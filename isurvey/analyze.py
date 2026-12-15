"""Analyze a survey's raw data: derive metrics and run rule-based classifiers.

Usage:
    python -m isurvey.analyze data/<survey-id>

Reads raw/<nnnn>-<host>/ (meta.json, site.json, har.json.gz, page.html.gz,
text.txt.gz) and writes results.jsonl, results.csv and review.csv. Nothing is
fetched from the network, so this can be re-run whenever rules improve.

Every classifier returns {"value", "confidence", "evidence"}. Confidence is
"high", "medium" or "low". Cases that are low confidence or "unclear" go to
review.csv for a person to decide, with the screenshot path.
"""
import argparse
import csv
import gzip
import json
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

from .domains import host_of, registrable, site_of

SIG_DIR = Path(__file__).resolve().parent / "signatures"
MAX_HTML = 3_000_000
SECURITY_HEADERS = ["strict-transport-security", "content-security-policy", "content-security-policy-report-only",
                    "x-frame-options", "x-content-type-options", "referrer-policy", "permissions-policy",
                    "cross-origin-opener-policy", "cross-origin-embedder-policy", "cross-origin-resource-policy"]


# ---------------------------------------------------------------- signatures
def _compile_list(v):
    if isinstance(v, str):
        v = [v]
    out = []
    for p in v or []:
        p = p.split("\\;")[0]  # drop Wappalyzer ";version:" / ";confidence:" suffixes
        try:
            out.append(re.compile(p, re.I))
        except re.error:
            pass
    return out


def _compile_map(v):
    out = {}
    for k, p in (v or {}).items():
        if isinstance(p, list):
            p = p[0] if p else ""
        p = (p or "").split("\\;")[0]
        try:
            out[k.lower()] = re.compile(p, re.I) if p else None
        except re.error:
            pass
    return out


def load_signatures():
    raw = json.loads((SIG_DIR / "technologies.json").read_text(encoding="utf-8"))["technologies"]
    ext = SIG_DIR / "external"
    if ext.is_dir():  # optional Wappalyzer-format files, never overriding our own names
        for f in sorted(ext.glob("*.json")):
            try:
                for name, t in json.loads(f.read_text(encoding="utf-8")).items():
                    if name in raw or not isinstance(t, dict):
                        continue
                    raw[name] = {"cats": [f"wappalyzer:{c}" for c in t.get("cats", [])],
                                 "url": t.get("scriptSrc", []) if isinstance(t.get("scriptSrc"), list) else [t.get("scriptSrc")] if t.get("scriptSrc") else [],
                                 "headers": t.get("headers", {}), "cookies": list((t.get("cookies") or {}).keys()),
                                 "js": [k.split(".")[0] for k in (t.get("js") or {})],
                                 "meta": t.get("meta", {}), "html": t.get("html", []), "source": f.name}
            except (ValueError, OSError) as e:
                print(f"warning: could not load {f}: {e}", file=sys.stderr)
    sigs = {}
    for name, t in raw.items():
        sigs[name] = {"cats": t.get("cats", []), "url": _compile_list(t.get("url")),
                      "headers": _compile_map(t.get("headers")), "cookies": _compile_list(t.get("cookies")),
                      "html": _compile_list(t.get("html")), "js": set(t.get("js") or []),
                      "meta": _compile_map(t.get("meta"))}
    return sigs


