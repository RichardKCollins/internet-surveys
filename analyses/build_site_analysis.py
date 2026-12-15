#!/usr/bin/env python3
"""Build a bare-bones HTML analysis page (and Markdown twin) for one site of a survey.

Usage:
    python analyses/build_site_analysis.py data/<survey-id> <n> analyses/<slug>

The measured sections are generated from results.jsonl, survey.json and the list metadata,
so every number on the page comes from the canonical data. Hand-written parts come from
analyses/<slug>/notes.json, a JSON object of HTML fragments:
  title, org (The organization behind the page), domain (what the domain is and what a visitor gets),
  weight, timing, cookies, telemetry, security, machine, openness, tech (notes after each section),
  interpretation (page findings connected to the business model, labeled as interpretation),
  recommendations, good, limitations (extra items, as <li>), closing.
"""
import datetime as dt
import html
import json
import shutil
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

CT = ZoneInfo("America/Chicago")
e = html.escape


def ct(iso):
    if not iso:
        return "unknown"
    t = dt.datetime.fromisoformat(str(iso).replace("Z", "+00:00")).astimezone(CT)
    return t.strftime("%b %-d, %Y %-I:%M:%S %p ") + t.tzname()


def num(x, unit=""):
    if x is None:
        return "–"
    if isinstance(x, bool):
        return "yes" if x else "no"
    if isinstance(x, float) and not x.is_integer():
        s = f"{x:,.1f}"
    elif isinstance(x, (int, float)):
        s = f"{int(x):,}"
    else:
        s = str(x)
    return s + (" " + unit if unit else "")


def table(head, rows, numeric=()):
    out = ["<table>", "<tr>" + "".join(f"<th>{e(h)}</th>" for h in head) + "</tr>"]
    for r in rows:
        out.append("<tr>" + "".join(
            f'<td{" class=n" if i in numeric else ""}>{c}</td>' for i, c in enumerate(r)) + "</tr>")
    out.append("</table>")
    return "\n".join(out)


