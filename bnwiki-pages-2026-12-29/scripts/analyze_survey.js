// analyze_survey.js - join per-page measurements and compute distributions and issue shares.
// Usage: node scripts/analyze_survey.js <outdir>
// Reads analysis/*.tsv produced earlier. Writes distributions.tsv, issue-summary.tsv, issues per page. License: MIT.
// Plain Node.js, no packages.
const fs = require('fs');
function readTsv(f) {
  if (!fs.existsSync(f)) return [];
  const lines = fs.readFileSync(f, 'utf8').split('\n').filter(l => l && !l.startsWith('#'));
  const h = lines[0].split('\t');
  return lines.slice(1).map(l => { const c = l.split('\t'); const o = {}; h.forEach((k, i) => o[k] = c[i] === undefined ? '' : c[i]); return o; });
}
const num = v => (v === '' || v === undefined || v === null || isNaN(+v)) ? null : +v;
function quant(vals) {
  const v = vals.filter(x => x !== null).sort((a, b) => a - b);
  if (!v.length) return null;
  const q = p => { const i = (v.length - 1) * p; const lo = Math.floor(i), hi = Math.ceil(i); return v[lo] + (v[hi] - v[lo]) * (i - lo); };
  const mean = v.reduce((a, b) => a + b, 0) / v.length;
  return { n: v.length, min: v[0], p10: q(0.1), p25: q(0.25), median: q(0.5), p75: q(0.75), p90: q(0.9), max: v[v.length - 1], mean };
}
const fmt = x => x === null || x === undefined ? 'NA' : (Number.isInteger(x) ? String(x) : x.toFixed(2));
const clean = s => String(s == null ? '' : s).replace(/[\t\r\n]/g, ' ');
const outdir = process.argv[2] || 'analysis';

const sets = {
  bn_desktop_100: { browser: readTsv('raw/browser/bn_desktop_100.pages.tsv'), html: readTsv(outdir + '/html_bn_desktop_100.tsv') },
  bn_mobile_100: { browser: readTsv('raw/browser/bn_mobile_100.pages.tsv'), html: readTsv(outdir + '/html_bn_mobile_100.tsv') },
  bn_desktop_1000: { browser: readTsv('raw/browser/bn_desktop_1000.pages.tsv'), html: readTsv(outdir + '/html_bn_desktop_1000.tsv') },
  en_desktop_100: { browser: readTsv('raw/browser/en_desktop_100.pages.tsv'), html: readTsv(outdir + '/html_en_desktop_100.tsv') },
};
const diagBn = new Map(readTsv(outdir + '/diag_bn_1000.diagnostics.tsv').map(r => [r.sample_rank, r]));
const diagEn = new Map(readTsv(outdir + '/diag_en_100.diagnostics.tsv').map(r => [r.sample_rank, r]));

// distributions
const distRows = [['set','measure','n','min','p10','p25','median','p75','p90','max','mean'].join('\t')];
const browserMeasures = ['requests','failed_requests','transfer_bytes','resource_bytes','hosts','third_party_hosts','dom_content_loaded_ms','load_event_ms','load_wall_ms','console_errors','console_warnings','doc_encoded_bytes','doc_decoded_bytes'];
const htmlMeasures = ['html_bytes','elements','max_dom_depth','distinct_tags','script_tags','script_inline','script_external','script_inline_bytes','link_stylesheets','style_blocks','templatestyles_blocks','style_attributes','content_bytes','content_elements','content_text_chars','images_content','images_missing_alt','images_empty_alt','tables_content','tables_without_th','infoboxes','references','links_content','internal_links','red_links','red_category_links','external_links','external_links_http','external_links_https','external_domains','interlanguage_links','categories_visible','categories_hidden','maintenance_boxes','headings','empty_sections','duplicate_ids','latin_letter_share','body_latin_share','bengali_digits','ascii_digits_in_text','zwj','zwnj','cite_errors','cs1_errors','cs1_maintenance','toc_items'];
for (const [name, s] of Object.entries(sets)) {
  for (const m of browserMeasures) {
    if (!s.browser.length) continue;
    const q = quant(s.browser.map(r => num(r[m])));
    if (q) distRows.push([name, 'browser_' + m, q.n, fmt(q.min), fmt(q.p10), fmt(q.p25), fmt(q.median), fmt(q.p75), fmt(q.p90), fmt(q.max), fmt(q.mean)].join('\t'));
  }
  for (const m of htmlMeasures) {
    if (!s.html.length) continue;
    const q = quant(s.html.map(r => num(r[m])));
    if (q) distRows.push([name, 'html_' + m, q.n, fmt(q.min), fmt(q.p10), fmt(q.p25), fmt(q.median), fmt(q.p75), fmt(q.p90), fmt(q.max), fmt(q.mean)].join('\t'));
  }
  const dg = name.startsWith('en') ? diagEn : diagBn;
  if (dg.size && s.html.length) {
    const ranks = new Set(s.html.map(r => r.sample_rank));
    for (const m of ['page_length_bytes','categories_total','categories_hidden','langlinks','lint_errors','pageviews_30d_user']) {
      const q = quant([...dg.values()].filter(r => ranks.has(r.sample_rank)).map(r => num(r[m])));
      if (q) distRows.push([name, 'diag_' + m, q.n, fmt(q.min), fmt(q.p10), fmt(q.p25), fmt(q.median), fmt(q.p75), fmt(q.p90), fmt(q.max), fmt(q.mean)].join('\t'));
    }
    const ages = [...dg.values()].filter(r => ranks.has(r.sample_rank) && r.created).map(r => (Date.parse('2026-12-29T20:00:00Z') - Date.parse(r.created)) / (365.25 * 86400000));
    const q = quant(ages);
    if (q) distRows.push([name, 'diag_age_years', q.n, fmt(q.min), fmt(q.p10), fmt(q.p25), fmt(q.median), fmt(q.p75), fmt(q.p90), fmt(q.max), fmt(q.mean)].join('\t'));
  }
}
fs.writeFileSync(outdir + '/distributions.tsv', distRows.join('\n') + '\n');