def detect_technologies(sigs, req_urls, headers, cookie_names, html, globals_, meta_tags):
    found = {}
    for name, s in sigs.items():
        ev = []
        for rx in s["url"]:
            hit = next((u for u in req_urls if rx.search(u)), None)
            if hit:
                ev.append(f"request {hit[:120]}")
                break
        for h, rx in s["headers"].items():
            if h in headers and (rx is None or rx.search(headers[h])):
                ev.append(f"header {h}: {headers[h][:60]}")
                break
        for rx in s["cookies"]:
            hit = next((c for c in cookie_names if rx.search(c)), None)
            if hit:
                ev.append(f"cookie {hit}")
                break
        g = s["js"] & globals_
        if g:
            ev.append("global " + ",".join(sorted(g)[:3]))
        for m, rx in s["meta"].items():
            v = meta_tags.get(m)
            if v and (rx is None or rx.search(v)):
                ev.append(f"meta {m}={v[:60]}")
        if not ev:
            for rx in s["html"]:
                mm = rx.search(html)
                if mm:
                    ev.append(f"html …{mm.group(0)[:60]}…")
                    break
        if ev:
            strong = any(not e.startswith("html") for e in ev)
            found[name] = {"cats": s["cats"], "confidence": "high" if strong or len(ev) > 1 else "medium", "evidence": ev}
    return found


# ---------------------------------------------------------------- helpers
def jl(path):
    try:
        with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
            return f.read()
    except (OSError, EOFError):
        return ""


def median(xs):
    xs = [x for x in xs if isinstance(x, (int, float))]
    return statistics.median(xs) if xs else None


def resource_class(entry):
    rt = (entry.get("_resourceType") or "").lower()
    mime = ((entry.get("response") or {}).get("content") or {}).get("mimeType", "").lower()
    url = entry["request"]["url"].split("?")[0].lower()
    if rt in ("document", "stylesheet", "script", "image", "font", "media", "xhr", "fetch", "websocket", "manifest", "ping", "eventsource"):
        return {"xhr": "fetch/xhr", "fetch": "fetch/xhr", "eventsource": "fetch/xhr"}.get(rt, rt)
    if "javascript" in mime or url.endswith((".js", ".mjs")):
        return "script"
    if mime.startswith("image/"):
        return "image"
    if "css" in mime:
        return "stylesheet"
    if "font" in mime or url.endswith((".woff", ".woff2", ".ttf", ".otf")):
        return "font"
    if mime.startswith(("video/", "audio/")):
        return "media"
    if "html" in mime:
        return "document"
    return rt or "other"


def fmt_class(entry):
    mime = ((entry.get("response") or {}).get("content") or {}).get("mimeType", "").lower().split(";")[0].strip()
    return mime or "unknown"


# ---------------------------------------------------------------- classifiers
CONSENT_STRONG = [r"accept all( cookies)?", r"reject all", r"allow all( cookies)?", r"we use cookies", r"(site|website) uses cookies",
                  r"accept cookies", r"we and our (\d+ )?partners", r"cookies? (and similar technologies )?to (improve|personali[sz]e|enhance)",
                  r"alle akzeptieren", r"tout accepter", r"aceptar todo", r"accetta tutto", r"i agree to the use of cookies",
                  r"before you continue to"]
CONSENT_WEAK = [r"cookie (settings|preferences|policy|notice)", r"manage cookies", r"your privacy choices", r"do not sell",
                r"privacy settings", r"consent"]


def classify_consent(text, techs, blocked):
    if blocked:
        return {"value": "n/a", "confidence": "high", "evidence": ["page blocked or not loaded"], "vendors": []}
    t = text.lower()[:200_000]
    strong = [p for p in CONSENT_STRONG if re.search(p, t)]
    weak = [p for p in CONSENT_WEAK if re.search(p, t)]
    vendors = [n for n, v in techs.items() if "Consent management" in v["cats"] and "IAB" not in n]
    apis = [n for n, v in techs.items() if "Consent management" in v["cats"] and "IAB" in n]
    ev = [f"text: {p}" for p in strong] + [f"weak text: {p}" for p in weak] + [f"vendor: {v}" for v in vendors + apis]
    if strong and (vendors or len(strong) >= 2 or weak):
        return {"value": "banner", "confidence": "high", "evidence": ev, "vendors": vendors}
    if strong:
        return {"value": "banner", "confidence": "medium", "evidence": ev, "vendors": vendors}
    if vendors or apis:
        # CMP code loaded but no banner text in the main document: it may be hidden
        # for this region, inside an iframe or shadow DOM, or not shown yet.
        return {"value": "unclear", "confidence": "low",
                "evidence": ev + ["CMP loaded but no banner text in main-document innerText"], "vendors": vendors}
    return {"value": "none", "confidence": "medium" if weak else "high", "evidence": ev or ["no CMP and no banner text"], "vendors": []}


