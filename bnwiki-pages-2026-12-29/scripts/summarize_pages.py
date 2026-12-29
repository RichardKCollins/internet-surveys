#!/usr/bin/env python3
# summarize_pages.py - join per-page browser, HTML, and diagnostics measurements for the Bangla Wikipedia
# page HTML and network survey, and compute distributions, issue shares, and English-counterpart comparisons.
# Usage: python3 scripts/summarize_pages.py   (run from /workspace/bnwiki-pages)
# Reads TSV by splitting lines on tabs (titles may contain double quotes). License: MIT.
# Prepared by Grok Bot for Richard Collins, The Internet Foundation, December 29, 2026.
import re, statistics as st, os
from collections import Counter, defaultdict
from urllib.parse import quote

def rd(f):
    if not os.path.exists(f): return []
    L = [l.rstrip('\n') for l in open(f, encoding='utf8') if l.strip() and not l.startswith('#')]
    h = L[0].split('\t')
    return [dict(zip(h, l.split('\t'))) for l in L[1:]]

def num(v):
    try: return float(v)
    except: return None
def n0(r, k): return num(r.get(k)) or 0.0

def quant(vals):
    v = sorted(x for x in vals if x is not None)
    if not v: return None
    def q(p):
        i = (len(v) - 1) * p; lo = int(i); hi = min(lo + 1, len(v) - 1)
        return v[lo] + (v[hi] - v[lo]) * (i - lo)
    return dict(n=len(v), min=v[0], p10=q(.1), p25=q(.25), median=q(.5), p75=q(.75), p90=q(.9), max=v[-1], mean=sum(v)/len(v))
def fmt(x):
    if x is None: return 'NA'
    return str(int(x)) if float(x).is_integer() else f'{x:.2f}'
def clean(s): return re.sub(r'[\t\r\n]', ' ', str(s if s is not None else ''))

HDR = lambda title, cols, rows, extra=(): '\n'.join([
    '# format: TIF-Internet-Surveys-TSV-v1',
    '# title: ' + title,
    '# license: CC BY 4.0 (measurements compiled by Grok Bot). Underlying Wikipedia text is CC BY-SA 4.0; Wikidata data is CC0.',
    '# owner: Richard Collins (@RichardKCollin2), The Internet Foundation',
    '# prepared_by: Grok Bot, working with Richard Collins, The Internet Foundation',
    '# created: Tuesday, December 29, 2026 (America/Chicago, CT, UTC-6)',
    '# encoding: UTF-8', '# delimiter: tab',
    '# note: titles can contain double quote characters; read by splitting on tabs, or with Python csv quoting=csv.QUOTE_NONE',
    *extra,
    '# columns: ' + ', '.join(cols),
    '# rows: ' + str(rows)]) + '\n'

def write(path, title, cols, rows, extra=()):
    with open(path, 'w', encoding='utf8') as f:
        f.write(HDR(title, cols, len(rows), extra))
        f.write('\t'.join(cols) + '\n')
        for r in rows: f.write('\t'.join(clean(x) for x in r) + '\n')

# ---------- load ----------
bn_b = {r['sample_rank']: r for r in rd('raw/browser/bn_desktop_1000.pages.tsv')}
bn_m = {r['sample_rank']: r for r in rd('raw/browser/bn_mobile_100.pages.tsv')}
bn_d100 = {r['sample_rank']: r for r in rd('raw/browser/bn_desktop_100.pages.tsv')}
en_b = {r['sample_rank']: r for r in rd('raw/browser/en_desktop_counterparts.pages.tsv')}
bn_h = {r['sample_rank']: r for r in rd('analysis/html_bn_desktop_1000.tsv')}
bn_hm = {r['sample_rank']: r for r in rd('analysis/html_bn_mobile_100.tsv')}
en_h = {r['sample_rank']: r for r in rd('analysis/html_en_counterparts.tsv')}
bn_g = {r['sample_rank']: r for r in rd('analysis/diag_bn_1000.diagnostics.tsv')}
en_g = {r['sample_rank']: r for r in rd('analysis/diag_en_counterparts.diagnostics.tsv')}
sample = {r['sample_rank']: r for r in rd('samples/sample_1000_with_en.tsv')}

def reqs(f):
    return rd(f)
bn_req = reqs('raw/browser/bn_desktop_1000.requests.tsv')
en_req = reqs('raw/browser/en_desktop_counterparts.requests.tsv')

