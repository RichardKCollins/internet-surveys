"""Site-level fetches with a plain HTTP client: robots.txt, sitemap, security.txt, ads.txt.

These are small, polite requests (a handful per site), made once per survey.
"""
import re
from urllib.parse import urlsplit

import requests

MAX_BYTES = 512 * 1024


def _get(session, url, timeout):
    rec = {"url": url}
    try:
        r = session.get(url, timeout=timeout, allow_redirects=True, stream=True)
        body = r.raw.read(MAX_BYTES + 1, decode_content=True) or b""
        r.close()
        rec.update(
            status=r.status_code,
            final_url=r.url,
            content_type=r.headers.get("content-type", ""),
            bytes=min(len(body), MAX_BYTES),
            truncated=len(body) > MAX_BYTES,
        )
        return rec, body[:MAX_BYTES].decode("utf-8", "replace")
    except requests.RequestException as e:
        rec.update(status=None, error=f"{type(e).__name__}: {e}"[:300])
        return rec, ""


def origin_of(url):
    p = urlsplit(url)
    return f"{p.scheme}://{p.netloc}"


def fetch_robots(session, origin, timeout=15):
    rec, text = _get(session, origin + "/robots.txt", timeout)
    looks_text = "html" not in rec.get("content_type", "").lower()
    rec["sitemaps"] = re.findall(r"(?im)^\s*sitemap\s*:\s*(\S+)", text)[:50]
    rec["lines"] = text.count("\n") + 1 if text else 0
    rec["looks_like_robots"] = bool(looks_text and re.search(r"(?im)^\s*(user-agent|disallow|allow|sitemap)\s*:", text))
    return rec, (text if rec.get("status") and rec["status"] < 400 and looks_text else "")


def parse_robots(text):
    """Parse robots.txt into groups of (agents, rules) following RFC 9309."""
    groups, cur, in_agents = [], None, False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        key, val = line.split(":", 1)
        key, val = key.strip().lower(), val.strip()
        if key == "user-agent":
            if not in_agents:
                cur = {"agents": [], "rules": []}
                groups.append(cur)
            cur["agents"].append(val.lower())
            in_agents = True
        elif key in ("allow", "disallow"):
            in_agents = False
            if cur is not None and val:
                cur["rules"].append((key == "allow", val))
        else:
            in_agents = False
    return groups


def _rule_regex(pattern):
    anchored = pattern.endswith("$")
    body = re.escape(pattern[:-1] if anchored else pattern).replace(r"\*", ".*")
    return re.compile(body + ("$" if anchored else ""))


def robots_decision(text, url, agent_token):
    """RFC 9309: our product-token group (else *), longest match wins, allow wins ties.

    Python's urllib.robotparser is not used: it turns a rule like "Disallow: /?"
    into "Disallow: /" and so wrongly blocks whole sites (google.com, for one).
    Returns (allowed, matched_rule or None).
    """
    p = urlsplit(url)
    target = (p.path or "/") + ("?" + p.query if p.query else "")
    groups = parse_robots(text)
    token = agent_token.lower()
    rules = [r for g in groups if token in g["agents"] for r in g["rules"]]
    if not rules and not any(token in g["agents"] for g in groups):
        rules = [r for g in groups if "*" in g["agents"] for r in g["rules"]]
    best = None
    for allow, pat in rules:
        if _rule_regex(pat).match(target):
            key = (len(pat), allow)
            if best is None or key > best[0]:
                best = (key, allow, pat)
    if best is None:
        return True, None
    return best[1], ("Allow: " if best[1] else "Disallow: ") + best[2]


def robots_allows(robots_rec, robots_text, url, agent_token, unreachable_policy="allow"):
    """Return (allowed: bool, reason: str). 4xx = allow all; 5xx/unreachable per policy."""
    status = robots_rec.get("status")
    if status is None or status >= 500:
        return unreachable_policy == "allow", f"robots.txt unreachable (status={status}); policy={unreachable_policy}"
    if status >= 400:
        return True, f"robots.txt status {status}: allow all"
    ok, rule = robots_decision(robots_text, url, agent_token)
    return ok, ("allowed" if ok else "disallowed") + " by robots.txt" + (f" ({rule})" if rule else " (no matching rule)")


def fetch_sitemap(session, origin, sitemaps, timeout=15):
    url = sitemaps[0] if sitemaps else origin + "/sitemap.xml"
    rec, text = _get(session, url, timeout)
    rec["declared_in_robots"] = bool(sitemaps)
    head = text[:4000].lower()
    rec["kind"] = ("sitemapindex" if "<sitemapindex" in head else
                   "urlset" if "<urlset" in head else
                   "rss/atom" if ("<rss" in head or "<feed" in head) else
                   "gzip-or-binary" if url.endswith(".gz") else
                   "html" if "<html" in head else
                   "other" if text else "none")
    rec["loc_count_in_first_512KB"] = text.lower().count("<loc>")
    return rec