CHALLENGE_PATTERNS = [
    ("cloudflare-challenge", r"<title>\s*(just a moment|attention required!? \| cloudflare|un instant)|_cf_chl_opt|cf-chl-|cf_chl_"),
    ("datadome-captcha", r"captcha-delivery\.com|geo\.captcha-delivery"),
    ("perimeterx-captcha", r"px-captcha|press (&amp;|&) hold"),
    ("akamai-block", r"<title>\s*access denied\s*</title>[\s\S]{0,2000}reference\s*#"),
    ("imperva-block", r"_incapsula_resource|request unsuccessful\. incapsula"),
    ("aws-waf-challenge", r"awswaf\.com/.*challenge|aws-waf-token|gokuprops"),
    ("kasada", r"kpsdk|ips\.js\?"),
    ("generic-captcha-page", r"<title>[^<]{0,60}(captcha|are you a robot|verify you are human|bot check|security check)[^<]{0,60}</title>"),
]


def classify_challenge(meta, html, text_chars, techs, n_requests):
    status = meta.get("status")
    h = html.lower()[:MAX_HTML]
    ev = []
    protection = [n for n, v in techs.items() if "Bot protection" in v["cats"]]
    captchas = [n for n, v in techs.items() if "CAPTCHA" in v["cats"]]
    if not meta.get("ok"):
        return {"value": "not-loaded", "confidence": "high", "evidence": [meta.get("error") or meta.get("skipped") or "no response"],
                "protection": protection, "captcha_widgets": captchas}
    for name, pat in CHALLENGE_PATTERNS:
        m = re.search(pat, h)
        if m:
            ev.append(f"html matches {name}: …{m.group(0)[:60]}…")
            conf = "high" if (status in (401, 403, 405, 429, 503) or text_chars < 1500) else "medium"
            return {"value": name, "confidence": conf, "evidence": ev + [f"status {status}", f"text chars {text_chars}"],
                    "protection": protection, "captcha_widgets": captchas}
    if status in (401, 403, 405, 429, 503):
        return {"value": "blocked-unknown", "confidence": "medium" if text_chars < 1500 else "low",
                "evidence": [f"HTTP {status}", f"text chars {text_chars}", f"server {meta.get('main_headers', {}).get('server', '')}"],
                "protection": protection, "captcha_widgets": captchas}
    if captchas and text_chars < 1000:
        return {"value": "captcha-widget", "confidence": "low",
                "evidence": [f"captcha script {captchas}", f"text chars {text_chars}"], "protection": protection, "captcha_widgets": captchas}
    if status and status < 400 and text_chars < 100:
        return {"value": "unclear-empty-page", "confidence": "low",
                "evidence": [f"HTTP {status} but only {text_chars} visible text chars, {n_requests} requests"],
                "protection": protection, "captcha_widgets": captchas}
    return {"value": "none", "confidence": "high", "evidence": [f"HTTP {status}", f"text chars {text_chars}"] +
            ([f"protection present: {', '.join(protection)}"] if protection else []),
            "protection": protection, "captcha_widgets": captchas}


LOGIN_PATH = re.compile(r"/(login|log-in|signin|sign-in|sign_in|accounts?/|auth\b|authorize|sso|identity|uas/login|checkpoint|session)", re.I)
LOGIN_TEXT = [r"(sign|log) ?in to (continue|see|view|access|read)", r"login to continue", r"you must be (logged|signed) in",
              r"forgot (your )?password", r"(sign|log) in with (google|apple|facebook)"]
REG_TEXT = [r"(create|open) (a |an |your )?(free )?account to (continue|see|view|read|access)", r"sign up to (continue|see|view|read)",
            r"join (now )?to (see|view|continue)", r"register to (continue|read|view)"]