def link(title, lang):
    return 'https://' + lang + '.wikipedia.org/wiki/' + quote(title.replace(' ', '_'), safe='/_():,')

# ---------- issue definitions ----------
# Each issue: key, group, description, kind (problem | signal | observation), function(html, browser, diag) -> 0/1 or None if not measurable
def hid(h): return h.get('hidden_category_list', '')
def hc(g): return g.get('hidden_categories', '')
ISSUES = [
 ('image_missing_alt', 'internal content', 'At least one image in the article content has no alt attribute', 'problem',
   lambda h,b,g: n0(h,'images_missing_alt') > 0),
 ('no_content_image', 'internal content', 'No image in the article content (excluding the login pixel)', 'signal',
   lambda h,b,g: n0(h,'images_content') == 0),
 ('red_links', 'internal content', 'At least one red link (link to a page that does not exist) in the article content', 'signal',
   lambda h,b,g: n0(h,'red_links') > 0),
 ('red_links_10_or_more', 'internal content', '10 or more red links in the article content', 'signal',
   lambda h,b,g: n0(h,'red_links') >= 10),
 ('red_category_link', 'internal content', 'At least one category link points to a category page that does not exist', 'problem',
   lambda h,b,g: n0(h,'red_category_links') > 0),
 ('no_references', 'internal content', 'No references (no cite_note list items) in the page', 'problem',
   lambda h,b,g: n0(h,'references') == 0),
 ('cite_error_visible', 'internal content', 'Visible reference error (mw-ext-cite-error), such as a footnote used but not defined', 'problem',
   lambda h,b,g: n0(h,'cite_errors') > 0),
 ('cs1_citation_error_visible', 'internal content', 'Visible citation-template (CS1) error message', 'problem',
   lambda h,b,g: n0(h,'cs1_errors') > 0),
 ('cs1_maintenance_visible', 'internal content', 'Visible citation-template (CS1) maintenance message', 'problem',
   lambda h,b,g: n0(h,'cs1_maintenance') > 0),
 ('dead_external_link_category', 'external content', 'Hidden category: articles with dead external links', 'problem',
   lambda h,b,g: bool(re.search(r'অকার্যকর বহিঃসংযোগ|dead external links', hid(h), re.I))),
 ('permanently_dead_external_link_category', 'external content', 'Hidden category: articles with permanently dead external links', 'problem',
   lambda h,b,g: bool(re.search(r'স্থায়ীভাবে অকার্যকর|permanently dead', hid(h), re.I))),
 ('http_external_link', 'external content', 'At least one external link uses plain http:// instead of https://', 'problem',
   lambda h,b,g: n0(h,'external_links_http') > 0),
 ('no_external_links', 'external content', 'No external links in the article content', 'signal',
   lambda h,b,g: n0(h,'external_links') == 0),
 ('english_external_links_category', 'external content', 'Hidden category: articles with external links in English', 'observation',
   lambda h,b,g: 'ইংরেজি ভাষার বহিঃসংযোগ' in hid(h) or 'English-language external links' in hid(h)),
 ('web_archive_template_category', 'external content', 'Hidden category: web archive (Wayback) template links', 'observation',
   lambda h,b,g: 'ওয়েব আর্কাইভ' in hid(h) or 'Webarchive template' in hid(h)),
 ('unsourced_category', 'internal content', 'Hidden category: unsourced articles or articles with unsourced statements', 'problem',
   lambda h,b,g: bool(re.search(r'উৎসবিহীন|unsourced', hid(h), re.I))),
 ('incomplete_or_stub', 'internal content', 'Hidden stub/incomplete category or a visible stub box', 'signal',
   lambda h,b,g: bool(re.search(r'অসম্পূর্ণ|সম্প্রসারণ প্রয়োজন|\bstubs?\b', hid(h), re.I)) or n0(h,'stub_box') > 0),
 ('maintenance_box', 'internal content', 'At least one visible article maintenance box (ambox)', 'signal',
   lambda h,b,g: n0(h,'maintenance_boxes') > 0),
 ('empty_section', 'coding', 'At least one section heading with no text, image, list, or table under it', 'problem',
   lambda h,b,g: n0(h,'empty_sections') > 0),
 ('no_headings', 'coding', 'No section headings', 'signal',
   lambda h,b,g: n0(h,'headings') == 0),
 ('heading_level_skip', 'coding', 'Heading level skipped (for example h2 followed by h4)', 'problem',
   lambda h,b,g: n0(h,'heading_level_skips') > 0),
 ('table_without_header', 'coding', 'At least one content table with no header cell (th)', 'problem',
   lambda h,b,g: n0(h,'tables_without_th') > 0),
 ('link_with_empty_text', 'coding', 'Link with no text, image, or label in the article content', 'problem',
   lambda h,b,g: n0(h,'links_empty_text') > 0),
 ('deprecated_tags', 'coding', 'Deprecated HTML tags (font, center, big, strike, tt, u) in the article content', 'problem',
   lambda h,b,g: n0(h,'deprecated_tags') > 0),
 ('obsolete_presentational_attrs', 'coding', 'Obsolete presentational attributes (align, bgcolor, cellpadding, ...) in the article content', 'problem',
   lambda h,b,g: n0(h,'obsolete_attrs') > 0),
 ('duplicate_ids_lint', 'coding', 'Wikipedia Linter reports duplicate ids (mostly repeated citation anchors)', 'problem',
   lambda h,b,g: None if not g else 'duplicate-ids' in g.get('lint_categories', '')),
 ('lint_errors_any', 'coding', 'Wikipedia Linter reports at least one markup error', 'problem',
   lambda h,b,g: None if not g else n0(g,'lint_errors') > 0),
 ('lint_night_mode_background', 'coding', 'Linter: background color that dark mode cannot adjust', 'problem',
   lambda h,b,g: None if not g else 'night-mode-unaware-background-color' in g.get('lint_categories', '')),
 ('lint_missing_end_tag', 'coding', 'Linter: missing end tag', 'problem',
   lambda h,b,g: None if not g else 'missing-end-tag' in g.get('lint_categories', '')),
 ('inline_style_attributes', 'network styles', 'Inline style attributes present (styling written into the HTML)', 'observation',
   lambda h,b,g: n0(h,'style_attributes') > 0),
 ('inline_scripts_present', 'network styles', 'Inline script blocks present', 'observation',
   lambda h,b,g: n0(h,'script_inline') > 0),
 ('autologin_pixel_in_noscript', 'network styles', 'CentralAutoLogin 1x1 pixel present inside <noscript> (loaded only when JavaScript is off)', 'observation',
   lambda h,b,g: n0(h,'noscript_pixels') > 0),
 ('replacement_or_mojibake', 'coding', 'Unicode replacement characters or mojibake sequences', 'problem',
   lambda h,b,g: n0(h,'replacement_chars') + n0(h,'mojibake_hits') > 0),
 ('body_latin_share_over_10pct', 'internal content', 'More than 10% of letters in the article body text (references and infobox removed) are Latin', 'observation',
   lambda h,b,g: (num(h.get('body_latin_share')) or 0) > 0.10),
 ('english_text_category', 'internal content', 'Hidden category: articles containing English-language text', 'observation',
   lambda h,b,g: 'ইংরেজি ভাষার লেখা থাকা' in hid(h)),
 ('no_interlanguage_links', 'internal content', 'No interlanguage links to other Wikipedia languages', 'signal',
   lambda h,b,g: n0(h,'interlanguage_links') == 0),
 ('console_warning_deprecated_module', 'network styles', 'Console warning: page uses the deprecated ResourceLoader module mediawiki.ui.button', 'problem',
   lambda h,b,g: None if not b else 'deprecated ResourceLoader module' in b.get('console_messages', '')),
 ('console_error', 'network styles', 'At least one browser console error while loading', 'problem',
   lambda h,b,g: None if not b else n0(b,'console_errors') > 0),
 ('http_404_response', 'network styles', 'At least one response with HTTP 404 during load', 'problem',
   lambda h,b,g: None if not b else b['sample_rank'] in R404.get(b.get('_set',''), set())),
 ('failed_requests', 'network styles', 'At least one failed network request', 'problem',
   lambda h,b,g: None if not b else n0(b,'failed_requests') > 0),
 ('third_party_host', 'network styles', 'At least one request to a host outside wikipedia.org, wikimedia.org, wikidata.org, wikimediafoundation.org', 'observation',
   lambda h,b,g: None if not b else n0(b,'third_party_hosts') > 0),
 ('non_wikimedia_host_incl_mediawiki_org', 'network styles', 'At least one request to a host outside Wikimedia projects, counting mediawiki.org as Wikimedia', 'observation',
   lambda h,b,g: None if not b else any(x and not re.search(r'(^|\.)(wikipedia\.org|wikimedia\.org|wikidata\.org|wikimediafoundation\.org|mediawiki\.org)$', x) for x in b.get('third_party_host_list','').split())),
]
R404 = {
 'bn': set(r['sample_rank'] for r in bn_req if r['status'] == '404'),
 'en': set(r['sample_rank'] for r in en_req if r['status'] == '404'),
 'bnm': set(r['sample_rank'] for r in reqs('raw/browser/bn_mobile_100.requests.tsv') if r['status'] == '404'),
}

