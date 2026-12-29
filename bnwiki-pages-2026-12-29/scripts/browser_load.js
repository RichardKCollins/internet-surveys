// browser_load.js - load sampled Wikipedia pages in headless Chrome and record every network request.
// Usage: node scripts/browser_load.js <sample.tsv> <mode: desktop|mobile> <outPrefix> [startRank] [endRank]
// Plain Node.js + playwright-core driving the installed Google Chrome. License: MIT.
const { chromium } = require('playwright-core');
const fs = require('fs');
const zlib = require('zlib');
const UA = 'TheInternetFoundation-Research/1.0 (Grok Bot for Richard Collins; https://richardcollins.org/)';
const MOBILE_UA = UA + ' Mobile';
const sleep = ms => new Promise(r => setTimeout(r, ms));
function readSample(f) {
  const lines = fs.readFileSync(f, 'utf8').split('\n').filter(l => l && !l.startsWith('#'));
  const h = lines[0].split('\t');
  return lines.slice(1).map(l => { const c = l.split('\t'); const o = {}; h.forEach((k, i) => o[k] = c[i]); return o; });
}
const clean = s => String(s == null ? '' : s).replace(/[\t\r\n]/g, ' ');
(async () => {
  const [sampleFile, mode, outPrefix, s0, s1] = process.argv.slice(2);
  const rows = readSample(sampleFile).filter(r => (!s0 || +r.sample_rank >= +s0) && (!s1 || +r.sample_rank <= +s1));
  const host = mode === 'en' ? 'en.wikipedia.org' : (mode === 'mobile' ? 'bn.m.wikipedia.org' : 'bn.wikipedia.org');
  const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', headless: true });
  const pagesOut = fs.createWriteStream(outPrefix + '.pages.tsv');
  const reqOut = fs.createWriteStream(outPrefix + '.requests.tsv');
  pagesOut.write(['sample_rank','page_id','title','mode','url','final_url','http_status','nav_error','load_wall_ms','dom_content_loaded_ms','load_event_ms','response_start_ms','requests','failed_requests','transfer_bytes','resource_bytes','hosts','third_party_hosts','third_party_host_list','console_errors','console_warnings','console_messages','doc_encoded_bytes','doc_decoded_bytes','html_file','delivered_html_file','delivered_html_bytes','started_ct'].join('\t') + '\n');
  reqOut.write(['sample_rank','page_id','mode','seq','host','resource_type','mime','status','protocol','from_cache','encoded_bytes','decoded_bytes','start_ms','end_ms','failed','error','url'].join('\t') + '\n');
  let done = 0;
  for (const r of rows) {
    const title = mode === 'en' ? r.en_title : r.title;
    if (!title) continue;
    const url = 'https://' + host + '/wiki/' + encodeURIComponent(title.replace(/ /g, '_'));
    const ctxOpts = mode === 'mobile'
      ? { userAgent: MOBILE_UA, viewport: { width: 412, height: 915 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 }
      : { userAgent: UA, viewport: { width: 1366, height: 900 } };
    const ctx = await browser.newContext(ctxOpts);
    const page = await ctx.newPage();
    const cdp = await ctx.newCDPSession(page);
    await cdp.send('Network.enable');
    await cdp.send('Network.setCacheDisabled', { cacheDisabled: true });
    const reqs = new Map();
    let order = 0;
    cdp.on('Network.requestWillBeSent', e => {
      if (!reqs.has(e.requestId)) reqs.set(e.requestId, { seq: ++order, url: e.request.url, type: e.type, t0: e.timestamp, wall: e.wallTime });
      else { const q = reqs.get(e.requestId); q.redirects = (q.redirects || 0) + 1; }
    });
    cdp.on('Network.responseReceived', e => {
      const q = reqs.get(e.requestId); if (!q) return;
      q.status = e.response.status; q.mime = e.response.mimeType; q.protocol = e.response.protocol;
      q.fromCache = e.response.fromDiskCache || e.response.fromMemoryCache || false;
      if (e.type) q.type = e.type;
      q.respUrl = e.response.url;
    });
    cdp.on('Network.loadingFinished', e => {
      const q = reqs.get(e.requestId); if (!q) return;
      q.encoded = e.encodedDataLength; q.t1 = e.timestamp;
    });
    cdp.on('Network.loadingFailed', e => {
      const q = reqs.get(e.requestId); if (!q) return;
      q.failed = true; q.error = e.errorText + (e.blockedReason ? ' blocked:' + e.blockedReason : ''); q.t1 = e.timestamp;
    });
    const cons = [];
    page.on('console', m => cons.push(m.type() + ': ' + m.text()));
    page.on('pageerror', e => cons.push('pageerror: ' + e.message));
    const started = new Date();
    const t0 = Date.now();
    let status = '', navErr = '', finalUrl = '';
    try {
      const resp = await page.goto(url, { waitUntil: 'load', timeout: 60000 });
      status = resp ? resp.status() : '';
      await page.waitForLoadState('networkidle', { timeout: 15000 }).catch(() => {});
      finalUrl = page.url();
    } catch (e) { navErr = e.message.split('\n')[0]; }
    const wall = Date.now() - t0;
    let perf = {}, html = '';
    try {
      perf = await page.evaluate(() => { const n = performance.getEntriesByType('navigation')[0] || {}; return { dcl: n.domContentLoadedEventEnd, load: n.loadEventEnd, rs: n.responseStart, enc: n.encodedBodySize, dec: n.decodedBodySize }; });
      html = await page.content();
    } catch (e) { navErr = navErr || ('eval: ' + e.message.split('\n')[0]); }
    const list = [...reqs.values()].sort((a, b) => a.seq - b.seq);
    const hosts = new Set(), third = new Set();
    let transfer = 0, resource = 0, failed = 0;
    const navStart = list.length ? list[0].t0 : 0;
    for (const q of list) {
      let h = ''; try { h = new URL(q.url).host; } catch (e) { h = q.url.split(':')[0]; }
      q.host = h;
      if (/^https?:/.test(q.url)) {
        hosts.add(h);
        if (!/(^|\.)(wikipedia\.org|wikimedia\.org|wikidata\.org|wikimediafoundation\.org)$/.test(h)) third.add(h);
      }
      transfer += q.encoded || 0;
      if (q.failed) failed++;
      let dec = '';
      if (!q.failed && q.status) {
        try { const b = await cdp.send('Network.getResponseBody', { requestId: [...reqs.entries()].find(x => x[1] === q)[0] }); dec = b.base64Encoded ? Buffer.from(b.body, 'base64').length : Buffer.byteLength(b.body); } catch (e) { dec = ''; }
      }
      q.decoded = dec; resource += dec || 0;
      reqOut.write([r.sample_rank, r.page_id, mode, q.seq, h, q.type || '', q.mime || '', q.status || '', q.protocol || '', q.fromCache ? 1 : 0, q.encoded == null ? '' : q.encoded, dec, ((q.t0 - navStart) * 1000).toFixed(1), q.t1 ? ((q.t1 - navStart) * 1000).toFixed(1) : '', q.failed ? 1 : 0, clean(q.error), clean(q.url)].join('\t') + '\n');
    }
    // delivered HTML = the document response body as sent by the server (before scripts run)
    let delivered = '';
    const docEntry = [...reqs.entries()].find(([id, q]) => q.type === 'Document' && q.seq === 1) || [...reqs.entries()].find(([id, q]) => q.type === 'Document');
    if (docEntry) { try { const b = await cdp.send('Network.getResponseBody', { requestId: docEntry[0] }); delivered = b.base64Encoded ? Buffer.from(b.body, 'base64').toString('utf8') : b.body; } catch (e) { delivered = ''; } }
    const safeRank = String(r.sample_rank).padStart(4, '0');
    const htmlFile = 'raw/html/' + mode + '_' + safeRank + '.html.gz';
    if (html) fs.writeFileSync(htmlFile, zlib.gzipSync(html));
    const rawFile = 'raw/html/' + mode + '_' + safeRank + '.delivered.html.gz';
    if (delivered) fs.writeFileSync(rawFile, zlib.gzipSync(delivered));
    const cerr = cons.filter(c => /^(error|pageerror)/.test(c)).length;
    const cwarn = cons.filter(c => /^warning/.test(c)).length;
    pagesOut.write([r.sample_rank, r.page_id, clean(title), mode, url, finalUrl, status, clean(navErr), wall, perf.dcl == null ? '' : perf.dcl.toFixed(1), perf.load == null ? '' : perf.load.toFixed(1), perf.rs == null ? '' : perf.rs.toFixed(1), list.length, failed, transfer, resource, hosts.size, third.size, [...third].join(' '), cerr, cwarn, clean(cons.join(' || ')).slice(0, 1500), perf.enc == null ? '' : perf.enc, perf.dec == null ? '' : perf.dec, html ? htmlFile : '', delivered ? rawFile : '', delivered ? Buffer.byteLength(delivered) : '', started.toLocaleString('sv-SE', { timeZone: 'America/Chicago' })].join('\t') + '\n');
    await ctx.close();
    done++;
    if (done % 25 === 0) console.log(new Date().toISOString(), mode, 'done', done, '/', rows.length);
    await sleep(1000);
  }
  pagesOut.end(); reqOut.end();
  await browser.close();
  console.log('finished', mode, done);
})();