PAYWALL_TEXT = [r"subscribe to (continue|read|keep reading)", r"(for|exclusive to) subscribers only", r"to continue reading",
                r"this (article|content|story) is (for|available to) subscribers", r"unlock (this|full) (article|access)",
                r"you('ve| have) (reached|read) (your|all) (free|\d+ free) (articles?|limit)"]


def is_accessible_for_free_false(jsonld_list):
    for s in jsonld_list or []:
        if re.search(r'"isAccessibleForFree"\s*:\s*("?false"?|"False")', s, re.I):
            return True
    return False


def classify_wall(meta, text, techs, blocked):
    if blocked:
        return {"value": "n/a", "confidence": "high", "evidence": ["page blocked or not loaded"]}
    page = meta.get("page") or {}
    t = text.lower()[:200_000]
    tc = page.get("text_chars") or 0
    ev = []
    final, start = meta.get("final_url") or "", meta.get("input_url") or ""
    login_redirect = bool(LOGIN_PATH.search(final.split("?")[0])) and not LOGIN_PATH.search(start)
    if login_redirect:
        ev.append(f"redirected to login-like URL {final[:100]}")
    pw = page.get("password_inputs_visible") or 0
    if pw:
        ev.append(f"{pw} visible password field(s); page text {tc} chars")
    lt = [p for p in LOGIN_TEXT if re.search(p, t)]
    rt = [p for p in REG_TEXT if re.search(p, t)]
    pt = [p for p in PAYWALL_TEXT if re.search(p, t)]
    free_false = is_accessible_for_free_false(page.get("jsonld"))
    pay_vendors = [n for n, v in techs.items() if "Paywall" in v["cats"]]
    ev += [f"login text: {p}" for p in lt] + [f"registration text: {p}" for p in rt] + [f"paywall text: {p}" for p in pt]
    if free_false:
        ev.append('JSON-LD isAccessibleForFree=false')
    if pay_vendors:
        ev.append("paywall vendor: " + ", ".join(pay_vendors))
    if free_false or (pt and pay_vendors):
        return {"value": "paywall", "confidence": "high", "evidence": ev}
    if pt:
        return {"value": "paywall", "confidence": "low", "evidence": ev}
    if login_redirect or (pw and tc < 3000) or (pw and lt):
        return {"value": "login-wall", "confidence": "high" if (login_redirect or lt) else "medium", "evidence": ev}
    if rt:
        return {"value": "registration-wall", "confidence": "low", "evidence": ev}
    if lt:
        return {"value": "unclear", "confidence": "low", "evidence": ev + ["login text without password field"]}
    return {"value": "open", "confidence": "high" if not pw else "medium",
            "evidence": ev or ["no login redirect, password field, wall text or paywall marker"],
            "paywall_vendor_present": pay_vendors}


