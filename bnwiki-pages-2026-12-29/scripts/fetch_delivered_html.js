// fetch_delivered_html.js - download the delivered HTML (server response) of sampled pages with plain Node.js fetch.
// Usage: node scripts/fetch_delivered_html.js <sample.tsv> <mode: desktop|mobile|en> <manifestOut.tsv>
// License: MIT.
const fs = require('fs');
const zlib = require('zlib');
const UA = 'TheInternetFoundation-Research/1.0 (Grok Bot for Richard Collins; https://richardcollins.org/)';
const sleep = ms => new Promise(r => setTimeout(r, ms));
function readSample(f) {
  const lines = fs.readFileSync(f, 'utf8').split('\n').filter(l => l && !l.startsWith('#'));
  const h = lines[0].split('\t');
  return lines.slice(1).map(l => { const c = l.split('\t'); const o = {}; h.forEach((k, i) => o[k] = c[i]); return o; });
}
(async () => {
  const [sampleFile, mode, out] = process.argv.slice(2);
  const rows = readSample(sampleFile).filter(r => mode !== 'en' || r.en_title);
  const ws = fs.createWriteStream(out);
  ws.write(['sample_rank','page_id','title','mode','url','status','final_url','delivered_bytes','last_modified','html_file','fetched_ct'].join('\t') + '\n');
  let n = 0, bytes = 0;
  for (const r of rows) {
    const title = mode === 'en' ? r.en_title : r.title;
    const host = mode === 'en' ? 'en.wikipedia.org' : (mode === 'mobile' ? 'bn.m.wikipedia.org' : 'bn.wikipedia.org');
    const url = 'https://' + host + '/wiki/' + encodeURIComponent(title.replace(/ /g, '_'));
    let status = '', html = '', finalUrl = '', lm = '';
    for (let t = 0; t < 4; t++) {
      try {
        const res = await fetch(url, { headers: { 'User-Agent': mode === 'mobile' ? UA + ' Mobile' : UA, 'Accept-Encoding': 'gzip' } });
        status = res.status; finalUrl = res.url; lm = res.headers.get('last-modified') || '';
        html = await res.text();
        if (status === 200) break;
      } catch (e) { status = 'ERR ' + e.message; }
      await sleep(4000 * (t + 1));
    }
    bytes += Buffer.byteLength(html);
    const f = 'raw/html/' + mode + '_' + String(r.sample_rank).padStart(4, '0') + '.delivered.html.gz';
    if (html) fs.writeFileSync(f, zlib.gzipSync(html));
    ws.write([r.sample_rank, r.page_id, title, mode, url, status, finalUrl, Buffer.byteLength(html), lm, html ? f : '', new Date().toLocaleString('sv-SE', { timeZone: 'America/Chicago' })].join('\t') + '\n');
    n++;
    if (n % 100 === 0) console.log(new Date().toISOString(), mode, n, '/', rows.length);
    await sleep(1000);
  }
  ws.end();
  console.log('done', mode, n, 'bytes', bytes);
})();
