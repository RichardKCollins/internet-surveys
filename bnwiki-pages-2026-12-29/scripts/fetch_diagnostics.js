// fetch_diagnostics.js - Wikipedia diagnostics for sampled pages: page info, first/last revision, categories, lint errors, sitelinks, pageviews.
// Usage: node scripts/fetch_diagnostics.js <sample.tsv> <outPrefix> <bn|en>
// For mode en, the sample must have an en_title column; rows without en_title are skipped.
// Plain Node.js (fetch). Polite: identifying User-Agent, >=1 s between requests, maxlag=5. License: MIT.
const fs = require('fs');
const UA = 'TheInternetFoundation-Research/1.0 (Grok Bot for Richard Collins; https://richardcollins.org/)';
const sleep = ms => new Promise(r => setTimeout(r, ms));
let reqCount = 0, byteCount = 0;
async function get(url, tries = 5) {
  for (let t = 0; t < tries; t++) {
    reqCount++;
    try {
      const res = await fetch(url, { headers: { 'User-Agent': UA, 'Api-User-Agent': UA } });
      const txt = await res.text(); byteCount += Buffer.byteLength(txt);
      await sleep(1000);
      if (res.status === 200) { const j = JSON.parse(txt); if (j.error && j.error.code === 'maxlag') { await sleep(5000 * (t + 1)); continue; } return j; }
      if (res.status === 404) return { notfound: true };
      await sleep(3000 * (t + 1));
    } catch (e) { await sleep(3000 * (t + 1)); }
  }
  return { failed: true };
}
const clean = s => String(s == null ? '' : s).replace(/[\t\r\n]/g, ' ');
function readSample(f) {
  const lines = fs.readFileSync(f, 'utf8').split('\n').filter(l => l && !l.startsWith('#'));
  const h = lines[0].split('\t');
  return lines.slice(1).map(l => { const c = l.split('\t'); const o = {}; h.forEach((k, i) => o[k] = c[i]); return o; });
}
(async () => {
  const [sampleFile, outPrefix, mode] = process.argv.slice(2);
  const host = mode === 'en' ? 'en.wikipedia.org' : 'bn.wikipedia.org';
  const project = mode === 'en' ? 'en.wikipedia' : 'bn.wikipedia';
  const rows = readSample(sampleFile).filter(r => mode !== 'en' || r.en_title);
  const titleOf = r => mode === 'en' ? r.en_title : r.title;
  const info = new Map(); // key: normalized title -> data
  const norm = s => s.replace(/_/g, ' ');
  // 1. page info in batches of 50 titles
  for (let i = 0; i < rows.length; i += 50) {
    const batch = rows.slice(i, i + 50);
    const titles = batch.map(r => norm(titleOf(r))).join('|');
    const u = 'https://' + host + '/w/api.php?action=query&format=json&formatversion=2&maxlag=5&redirects=0&prop=info%7Cpageprops%7Ccategories%7Clanglinks&inprop=protection%7Curl&cllimit=max&clprop=hidden&lllimit=max&llprop=langname&titles=' + encodeURIComponent(titles);
    let j = await get(u);
    const pages = (j.query && j.query.pages) || [];
    const normalized = {}; for (const n of (j.query && j.query.normalized) || []) normalized[n.from] = n.to;
    // handle continuation for categories/langlinks
    let cont = j.continue;
    while (cont) {
      const cu = u + '&' + Object.entries(cont).map(([k, v]) => k + '=' + encodeURIComponent(v)).join('&');
      const j2 = await get(cu);
      for (const p of (j2.query && j2.query.pages) || []) {
        const ex = pages.find(x => x.title === p.title);
        if (ex) { if (p.categories) ex.categories = (ex.categories || []).concat(p.categories); if (p.langlinks) ex.langlinks = (ex.langlinks || []).concat(p.langlinks); }
      }
      cont = j2.continue;
    }
    for (const r of batch) {
      let t = norm(titleOf(r)); t = normalized[t] || t;
      const p = pages.find(x => x.title === t);
      info.set(r.sample_rank, p || {});
    }
    // first revision (creation) and last revision need separate calls because rvdir differs; use rvlimit=1 twice
  }
  for (let i = 0; i < rows.length; i += 50) {
    const batch = rows.slice(i, i + 50);
    const titles = batch.map(r => norm(titleOf(r))).join('|');
    for (const dir of ['newer', 'older']) {
      const u = 'https://' + host + '/w/api.php?action=query&format=json&formatversion=2&maxlag=5&prop=revisions&rvprop=timestamp%7Csize%7Cids&rvlimit=1&rvdir=' + dir + '&titles=' + encodeURIComponent(titles);
      const j = await get(u);
      const pages = (j.query && j.query.pages) || [];
      const normalized = {}; for (const n of (j.query && j.query.normalized) || []) normalized[n.from] = n.to;
      for (const r of batch) {
        let t = norm(titleOf(r)); t = normalized[t] || t;
        const p = pages.find(x => x.title === t);
        const d = info.get(r.sample_rank) || {};
        if (p && p.revisions && p.revisions[0]) d[dir === 'newer' ? 'created' : 'lastedit'] = p.revisions[0].timestamp;
        if (p && p.revisions && p.revisions[0] && dir === 'older') d.lastrevid_now = p.revisions[0].revid;
        info.set(r.sample_rank, d);
      }
    }
  }
  // 2. lint errors per page
  const lintRows = [];
  for (const r of rows) {
    const d = info.get(r.sample_rank) || {};
    const pid = d.pageid || r.page_id;
    let errs = [], cont = null, failed = false;
    do {
      let u = 'https://' + host + '/w/api.php?action=query&format=json&formatversion=2&maxlag=5&list=linterrors&lntlimit=500&lntpageid=' + pid;
      if (cont) u += '&lntfrom=' + encodeURIComponent(cont.lntfrom);
      const j = await get(u);
      if (j.failed) { failed = true; break; }
      errs = errs.concat((j.query && j.query.linterrors) || []);
      cont = j.continue;
    } while (cont);
    d.lint_failed = failed ? 1 : 0;
    d.lint = errs;
    for (const e of errs) lintRows.push([r.sample_rank, pid, clean(titleOf(r)), e.category, e.location ? e.location.join('-') : '', clean(JSON.stringify(e.params || {})), clean(JSON.stringify(e.templateInfo || {}))].join('\t'));
    if (+r.sample_rank % 100 === 0) console.log(new Date().toISOString(), 'lint', r.sample_rank);
  }
  // 3. pageviews last 30 days (2026-11-29 to 2026-12-28)
  for (const r of rows) {
    const d = info.get(r.sample_rank) || {};
    const t = encodeURIComponent(norm(d.title || titleOf(r)).replace(/ /g, '_'));
    const u = 'https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/' + project + '/all-access/user/' + t + '/daily/20261129/20261228';
    const j = await get(u);
    d.pageviews_30d = j.items ? j.items.reduce((a, x) => a + x.views, 0) : (j.notfound ? 0 : '');
    info.set(r.sample_rank, d);
  }
  // 4. English sitelinks for bn mode
  if (mode !== 'en') {
    const ids = [...new Set(rows.map(r => r.wikibase_item).filter(Boolean))];
    const en = new Map();
    for (let i = 0; i < ids.length; i += 50) {
      const u = 'https://www.wikidata.org/w/api.php?action=wbgetentities&format=json&props=sitelinks&sitefilter=enwiki&ids=' + ids.slice(i, i + 50).join('%7C');
      const j = await get(u);
      for (const [id, e] of Object.entries(j.entities || {})) en.set(id, e.sitelinks && e.sitelinks.enwiki ? e.sitelinks.enwiki.title : '');
    }
    for (const r of rows) { const d = info.get(r.sample_rank) || {}; d.en_title = r.wikibase_item ? (en.get(r.wikibase_item) || '') : ''; }
  }
  const cols = ['sample_rank','sample_page_id','title','api_pageid','api_title','missing','redirect_now','page_length_bytes','lastrevid_sample','lastrevid_now','changed_since_sample','created','lastedit','protection','wikibase_item','categories_total','categories_hidden','hidden_categories','langlinks','lint_errors','lint_categories','pageviews_30d_user','en_title','lint_failed'];
  const out = [cols.join('\t')];
  for (const r of rows) {
    const d = info.get(r.sample_rank) || {};
    const cats = d.categories || [];
    const hid = cats.filter(c => c.hidden);
    const lc = {}; for (const e of d.lint || []) lc[e.category] = (lc[e.category] || 0) + 1;
    const sampleRev = r.revision_id || r.lastrevid || '';
    out.push([r.sample_rank, r.page_id, clean(titleOf(r)), d.pageid || '', clean(d.title || ''), d.missing ? 1 : 0, d.redirect ? 1 : 0, d.length == null ? '' : d.length,
      sampleRev, d.lastrevid_now || d.lastrevid || '', sampleRev && d.lastrevid_now ? (String(sampleRev) !== String(d.lastrevid_now) ? 1 : 0) : '',
      d.created || '', d.lastedit || '', clean((d.protection || []).map(p => p.type + ':' + p.level).join(' ')), d.pageprops && d.pageprops.wikibase_item || '',
      cats.length, hid.length, clean(hid.map(c => c.title.replace(/^[^:]+:/, '')).join(' | ')), (d.langlinks || []).length,
      (d.lint || []).length, Object.entries(lc).map(([k, v]) => k + ':' + v).join(' '), d.pageviews_30d, clean(d.en_title || ''), d.lint_failed].join('\t'));
  }
  fs.writeFileSync(outPrefix + '.diagnostics.tsv', out.join('\n') + '\n');
  fs.writeFileSync(outPrefix + '.linterrors.tsv', ['sample_rank','page_id','title','lint_category','location','params','template_info'].join('\t') + '\n' + lintRows.join('\n') + (lintRows.length ? '\n' : ''));
  console.log('done', mode, 'rows', rows.length, 'requests', reqCount, 'bytes', byteCount);
})();
