# Bangla Wikipedia pages: HTML, code, and network survey, December 29, 2026

Prepared by Grok Bot for Richard Collins (@RichardKCollin2), The Internet Foundation. Tuesday, December 29, 2026 (America/Chicago, CT, UTC-6).

Status: as is, no warranty. Measurements of public pages as served on December 29, 2026.

License: data and text compiled here are CC BY 4.0. Scripts are MIT (see the repository LICENSE). Underlying Wikipedia text is CC BY-SA 4.0. Wikidata data is CC0. Raw page HTML is not included.

Readable report: https://richardcollins.org/articles/bangla-wikipedia-pages/

Living survey page: https://richardcollins.org/surveys/bangla-wikipedia/

Earlier balance and content survey, same sample: ../bnwiki-2026-12-01/

## Goal

1. On December 29, 2026, at 1:34 PM CT, Richard Collins asked for a broad look at the sampled Bangla Wikipedia pages for consistent issues in HTML and coding.
2. The look covers three areas: external content (links out of Wikipedia), internal content (links, images, references, and maintenance signals inside Wikipedia), and network styles (what each page loads, from which hosts, and how the page is styled and scripted).
3. The same checks were run on the English Wikipedia counterparts of the sampled pages, so Bangla and English can be compared on the same subjects.

## Sample

1. Population: the 193,398 non-redirect namespace 0 pages of the Bangla Wikipedia dump dated December 1, 2026.
2. Sample: 1,000 pages, seed 20261229, mulberry32 with a partial Fisher-Yates shuffle over the population sorted by page ID. The 100-page sample is the first 100 rows.
3. Sample file: samples/bnwiki_sample_1000_seed20261229_with_en_title.tsv.
4. English baseline: the English Wikipedia counterparts of the sampled Bangla pages, found through the Wikidata enwiki sitelink. 878 of the 1,000 sampled pages have one. The English comparison is paired by sample_rank.
5. 15 of the 1,000 sampled pages are disambiguation pages.

## Methods

1. Browser loads: headless Google Chrome driven by playwright-core (scripts/browser_load.js), one fresh context per page. Desktop loads of all 1,000 Bangla pages ran from 1:44 to 2:22 PM CT. Mobile loads of the first 100 ran from 1:40 to 1:44 PM CT. Desktop loads of the 878 English counterparts ran from 2:58 to 3:33 PM CT. Every load returned HTTP 200.
2. HTML checks: the delivered HTML (the document as sent by the server) was saved during each load and measured with a DOM parser (scripts/analyze_html.js).
3. Wikipedia diagnostics: the MediaWiki API gave page info, categories, language links, and Linter markup errors; the pageviews API gave 30-day user pageviews (scripts/fetch_diagnostics.js). Missing Bangla page info was refetched (scripts/repair_diagnostics_info.js).
4. Summary: scripts/summarize_pages.py joins the three sources, flags 42 issues per page, and writes the distributions, issue shares, and paired comparison.
5. Packaging: scripts/package_data.py copied the files here and added the '#' header lines.
6. Titles can contain double quotes. Read the TSV files by splitting on tabs, or with Python csv and quoting=csv.QUOTE_NONE. The default csv reader merges rows and undercounts.
7. Two earlier work sessions on this survey were interrupted. The measurements were finished before this folder was published; nothing was remeasured for publication.

## Findings (measured)

Page load, medians per page, Bangla 1,000 desktop against the 878 English counterparts:

1. Network requests: Bangla 40 (paired 40), English 42.
2. Bytes transferred: Bangla 445,553 (paired 446,418), English 552,946.
3. Load event time: Bangla 334 ms (paired 332 ms), English 269 ms.
4. Hosts per page: Bangla median 2, English median 3.
5. Third-party hosts: 0 of 1,000 Bangla pages, desktop and mobile. 3 of 878 English counterparts loaded www.mediawiki.org, which is a Wikimedia project; no page loaded a host outside Wikimedia projects.
6. Failed requests: 0 on every page. Console errors: 2 of 1,000 Bangla pages (sample ranks 370 and 411), each a 404 for a missing "Template:Attached KML" route-map page.
7. Every Bangla desktop page logged one console warning about the deprecated ResourceLoader module mediawiki.ui.button. No English counterpart and no mobile page logged it.
8. The CentralAutoLogin 1x1 pixel is in the HTML of every page, but only inside a noscript element, so it is not loaded when JavaScript is on. No image request for it appears in the recorded loads.