def flags(html_rows, browser_rows, diag_rows, setname):
    out = {}
    for rank, h in html_rows.items():
        b = browser_rows.get(rank)
        if b is not None: b = dict(b); b['_set'] = setname
        g = diag_rows.get(rank)
        out[rank] = {k: f(h, b, g) for k, grp, d, kind, f in ISSUES}
    return out

F_bn = flags(bn_h, bn_b, bn_g, 'bn')
F_bnm = flags(bn_hm, bn_m, bn_g, 'bnm')
F_en = flags(en_h, en_b, en_g, 'en')
paired = sorted([r for r in F_en if r in F_bn], key=int)

def share(F, key, ranks=None):
    ranks = list(F) if ranks is None else ranks
    vals = [F[r][key] for r in ranks if F[r][key] is not None]
    return sum(1 for v in vals if v), len(vals)

# ---------- issue summary ----------
rows = []
for k, grp, d, kind, f in ISSUES:
    a, na = share(F_bn, k)
    e, ne = share(F_en, k)
    pa, pna = share(F_bn, k, paired)
    m, nm = share(F_bnm, k)
    exb = [link(bn_h[r]['title'], 'bn') for r in sorted(F_bn, key=int) if F_bn[r][k]][:2]
    exe = [link(en_h[r]['title'], 'en') for r in sorted(F_en, key=int) if F_en[r][k]][:2]
    rows.append([k, grp, kind, d, a, na, f'{100*a/na:.1f}' if na else 'NA', pa, pna, f'{100*pa/pna:.1f}' if pna else 'NA',
                 e, ne, f'{100*e/ne:.1f}' if ne else 'NA', m, nm, f'{100*m/nm:.1f}' if nm else 'NA', ' '.join(exb), ' '.join(exe)])
