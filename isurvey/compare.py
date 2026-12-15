"""Write compare.html: one static page with a sortable, filterable table of every site in a survey.

Usage:
    python -m isurvey.compare data/<survey-id>

No external scripts or styles. Click a column header to sort; type in the filter box to
show only rows containing that text. Data are embedded from results.jsonl.
"""
import argparse
import html
import json
from pathlib import Path

COLUMNS = [  # (field or path, header, unit)
    ("n", "#", ""), ("site", "Site", ""), ("organization", "Organization", ""), ("page_kind", "Kind", ""),
    ("status", "HTTP", ""), ("redirects", "Redirects", "count"), ("requests", "Requests", "count"),
    ("bytes_transfer", "Transferred", "bytes"), ("bytes_decoded", "Decoded", "bytes"), ("js_bytes", "JS", "bytes"),
    ("js_coverage_unused_pct", "Unused JS", "%"), ("text_words", "Words", "count"), ("bytes_per_word", "Bytes/word", "bytes"),
    ("third_party_domains", "3P domains", "count"), ("third_party_other_org_domains", "3P other org", "count"),
    ("telemetry_requests", "Telemetry", "count"), ("cookies", "Cookies", "count"), ("cookies_third_party", "3P cookies", "count"),
    ("cookies_long_lived", "Cookies >30d", "count"), ("cookies_max_days", "Max cookie", "days"), ("cookies_not_secure", "Not Secure", "count"),
    ("ttfb_ms", "TTFB", "ms"), ("ttfb_final_doc_ms", "TTFB final doc", "ms"), ("fcp_ms", "FCP", "ms"), ("lcp_ms", "LCP", "ms"),
    ("load_ms", "Load", "ms"), ("hsts", "HSTS", ""), ("hsts_preload.preloaded", "Preloaded", ""), ("csp_enforced", "CSP", ""),
    ("robots_txt", "robots", ""), ("sitemap_kind", "Sitemap", ""), ("security_txt", "security.txt", ""),
    ("jsonld_blocks", "JSON-LD", "count"), ("meta_description", "Meta desc", ""),
    ("consent.value", "Consent", ""), ("challenge.value", "Challenge", ""), ("wall.value", "Wall", ""),
    ("server", "Server", ""), ("title", "Title", ""),
]


def started_ct(iso):
    """ISO time shown in America/Chicago, with UTC in parentheses."""
    import datetime as dt
    from zoneinfo import ZoneInfo
    try:
        t = dt.datetime.fromisoformat(str(iso))
    except ValueError:
        return str(iso)
    c = t.astimezone(ZoneInfo("America/Chicago"))
    u = t.astimezone(dt.timezone.utc)
    return f"{c:%b %-d, %Y %-I:%M %p} {c.tzname()} ({u:%H:%M} UTC)"


def get(r, path):
    v = r
    for p in path.split("."):
        v = v.get(p) if isinstance(v, dict) else None
    if path == "hsts":
        return "yes" if v else "no"
    if isinstance(v, bool):
        return "yes" if v else "no"
    return v


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("survey_dir")
    out = Path(ap.parse_args().survey_dir)
    survey = json.loads((out / "survey.json").read_text(encoding="utf-8"))
    rs = [json.loads(l) for l in (out / "results.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    rows = [[get(r, c) for c, _, _ in COLUMNS] for r in rs]
    ex = survey.get("network_exit") or {}
    rows_json = json.dumps(rows, ensure_ascii=False).replace("</", "<" + chr(92) + "/")  # safe inside <script>
    head = "".join(f'<th data-i="{i}" title="{html.escape(c)}">{html.escape(h)}{("<br><small>" + u + "</small>") if u else ""}</th>'
                   for i, (c, h, u) in enumerate(COLUMNS))
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Compare sites: {html.escape(survey['survey_id'])}</title>
<style>
body{{font:14px/1.4 sans-serif;margin:1em}} table{{border-collapse:collapse}} th,td{{border:1px solid #bbb;padding:2px 6px;white-space:nowrap}}
th{{background:#eee;cursor:pointer;position:sticky;top:0}} td.num{{text-align:right}} small{{font-weight:normal;color:#555}}
</style></head><body>
<h1>Compare sites: {html.escape(survey['survey_id'])}</h1>
<p>{len(rs)} sites. Runner: {html.escape(str(survey.get('runner', {}).get('name')))}. Exit: {html.escape(str(ex.get('country') or ex.get('country_iso')))} ({html.escape(str(ex.get('asn_org') or ''))}).
Started {html.escape(started_ct(survey.get('started')))}. Canonical data: <a href="results.jsonl">results.jsonl</a> ·
<a href="results.parquet">results.parquet</a> · <a href="survey.sqlite">survey.sqlite</a> · <a href="results.csv">results.csv</a>.
Click a header to sort; click again to reverse.</p>
<p><label>Filter rows: <input id="f" size="40" placeholder="text in any column"></label> <span id="c"></span></p>
<table id="t"><thead><tr>{head}</tr></thead><tbody></tbody></table>
<p>Data: CC BY 4.0. Field definitions: schema/site-result.v1.schema.json in the internet-surveys repository.</p>
<script>
const COLS = {json.dumps([c for c, _, _ in COLUMNS])};
const ROWS = {rows_json};
let key = 0, dir = 1;
const tb = document.querySelector('#t tbody'), f = document.getElementById('f'), cnt = document.getElementById('c');
function cell(v) {{ return v === null || v === undefined ? '' : (typeof v === 'number' ? v.toLocaleString('en-US') : String(v)); }}
function draw() {{
  const q = f.value.toLowerCase();
  const rows = ROWS.filter(r => !q || r.some(v => cell(v).toLowerCase().includes(q)));
  rows.sort((a, b) => {{
    const x = a[key], y = b[key];
    if (x === y) return 0; if (x === null || x === undefined) return 1; if (y === null || y === undefined) return -1;
    return (typeof x === 'number' && typeof y === 'number' ? x - y : String(x).localeCompare(String(y))) * dir;
  }});
  tb.innerHTML = '';
  for (const r of rows) {{
    const tr = document.createElement('tr');
    r.forEach(v => {{ const td = document.createElement('td'); td.textContent = cell(v); if (typeof v === 'number') td.className = 'num'; tr.appendChild(td); }});
    tb.appendChild(tr);
  }}
  cnt.textContent = rows.length + ' of ' + ROWS.length + ' rows';
}}
document.querySelectorAll('th').forEach(th => th.addEventListener('click', () => {{
  const i = +th.dataset.i; dir = (key === i) ? -dir : 1; key = i; draw(); }}));
f.addEventListener('input', draw);
draw();
</script>
</body></html>
"""
    (out / "compare.html").write_text(page, encoding="utf-8")
    print(out / "compare.html")


if __name__ == "__main__":
    main()