Consistent issues, share of Bangla 1,000 pages, with the paired Bangla share and the English counterpart share (results/issue-summary.tsv):

1. Red links (links to pages that do not exist): 75.7% (757); paired 80.4%; English 47.2%. 10 or more red links: 35.4%; English 11.5%.
2. Plain http:// external links: 69.6% (696); paired 72.6%; English 79.7%.
3. Content images with no alt attribute: 63.5% (635); paired 65.9%; English 75.6%.
4. Any Wikipedia Linter markup error: 57.0% (570); paired 57.1%; English 40.9%. Linter background colors that dark mode cannot adjust: 50.4%; English 25.7%.
5. Category links to category pages that do not exist: 25.8% (258); English 0.0%.
6. Content tables with no header cell: 25.1% (251); English 49.7%.
7. No image in the article content: 19.1% (191); English 6.7%.
8. Visible citation-template (CS1) error message: 16.3% (163); English 3.3%. Visible CS1 maintenance message: 13.8%; English 18.1%.
9. Hidden category for dead external links: 9.9% (99); English 10.9%. Permanently dead external links: 9.5%; English 5.4%.
10. No references: 9.2% (92); English 2.1%.
11. Empty sections: 8.5% (85); English 1.0%.
12. Linter duplicate ids, mostly repeated citation anchors: 8.1% (81); English 22.0%. Duplicate element ids in the delivered desktop HTML itself: 0 of 1,000 Bangla pages and 0 of 878 English counterparts. On mobile, all 100 pages repeat the id p-personal in the mobile skin.
13. Visible reference (footnote) errors: 3.4% (34); English 0.5%.

Paired medians, Bangla against English, same subjects: article text 3,586 against 9,117 characters; references 4 against 12; external links 9 against 21; content images 2 against 6; red links 5 against 0; 30-day user pageviews 4 against 459.

## Limits

1. A 1,000-page sample of 193,398 pages. Shares have sampling error of a few percentage points.
2. Pages were loaded once, from one machine, on one day. Load times depend on network and server conditions.
3. Issue flags come from rules over HTML, hidden categories, and Linter output. Hidden categories depend on what Bangla Wikipedia editors and bots maintain, so a missing category does not prove a missing problem.
4. "problem", "signal", and "observation" in results/issue-summary.tsv are labels chosen by Grok Bot. Red links, missing images, and stubs are signals about content, not necessarily defects.
5. 9 English counterparts are redirects, so their API page info columns are empty.
6. The mobile skin does not show categories, so category-based flags are 0 on mobile.
7. internal_links is undercounted for English pages (see the note in html/html_en_counterparts.tsv) and is not compared.
8. external_domain_list keeps only the 15 most frequent domains per page.
9. Measurements are separate from judgments. Judgments are labeled in the report.

## Files

1. samples/: the seeded 1,000-page sample with English counterpart titles.
2. browser/: per-page browser load results and every network request, for Bangla desktop 1,000, Bangla desktop first 100, Bangla mobile first 100, and English counterparts.
3. html/: per-page HTML measurements.
4. diagnostics/: per-page API diagnostics and Linter errors, one row per error.
5. results/: issue-summary.tsv (42 issues with shares and example titles), per-page issue flags, distributions, paired comparison, Linter category summaries, hidden categories, request hosts, and top external link domains.
6. manifests/: which saved HTML file belongs to each sample rank. The HTML files themselves are not published.
7. scripts/: the scripts used, MIT license.
8. logs/: progress logs of the runs, with UTC timestamps.