rows.sort(key=lambda r: -r[4])
cols = ['issue','group','kind','description','bn_1000_pages','bn_1000_measured','bn_1000_share_pct','bn_paired_pages','bn_paired_measured','bn_paired_share_pct','en_counterparts_pages','en_counterparts_measured','en_counterparts_share_pct','bn_mobile_first100_pages','bn_mobile_first100_measured','bn_mobile_first100_share_pct','bn_examples','en_examples']
write('analysis/issue-summary.tsv', 'Consistent page issues: Bangla Wikipedia seeded 1,000 sample vs English counterparts', cols, rows,
  ['# kind: problem = markup or link defect; signal = content-quality signal, not necessarily a defect; observation = neutral property recorded for comparison',
   '# paired = the Bangla pages whose English counterpart exists (same sample_rank), so Bangla and English are compared on the same subjects',
   '# sorted by bn_1000_pages descending'])

# per-page flags
for name, F, H, lang in [('bn_desktop_1000', F_bn, bn_h, 'bn'), ('en_counterparts', F_en, en_h, 'en'), ('bn_mobile_100', F_bnm, bn_hm, 'bn')]:
    keys = [k for k, *_ in ISSUES]
    rr = [[r, H[r]['title'], link(H[r]['title'], lang)] + ['' if F[r][k] is None else int(bool(F[r][k])) for k in keys] for r in sorted(F, key=int)]
    write(f'analysis/issue-flags-{name}.tsv', f'Per-page issue flags, {name}', ['sample_rank','title','url'] + keys, rr)

