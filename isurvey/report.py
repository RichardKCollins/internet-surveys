"""Write a plain factual summary of a survey as report.md and report.html.

Usage:
    python -m isurvey.report data/<survey-id>

This is a summary of what was recorded, not an analysis. Analyses such as
"State of Internet Pages" are meant to be separate projects that read
results.jsonl.
"""
import argparse
import html
import json
import statistics
from collections import Counter
from pathlib import Path


def q(xs, p):
    xs = sorted(x for x in xs if isinstance(x, (int, float)))
    if not xs:
        return None
    k = (len(xs) - 1) * p
    lo, hi = int(k), min(int(k) + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def fmt(x):
    if x is None:
        return "–"
    if isinstance(x, float):
        return f"{x:,.1f}" if abs(x) < 1000 else f"{x:,.0f}"
    return f"{x:,}" if isinstance(x, int) else str(x)


def build(out: Path):
    survey = json.loads((out / "survey.json").read_text(encoding="utf-8"))
    rs = [json.loads(l) for l in (out / "results.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    review = max(0, len((out / "review.csv").read_text(encoding="utf-8").splitlines()) - 1) if (out / "review.csv").exists() else 0
    loaded = [r for r in rs if r["ok"]]
    content = [r for r in rs if r.get("page_kind") == "content"]
    sec = []  # (title, header, rows)
    rn = survey.get("runner", {})
    sec.append(("Survey", ["Field", "Value"], [
        ["Survey id", survey["survey_id"]], ["Started", survey.get("started")], ["Finished", survey.get("finished")],
        ["Runner", rn.get("name")], ["Machine", rn.get("machine")], ["Network", rn.get("network")], ["Location", rn.get("location")],
        ["Notes", rn.get("notes")], ["List", f"{survey['list'].get('name')} ({survey['list'].get('count')} URLs) {survey['list'].get('tranco_list_id', '')}"],
        ["Browser", f"{survey['browser']['name']} {survey['browser']['version']}"], ["User agent", survey.get("user_agent")],
        ["Tool", f"{survey['tool']} {survey['tool_version']}"]]))
    kinds = Counter(r.get("page_kind") for r in rs)
    sec.append(("Outcomes", ["Page kind", "Sites"], [[k, v] for k, v in kinds.most_common()] +
                [["total", len(rs)], ["rows for human review", review]]))
    metrics = [("Transfer bytes", "bytes_transfer"), ("Decoded bytes", "bytes_decoded"), ("Requests", "requests"),
               ("JS bytes (transfer)", "js_bytes"), ("Image bytes (transfer)", "image_bytes"),
               ("Third-party domains", "third_party_domains"), ("Third-party requests", "third_party_requests"),
               ("Cookies before any interaction", "cookies"), ("Third-party cookies before interaction", "cookies_third_party"),
               ("DOM elements", "elements"), ("Scripts", "scripts"), ("Iframes", "iframes"), ("Visible text chars", "text_chars"),
               ("TTFB ms", "ttfb_ms"), ("FCP ms", "fcp_ms"), ("LCP ms", "lcp_ms"), ("Load ms", "load_ms"), ("CLS", "cls"),
               ("Unused JS % (main frame)", "js_coverage_unused_pct")]
    rows = []
    for label, k in metrics:
        xs = [r.get(k) for r in loaded]
        n = sum(isinstance(x, (int, float)) for x in xs)
        rows.append([label, n, fmt(q(xs, .25)), fmt(q(xs, .5)), fmt(q(xs, .75)), fmt(q(xs, 1.0))])
    sec.append((f"Distributions (pages that loaded, n={len(loaded)})", ["Measure", "n", "p25", "median", "p75", "max"], rows))
    def share(pred, pool):
        k = sum(1 for r in pool if pred(r))
        return f"{k} / {len(pool)}" + (f" ({100 * k / len(pool):.0f}%)" if pool else "")
    sec.append(("Classifiers", ["Measure", "Sites"], [
        ["Consent banner seen (main document text)", share(lambda r: r["consent"]["value"] == "banner", content)],
        ["Consent platform loaded, banner unclear", share(lambda r: r["consent"]["value"] == "unclear", content)],
        ["Cookies set before any interaction (≥1)", share(lambda r: (r.get("cookies") or 0) > 0, loaded)],
        ["Bot challenge or block page", share(lambda r: r["page_kind"] == "challenge", rs)],
        ["Bot-protection vendor present", share(lambda r: bool(r["challenge"].get("protection")), loaded)],
        ["Login wall", share(lambda r: r["wall"]["value"] == "login-wall", content)],
        ["Registration wall", share(lambda r: r["wall"]["value"] == "registration-wall", content)],
        ["Paywall", share(lambda r: r["wall"]["value"] == "paywall", content)],
        ["robots.txt", share(lambda r: r.get("robots_txt"), loaded)],
        ["Sitemap found (urlset/index)", share(lambda r: r.get("sitemap_kind") in ("urlset", "sitemapindex"), loaded)],
        ["security.txt with Contact", share(lambda r: r.get("security_txt"), loaded)],
        ["JSON-LD present", share(lambda r: (r.get("jsonld_blocks") or 0) > 0, content)],
        ["RSS/Atom feed link", share(lambda r: (r.get("feeds") or 0) > 0, content)],
        ["html lang set", share(lambda r: bool(r.get("lang")), content)],
        ["Privacy link", share(lambda r: (r.get("legal_links") or {}).get("privacy"), content)],
        ["License link", share(lambda r: (r.get("legal_links") or {}).get("license"), content)],
        ["HSTS header", share(lambda r: bool(r.get("hsts")), loaded)],
    ]))
    tech = Counter(t for r in loaded for t in r.get("technologies", {}))
    cats = Counter(c for r in loaded for c in r.get("tech_categories", []))
    sec.append(("Technologies (top 30)", ["Technology", "Sites"], [[t, n] for t, n in tech.most_common(30)]))
    sec.append(("Technology categories", ["Category", "Sites"], [[t, n] for t, n in cats.most_common()]))
    tp = Counter(d for r in loaded for d in r.get("third_party_top", []))
    sec.append(("Most common third-party domains", ["Domain", "Sites"], [[t, n] for t, n in tp.most_common(20)]))
    sec.append(("Per site", ["#", "Site", "Kind", "Status", "KB", "Req", "3P dom", "Cookies", "LCP ms", "Consent", "Challenge", "Wall"],
                [[r["n"], r["site"], r["page_kind"], r.get("status"), fmt(round((r.get("bytes_transfer") or 0) / 1024)), r.get("requests"),
                  r.get("third_party_domains"), r.get("cookies"), r.get("lcp_ms"), r["consent"]["value"], r["challenge"]["value"],
                  r["wall"]["value"]] for r in rs]))
    return survey, sec


def to_md(survey, sec):
    out = [f"# Survey {survey['survey_id']}", "", "A factual summary of recorded data. Not an analysis. "
           "Medians and shares refer only to this list, this machine and this network.", ""]
    for title, head, rows in sec:
        out += [f"## {title}", "", "| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
        out += ["| " + " | ".join(str(c if c is not None else "–").replace("|", "\\|") for c in row) + " |" for row in rows]
        out.append("")
    return "\n".join(out)


def to_html(survey, sec):
    e = html.escape
    parts = [f"<!doctype html><html lang='en'><meta charset='utf-8'><title>Survey {e(survey['survey_id'])}</title>",
             "<style>body{font-family:system-ui,sans-serif;max-width:1100px;margin:2em auto;padding:0 1em;color:#222}"
             "table{border-collapse:collapse;margin:.5em 0 2em}td,th{border:1px solid #ccc;padding:3px 8px;font-size:14px;text-align:left}"
             "th{background:#f3f3f3}</style>",
             f"<h1>Survey {e(survey['survey_id'])}</h1><p>A factual summary of recorded data. Not an analysis. "
             "Medians and shares refer only to this list, this machine and this network.</p>"]
    for title, head, rows in sec:
        parts.append(f"<h2>{e(title)}</h2><table><tr>" + "".join(f"<th>{e(h)}</th>" for h in head) + "</tr>")
        for row in rows:
            parts.append("<tr>" + "".join(f"<td>{e(str(c) if c is not None else '–')}</td>" for c in row) + "</tr>")
        parts.append("</table>")
    parts.append("<p>Data: CC BY 4.0. Generated by internet-surveys.</p></html>")
    return "\n".join(parts)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("survey_dir")
    out = Path(ap.parse_args().survey_dir)
    survey, sec = build(out)
    (out / "report.md").write_text(to_md(survey, sec), encoding="utf-8")
    (out / "report.html").write_text(to_html(survey, sec), encoding="utf-8")
    print(out / "report.html")


if __name__ == "__main__":
    main()