# ---------------------------------------------------------------- per site
def analyze_site(d: Path, sigs):
    meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    site = json.loads((d / "site.json").read_text(encoding="utf-8")) if (d / "site.json").exists() else {}
    har = {}
    if (d / "har.json.gz").exists():
        try:
            har = json.loads(jl(d / "har.json.gz") or "{}")
        except ValueError:
            har = {}
    entries = (har.get("log") or {}).get("entries", [])
    html = jl(d / "page.html.gz")[:MAX_HTML]
    text = jl(d / "text.txt.gz")
    page = meta.get("page") or {}
    final = meta.get("final_url") or meta.get("input_url")
    first = site_of(final)
    r = {"n": meta.get("n"), "dir": d.name, "input_url": meta.get("input_url"), "final_url": meta.get("final_url"),
         "site": first, "ok": bool(meta.get("ok")), "status": meta.get("status"),
         "error": meta.get("error") or meta.get("skipped"), "attempt": meta.get("attempt")}
    r["offsite_redirect"] = bool(meta.get("final_url")) and site_of(meta["input_url"]) != first
    r["redirects"] = len(meta.get("redirect_chain") or [])
    r["screenshot"] = str(d / "screenshot.png") if (d / "screenshot.png").exists() else None

    # ---- requests (HAR)
    by_class, bytes_class, fmts, protos, tp_domains, fail = Counter(), Counter(), Counter(), Counter(), Counter(), 0
    tx_total = dec_total = js_mime_bytes = 0
    tp_req = tp_bytes = 0
    for e in entries:
        resp = e.get("response") or {}
        url = e["request"]["url"]
        if url.startswith("data:"):
            continue
        tx = resp.get("_transferSize")
        if not isinstance(tx, (int, float)) or tx < 0:
            tx = max(resp.get("bodySize") or 0, 0) + max(resp.get("headersSize") or 0, 0)
        dec = max(((resp.get("content") or {}).get("size") or 0), 0)
        c = resource_class(e)
        by_class[c] += 1
        bytes_class[c] += tx
        if dec > 0:  # count formats only for responses that carried a body
            fmts[fmt_class(e)] += 1
        if "javascript" in fmt_class(e) or "ecmascript" in fmt_class(e):
            js_mime_bytes += tx
        protos[(resp.get("httpVersion") or "?").lower()] += 1
        tx_total += tx
        dec_total += dec
        st = resp.get("status") or 0
        if st == 0 or st >= 400:
            fail += 1
        dom = site_of(url)
        if dom and dom != first:
            tp_req += 1
            tp_bytes += tx
            tp_domains[dom] += 1
    # Note: Playwright's HAR _transferSize equals the encoded body size; it does not
    # include HTTP headers (headersSize is reported as 0). So bytes_transfer is
    # "compressed body bytes", slightly below what DevTools shows as transferred.
    r.update(requests=len([e for e in entries if not e["request"]["url"].startswith("data:")]),
             bytes_transfer=tx_total, bytes_decoded=dec_total, failed_requests=fail,
             third_party_requests=tp_req, third_party_bytes=tp_bytes, third_party_domains=len(tp_domains),
             third_party_top=[d_ for d_, _ in tp_domains.most_common(15)],
             requests_by_type=dict(by_class), bytes_by_type=dict(bytes_class),
             js_bytes=js_mime_bytes, js_bytes_script_tags=bytes_class.get("script", 0), image_bytes=bytes_class.get("image", 0),
             formats=dict(fmts.most_common(25)), protocols=dict(protos))

    # ---- cookies set before any interaction
    cks = meta.get("cookies") or []
    tp_ck = [c for c in cks if registrable((c.get("domain") or "").lstrip(".")) != first]
    now = None
    try:
        import datetime as _dt
        now = _dt.datetime.fromisoformat(meta.get("finished")).timestamp()
    except (TypeError, ValueError):
        pass
    persistent = [c for c in cks if (c.get("expires") or -1) > 0]
    max_days = max(((c["expires"] - now) / 86400 for c in persistent), default=None) if now else None
    r.update(cookies=len(cks), cookies_third_party=len(tp_ck), cookies_session=len(cks) - len(persistent),
             cookies_max_days=round(max_days, 1) if max_days is not None else None,
             cookies_not_secure=sum(1 for c in cks if not c.get("secure")),
             cookies_samesite_none=sum(1 for c in cks if c.get("sameSite") == "None"),
             cookie_domains=sorted({(c.get("domain") or "").lstrip(".") for c in cks}),
             local_storage_keys=page.get("local_storage_keys"))

    # ---- main document headers
    hdr = {k.lower(): v for k, v in (meta.get("main_headers") or {}).items()}
    r.update(server=hdr.get("server"), content_type=hdr.get("content-type"), content_encoding=hdr.get("content-encoding"),
             cache_control=hdr.get("cache-control"),
             security_headers=[h for h in SECURITY_HEADERS if h in hdr],
             hsts=hdr.get("strict-transport-security"), tls_protocol=(meta.get("tls") or {}).get("protocol"),
             server_ip=(meta.get("server_addr") or {}).get("ipAddress"))

    # ---- performance
    nt = page.get("nav_timing") or {}
    vit = page.get("vitals") or {}
    cov = meta.get("js_coverage") or {}
    r.update(ttfb_ms=_r(nt.get("ttfb")), dcl_ms=_r(nt.get("dom_content_loaded")), load_ms=_r(nt.get("load")),
             fcp_ms=_r((page.get("paint") or {}).get("first-contentful-paint")), lcp_ms=_r(vit.get("lcp")),
             cls=round(vit["cls"], 4) if isinstance(vit.get("cls"), (int, float)) else None,
             long_task_ms=_r(vit.get("long_task_ms")), main_protocol=nt.get("protocol"),
             js_coverage_unused_pct=cov.get("unused_pct"), js_coverage_total_chars=cov.get("total_chars"),
             timeouts=[k for k in ("nav_timeout", "load_timeout", "networkidle_timeout") if meta.get(k)],
             console_errors=len(meta.get("console_errors") or []))

    # ---- DOM and content
    cnt = page.get("counts") or {}
    r.update(title=page.get("title"), lang=page.get("lang"), elements=cnt.get("elements"), dom_depth=cnt.get("max_depth"),
             scripts=cnt.get("scripts"), scripts_external=cnt.get("scripts_external"), iframes=cnt.get("iframes"),
             images=cnt.get("images"), images_no_alt=cnt.get("images_no_alt"), links=cnt.get("links"),
             forms=cnt.get("forms"), shadow_hosts=cnt.get("shadow_hosts"),
             text_chars=page.get("text_chars"), text_words=page.get("text_words"), html_chars=page.get("html_chars"),
             text_chars_per_kb=round(page["text_chars"] / (tx_total / 1024), 2) if page.get("text_chars") and tx_total else None)

    # ---- machine-readability and completeness
    types = Counter()
    for s in page.get("jsonld") or []:
        for m in re.finditer(r'"@type"\s*:\s*"([^"]+)"', s):
            types[m.group(1)] += 1
    rob, sm = site.get("robots") or {}, site.get("sitemap") or {}
    r.update(meta_description=bool((page.get("meta") or {}).get("description")), canonical=bool(page.get("canonical")),
             hreflang=page.get("hreflang_count"), opengraph=page.get("opengraph_count"), jsonld_blocks=len(page.get("jsonld") or []),
             jsonld_types=dict(types.most_common(10)), microdata_items=page.get("microdata_items"), feeds=len(page.get("feeds") or []),
             robots_txt=rob.get("status") == 200 and bool(rob.get("looks_like_robots")), robots_sitemaps=len(rob.get("sitemaps") or []),
             sitemap_status=sm.get("status"), sitemap_kind=sm.get("kind"),
             security_txt=bool((site.get("security_txt") or {}).get("has_contact")),
             ads_txt=bool((site.get("ads_txt") or {}).get("valid")), ads_txt_records=(site.get("ads_txt") or {}).get("records"),
             legal_links={k: bool(v) for k, v in (page.get("legal_links") or {}).items()},
             manifest=bool(page.get("manifest")), service_worker=page.get("service_worker_controlled"))

    # ---- classifiers
    req_urls = [e["request"]["url"] for e in entries if not e["request"]["url"].startswith("data:")]
    globals_ = set(page.get("window_globals") or [])
    meta_tags = {k: v for k, v in (page.get("meta") or {}).items() if v}
    techs = detect_technologies(sigs, req_urls, hdr, [c.get("name", "") for c in cks], html, globals_, meta_tags)
    r["technologies"] = {k: {"cats": v["cats"], "confidence": v["confidence"], "evidence": v["evidence"]} for k, v in sorted(techs.items())}
    r["tech_categories"] = sorted({c for v in techs.values() for c in v["cats"]})
    ch = classify_challenge(meta, html, page.get("text_chars") or 0, techs, r["requests"])
    blocked = ch["value"] not in ("none",)  and ch["confidence"] != "low" or not meta.get("ok")
    r["challenge"] = ch
    r["consent"] = classify_consent(text, techs, blocked)
    r["wall"] = classify_wall(meta, text, techs, blocked)
    r["page_kind"] = ("not-loaded" if not meta.get("ok") else "challenge" if ch["value"] not in ("none", "unclear-empty-page", "captcha-widget")
                      else "http-error" if (meta.get("status") or 0) >= 400 else
                      "non-html" if "html" not in (hdr.get("content-type") or "html") else
                      "empty" if (page.get("text_chars") or 0) < 50 else "content")
    return r