# ---------- distributions ----------
browser_measures = ['requests','failed_requests','transfer_bytes','resource_bytes','hosts','third_party_hosts','dom_content_loaded_ms','load_event_ms','load_wall_ms','console_errors','console_warnings','doc_encoded_bytes','doc_decoded_bytes']
html_measures = ['html_bytes','elements','max_dom_depth','distinct_tags','script_tags','script_inline','script_external','script_inline_bytes','link_stylesheets','style_blocks','templatestyles_blocks','style_attributes','content_bytes','content_elements','content_text_chars','images_content','images_missing_alt','images_empty_alt','tables_content','tables_without_th','infoboxes','references','links_content','internal_links','red_links','red_category_links','external_links','external_links_http','external_links_https','external_domains','interlanguage_links','categories_visible','categories_hidden','maintenance_boxes','headings','empty_sections','latin_letter_share','body_latin_share','bengali_digits','ascii_digits_in_text','zwj','zwnj','cite_errors','cs1_errors','cs1_maintenance','toc_items']
diag_measures = ['page_length_bytes','categories_total','categories_hidden','langlinks','lint_errors','pageviews_30d_user']
drows = []
sets = [('bn_desktop_1000', bn_b, bn_h, bn_g, None), ('bn_desktop_1000_paired', bn_b, bn_h, bn_g, paired),
        ('bn_desktop_first100', bn_d100, {r: bn_h[r] for r in bn_d100 if r in bn_h}, bn_g, None),
        ('bn_mobile_first100', bn_m, bn_hm, bn_g, None),
        ('en_desktop_counterparts', en_b, en_h, en_g, None)]
for name, B, H, G, sub in sets:
    for src, meas, pref in [(B, browser_measures, 'browser_'), (H, html_measures, 'html_'), (G, diag_measures, 'diag_')]:
        for msr in meas:
            vals = [num(src[r].get(msr)) for r in src if (sub is None or r in sub)]
            q = quant(vals)
            if q: drows.append([name, pref + msr] + [fmt(q[x]) for x in ['n','min','p10','p25','median','p75','p90','max','mean']])
write('analysis/distributions.tsv', 'Distributions of per-page browser, HTML, and diagnostics measures', ['set','measure','n','min','p10','p25','median','p75','p90','max','mean'], drows,
  ['# percentiles use linear interpolation; bn_desktop_1000_paired = Bangla pages that have an English counterpart'])

# ---------- paired comparison ----------
prow = []
for msr in ['html_bytes','content_text_chars','references','external_links','external_links_http','red_links','images_content','images_missing_alt','interlanguage_links','style_attributes']:
    diffs = []; bwin = ewin = tie = 0
    for r in paired:
        a = num(bn_h[r].get(msr)); e = num(en_h[r].get(msr))
        if a is None or e is None: continue
        if a > e: bwin += 1
        elif e > a: ewin += 1
        else: tie += 1
        if e > 0: diffs.append(a / e)
    bm = st.median([num(bn_h[r].get(msr)) for r in paired if num(bn_h[r].get(msr)) is not None])
    em = st.median([num(en_h[r].get(msr)) for r in paired if num(en_h[r].get(msr)) is not None])
    prow.append(['html_' + msr, len(paired), fmt(bm), fmt(em), fmt(st.median(diffs)) if diffs else 'NA', bwin, ewin, tie])
for msr in ['requests','transfer_bytes','load_event_ms','doc_decoded_bytes']:
    pr = [r for r in paired if r in bn_b and r in en_b]
    bm = st.median([num(bn_b[r][msr]) for r in pr]); em = st.median([num(en_b[r][msr]) for r in pr])
    diffs = [num(bn_b[r][msr]) / num(en_b[r][msr]) for r in pr if num(en_b[r][msr])]
    bwin = sum(num(bn_b[r][msr]) > num(en_b[r][msr]) for r in pr); ewin = sum(num(en_b[r][msr]) > num(bn_b[r][msr]) for r in pr)
    prow.append(['browser_' + msr, len(pr), fmt(bm), fmt(em), fmt(st.median(diffs)) if diffs else 'NA', bwin, ewin, len(pr) - bwin - ewin])
