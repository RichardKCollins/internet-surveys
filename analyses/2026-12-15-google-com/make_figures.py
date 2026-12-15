#!/usr/bin/env python3
"""Recompute the numbers and draw the figures for this analysis from the saved raw data.

Run from the repo root:  python3 analyses/2026-12-15-google-com/make_figures.py
Reads only data/2026-12-15-grokbot-box-tranco-Q2ZV4-top1/ (no network). Writes figures.json and *.svg here.
"""
import gzip
import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE.parent.parent / "data/2026-12-15-grokbot-box-tranco-Q2ZV4-top1/raw/0001-google.com"
har = json.load(gzip.open(RAW / "har.json.gz"))
E = har["log"]["entries"]
meta = json.loads((RAW / "meta.json").read_text())

def rtype(e):
    rt = e.get("_resourceType", "other")
    return {"xhr": "fetch/xhr", "fetch": "fetch/xhr"}.get(rt, rt)

def mime(e):
    return e["response"]["content"].get("mimeType", "").split(";")[0].strip()

T = defaultdict(lambda: {"requests": 0, "transfer": 0, "decoded": 0})
for e in E:
    t = T[rtype(e)]
    t["requests"] += 1
    t["transfer"] += max(e["response"].get("_transferSize") or 0, 0)
    t["decoded"] += max(e["response"]["content"].get("size") or 0, 0)
tx = sum(v["transfer"] for v in T.values())
dec = sum(v["decoded"] for v in T.values())
js_tx = sum(max(e["response"].get("_transferSize") or 0, 0) for e in E if "javascript" in mime(e))
js_dec = sum(max(e["response"]["content"].get("size") or 0, 0) for e in E if "javascript" in mime(e))
tele = [e for e in E if "_204" in e["request"]["url"] or "play.google.com/log" in e["request"]["url"]]
p = meta["page"]
fig = {
    "requests": len(E), "by_type": dict(T), "transfer": tx, "decoded": dec,
    "js_transfer": js_tx, "js_decoded": js_dec, "js_share_transfer": round(100 * js_tx / tx, 1),
    "js_share_decoded": round(100 * js_dec / dec, 1), "coverage": meta["js_coverage"],
    "words": p["text_words"], "chars": p["text_chars"],
    "bytes_per_word_transfer": round(tx / p["text_words"]), "bytes_per_word_decoded": round(dec / p["text_words"]),
    "telemetry_requests": len(tele), "telemetry_transfer": sum(max(e["response"].get("_transferSize") or 0, 0) for e in tele),
    "telemetry": [{"type": rtype(e), "method": e["request"]["method"], "status": e["response"]["status"],
                   "url": e["request"]["url"].split("?")[0]} for e in tele],
    "first_request": E[0]["startedDateTime"], "last_request": E[-1]["startedDateTime"],
    "redirect_ms": round(E[0]["time"]),
}
(HERE / "figures.json").write_text(json.dumps(fig, indent=1))

def bars(title, rows, unit, path, color):
    w, rowh, left = 640, 30, 120
    mx = max(v for _, v in rows) or 1
    h = 40 + rowh * len(rows) + 10
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="system-ui,sans-serif" font-size="13">',
         f'<text x="0" y="18" font-weight="600" font-size="14">{title}</text>']
    for i, (k, v) in enumerate(rows):
        y = 34 + i * rowh
        bw = max(1, (w - left - 150) * v / mx)
        s.append(f'<text x="{left - 8}" y="{y + 15}" text-anchor="end">{k}</text>')
        s.append(f'<rect x="{left}" y="{y + 2}" width="{bw:.1f}" height="18" fill="{color}"/>')
        s.append(f'<text x="{left + bw + 6:.1f}" y="{y + 15}">{v:,} {unit}</text>')
    s.append("</svg>")
    path.write_text("\n".join(s))

order = sorted(T, key=lambda k: -T[k]["decoded"])
bars("Bytes transferred (compressed body) by request type", [(k, T[k]["transfer"]) for k in order], "B", HERE / "bytes-transfer.svg", "#3b6ea5")
bars("Bytes after decompression by request type", [(k, T[k]["decoded"]) for k in order], "B", HERE / "bytes-decoded.svg", "#7a9cc6")
bars("Requests by type", [(k, T[k]["requests"]) for k in sorted(T, key=lambda k: -T[k]["requests"])], "", HERE / "requests.svg", "#5a8f5a")
nt, v = p["nav_timing"], p["vitals"]
bars("Page timeline (ms from navigation start)", [("TTFB", round(nt["ttfb"])), ("First paint", round(p["paint"]["first-contentful-paint"])),
     ("LCP", round(v["lcp"])), ("DOM ready", round(nt["dom_content_loaded"])), ("Load", round(nt["load"]))], "ms", HERE / "timeline.svg", "#a5713b")
print(json.dumps({k: v for k, v in fig.items() if k not in ("telemetry", "by_type")}, indent=1))
print(json.dumps(fig["by_type"]))
