#!/usr/bin/env python3
"""Independent cross-check of one site's result against its raw files (for human verification).

Usage: python tools/verify_site.py data/<survey-id> <nnnn>
Recomputes key numbers directly from har.json.gz / meta.json / site.json with simple code
(not the analyze.py functions) and prints them beside results.jsonl, plus details a person
should look at: redirect hops, Set-Cookie headers, security headers, visible text, frames.
"""
import gzip, json, re, sys
from pathlib import Path

out = Path(sys.argv[1]); n = int(sys.argv[2])
d = next(p for p in (out / "raw").iterdir() if p.name.startswith(f"{n:04d}-"))
r = next(json.loads(l) for l in open(out / "results.jsonl") if json.loads(l)["n"] == n)
m = json.load(open(d / "meta.json"))
E = json.load(gzip.open(d / "har.json.gz"))["log"]["entries"] if (d / "har.json.gz").exists() else []
E = [e for e in E if not e["request"]["url"].startswith("data:")]
chk = lambda k, mine: print(f"{'OK ' if r.get(k) == mine else 'DIFF'} {k}: results={r.get(k)!r} recomputed={mine!r}")
chk("requests", len(E))
chk("bytes_transfer", sum(max(e["response"].get("_transferSize") or 0, 0) for e in E))
chk("bytes_decoded", sum(max(e["response"]["content"].get("size") or 0, 0) for e in E))
chk("cookies", len(m.get("cookies") or []))
chk("status", m.get("status"))
print("ok:", m.get("ok"), "error:", m.get("error"), "final:", m.get("final_url"), "kind:", r["page_kind"])
print("hops:", json.dumps(r["redirect_hops"])[:900])
print("HAR documents:")
for e in E:
    if e.get("_resourceType") == "document":
        hs = {h["name"].lower(): h["value"] for h in e["response"]["headers"]}
        print("  ", e["response"]["status"], e["request"]["url"][:100], "->", hs.get("location", "")[:100], "| server:", hs.get("server"), "| hsts:", hs.get("strict-transport-security"))
print("Set-Cookie headers (grouped by cookie name; first example shown):")
seen = {}
for e in E:
    for h in e["response"]["headers"]:
        if h["name"].lower() == "set-cookie":
            for line in h["value"].split("\n"):
                nm = line.split("=", 1)[0].strip()
                if nm not in seen:
                    seen[nm] = [0, e["request"]["url"][:60], re.sub(r"=([^;]{16})[^;]*", r"=\1…", line)[:200]]
                seen[nm][0] += 1
for nm, (c, u, ex) in seen.items():
    print(f"   x{c} {u} | {ex}")
print("cookie_details:", json.dumps(r["cookie_details"])[:1500])
print("main headers:", sorted((m.get("main_headers") or {}).keys()))
print("security:", r["security_headers"], "hsts:", r["hsts"], "preload:", r["hsts_preload"], "csp:", r["csp_enforced"], r["csp_report_only"])
print("timing: ttfb", r["ttfb_ms"], "ttfb_final", r["ttfb_final_doc_ms"], "pre_fetch", r["pre_fetch_ms"], "fcp", r["fcp_ms"], "lcp", r["lcp_ms"], r["lcp_element"], "dcl", r["dcl_ms"], "load", r["load_ms"], "cls", r["cls"], "timeouts", r["timeouts"])
print("by type:", r["requests_by_type"], "bytes:", r["bytes_by_type"])
print("3p:", r["third_party_domains"], r["third_party_top"], "same-org:", r["third_party_same_org_requests"], "other:", r["third_party_other_org_top"])
print("telemetry:", r["telemetry_requests"], r["telemetry_endpoints"])
print("text:", repr((gzip.open(d / "text.txt.gz").read().decode("utf-8", "replace") if (d / "text.txt.gz").exists() else "")[:700]))
print("title:", r["title"], "| lang:", r["lang"], "| words:", r["text_words"], "| frames:", (m.get("frames") or [])[:5])
print("machine:", {k: r[k] for k in ("meta_description", "canonical", "opengraph", "jsonld_blocks", "jsonld_types", "microdata_items", "feeds", "robots_txt", "robots_sitemaps", "sitemap_kind", "sitemap_entries", "security_txt", "ads_txt", "ads_txt_records")})
print("legal:", r["legal_links"])
print("tech:", {k: v["evidence"] for k, v in r["technologies"].items()})
for c in ("challenge", "consent", "wall"):
    print(c, r[c]["value"], r[c]["confidence"], r[c]["evidence"][:6])
print("console errors:", (m.get("console_errors") or [])[:5])
