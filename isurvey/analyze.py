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
from urllib.parse import urlsplit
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
        if meta.get("skipped") == "robots":
            return {"value": "n/a", "confidence": "high", "evidence": ["not visited: " + (meta.get("reason") or "robots.txt")],
                    "protection": protection, "captcha_widgets": captchas}
        ev = [meta.get("error") or meta.get("skipped") or "no response"]
        if (meta.get("dns_public") or {}).get("has_address") is False:
            ev.append("public DNS has no A/AAAA address for the host")
        return {"value": "not-loaded", "confidence": "high", "evidence": ev,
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



# ---------------------------------------------------------------- challenge details (vendor-aware)
VENDOR_OF = {"cloudflare-challenge": "Cloudflare", "datadome-captcha": "DataDome", "perimeterx-captcha": "HUMAN (PerimeterX)",
             "akamai-block": "Akamai", "imperva-block": "Imperva", "aws-waf-challenge": "AWS WAF", "kasada": "Kasada"}
WATCH_VENDOR = {"cloudflare": "Cloudflare", "datadome": "DataDome", "perimeterx": "HUMAN (PerimeterX)", "akamai": "Akamai",
                "imperva": "Imperva", "aws-waf": "AWS WAF", "generic": None}
BRAND_RE = re.compile(r"cloudflare|akamai|datadome|perimeterx|human security|imperva|incapsula|aws waf|kasada|hcaptcha|recaptcha", re.I)


def challenge_type(vendor, html, text):
    h, t = html.lower(), text.lower()
    if vendor == "Cloudflare":
        m = re.search(r"error(?: code)?:?\s*(10\d\d)", t) or re.search(r"error(?: code)?:?\s*(10\d\d)", h)
        if m or "attention required" in h[:3000] or "sorry, you have been blocked" in t:
            return "block-page" + (f" (error {m.group(1)})" if m else "")
        kind = "interstitial (Just a moment / managed or JS challenge)"
        if "challenges.cloudflare.com/turnstile" in h or "cf-turnstile" in h:
            kind += " + Turnstile widget"
        return kind
    if vendor == "DataDome":
        return "captcha interstitial"
    if vendor == "HUMAN (PerimeterX)":
        return "press-and-hold captcha" if "hold" in h else "captcha"
    if vendor == "Akamai":
        return "access-denied block page"
    if vendor == "Imperva":
        return "block or challenge page"
    if vendor == "AWS WAF":
        return "challenge or captcha"
    return None


def ray_id(vendor, headers, html, text):
    if vendor == "Cloudflare":
        m = re.search(r"ray id:?\s*([0-9a-f]{16})", text, re.I) or re.search(r"ray id:?\s*(?:<[^>]+>\s*)*([0-9a-f]{16})", html, re.I)
        if m:
            return {"id": m.group(1), "evidence": "Ray ID in page"}
        if headers.get("cf-ray"):
            return {"id": headers["cf-ray"], "evidence": "cf-ray header"}
    if vendor == "Akamai":
        m = re.search(r"reference\s*#\s*([0-9a-f.]+)", html, re.I)
        if m:
            return {"id": m.group(1), "evidence": "Reference # in page"}
    if vendor == "DataDome":
        m = re.search(r"'cid'\s*:\s*'([^']+)'", html)
        if m:
            return {"id": m.group(1)[:80], "evidence": "dd.cid in page"}
    if vendor == "Imperva":
        m = re.search(r"incident id:?\s*([0-9-]+)", html, re.I)
        if m:
            return {"id": m.group(1), "evidence": "Incident ID in page"}
    return None


def challenge_details(meta, html, text, ch, headers, challenge_html=""):
    """Vendor, type, hold time, Ray ID and vendor branding for bot challenges."""
    watch = meta.get("challenge_watch")
    vendor, src_html = VENDOR_OF.get(ch["value"]), html
    if not vendor and ch["value"] == "blocked-unknown":
        srv = (headers.get("server") or "").lower()
        vendor = "Cloudflare" if "cloudflare" in srv else "Akamai" if "akamai" in srv else None
    if watch and not vendor:
        vendor = next((WATCH_VENDOR[m] for m in watch.get("markers", []) if WATCH_VENDOR.get(m)), None)
    if watch and challenge_html:
        src_html = challenge_html
    challenged = ch["value"] not in ("none", "n/a", "not-loaded", "unclear-empty-page", "captcha-widget") or bool(watch)
    out = {"challenge_vendor": vendor if challenged else None,
           "challenge_type": (challenge_type(vendor, src_html, text) or ch["value"]) if challenged else None,
           "challenge_cleared": None, "challenge_held_ms": None,
           "challenge_ray_id": None}
    if watch:
        out["challenge_cleared"] = watch.get("cleared_s") is not None
        out["challenge_held_ms"] = round(watch["cleared_s"] * 1000) if watch.get("cleared_s") is not None else None
    elif challenged:
        out["challenge_cleared"] = False
    if challenged:
        out["challenge_ray_id"] = ray_id(vendor, headers, src_html, text)
    # vendor branding visible on the final page (text share from visible text, area from element boxes)
    page = meta.get("page") or {}
    brands = page.get("branding") or []
    vp = page.get("viewport") or {"w": 1366, "h": 768}
    area = 0
    for b in brands:
        x0, y0 = max(b["x"], 0), max(b["y"], 0)
        x1, y1 = min(b["x"] + b["w"], vp["w"]), min(b["y"] + b["h"], vp["h"])
        if x1 > x0 and y1 > y0:
            area += (x1 - x0) * (y1 - y0)
    lines = [l for l in text.splitlines() if l.strip()]
    brand_chars = sum(len(l) for l in lines if BRAND_RE.search(l))
    have = "branding" in page  # crawls before engine 0.1.0+challenge-watch did not record it
    out.update(vendor_branding_visible=bool(brands) if have else None,
               vendor_branding_vendors=sorted({b["vendor"] for b in brands}) if have else None,
               vendor_branding_text_share=round(brand_chars / max(len(text), 1), 4) if text else None,
               vendor_branding_area_share=round(min(area / (vp["w"] * vp["h"]), 1.0), 4) if have else None)
    return out


# ---------------------------------------------------------------- organizations and request classes
def load_organizations():
    raw = json.loads((SIG_DIR / "organizations.json").read_text(encoding="utf-8"))["organizations"]
    return {d.lower(): org for org, ds in raw.items() for d in ds}


TELEMETRY_URL = re.compile(
    r"/(gen_204|client_204|generate_204|collect|g/collect|j/collect|beacon|b/ss/|log(?:ging)?(?:\?|$|/)|track|pixel|"
    r"tr(?:\?|/)|events?(?:\?|$|/)|rum(?:\?|$|/)|telemetry|metrics(?:\?|$|/)|ping(?:\?|$)|csp[-_/]?report|report-to(?:\?|$|/)|"
    r"v1/events|i/jot|ajax/bz|ajax/bnzai|cdn-cgi/rum)", re.I)


def is_telemetry(entry):
    """Beacon / telemetry: ping resource type, known collector paths, or empty 204 replies to scripts."""
    rt = (entry.get("_resourceType") or "").lower()
    url = entry["request"]["url"]
    resp = entry.get("response") or {}
    if rt == "ping":
        return True, "resource type ping"
    path = re.sub(r"^[a-z]+://[^/]+", "", url)
    if rt in ("xhr", "fetch", "image", "other", "") and TELEMETRY_URL.search(path):
        return True, "collector-like path"
    if rt in ("xhr", "fetch", "image") and resp.get("status") == 204 and not ((resp.get("content") or {}).get("size") or 0):
        return True, "empty 204 reply"
    return False, ""


def endpoint_of(url):
    p = re.match(r"^[a-z]+://([^/?#]+)([^?#]*)", url)
    return (p.group(1) + (p.group(2) or "/")) if p else url[:100]


def parse_set_cookie(value):
    parts = [p.strip() for p in value.split(";")]
    name = parts[0].split("=", 1)[0].strip() if parts else ""
    attrs = {}
    for p in parts[1:]:
        k, _, v = p.partition("=")
        attrs[k.strip().lower()] = v.strip()
    return name, attrs


def request_rows(entries, first, orgs):
    """One normalized row per HAR request (shared by analyze and export)."""
    first_org = orgs.get(first)
    rows = []
    for i, e in enumerate(entries):
        url = e["request"]["url"]
        if url.startswith("data:"):
            continue
        resp = e.get("response") or {}
        tx = resp.get("_transferSize")
        if not isinstance(tx, (int, float)) or tx < 0:
            tx = max(resp.get("bodySize") or 0, 0) + max(resp.get("headersSize") or 0, 0)
        dec = max(((resp.get("content") or {}).get("size") or 0), 0)
        tele, why = is_telemetry(e)
        cls = "beacon" if tele else resource_class(e)
        dom = site_of(url)
        org = orgs.get(dom)
        party = "first" if dom == first else ("third-same-org" if first_org and org == first_org else "third-other-org")
        rows.append({"i": i, "url": url, "host": host_of(url), "domain": dom, "organization": org, "party": party,
                     "method": e["request"].get("method"), "status": resp.get("status"), "class": cls,
                     "resource_type": e.get("_resourceType"), "mime": fmt_class(e), "http_version": (resp.get("httpVersion") or "").lower(),
                     "transfer_bytes": int(tx), "decoded_bytes": int(dec), "time_ms": e.get("time"),
                     "started": e.get("startedDateTime"), "server_ip": e.get("serverIPAddress"),
                     "telemetry_reason": why or None, "redirect_url": resp.get("redirectURL") or None,
                     "set_cookie_count": sum(1 for h in resp.get("headers", []) if h["name"].lower() == "set-cookie")})
    return rows


# ---------------------------------------------------------------- per site
def _r(x):
    return round(x) if isinstance(x, (int, float)) else None


def analyze_site(d: Path, sigs, orgs, survey_id="", hsts_preload=None):
    from .fields import NAMES, SCHEMA_VERSION
    meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    site = json.loads((d / "site.json").read_text(encoding="utf-8")) if (d / "site.json").exists() else {}
    meta.setdefault("dns_public", site.get("dns_public"))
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
    first_org = orgs.get(first)
    r = {"schema_version": SCHEMA_VERSION, "survey_id": survey_id, "n": meta.get("n"), "dir": d.name,
         "input_url": meta.get("input_url"), "final_url": meta.get("final_url"),
         # site = the list entry as given (its host), never derived from where the page ended up
         "site": (urlsplit(meta.get("input_url") or "").hostname or "").lower(),
         "final_host": host_of(final) if meta.get("final_url") else None,
         "final_registrable_domain": first if meta.get("final_url") else None,
         "organization": first_org,
         "ok": bool(meta.get("ok")), "status": meta.get("status"),
         "error": meta.get("error") or meta.get("skipped"), "attempt": meta.get("attempt")}
    r["offsite_redirect"] = bool(meta.get("final_url")) and site_of(meta["input_url"]) != first
    r["screenshot"] = f"raw/{d.name}/screenshot.png" if (d / "screenshot.png").exists() else None
    dns = site.get("dns_public")
    r["dns_public"] = dns
    r["dns_public_has_address"] = dns.get("has_address") if dns and "has_address" in dns else None

    # ---- redirects
    hops = []
    for h in meta.get("redirect_hops") or []:
        t = h.get("timing") or {}
        hops.append({"url": h.get("url"), "method": h.get("method"), "status": h.get("status"), "location": h.get("location"),
                     "started": t.get("startTime"), "response_start_ms": _r(t.get("responseStart")) if (t.get("responseStart") or -1) >= 0 else None})
    if not hops and meta.get("redirect_chain") is not None:  # records from tool versions before redirect_hops
        hops = [{"url": u, "method": None, "status": None, "location": None, "started": None, "response_start_ms": None}
                for u in meta["redirect_chain"] + [meta.get("final_url")]]
    r["redirects"] = max(len(hops) - 1, 0) if hops else 0
    r["redirect_hops"] = hops
    docs3 = [e for e in entries if e.get("_resourceType") == "document" and 300 <= ((e.get("response") or {}).get("status") or 0) < 400]
    r["redirect_ms"] = _r(sum(e.get("time") or 0 for e in docs3)) if docs3 else 0

    def hval(e, name):
        for h in (e.get("response") or {}).get("headers", []):
            if h["name"].lower() == name:
                return h["value"]
        return None
    r_hsts_redirects = [hval(e, "strict-transport-security") for e in docs3]

    # ---- requests
    rows = request_rows(entries, first, orgs)
    by_class, bytes_class, fmts, protos = Counter(), Counter(), Counter(), Counter()
    tp_dom, same_dom, other_dom, tele_ep = Counter(), Counter(), Counter(), Counter()
    agg = Counter()
    for q in rows:
        by_class[q["class"]] += 1
        bytes_class[q["class"]] += q["transfer_bytes"]
        if q["decoded_bytes"] > 0:
            fmts[q["mime"] or "unknown"] += 1
        protos[q["http_version"] or "?"] += 1
        agg["tx"] += q["transfer_bytes"]
        agg["dec"] += q["decoded_bytes"]
        if not q["status"] or q["status"] >= 400:
            agg["fail"] += 1
        if "javascript" in q["mime"] or "ecmascript" in q["mime"]:
            agg["js"] += q["transfer_bytes"]
            agg["jsd"] += q["decoded_bytes"]
        if q["party"] != "first" and q["domain"]:
            tp_dom[q["domain"]] += 1
            agg["tp"] += 1
            agg["tpb"] += q["transfer_bytes"]
            if q["party"] == "third-same-org":
                same_dom[q["domain"]] += 1
                agg["sp"] += 1
                agg["spb"] += q["transfer_bytes"]
            else:
                other_dom[q["domain"]] += 1
                agg["op"] += 1
                agg["opb"] += q["transfer_bytes"]
        if q["class"] == "beacon":
            tele_ep[endpoint_of(q["url"])] += 1
            agg["tel"] += 1
            agg["telb"] += q["transfer_bytes"]
    r.update(requests=len(rows), bytes_transfer=agg["tx"], bytes_decoded=agg["dec"], failed_requests=agg["fail"],
             requests_by_type=dict(by_class), bytes_by_type=dict(bytes_class),
             js_bytes=agg["js"], js_bytes_decoded=agg["jsd"], image_bytes=bytes_class.get("image", 0),
             formats=dict(fmts.most_common(25)), protocols=dict(protos),
             third_party_requests=agg["tp"], third_party_bytes=agg["tpb"], third_party_domains=len(tp_dom),
             third_party_top=[x for x, _ in tp_dom.most_common(15)],
             third_party_same_org_requests=agg["sp"], third_party_same_org_bytes=agg["spb"], third_party_same_org_domains=len(same_dom),
             third_party_other_org_requests=agg["op"], third_party_other_org_bytes=agg["opb"], third_party_other_org_domains=len(other_dom),
             third_party_other_org_top=[x for x, _ in other_dom.most_common(15)],
             telemetry_requests=agg["tel"], telemetry_bytes=agg["telb"],
             telemetry_endpoints=[{"endpoint": k, "count": v} for k, v in tele_ep.most_common(30)])

    # ---- cookies set before any interaction
    import datetime as _dt
    cks = meta.get("cookies") or []
    try:
        now = _dt.datetime.fromisoformat(meta.get("finished")).timestamp()
    except (TypeError, ValueError):
        now = None
    set_events, sent_attrs = Counter(), {}
    for e in entries:
        for h in (e.get("response") or {}).get("headers", []):
            if h["name"].lower() == "set-cookie":
                for line in h["value"].split("\n"):
                    name, attrs = parse_set_cookie(line)
                    dom = (attrs.get("domain") or host_of(e["request"]["url"])).lstrip(".").lower()
                    set_events[(name, dom)] += 1
                    sent_attrs[(name, dom)] = attrs
    details = []
    for c in cks:
        cd = (c.get("domain") or "").lstrip(".").lower()
        reg = registrable(cd)
        org = orgs.get(reg)
        party = "first" if reg == first else ("third-same-org" if first_org and org == first_org else "third-other-org")
        exp = c.get("expires")
        life = round((exp - now) / 86400, 3) if (now and isinstance(exp, (int, float)) and exp > 0) else None
        sa = sent_attrs.get((c.get("name"), cd))
        details.append({"name": c.get("name"), "domain": c.get("domain"), "party": party, "organization": org,
                        "lifetime_days": life, "secure": c.get("secure"), "http_only": c.get("httpOnly"),
                        "same_site": c.get("sameSite"),
                        "same_site_attribute": (sa.get("samesite") if sa and "samesite" in sa else None),
                        "set_events": set_events.get((c.get("name"), cd), 0)})
    lives = [x["lifetime_days"] for x in details if x["lifetime_days"] is not None]
    r.update(cookies=len(cks), cookies_third_party=sum(1 for x in details if x["party"] != "first"),
             cookies_third_party_other_org=sum(1 for x in details if x["party"] == "third-other-org"),
             cookies_session=sum(1 for x in details if x["lifetime_days"] is None),
             cookies_long_lived=sum(1 for v in lives if v > 30),
             cookies_max_days=round(max(lives), 1) if lives else None,
             cookies_not_secure=sum(1 for c in cks if not c.get("secure")),
             cookies_samesite_none=sum(1 for c in cks if c.get("sameSite") == "None"),
             cookie_domains=sorted({(c.get("domain") or "").lstrip(".") for c in cks}),
             cookie_details=details, local_storage_keys=page.get("local_storage_keys"))

    # ---- main document headers
    hdr = {k.lower(): v for k, v in (meta.get("main_headers") or {}).items()}
    final_doc = next((e for e in reversed(entries) if e.get("_resourceType") == "document"
                      and e["request"]["url"] == meta.get("final_url")), None)
    ach = []
    if final_doc:
        for h in final_doc["response"].get("headers", []):
            if h["name"].lower() == "accept-ch":
                ach += [x.strip() for x in h["value"].split(",") if x.strip()]
    hp = (hsts_preload or {}).get(host_of(final or "")) if hsts_preload else None
    r.update(server=hdr.get("server"), content_type=hdr.get("content-type"), content_encoding=hdr.get("content-encoding"),
             cache_control=hdr.get("cache-control"),
             security_headers=[h for h in SECURITY_HEADERS if h in hdr],
             hsts=hdr.get("strict-transport-security"), hsts_on_redirects=r_hsts_redirects, hsts_preload=hp,
             csp_enforced="content-security-policy" in hdr, csp_report_only="content-security-policy-report-only" in hdr,
             accept_ch=ach, tls_protocol=(meta.get("tls") or {}).get("protocol"),
             server_ip=(meta.get("server_addr") or {}).get("ipAddress"))

    # ---- performance
    nt = page.get("nav_timing") or {}
    vit = page.get("vitals") or {}
    cov = meta.get("js_coverage") or {}
    fs = nt.get("fetch_start")
    ttfb = nt.get("ttfb")
    r.update(ttfb_ms=_r(ttfb) if ttfb else None,
             ttfb_final_doc_ms=_r(ttfb - fs) if (ttfb and isinstance(fs, (int, float))) else None,
             pre_fetch_ms=_r(fs) if isinstance(fs, (int, float)) else None,
             dcl_ms=_r(nt.get("dom_content_loaded")) or None, load_ms=_r(nt.get("load")) or None,
             fcp_ms=_r((page.get("paint") or {}).get("first-contentful-paint")), lcp_ms=_r(vit.get("lcp")),
             lcp_element=vit.get("lcp_element"),
             cls=round(vit["cls"], 4) if isinstance(vit.get("cls"), (int, float)) else None,
             long_task_ms=_r(vit.get("long_task_ms")), main_protocol=nt.get("protocol") or None,
             js_coverage_total_chars=cov.get("total_chars"), js_coverage_used_chars=cov.get("used_chars"),
             js_coverage_unused_pct=cov.get("unused_pct"),
             timeouts=[k for k in ("nav_timeout", "load_timeout", "networkidle_timeout") if meta.get(k)],
             console_errors=len(meta.get("console_errors") or []))

    # ---- DOM and content
    cnt = page.get("counts") or {}
    tc, tw = page.get("text_chars"), page.get("text_words")
    r.update(title=page.get("title"), lang=page.get("lang"), elements=cnt.get("elements"), dom_depth=cnt.get("max_depth"),
             scripts=cnt.get("scripts"), scripts_external=cnt.get("scripts_external"), iframes=cnt.get("iframes"),
             images=cnt.get("images"), images_no_alt=cnt.get("images_no_alt"), links=cnt.get("links"),
             forms=cnt.get("forms"), shadow_hosts=cnt.get("shadow_hosts"),
             text_chars=tc, text_words=tw, html_chars=page.get("html_chars"),
             text_chars_per_kb=round(tc / (agg["tx"] / 1024), 2) if tc and agg["tx"] else None,
             bytes_per_word=round(agg["tx"] / tw, 1) if tw else None)

    # ---- machine-readability
    types = Counter()
    for s in page.get("jsonld") or []:
        for m in re.finditer(r'"@type"\s*:\s*"([^"]+)"', s):
            types[m.group(1)] += 1
    rob, sm = site.get("robots") or {}, site.get("sitemap") or {}
    # A file that could not be fetched at all (no HTTP status) is unknown, not absent.
    reached = lambda x: bool(x) and x.get("status") is not None
    if not reached(rob):
        rob = {}
    if not reached(sm):
        sm = {}
    sec_txt, ads = site.get("security_txt"), site.get("ads_txt")
    sec_txt = sec_txt if reached(sec_txt) else None
    ads = ads if reached(ads) else None
    r.update(meta_description=bool((page.get("meta") or {}).get("description")) if page else None,
             canonical=bool(page.get("canonical")) if page else None,
             hreflang=page.get("hreflang_count"), opengraph=page.get("opengraph_count"),
             jsonld_blocks=len(page.get("jsonld") or []) if page else None,
             jsonld_types=dict(types.most_common(10)), microdata_items=page.get("microdata_items"), feeds=len(page.get("feeds") or []) if page else None,
             robots_txt=(rob.get("status") == 200 and bool(rob.get("looks_like_robots"))) if rob else None,
             robots_sitemaps=len(rob.get("sitemaps") or []) if rob else None,
             sitemap_status=sm.get("status"), sitemap_kind=sm.get("kind"), sitemap_entries=sm.get("loc_count_in_first_512KB"),
             security_txt=bool(sec_txt.get("has_contact")) if sec_txt else None,
             ads_txt=bool(ads.get("valid")) if ads else None,
             ads_txt_records=ads.get("records") if ads else None,
             legal_links={k: bool(v) for k, v in (page.get("legal_links") or {}).items()},
             manifest=bool(page.get("manifest")) if page else None, service_worker=page.get("service_worker_controlled"))

    # ---- classifiers
    req_urls = [q["url"] for q in rows]
    globals_ = set(page.get("window_globals") or [])
    meta_tags = {k: v for k, v in (page.get("meta") or {}).items() if v}
    techs = detect_technologies(sigs, req_urls, hdr, [c.get("name", "") for c in cks], html, globals_, meta_tags)
    r["technologies"] = {k: {"cats": v["cats"], "confidence": v["confidence"], "evidence": v["evidence"]} for k, v in sorted(techs.items())}
    r["tech_categories"] = sorted({c for v in techs.values() for c in v["cats"]})
    ch = classify_challenge(meta, html, page.get("text_chars") or 0, techs, r["requests"])
    blocked = (ch["value"] != "none" and ch["confidence"] != "low") or not meta.get("ok")
    r["challenge"] = ch
    r.update(challenge_details(meta, html, text, ch, hdr, jl(d / "challenge.html.gz") if (d / "challenge.html.gz").exists() else ""))
    r["consent"] = classify_consent(text, techs, blocked)
    r["wall"] = classify_wall(meta, text, techs, blocked)
    r["page_kind"] = ("robots-excluded" if meta.get("skipped") == "robots" else "not-loaded" if not meta.get("ok") else "challenge" if ch["value"] not in ("none", "unclear-empty-page", "captcha-widget")
                      else "http-error" if (meta.get("status") or 0) >= 400 else
                      "non-html" if "html" not in (hdr.get("content-type") or "html") else
                      "empty" if (page.get("text_chars") or 0) < 50 else "content")
    missing = [k for k in NAMES if k not in r]
    if missing:
        raise ValueError(f"fields not set: {missing}")
    return {k: r[k] for k in NAMES}


CSV_FIELDS = None  # flat columns are defined in isurvey/export.py


def main():
    from .fields import json_schema
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("survey_dir")
    a = ap.parse_args()
    out = Path(a.survey_dir)
    sigs, orgs = load_signatures(), load_organizations()
    survey = json.loads((out / "survey.json").read_text(encoding="utf-8")) if (out / "survey.json").exists() else {}
    hp = json.loads((out / "hsts_preload.json").read_text(encoding="utf-8"))["hosts"] if (out / "hsts_preload.json").exists() else None
    try:
        import jsonschema
        validator = jsonschema.Draft202012Validator(json_schema())
    except ImportError:
        validator = None
        print("warning: jsonschema not installed; records not validated", file=sys.stderr)
    results, review, invalid = [], [], 0
    for d in sorted((out / "raw").iterdir()):
        if not (d / "meta.json").exists():
            continue
        try:
            r = analyze_site(d, sigs, orgs, survey.get("survey_id", out.name), hp)
        except Exception as e:  # log and continue; one bad file must not stop the run
            print(f"error analyzing {d}: {type(e).__name__}: {e}", file=sys.stderr)
            with open(out / "errors.log", "a", encoding="utf-8") as f:
                f.write(f"analyze\t{d.name}\t{type(e).__name__}: {e}\n")
            continue
        if validator:
            errs = sorted(validator.iter_errors(r), key=lambda e: list(e.path))
            for e in errs[:5]:
                print(f"schema: {d.name}: {'/'.join(map(str, e.path))}: {e.message[:200]}", file=sys.stderr)
            invalid += bool(errs)
        results.append(r)
        for cname in ("challenge", "consent", "wall"):
            c = r[cname]
            if c["confidence"] == "low" or c["value"] == "unclear":
                review.append({"n": r["n"], "site": r["site"], "url": r["final_url"] or r["input_url"], "classifier": cname,
                               "value": c["value"], "confidence": c["confidence"], "evidence": " | ".join(c["evidence"])[:600],
                               "screenshot": r["screenshot"], "human_decision": ""})
    # keep human decisions already written into review.csv
    prev = {}
    if (out / "review.csv").exists():
        with open(out / "review.csv", newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if row.get("human_decision"):
                    prev[(row["n"], row["classifier"])] = row["human_decision"]
    for row in review:
        row["human_decision"] = prev.get((str(row["n"]), row["classifier"]), "")
    with open(out / "results.jsonl", "w", encoding="utf-8") as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False, sort_keys=False) + "\n")
    with open(out / "review.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["n", "site", "url", "classifier", "value", "confidence", "evidence", "screenshot", "human_decision"])
        w.writeheader()
        w.writerows(review)
    print(f"{len(results)} sites analyzed, {invalid} failed schema validation, {len(review)} rows for human review -> {out}")
    return 1 if invalid else 0


if __name__ == "__main__":
    sys.exit(main())
