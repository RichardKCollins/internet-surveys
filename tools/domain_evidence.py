"""Collect who-runs-this-domain evidence: RDAP, public DNS, TLS certificate, plain HTTP(S) probes.

Usage: python tools/domain_evidence.py <domain> <out.json> [extra hosts...]

Everything comes from public sources and is stored with the time it was checked:
- RDAP for the domain (registry, then registrar link if present);
- public DNS-over-HTTPS answers (dns.google) for the domain, www and any extra hosts;
- RDAP for the IP addresses found (A records and SPF ip4: entries);
- the TLS certificate each host presents (read without trusting it, so expired or
  mismatched certificates are recorded rather than refused);
- one HTTP and one HTTPS request per host, without following redirects.
Used for the "organization behind the page" section when ownership is unclear.
"""
import datetime as dt
import json
import re
import socket
import ssl
import subprocess
import sys

import requests
import urllib3

from isurvey.sitefetch import robots_decision

AGENT_TOKEN = "InternetSurveys"

urllib3.disable_warnings()
UA = "InternetSurveys-evidence/0.1 (+https://github.com/RichardKCollins/internet-surveys)"
S = requests.Session()
S.headers["User-Agent"] = UA


def now():
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def doh(name, t):
    try:
        j = S.get("https://dns.google/resolve", params={"name": name, "type": t}, timeout=15).json()
        return {"status": j.get("Status"), "answer": [a["data"] for a in j.get("Answer", [])],
                "authority": [a["data"] for a in j.get("Authority", [])]}
    except (requests.RequestException, ValueError) as e:
        return {"error": type(e).__name__}


def rdap(url):
    try:
        r = S.get(url, timeout=20, headers={"Accept": "application/rdap+json"})
        j = r.json()
    except (requests.RequestException, ValueError) as e:
        return {"url": url, "error": type(e).__name__}
    ents = []
    for e in j.get("entities", []):
        v = (e.get("vcardArray") or [None, []])[1]
        ents.append({"roles": e.get("roles"), "fn": next((x[3] for x in v if x[0] == "fn"), None),
                     "org": next((x[3] for x in v if x[0] == "org"), None),
                     "country": next((x[1].get("cc") for x in v if x[0] == "adr" and isinstance(x[1], dict)), None)})
    return {"url": url, "status_code": r.status_code, "handle": j.get("handle"), "name": j.get("name") or j.get("ldhName"),
            "country": j.get("country"), "range": [j.get("startAddress"), j.get("endAddress")] if j.get("startAddress") else None,
            "events": j.get("events"), "status": j.get("status"),
            "nameservers": [n.get("ldhName") for n in j.get("nameservers", [])] or None, "entities": ents,
            "remarks": [" ".join(x.get("description", [])) for x in j.get("remarks", [])][:3] or None}


def cert(host):
    ctx = ssl.create_default_context()
    ctx.check_hostname, ctx.verify_mode = False, ssl.CERT_NONE
    try:
        with socket.create_connection((host, 443), timeout=15) as sock, ctx.wrap_socket(sock, server_hostname=host) as s:
            der = s.getpeercert(binary_form=True)
            proto = s.version()
    except (OSError, ssl.SSLError) as e:
        return {"host": host, "error": f"{type(e).__name__}: {str(e)[:160]}"}
    pem = ssl.DER_cert_to_PEM_cert(der)
    out = subprocess.run(["openssl", "x509", "-noout", "-subject", "-issuer", "-dates", "-serial", "-ext", "subjectAltName"],
                         input=pem, capture_output=True, text=True).stdout
    return {"host": host, "tls": proto, "openssl": out.strip().splitlines()}


def probe(url):
    try:
        r = S.get(url, timeout=20, allow_redirects=False, verify=False)
        return {"url": url, "status": r.status_code, "location": r.headers.get("location"), "server": r.headers.get("server"),
                "content_type": r.headers.get("content-type"), "bytes": len(r.content), "title": (re.search(rb"<title>(.*?)</title>", r.content, re.I | re.S) or [None, b""])[1].decode("utf-8", "replace")[:120]}
    except requests.RequestException as e:
        return {"url": url, "error": f"{type(e).__name__}: {str(e)[:160]}"}


def robots_ok(host):
    """Respect robots.txt for the HTTP probes, as the survey does (certificates and DNS are not fetches of pages)."""
    try:
        r = S.get(f"https://{host}/robots.txt", timeout=15)
    except requests.RequestException:
        return True, "robots.txt unreachable"
    if r.status_code != 200:
        return True, f"robots.txt HTTP {r.status_code}"
    ok, rule = robots_decision(r.text, f"https://{host}/", AGENT_TOKEN)
    return ok, rule


def main():
    domain, out = sys.argv[1], sys.argv[2]
    hosts = [domain, "www." + domain] + sys.argv[3:]
    ev = {"domain": domain, "checked": now(), "note": "Probes ran from the survey runner; DNS answers are from public DNS (dns.google), not the runner's resolver. Check plain_http_works: some runners cannot reach port 80 at all.", "plain_http_works": None,
          "rdap_domain": rdap(f"https://rdap.org/domain/{domain}"), "dns": {}, "ip_rdap": {}, "certificates": [], "http": []}
    for t in ("NS", "SOA", "MX", "TXT", "CAA"):
        ev["dns"][f"{domain} {t}"] = doh(domain, t)
    ips = set()
    for h in hosts:
        for t in ("A", "AAAA", "CNAME"):
            a = doh(h, t)
            ev["dns"][f"{h} {t}"] = a
            if t in ("A", "AAAA"):
                ips |= {x for x in a.get("answer", []) if re.fullmatch(r"[\d.]+|[0-9a-f:]+", x)}
    for txt in ev["dns"][f"{domain} TXT"].get("answer", []):
        ips |= set(re.findall(r"ip4:([\d.]+)", txt))
    for ip in sorted(ips)[:12]:
        rec = rdap(f"https://rdap.org/ip/{ip}")
        if not rec.get("name"):  # rdap.org can rate-limit; ARIN redirects to the right registry
            rec = rdap(f"https://rdap.arin.net/registry/ip/{ip}")
        ev["ip_rdap"][ip] = rec
    ctl = [probe(u) for u in ("http://neverssl.com/", "http://example.com/")]
    ev["plain_http_works"], ev["plain_http_control"] = any("status" in c for c in ctl), ctl
    for h in hosts:
        ev["certificates"].append(cert(h))
        ok, rule = robots_ok(h)
        if ok:
            ev["http"] += [probe(f"http://{h}/"), probe(f"https://{h}/")]
        else:
            ev["http"].append({"url": f"https://{h}/", "skipped": "robots.txt disallows / for our agent", "rule": rule})
    with open(out, "w", encoding="utf-8") as f:
        json.dump(ev, f, indent=1, ensure_ascii=False)
    print(out)


if __name__ == "__main__":
    main()
