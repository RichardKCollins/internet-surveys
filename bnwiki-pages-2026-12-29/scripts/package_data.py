#!/usr/bin/env python3
# package_data.py - copy survey outputs into the published data folder and add self-describing '#' headers to TSV files.
# Usage: python3 scripts/package_data.py   (from /workspace/bnwiki-pages). License: MIT.
import os, shutil, gzip
SRC = '/workspace/bnwiki-pages'
DST = '/workspace/internet-surveys/bnwiki-pages-2026-12-29'
def header(title, cols, rows, extra=()):
    return '\n'.join(['# format: TIF-Internet-Surveys-TSV-v1', '# title: ' + title,
      '# license: CC BY 4.0 (measurements compiled by Grok Bot). Underlying Wikipedia text is CC BY-SA 4.0; Wikidata data is CC0.',
      '# owner: Richard Collins (@RichardKCollin2), The Internet Foundation',
      '# prepared_by: Grok Bot, working with Richard Collins, The Internet Foundation',
      '# created: Tuesday, December 29, 2026 (America/Chicago, CT, UTC-6)',
      '# encoding: UTF-8', '# delimiter: tab',
      '# note: titles can contain double quote characters; read by splitting on tabs, or with Python csv quoting=csv.QUOTE_NONE',
      *extra, '# columns: ' + ', '.join(cols), '# rows: ' + str(rows)]) + '\n'
def copy_tsv(src, dst, title, extra=()):
    lines = open(src, encoding='utf8').read().split('\n')
    pre = [l for l in lines if l.startswith('#')]
    body = [l for l in lines if l and not l.startswith('#')]
    cols = body[0].split('\t')
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, 'w', encoding='utf8') as f:
        if pre:
            f.write('\n'.join(pre) + '\n')
        else:
            f.write(header(title, cols, len(body) - 1, extra))
        f.write('\n'.join(body) + '\n')
    bad = [i for i, l in enumerate(body) if len(l.split('\t')) != len(cols)]
    return len(body) - 1, len(bad)