// issues
const link = (r, lang) => 'https://' + (lang === 'en' ? 'en' : 'bn') + '.wikipedia.org/wiki/' + encodeURIComponent(r.title.replace(/ /g, '_'));
function issuesFor(name) {
  const s = sets[name];
  const lang = name.startsWith('en') ? 'en' : 'bn';
  const dg = lang === 'en' ? diagEn : diagBn;
  const bmap = new Map(s.browser.map(r => [r.sample_rank, r]));
  const out = [];
  for (const h of s.html) {
    const b = bmap.get(h.sample_rank) || {};
    const d = dg.get(h.sample_rank) || {};
    const hid = h.hidden_category_list || '';
    const I = {};
    const n = k => num(h[k]) || 0;
    I.console_warning_deprecated_module = /deprecated ResourceLoader module/.test(b.console_messages || '') ? 1 : 0;
    I.console_error = (num(b.console_errors) || 0) > 0 ? 1 : 0;
    I.failed_requests = (num(b.failed_requests) || 0) > 0 ? 1 : 0;
    I.third_party_host = (num(b.third_party_hosts) || 0) > 0 ? 1 : 0;
    I.autologin_pixel_noscript = n('noscript_pixels') > 0 ? 1 : 0;
    I.inline_scripts_present = n('script_inline') > 0 ? 1 : 0;
    I.inline_style_attributes = n('style_attributes') > 0 ? 1 : 0;
    I.image_missing_alt = n('images_missing_alt') > 0 ? 1 : 0;
    I.image_empty_alt = n('images_empty_alt') > 0 ? 1 : 0;
    I.no_content_image = n('images_content') === 0 ? 1 : 0;
    I.table_without_header = n('tables_without_th') > 0 ? 1 : 0;
    I.no_references = n('references') === 0 ? 1 : 0;
    I.cite_error_visible = n('cite_errors') > 0 ? 1 : 0;
    I.cs1_citation_error_visible = n('cs1_errors') > 0 ? 1 : 0;
    I.reference_error_category = /তথ্যসূত্র ত্রুটিসহ|Pages with reference errors|তথ্যসূত্রে ত্রুটি/.test(hid) ? 1 : 0;
    I.dead_external_link_category = /অকার্যকর বহিঃসংযোগ|dead external links/i.test(hid) ? 1 : 0;
    I.permanently_dead_external_link_category = /স্থায়ীভাবে অকার্যকর|permanently dead/i.test(hid) ? 1 : 0;
    I.http_external_link = n('external_links_http') > 0 ? 1 : 0;
    I.red_links = n('red_links') > 0 ? 1 : 0;
    I.red_links_10_or_more = n('red_links') >= 10 ? 1 : 0;
    I.red_category_link = n('red_category_links') > 0 ? 1 : 0;
    I.maintenance_box = n('maintenance_boxes') > 0 ? 1 : 0;
    I.unsourced_category = /উৎসবিহীন|unsourced/i.test(hid) ? 1 : 0;
    I.incomplete_or_stub_category = /অসম্পূর্ণ|সম্প্রসারণ প্রয়োজন|stub/i.test(hid) || n('stub_box') > 0 ? 1 : 0;
    I.cs1_maintenance_visible = n('cs1_maintenance') > 0 ? 1 : 0;
    I.citation_style_error_category = /উদ্ধৃতি শৈলী ত্রুটি|CS1 errors/i.test(hid) ? 1 : 0;
    I.empty_section = n('empty_sections') > 0 ? 1 : 0;
    I.heading_level_skip = n('heading_level_skips') > 0 ? 1 : 0;
    I.no_headings = n('headings') === 0 ? 1 : 0;
    I.duplicate_ids = n('duplicate_ids') > 0 ? 1 : 0;
    I.link_with_empty_text = n('links_empty_text') > 0 ? 1 : 0;
    I.deprecated_tags = n('deprecated_tags') > 0 ? 1 : 0;
    I.obsolete_presentational_attrs = n('obsolete_attrs') > 0 ? 1 : 0;
    I.replacement_or_mojibake = (n('replacement_chars') + n('mojibake_hits')) > 0 ? 1 : 0;
    I.zwj_or_zwnj_present = (n('zwj') + n('zwnj')) > 0 ? 1 : 0;
    I.body_latin_share_over_10pct = (num(h.body_latin_share) || 0) > 0.10 ? 1 : 0;
    I.english_text_category = /ইংরেজি ভাষার লেখা থাকা|English language text/i.test(hid) ? 1 : 0;
    I.ascii_digits_in_text = n('ascii_digits_in_text') > 0 ? 1 : 0;
    I.no_interlanguage_links = n('interlanguage_links') === 0 ? 1 : 0;
    I.short_page_under_2kb_wikitext = d.page_length_bytes !== undefined && d.page_length_bytes !== '' && +d.page_length_bytes < 2000 ? 1 : 0;
    I.lint_errors = d.lint_errors !== undefined && d.lint_errors !== '' && +d.lint_errors > 0 ? 1 : 0;
    I.missing_or_redirect_now = (d.missing === '1' || d.redirect_now === '1') ? 1 : 0;
    out.push({ rank: h.sample_rank, title: h.title, lang, I, lint: d.lint_categories || '' });
  }
  return out;
}
const issueRows = [['set','issue','pages_with_issue','pages_measured','share_percent','examples'].join('\t')];
const perPage = {};
for (const name of Object.keys(sets)) {
  if (!sets[name].html.length) continue;
  const rows = issuesFor(name);
  perPage[name] = rows;
  const keys = Object.keys(rows[0].I);
  const summ = keys.map(k => {
    const hit = rows.filter(r => r.I[k]);
    return { k, count: hit.length, share: hit.length / rows.length, ex: hit.slice(0, 5).map(r => link(r, r.lang)).join(' ') };
  }).sort((a, b) => b.count - a.count);
  for (const s of summ) issueRows.push([name, s.k, s.count, rows.length, (100 * s.share).toFixed(1), s.ex].join('\t'));
}
fs.writeFileSync(outdir + '/issue-summary.tsv', issueRows.join('\n') + '\n');