for msr in ['page_length_bytes','lint_errors','pageviews_30d_user','langlinks']:
    pr = [r for r in paired if r in bn_g and r in en_g]
    bm = st.median([num(bn_g[r][msr]) for r in pr if num(bn_g[r][msr]) is not None]); em = st.median([num(en_g[r][msr]) for r in pr if num(en_g[r][msr]) is not None])
    diffs = [num(bn_g[r][msr]) / num(en_g[r][msr]) for r in pr if num(en_g[r][msr]) and num(bn_g[r][msr]) is not None]
    bwin = sum((num(bn_g[r][msr]) or 0) > (num(en_g[r][msr]) or 0) for r in pr); ewin = sum((num(en_g[r][msr]) or 0) > (num(bn_g[r][msr]) or 0) for r in pr)
    prow.append(['diag_' + msr, len(pr), fmt(bm), fmt(em), fmt(st.median(diffs)) if diffs else 'NA', bwin, ewin, len(pr) - bwin - ewin])
write('analysis/paired-comparison.tsv', 'Paired comparison: Bangla pages and their English counterparts, same subjects', ['measure','pairs','bn_median','en_median','median_of_bn_over_en_ratio_where_en_gt_0','pairs_bn_greater','pairs_en_greater','pairs_equal'], prow,
  ['# pairs = sample ranks where the Bangla page has an English counterpart (Wikidata enwiki sitelink)'])

# ---------- hosts ----------
for name, R in [('bn_desktop_1000', bn_req), ('en_desktop_counterparts', en_req), ('bn_mobile_first100', reqs('raw/browser/bn_mobile_100.requests.tsv'))]:
    c = Counter(); pages = defaultdict(set); byt = Counter(); types = defaultdict(Counter)
    for r in R:
        hst = r['host'] or '(inline data: or blob:)'
        c[hst] += 1; pages[hst].add(r['sample_rank']); byt[hst] += int(num(r['encoded_bytes']) or 0); types[hst][r['resource_type']] += 1
    rr = [[h, c[h], len(pages[h]), byt[h], ' '.join(f'{k}:{v}' for k, v in types[h].most_common())] for h in sorted(c, key=lambda x: -c[x])]
    write(f'analysis/hosts-{name}.tsv', f'Request hosts, {name}', ['host','requests','pages','encoded_bytes','resource_types'], rr)

# ---------- lint ----------
for nm, f in [('bn', 'analysis/diag_bn_1000.linterrors.tsv'), ('en', 'analysis/diag_en_counterparts.linterrors.tsv')]:
    L = rd(f)
    if not L: continue
    c = Counter(r['lint_category'] for r in L); p = defaultdict(set)
    for r in L: p[r['lint_category']].add(r['sample_rank'])
    meas = len(bn_g) if nm == 'bn' else len(en_g)
    rr = [[k, c[k], len(p[k]), meas] for k in sorted(c, key=lambda x: -len(p[x]))]
    rr.append(['ANY', len(L), len(set(r['sample_rank'] for r in L)), meas])
    write(f'analysis/lint-summary-{nm}.tsv', f'Wikipedia Linter error categories, {nm}', ['lint_category','errors','pages','pages_measured'], rr)

# ---------- hidden categories ----------
for nm, H in [('bn', bn_h), ('en', en_h)]:
    c = Counter()
    for r in H.values():
        for x in [x.strip() for x in r.get('hidden_category_list', '').split(' | ') if x.strip()]: c[x] += 1
    rr = [[k, v, len(H), f'{100*v/len(H):.1f}'] for k, v in c.most_common()]
    write(f'analysis/hidden-categories-{nm}.tsv', f'Hidden categories shown on pages, {nm}', ['hidden_category','pages','pages_measured','share_pct'], rr)

# ---------- external domains ----------
for nm, H in [('bn', bn_h), ('en', en_h)]:
    c = Counter(); p = defaultdict(set)
    for rank, r in H.items():
        for x in r.get('external_domain_list', '').split():
            if ':' in x:
                d, k = x.rsplit(':', 1)
                try: c[d] += int(k); p[d].add(rank)
                except: pass
    rr = [[d, c[d], len(p[d])] for d in sorted(c, key=lambda x: -len(p[x]))[:60]]
    write(f'analysis/external-domains-top-{nm}.tsv', f'Top external link domains (from the first 15 domains recorded per page), {nm}', ['domain','links_in_top15_lists','pages_in_top15_lists'], rr,
      ['# external_domain_list keeps only the 15 most frequent domains per page, so counts are slightly low for rare domains'])
print('bn', len(bn_h), 'en html', len(en_h), 'en browser', len(en_b), 'paired', len(paired), 'bn diag', len(bn_g), 'en diag', len(en_g))