def _r(x):
    return round(x) if isinstance(x, (int, float)) else None


CSV_FIELDS = ["n", "input_url", "final_url", "site", "ok", "status", "page_kind", "error", "offsite_redirect", "redirects",
              "requests", "bytes_transfer", "bytes_decoded", "js_bytes", "image_bytes", "third_party_requests", "third_party_domains",
              "third_party_bytes", "failed_requests", "cookies", "cookies_third_party", "cookies_max_days", "local_storage_keys",
              "ttfb_ms", "fcp_ms", "lcp_ms", "cls", "dcl_ms", "load_ms", "long_task_ms", "js_coverage_unused_pct", "main_protocol",
              "server", "content_encoding", "security_headers", "elements", "dom_depth", "scripts", "iframes", "images",
              "text_chars", "text_words", "lang", "title", "meta_description", "canonical", "opengraph", "jsonld_blocks", "feeds",
              "robots_txt", "sitemap_kind", "security_txt", "ads_txt",
              "challenge", "challenge_conf", "consent", "consent_conf", "consent_vendors", "wall", "wall_conf", "technologies", "screenshot"]


def flat(r):
    row = {k: r.get(k) for k in CSV_FIELDS}
    row["security_headers"] = " ".join(r.get("security_headers") or [])
    row["challenge"], row["challenge_conf"] = r["challenge"]["value"], r["challenge"]["confidence"]
    row["consent"], row["consent_conf"] = r["consent"]["value"], r["consent"]["confidence"]
    row["consent_vendors"] = " ".join(r["consent"].get("vendors") or [])
    row["wall"], row["wall_conf"] = r["wall"]["value"], r["wall"]["confidence"]
    row["technologies"] = "; ".join(r["technologies"].keys())
    return row


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("survey_dir")
    a = ap.parse_args()
    out = Path(a.survey_dir)
    sigs = load_signatures()
    results, review = [], []
    for d in sorted((out / "raw").iterdir()):
        if not (d / "meta.json").exists():
            continue
        try:
            r = analyze_site(d, sigs)
        except Exception as e:  # log and continue; one bad file must not stop the run
            print(f"error analyzing {d}: {type(e).__name__}: {e}", file=sys.stderr)
            with open(out / "errors.log", "a", encoding="utf-8") as f:
                f.write(f"analyze\t{d.name}\t{type(e).__name__}: {e}\n")
            continue
        results.append(r)
        for cname in ("challenge", "consent", "wall"):
            c = r[cname]
            if c["confidence"] == "low" or c["value"] == "unclear":
                review.append({"n": r["n"], "site": r["site"], "url": r["final_url"] or r["input_url"], "classifier": cname,
                               "value": c["value"], "confidence": c["confidence"], "evidence": " | ".join(c["evidence"])[:600],
                               "screenshot": r["screenshot"], "human_decision": ""})
    with open(out / "results.jsonl", "w", encoding="utf-8") as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False, default=str) + "\n")
    with open(out / "results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        w.writeheader()
        for r in results:
            w.writerow(flat(r))
    with open(out / "review.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["n", "site", "url", "classifier", "value", "confidence", "evidence", "screenshot", "human_decision"])
        w.writeheader()
        w.writerows(review)
    print(f"{len(results)} sites analyzed, {len(review)} rows for human review -> {out}")


if __name__ == "__main__":
    main()