// per-page issue flags
for (const [name, rows] of Object.entries(perPage)) {
  const keys = Object.keys(rows[0].I);
  const lines = [['sample_rank', 'title', ...keys].join('\t')];
  for (const r of rows) lines.push([r.rank, clean(r.title), ...keys.map(k => r.I[k])].join('\t'));
  fs.writeFileSync(outdir + '/issue-flags-' + name + '.tsv', lines.join('\n') + '\n');
}
// lint category totals
for (const [nm, dg] of [['bn', diagBn], ['en', diagEn]]) {
  if (!dg.size) continue;
  const c = {}, pages = {};
  for (const d of dg.values()) for (const part of (d.lint_categories || '').split(' ').filter(Boolean)) { const [k, v] = part.split(':'); c[k] = (c[k] || 0) + (+v); pages[k] = (pages[k] || 0) + 1; }
  const lines = ['lint_category\terrors\tpages\tpages_measured'];
  for (const k of Object.keys(c).sort((a, b) => c[b] - c[a])) lines.push([k, c[k], pages[k], dg.size].join('\t'));
  const withLint = [...dg.values()].filter(d => +d.lint_errors > 0).length;
  lines.push(['ANY', [...dg.values()].reduce((a, d) => a + (+d.lint_errors || 0), 0), withLint, dg.size].join('\t'));
  fs.writeFileSync(outdir + '/lint-summary-' + nm + '.tsv', lines.join('\n') + '\n');
}
console.log('analysis written');