def main():
    sdir, n, adir = Path(sys.argv[1]), int(sys.argv[2]), Path(sys.argv[3])
    survey = json.loads((sdir / "survey.json").read_text())
    r = next(json.loads(l) for l in (sdir / "results.jsonl").read_text().splitlines() if l.strip() and json.loads(l)["n"] == n)
    meta = json.loads((sdir / "raw" / r["dir"] / "meta.json").read_text())
    notes = json.loads((adir / "notes.json").read_text())
    rel = "../../" + str(sdir) + "/"
    raw = rel + "raw/" + r["dir"] + "/"
    shot = None
    if (sdir / "raw" / r["dir"] / "screenshot.png").exists():
        shot = "screenshot.png"
        shutil.copy(sdir / "raw" / r["dir"] / "screenshot.png", adir / shot)
    rank = (survey.get("list", {}).get("ranks") or {}).get(r["input_url"].split("/")[2])
    if rank is None:
        lm = Path("lists") / (Path(survey["list"]["file"]).stem + ".json")
        if lm.exists():
            rank = json.loads(lm.read_text()).get("ranks", {}).get(r["input_url"].split("/")[2])
    ex = survey.get("network_exit") or {}
    N = lambda k: notes.get(k, "")
    P = []
    a = P.append
    a('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">')
    a(f"<title>{e(notes['title'])}</title>")
    a('<style>body{max-width:52em;margin:1em auto;padding:0 1em;font-family:sans-serif;line-height:1.5}'
      'table{border-collapse:collapse;margin:.5em 0 1em}th,td{border:1px solid #999;padding:2px 6px;text-align:left;vertical-align:top}'
      'td.n{text-align:right}img{max-width:100%;height:auto;border:1px solid #999}</style>\n</head>\n<body>')
    a(f"<p>Internet Surveys · Analysis</p>\n<h1>{e(notes['title'])}</h1>")
    a("<p>Richard Collins, The Internet Foundation, with GrokBot · Written " + dt.datetime.now(CT).strftime("%B %-d, %Y") +
      ' · Text and data: <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></p>')
    a("<p>Part of <em>Internet Surveys</em>, an open tool that records what a page sends to a first-time visitor: a fresh browser, "
      "no history, no clicks, no consent given or refused. These are observations from one visit, to be checked, not verdicts. "
      "Broader surveys are a hope, not a promise. Sections marked <strong>Interpretation</strong> go beyond the measurements.</p>")
    toc = [("org", "The organization behind the page"), ("domain", "What this domain is and what a visitor gets"), ("method", "Method and conditions"),
           ("weight", "Weight and composition"), ("timing", "Timing"), ("cookies", "Cookies before any choice"), ("telemetry", "Telemetry requests"),
           ("security", "Security headers and HSTS"), ("machine", "Machine-readability"), ("openness", "Openness: walls, challenges, consent"),
           ("tech", "Technologies and third parties"), ("interpretation", "Interpretation: the page and the business model"),
           ("recommendations", "Recommendations"), ("limitations", "Limitations"), ("files", "Files and evidence")]
    if notes.get("gatekeeper"):
        i = [k for k, _ in toc].index("openness") + 1
        toc.insert(i, ("gatekeeper", notes.get("gatekeeper_title", "Gatekeeper role")))
    toc = [(k, t) for k, t in toc if k in ("method", "files") or notes.get(k)
           or (r["ok"] and k in ("weight", "timing", "cookies", "telemetry", "security", "machine", "tech"))]
    if not r["ok"]:  # nothing loaded: no measurement sections
        toc = [(k, t) for k, t in toc if k not in ("weight", "timing", "cookies", "telemetry", "security", "machine", "tech")]
    a("<nav><p>Contents</p><ol>" + "".join(f'<li><a href="#{k}">{e(t)}</a></li>' for k, t in toc) + "</ol></nav>")
    order = [k for k, _ in toc]
    sec = lambda k: a(f'<h2 id="{k}">{order.index(k) + 1}. {e(dict(toc)[k])}</h2>')

    sec("org"); a(N("org"))
    sec("domain"); a(N("domain"))
    if shot:
        a(f'<figure><img src="{shot}" width="1366" height="768" alt="{e(notes.get("shot_alt", "Screenshot of the page as the survey browser saw it"))}">'
          f'<figcaption>What the survey browser saw at 1366×768 after the page settled. Copy of <a href="{raw}screenshot.png">raw/{e(r["dir"])}/screenshot.png</a>.</figcaption></figure>')

    sec("method")
    hops = " → ".join(f'{e(h["url"])} ({h["status"]})' for h in r["redirect_hops"]) or e(r["input_url"])
    rows = [["Page", hops],
            ["Why this site", f'Rank {rank} on <a href="{e(survey["list"].get("tranco_list_url", ""))}">Tranco list {e(survey["list"].get("tranco_list_id", ""))}</a>' if rank else "From the survey list"],
            ["When", f'{ct(meta.get("started"))} to {ct(meta.get("finished"))}' if meta.get("started") else
             ("Not visited (robots.txt disallows our agent); robots.txt and DNS checked " + ct(meta.get("checked") or (r.get("dns_public") or {}).get("checked"))
              if meta.get("skipped") == "robots" else
              "Not recorded in meta.json (failed visit, engine before the fix); public DNS checked " + ct((r.get("dns_public") or {}).get("checked")))],
            ["Browser", f'{e(survey["browser"]["name"])} {e(survey["browser"]["version"])}; fresh profile; 1366×768; locale en-US; no clicks'],
            ["User agent", f'<code>{e(survey["user_agent"])}</code>'],
            ["Network", e(survey["runner"].get("network", "")) + f' Exit address checked at the start of the run with {e(ex.get("service", "?"))}: '
             f'{e(str(ex.get("country")))} ({e(str(ex.get("region")))}), {e(str(ex.get("asn")))} {e(str(ex.get("asn_org")))}. <strong>Not representative of a home user.</strong>'],
            ["Sample", "One visit, one page, one moment"],
            ["Tool", f'internet-surveys {e(meta.get("tool_version", survey["tool_version"]))}, commit <code>{e(str(meta.get("tool_commit") or survey.get("git_commit")))[:12]}</code>'],
            ["Survey data", f'<a href="{rel}compare.html">compare.html</a> · <a href="{rel}results.jsonl">results.jsonl</a> (record n={n})']]
    a(table(["Item", "Value"], rows))

    if r["ok"]:
        sec("weight")
        bt, bb = r["requests_by_type"], r["bytes_by_type"]
        rows = [[e(k), num(bt[k]), num(bb.get(k, 0))] for k in sorted(bt, key=lambda k: -bb.get(k, 0))]
        rows.append(["<strong>Total</strong>", num(r["requests"]), num(r["bytes_transfer"])])
        a(table(["Request class", "Requests", "Transferred bytes"], rows, numeric=(1, 2)))
        js_share = (100 * r["js_bytes"] / r["bytes_transfer"]) if r["bytes_transfer"] else None
        a(table(["Measure", "Value"], [
            ["Transferred (compressed bodies, headers excluded)", num(r["bytes_transfer"], "bytes")],
            ["Decoded", num(r["bytes_decoded"], "bytes")],
            ["JavaScript transferred / decoded", f'{num(r["js_bytes"])} / {num(r["js_bytes_decoded"])} bytes' + (f" ({js_share:.1f}% of transferred)" if js_share is not None else "")],
            ["JavaScript parsed in main frame / never executed", f'{num(r["js_coverage_total_chars"])} chars / {num(r["js_coverage_unused_pct"])}%'],
            ["Images transferred", num(r["image_bytes"], "bytes")],
            ["Failed requests", num(r["failed_requests"])],
            ["Protocols", e(", ".join(f"{k}: {v}" for k, v in r["protocols"].items()))],
            ["DOM elements / scripts / iframes / images", f'{num(r["elements"])} / {num(r["scripts"])} / {num(r["iframes"])} / {num(r["images"])}'],
            ["Visible text", f'{num(r["text_chars"])} characters, {num(r["text_words"])} words'],
            ["Transferred bytes per visible word", num(r["bytes_per_word"])],
        ]))
        a(N("weight"))

        sec("timing")
        a(table(["Milestone (ms from navigation start)", "ms"], [
            ["Redirects (HAR time of 3xx responses)", num(r["redirect_ms"])],
            ["Navigation start to final-document fetch (redirects and setup)", num(r["pre_fetch_ms"])],
            ["First byte of final document, including redirects", num(r["ttfb_ms"])],
            ["First byte of final document, from its own fetch start", num(r["ttfb_final_doc_ms"])],
            ["First contentful paint", num(r["fcp_ms"])],
            [f'Largest contentful paint (element: {e(str(r["lcp_element"]))})', num(r["lcp_ms"])],
            ["DOMContentLoaded", num(r["dcl_ms"])], ["Load event", num(r["load_ms"])],
            ["Long tasks, total", num(r["long_task_ms"])], ["Cumulative layout shift", num(r["cls"])],
            ["Timeouts", e(", ".join(r["timeouts"]) or "none")]], numeric=(1,)))
        a(N("timing"))

        sec("cookies")
        a(f'<p>{num(r["cookies"])} cookies were in the browser after the page settled, before any click: '
          f'{num(r["cookies"] - r["cookies_third_party"])} first-party and {num(r["cookies_third_party"])} third-party '
          f'({num(r["cookies_third_party_other_org"])} from other organizations). {num(r["cookies_long_lived"])} live more than 30 days; '
          f'the longest lives {num(r["cookies_max_days"])} days. {num(r["cookies_not_secure"])} lack the Secure flag; '
          f'{num(r["cookies_samesite_none"])} are SameSite=None. localStorage keys: {num(r["local_storage_keys"])}. '
          f'Each row was checked against the Set-Cookie headers in the HAR and the browser cookie store (<a href="{raw}meta.json">meta.json</a>).</p>')
        if r["cookie_details"]:
            cd = sorted(r["cookie_details"], key=lambda c: (c["party"] != "first", -(c["lifetime_days"] or 0)))
            a(table(["Cookie", "Domain", "Party", "Organization", "Lifetime (days)", "Secure", "HttpOnly", "SameSite (as sent)", "Times set"],
                    [[f'<code>{e(c["name"][:48])}</code>', e(c["domain"] or ""), e(c["party"]), e(c["organization"] or "unknown"),
                      num(c["lifetime_days"]) if c["lifetime_days"] is not None else "session", num(c["secure"]), num(c["http_only"]),
                      e(str(c["same_site_attribute"] or "not set")), num(c["set_events"])] for c in cd], numeric=(4, 8)))
        a(N("cookies"))

        sec("telemetry")
        if r["telemetry_endpoints"]:
            a(f'<p>{num(r["telemetry_requests"])} requests ({num(r["telemetry_bytes"])} bytes) were classed as beacons or telemetry: '
              'the browser ping type, collector-like paths, or empty 204 replies.</p>')
            a(table(["Endpoint", "Requests"], [[f'<code>{e(t["endpoint"])}</code>', num(t["count"])] for t in r["telemetry_endpoints"]], numeric=(1,)))
        else:
            a("<p>No requests were classed as telemetry.</p>")
        a(N("telemetry"))

        sec("security")
        hp = r["hsts_preload"] or {}
        a(table(["Item", "Observed"], [
            ["HTTPS / TLS", e(str(r["tls_protocol"]))],
            ["Strict-Transport-Security on final document", f'<code>{e(r["hsts"])}</code>' if r["hsts"] else "<strong>absent</strong>"],
            ["HSTS on redirect responses", e("; ".join(str(x) if x else "absent" for x in r["hsts_on_redirects"])) or "no redirects"],
            ["Chromium HSTS preload list", (f'preloaded via entry <code>{e(hp["entry"])}</code> (include_subdomains: {num(hp.get("include_subdomains"))})' if hp.get("preloaded")
                                            else "not preloaded" if hp else "not checked") + (f'; list commit <code>{e(str(hp.get("list_commit"))[:10])}</code>, checked {ct(hp.get("checked"))}' if hp else "")],
            ["Content-Security-Policy", "enforced" if r["csp_enforced"] else ("report-only" if r["csp_report_only"] else "absent")],
            ["Security headers present", e(", ".join(r["security_headers"]) or "none")],
            ["Client hints requested (Accept-CH)", e(", ".join(r["accept_ch"]) or "none")],
            ["Server header", e(str(r["server"]))]]))
        a(N("security"))

        sec("machine")
        ll = r["legal_links"] or {}
        a(table(["Item", "Observed"], [
            ["Title / lang", f'{e(str(r["title"]))} / {e(str(r["lang"]))}'],
            ["Meta description / canonical", f'{num(r["meta_description"])} / {num(r["canonical"])}'],
            ["OpenGraph tags / JSON-LD blocks / microdata items", f'{num(r["opengraph"])} / {num(r["jsonld_blocks"])} / {num(r["microdata_items"])}'],
            ["JSON-LD types", e(", ".join(f"{k} ({v})" for k, v in r["jsonld_types"].items()) or "none")],
            ["RSS/Atom feeds", num(r["feeds"])],
            ["robots.txt", f'{num(r["robots_txt"])} ({num(r["robots_sitemaps"])} sitemap lines)'],
            ["Sitemap", f'{e(str(r["sitemap_kind"]))} (HTTP {e(str(r["sitemap_status"]))}, {num(r["sitemap_entries"])} entries in first 512 KB)'],
            ["security.txt with Contact", num(r["security_txt"])],
            ["ads.txt", f'{num(r["ads_txt"])} ({num(r["ads_txt_records"])} records)'],
            ["Links on the page", e(", ".join(f'{k}: {"yes" if v else "no"}' for k, v in ll.items()))]]))
        a(N("machine"))

    sec("openness")
    rows = []
    for k, label in (("wall", "Login / registration / paywall"), ("challenge", "Bot challenge or block"), ("consent", "Consent banner")):
        c = r[k]
        rows.append([label, f'<strong>{e(c["value"])}</strong> ({e(c["confidence"])})', e("; ".join(c["evidence"]))])
    a(table(["Classifier", "Result (confidence)", "Evidence"], rows))
    a(f'<p>Page kind: <strong>{e(r["page_kind"])}</strong>; HTTP status {e(str(r["status"]))}.</p>')
    cd = [("Challenge vendor", r.get("challenge_vendor")), ("Challenge type", r.get("challenge_type")),
          ("Cleared by itself", r.get("challenge_cleared")), ("Held (ms)", r.get("challenge_held_ms")),
          ("Ray ID or similar", (r.get("challenge_ray_id") or {}).get("id") if r.get("challenge_ray_id") else None),
          ("Vendor names visible", ", ".join(r["vendor_branding_vendors"]) if r.get("vendor_branding_vendors") else r.get("vendor_branding_visible")),
          ("Share of visible text naming a vendor", r.get("vendor_branding_text_share")),
          ("Share of first screen naming a vendor", r.get("vendor_branding_area_share"))]
    a(table(["Challenge detail", "Value"], [[k, "—" if v is None else e(str(v))] for k, v in cd]))
    a("<p>— means not applicable, or not recorded by the engine version used for this crawl.</p>")
    a(N("openness"))
    if "gatekeeper" in order:
        sec("gatekeeper")
        a(N("gatekeeper"))

    if r["ok"]:
        sec("tech")
        if r["technologies"]:
            a(table(["Technology", "Categories", "Evidence"], [[e(k), e(", ".join(v["cats"])), e("; ".join(v["evidence"]))[:300]] for k, v in r["technologies"].items()]))
        else:
            a("<p>No technologies matched the signature set.</p>")
        a(f'<p>Third parties: {num(r["third_party_domains"])} registrable domains, {num(r["third_party_requests"])} requests, {num(r["third_party_bytes"])} bytes. '
          f'Same organization as the final page\'s domain ({e(r.get("final_registrable_domain") or r["site"])}): {num(r["third_party_same_org_domains"])} domains ({num(r["third_party_same_org_requests"])} requests). '
          f'Other or unknown organizations: {num(r["third_party_other_org_domains"])} domains ({num(r["third_party_other_org_requests"])} requests)'
          + (": " + e(", ".join(r["third_party_other_org_top"])) if r["third_party_other_org_top"] else "") + ".</p>")
        a(N("tech"))

    sec("interpretation")
    a("<p><strong>Interpretation.</strong> The following connects the measurements to the organization's business model. It is reasoning, not measurement.</p>")
    a(N("interpretation"))
    sec("recommendations")
    a(N("recommendations"))
    if N("good"):
        a("<h3>What is already good</h3>" + N("good"))
    sec("limitations")
    a("<ul><li>One sample: one visit, from one network, at one moment.</li>"
      "<li>Transferred bytes are compressed bodies as Playwright's HAR reports them; HTTP header bytes are not counted.</li>"
      "<li>The exit was a datacenter-style network (" + e(str(ex.get("asn_org"))) + ", " + e(str(ex.get("country"))) + "). Timings, consent and bot treatment can differ at home and in other countries.</li>"
      "<li>Organization ownership comes from an editable hand-made map; domains not in it count as other or unknown organizations.</li>"
      "<li>Request bodies are not stored, so what beacons carried in their bodies is unknown.</li>"
      "<li>JavaScript coverage is for the main frame only and counts characters.</li>" + N("limitations") + "</ul>")
    if N("closing"):
        a("<h3>Closing note</h3>" + N("closing"))
    sec("files")
    a(table(["File", "What it is"], [
        [f'<a href="{rel}survey.json">survey.json</a>', "Survey metadata: time, list, browser, user agent, exit network"],
        [f'<a href="{rel}results.jsonl">results.jsonl</a> · <a href="{rel}results.parquet">results.parquet</a> · <a href="{rel}survey.sqlite">survey.sqlite</a>', "Canonical record and derived tables"],
        *([[f'<a href="{raw}har.json.gz">raw/{e(r["dir"])}/har.json.gz</a>', "Every request and response header (bodies omitted)"]]
          if (sdir / "raw" / r["dir"] / "har.json.gz").exists() else []),
        [f'<a href="{raw}meta.json">meta.json</a> · <a href="{raw}site.json">site.json</a>', "Page record; robots.txt, sitemap, security.txt, ads.txt fetches"],
        [f'<a href="{raw}page.html.gz">page.html.gz</a> · <a href="{raw}text.txt.gz">text.txt.gz</a>', "Rendered HTML and visible text"]][: None if r["ok"] else -1]
        + [[f'<a href="{e(f)}">{e(f)}</a>', e(d)] for f, d in notes.get("files_extra", [])]))
    a('<p>Raw files are third-party material kept as research evidence, not under CC BY; see <a href="../../RAW-DATA-NOTICE.md">RAW-DATA-NOTICE.md</a>.</p>')
    a('<footer><p>Internet Surveys, The Internet Foundation. Text and data: CC BY 4.0. Code: MIT. The screenshot is a copy of the site\'s page, kept for review; its content belongs to the site.</p></footer>\n</body>\n</html>')
    (adir / "index.html").write_text("\n".join(P), encoding="utf-8")
    print(adir / "index.html")


if __name__ == "__main__":
    main()