def fetch_security_txt(session, origin, timeout=15):
    rec, text = _get(session, origin + "/.well-known/security.txt", timeout)
    rec["has_contact"] = bool(re.search(r"(?im)^\s*contact\s*:", text)) and "html" not in rec.get("content_type", "")
    rec["has_expires"] = bool(re.search(r"(?im)^\s*expires\s*:", text))
    return rec


def fetch_ads_txt(session, origin, timeout=15):
    rec, text = _get(session, origin + "/ads.txt", timeout)
    ok = rec.get("status") == 200 and "html" not in rec.get("content_type", "").lower()
    lines = [l for l in text.splitlines() if l.strip() and not l.strip().startswith("#")] if ok else []
    rec["records"] = sum(1 for l in lines if l.count(",") >= 2)
    rec["valid"] = ok and rec["records"] > 0
    return rec


def make_session(user_agent):
    s = requests.Session()
    s.headers["User-Agent"] = user_agent
    s.headers["Accept-Language"] = "en-US,en;q=0.8"
    return s


EXIT_SERVICES = ["https://ifconfig.co/json", "https://www.cloudflare.com/cdn-cgi/trace"]


def exit_info(session, timeout=15):
    """Public exit IP and country of this machine, from one neutral lookup service.

    Tries ifconfig.co first and Cloudflare's trace endpoint as a fallback. The
    service used is recorded with the answer. Only the HTTP client is checked;
    the browser goes out through the same machine network.
    """
    import datetime as dt
    out = {"checked": dt.datetime.now().astimezone().isoformat(timespec="seconds")}
    for url in EXIT_SERVICES:
        try:
            r = session.get(url, timeout=timeout, headers={"Accept": "application/json"})
            if r.status_code != 200:
                out.setdefault("errors", []).append(f"{url}: HTTP {r.status_code}")
                continue
            if url.endswith("/json"):
                j = r.json()
                out.update(service=url, ip=j.get("ip"), country=j.get("country"), country_iso=j.get("country_iso"),
                           region=j.get("region_name"), city=j.get("city"), asn=j.get("asn"), asn_org=j.get("asn_org"))
            else:
                kv = dict(line.split("=", 1) for line in r.text.splitlines() if "=" in line)
                out.update(service=url, ip=kv.get("ip"), country_iso=kv.get("loc"), colo=kv.get("colo"))
            return out
        except (requests.RequestException, ValueError) as e:
            out.setdefault("errors", []).append(f"{url}: {type(e).__name__}")
    return out


DOH_SERVICES = ["https://dns.google/resolve", "https://cloudflare-dns.com/dns-query"]


def public_dns(session, host, timeout=10):
    """A, AAAA and CNAME answers for a host from a public DNS-over-HTTPS resolver.

    The local resolver of a runner can differ from public DNS (a proxy may invent
    addresses, or a home router may filter). This records what public DNS says, so a
    'connection closed' can be told apart from 'the name has no address at all'.
    """
    import datetime as dt
    out = {"host": host, "checked": dt.datetime.now().astimezone().isoformat(timespec="seconds")}
    for svc in DOH_SERVICES:
        try:
            ans, chain = {}, []
            for t, code in (("A", 1), ("AAAA", 28)):
                r = session.get(svc, params={"name": host, "type": t}, timeout=timeout, headers={"Accept": "application/dns-json"})
                r.raise_for_status()
                j = r.json()
                ans[t] = [a["data"] for a in j.get("Answer", []) if a.get("type") == code]
                ans["rcode_" + t] = j.get("Status")
                chain += [a["data"] for a in j.get("Answer", []) if a.get("type") == 5 and a["data"] not in chain]
            out.update(resolver=svc, a=ans["A"], aaaa=ans["AAAA"], cname=chain, rcode=ans["rcode_A"],
                       has_address=bool(ans["A"] or ans["AAAA"]))
            return out
        except (requests.RequestException, ValueError, KeyError) as e:
            out.setdefault("errors", []).append(f"{svc}: {type(e).__name__}")
    return out


PLAIN_HTTP_TESTS = ["http://neverssl.com/", "http://example.com/"]


def plain_http_check(session, timeout=15):
    """Does this runner get replies to unencrypted HTTP (port 80) test requests?

    Some networks (proxies, corporate or cloud egress) refuse port 80 for most or all
    hosts. Then http:// failures may be runner artifacts, not properties of the site.
    """
    import datetime as dt
    out = {"checked": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "tests": []}
    for url in PLAIN_HTTP_TESTS:
        try:
            r = session.get(url, timeout=timeout, allow_redirects=False)
            out["tests"].append({"url": url, "status": r.status_code})
        except requests.RequestException as e:
            out["tests"].append({"url": url, "error": f"{type(e).__name__}: {str(e)[:120]}"})
    out["works"] = any("status" in t for t in out["tests"])
    return out
