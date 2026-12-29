// repair_diagnostics_info.js - refetch page info (info, pageprops, categories, langlinks) for diagnostics rows whose API
// page info is missing (api_pageid empty), in batches of 25 titles, and fill those columns. Also fetch first/last revision
// timestamps per page with rvlimit=1 (the batch revision calls in fetch_diagnostics.js returned nothing).
// Usage: node scripts/repair_diagnostics_info.js <diagnostics.tsv> <bn|en>
// License: MIT. Grok Bot for Richard Collins, The Internet Foundation.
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
(async () => {
  const [file, mode] = process.argv.slice(2);
  const host = mode === 'en' ? 'en.wikipedia.org' : 'bn.wikipedia.org';
  const text = fs.readFileSync(file, 'utf8');
  const lines = text.split('\n');
  const hi = lines.findIndex(l => l && !l.startsWith('#'));
  const cols = lines[hi].split('\t');
  const rows = [];
  for (let i = hi + 1; i < lines.length; i++) { if (!lines[i]) continue; const c = lines[i].split('\t'); const o = {}; cols.forEach((k, j) => o[k] = c[j] === undefined ? '' : c[j]); rows.push(o); }
  const norm = s => s.replace(/_/g, ' ');
  // 1. missing page info
  const missing = rows.filter(r => !r.api_pageid && mode !== 'en');
  for (let i = 0; i < missing.length; i += 25) {
    const batch = missing.slice(i, i + 25);
    const u = 'https://' + host + '/w/api.php?action=query&format=json&formatversion=2&maxlag=5&redirects=0&prop=info%7Cpageprops%7Ccategories%7Clanglinks&inprop=protection%7Curl&cllimit=max&clprop=hidden&lllimit=max&llprop=langname&titles=' + encodeURIComponent(batch.map(r => norm(r.title)).join('|'));
    let j = await get(u);
    const pages = (j.query && j.query.pages) || [];
    const normalized = {}; for (const n of (j.query && j.query.normalized) || []) normalized[n.from] = n.to;
    let cont = j.continue;
    while (cont) {
      const j2 = await get(u + '&' + Object.entries(cont).map(([k, v]) => k + '=' + encodeURIComponent(v)).join('&'));
      for (const p of (j2.query && j2.query.pages) || []) {
        const ex = pages.find(x => x.title === p.title);
        if (ex) { if (p.categories) ex.categories = (ex.categories || []).concat(p.categories); if (p.langlinks) ex.langlinks = (ex.langlinks || []).concat(p.langlinks); }
      }
      cont = j2.continue;
    }
    for (const r of batch) {
      let t = norm(r.title); t = normalized[t] || t;
      const p = pages.find(x => x.title === t);
      if (!p || p.missing) { console.log('still missing', r.sample_rank, r.title); continue; }
      const cats = p.categories || []; const hid = cats.filter(c => c.hidden);
      r.api_pageid = p.pageid; r.api_title = clean(p.title); r.missing = p.missing ? 1 : 0; r.redirect_now = p.redirect ? 1 : 0;
      r.page_length_bytes = p.length == null ? '' : p.length;
      r.lastrevid_now = p.lastrevid || '';
      r.protection = clean((p.protection || []).map(x => x.type + ':' + x.level).join(' '));
      r.wikibase_item = (p.pageprops && p.pageprops.wikibase_item) || '';
      r.categories_total = cats.length; r.categories_hidden = hid.length;
      r.hidden_categories = clean(hid.map(c => c.title.replace(/^[^:]+:/, '')).join(' | '));
      r.langlinks = (p.langlinks || []).length;
    }
    console.log(new Date().toISOString(), 'info repaired', Math.min(i + 25, missing.length), '/', missing.length);
  }
  // 2. first and last revision timestamps, one title per call
  let k = 0;
  for (const r of rows) {
    if (!r.api_pageid) { k++; continue; }
    if (r.created && r.lastedit) { k++; continue; }
    for (const dir of ['newer', 'older']) {
      const j = await get('https://' + host + '/w/api.php?action=query&format=json&formatversion=2&maxlag=5&prop=revisions&rvprop=timestamp%7Cids&rvlimit=1&rvdir=' + dir + '&pageids=' + r.api_pageid);
      const p = j.query && j.query.pages && j.query.pages[0];
      if (p && p.revisions && p.revisions[0]) r[dir === 'newer' ? 'created' : 'lastedit'] = p.revisions[0].timestamp;
    }
    k++;
    if (k % 100 === 0) console.log(new Date().toISOString(), 'revisions', k, '/', rows.length);
  }
  const out = lines.slice(0, hi).concat([cols.join('\t')], rows.map(r => cols.map(c => r[c]).join('\t')));
  fs.writeFileSync(file, out.join('\n') + '\n');
  console.log('done', mode, 'rows', rows.length, 'requests', reqCount, 'bytes', byteCount);
})();
