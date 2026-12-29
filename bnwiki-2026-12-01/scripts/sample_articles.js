// Deterministic random sample of wiki articles, identical to seeded_sample.py.
// Usage (Node.js):  node sample_articles.js ns0_pages.tsv 20261229 1000
// Usage (browser):  open sample_in_browser.html, choose the ns0_pages TSV file.
// Population: rows with is_redirect == 0, sorted by page_id ascending.
// PRNG: mulberry32. Sampling: partial Fisher-Yates; first N positions are the sample.

function mulberry32(seed) {
  let a = seed >>> 0;
  return function () {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t = (t + Math.imul(t ^ (t >>> 7), t | 61)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function loadPopulation(text) {
  const lines = text.split('\n');
  const header = lines[0].replace(/\r$/, '').split('\t');
  const ip = header.indexOf('page_id'), ir = header.indexOf('is_redirect');
  const rows = [];
  for (let k = 1; k < lines.length; k++) {
    const line = lines[k].replace(/\r$/, '');
    if (!line) continue;
    const f = line.split('\t');
    if (ir >= 0 && f[ir] !== '0') continue;
    rows.push(f);
  }
  rows.sort((x, y) => Number(x[ip]) - Number(y[ip]));
  return { header, rows };
}

function sampleOrder(n, k, seed) {
  const rnd = mulberry32(seed);
  const idx = Array.from({ length: n }, (_, i) => i);
  for (let i = 0; i < Math.min(k, n); i++) {
    const j = i + Math.floor(rnd() * (n - i));
    const tmp = idx[i]; idx[i] = idx[j]; idx[j] = tmp;
  }
  return idx.slice(0, k);
}

function sampleTSV(text, seed, size) {
  const { header, rows } = loadPopulation(text);
  const order = sampleOrder(rows.length, size, seed);
  const out = ['sample_rank\tpopulation_index\t' + header.join('\t')];
  order.forEach((i, r) => out.push((r + 1) + '\t' + i + '\t' + rows[i].join('\t')));
  return { population: rows.length, tsv: out.join('\n') + '\n' };
}

if (typeof require !== 'undefined' && typeof module !== 'undefined' && require.main === module) {
  const fs = require('fs');
  const [file, seed, size] = process.argv.slice(2);
  const res = sampleTSV(fs.readFileSync(file, 'utf8'), Number(seed || 20261229), Number(size || 1000));
  process.stderr.write('population=' + res.population + '\n');
  process.stdout.write(res.tsv);
}