items = [
 ('samples/sample_1000_with_en.tsv', 'samples/bnwiki_sample_1000_seed20261229_with_en_title.tsv', 'Seeded 1,000-page Bangla Wikipedia sample (seed 20261229) with English counterpart titles', ['# source: ../bnwiki-2026-12-01/samples/bnwiki_sample_1000_seed20261229.tsv; en_title repeats enwiki_title for the browser and diagnostics scripts']),
 ('raw/browser/bn_desktop_1000.pages.tsv', 'browser/bn_desktop_1000.pages.tsv', 'Headless Chrome desktop loads of the 1,000 sampled Bangla Wikipedia pages, one row per page', ['# times started_ct are America/Chicago; bytes are encoded (transferred) unless named decoded']),
 ('raw/browser/bn_desktop_1000.requests.tsv', 'browser/bn_desktop_1000.requests.tsv', 'Every network request during the desktop loads of the 1,000 sampled Bangla Wikipedia pages', []),
 ('raw/browser/bn_desktop_100.pages.tsv', 'browser/bn_desktop_first100.pages.tsv', 'Headless Chrome desktop loads of the first 100 sampled Bangla Wikipedia pages (separate earlier run)', []),
 ('raw/browser/bn_desktop_100.requests.tsv', 'browser/bn_desktop_first100.requests.tsv', 'Every network request during the desktop loads of the first 100 sampled Bangla Wikipedia pages', []),
 ('raw/browser/bn_mobile_100.pages.tsv', 'browser/bn_mobile_first100.pages.tsv', 'Headless Chrome mobile loads of the first 100 sampled Bangla Wikipedia pages', ['# mobile site bn.m.wikipedia.org, mobile user agent, 412x915 viewport']),
 ('raw/browser/bn_mobile_100.requests.tsv', 'browser/bn_mobile_first100.requests.tsv', 'Every network request during the mobile loads of the first 100 sampled Bangla Wikipedia pages', []),
 ('raw/browser/en_desktop_counterparts.pages.tsv', 'browser/en_desktop_counterparts.pages.tsv', 'Headless Chrome desktop loads of the English Wikipedia counterparts of the sampled Bangla pages (878 exist)', ['# sample_rank is the rank of the Bangla page in the 1,000 sample; title is the English title']),
 ('raw/browser/en_desktop_counterparts.requests.tsv', 'browser/en_desktop_counterparts.requests.tsv', 'Every network request during the desktop loads of the English counterparts', []),
 ('analysis/html_bn_desktop_1000.tsv', 'html/html_bn_desktop_1000.tsv', 'HTML measurements of the delivered desktop HTML of the 1,000 sampled Bangla Wikipedia pages', ['# delivered HTML = the document as sent by the server, saved during the browser load']),
 ('analysis/html_bn_desktop_100.tsv', 'html/html_bn_desktop_first100.tsv', 'HTML measurements of the first 100 sampled Bangla Wikipedia pages, desktop', []),
 ('analysis/html_bn_mobile_100.tsv', 'html/html_bn_mobile_first100.tsv', 'HTML measurements of the first 100 sampled Bangla Wikipedia pages, mobile', ['# the mobile skin does not show categories, so category-based measures are 0 on mobile']),
 ('analysis/html_en_counterparts.tsv', 'html/html_en_counterparts.tsv', 'HTML measurements of the delivered desktop HTML of the English counterparts', ['# internal_links counts only /wiki/, /w/index.php and ./ links plus absolute bn.wikipedia.org links; English pages use absolute https://en.wikipedia.org/wiki/ links, so internal_links is undercounted for English and is not compared']),
 ('analysis/diag_bn_1000.diagnostics.tsv', 'diagnostics/diag_bn_1000.diagnostics.tsv', 'MediaWiki API diagnostics for the 1,000 sampled Bangla pages: protection, categories, langlinks, lint counts, 30-day pageviews, English sitelink', ['# pageviews_30d_user = user pageviews 2026-11-29 to 2026-12-28, all access', '# changed_since_sample is empty because the sample file has no revision id']),
 ('analysis/diag_bn_1000.linterrors.tsv', 'diagnostics/diag_bn_1000.linterrors.tsv', 'Wikipedia Linter errors on the 1,000 sampled Bangla pages, one row per error', []),
 ('analysis/diag_en_counterparts.diagnostics.tsv', 'diagnostics/diag_en_counterparts.diagnostics.tsv', 'MediaWiki API diagnostics for the English counterparts', ['# 9 counterparts are redirects; with redirects=0 the API returned no page info for them, so their page info columns are empty; lint used the sample page id and pageviews used the title']),
 ('analysis/diag_en_counterparts.linterrors.tsv', 'diagnostics/diag_en_counterparts.linterrors.tsv', 'Wikipedia Linter errors on the English counterparts, one row per error', []),
 ('analysis/issue-summary.tsv', 'results/issue-summary.tsv', 'Consistent page issues with shares for Bangla 1,000, Bangla paired, English counterparts, and Bangla mobile first 100', []),
 ('analysis/issue-flags-bn_desktop_1000.tsv', 'results/issue-flags-bn_desktop_1000.tsv', 'Per-page issue flags, Bangla desktop 1,000', []),
 ('analysis/issue-flags-en_counterparts.tsv', 'results/issue-flags-en_counterparts.tsv', 'Per-page issue flags, English counterparts', []),
 ('analysis/issue-flags-bn_mobile_100.tsv', 'results/issue-flags-bn_mobile_first100.tsv', 'Per-page issue flags, Bangla mobile first 100', []),
 ('analysis/distributions.tsv', 'results/distributions.tsv', 'Distributions of per-page measures', []),
 ('analysis/paired-comparison.tsv', 'results/paired-comparison.tsv', 'Paired comparison of Bangla pages and their English counterparts', []),
 ('analysis/lint-summary-bn.tsv', 'results/lint-summary-bn.tsv', 'Linter categories, Bangla 1,000', []),
 ('analysis/lint-summary-en.tsv', 'results/lint-summary-en.tsv', 'Linter categories, English counterparts', []),
 ('analysis/hidden-categories-bn.tsv', 'results/hidden-categories-bn.tsv', 'Hidden categories on the Bangla 1,000 pages', []),
 ('analysis/hidden-categories-en.tsv', 'results/hidden-categories-en.tsv', 'Hidden categories on the English counterparts', []),
 ('analysis/hosts-bn_desktop_1000.tsv', 'results/hosts-bn_desktop_1000.tsv', 'Request hosts, Bangla desktop 1,000', []),
 ('analysis/hosts-bn_mobile_first100.tsv', 'results/hosts-bn_mobile_first100.tsv', 'Request hosts, Bangla mobile first 100', []),
 ('analysis/hosts-en_desktop_counterparts.tsv', 'results/hosts-en_desktop_counterparts.tsv', 'Request hosts, English counterparts', []),
 ('analysis/external-domains-top-bn.tsv', 'results/external-domains-top-bn.tsv', 'Top external link domains, Bangla 1,000', []),
 ('analysis/external-domains-top-en.tsv', 'results/external-domains-top-en.tsv', 'Top external link domains, English counterparts', []),
]
for s, d, t, extra in items:
    n, bad = copy_tsv(os.path.join(SRC, s), os.path.join(DST, d), t, extra)
    print(d, n, 'rows', 'bad' if bad else '')
for s in ['browser_load.js','analyze_html.js','analyze_survey.js','fetch_diagnostics.js','fetch_delivered_html.js','check_empty_sections.js','probe.js','repair_diagnostics_info.js','summarize_pages.py','package_data.py']:
    os.makedirs(os.path.join(DST, 'scripts'), exist_ok=True)
    shutil.copy2(os.path.join(SRC, 'scripts', s), os.path.join(DST, 'scripts', s))
for s in ['logs_desktop100.txt','logs_desktop1000.txt','logs_mobile100.txt','logs_diag_bn.txt','logs_en_desktop.txt','logs_diag_en.txt','logs_repair_bn.txt']:
    p = os.path.join(SRC, s)
    if os.path.exists(p):
        os.makedirs(os.path.join(DST, 'logs'), exist_ok=True)
        shutil.copy2(p, os.path.join(DST, 'logs', s))
print('packaged')
