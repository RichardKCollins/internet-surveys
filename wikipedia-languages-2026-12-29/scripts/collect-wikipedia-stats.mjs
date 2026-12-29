#!/usr/bin/env node
// collect-wikipedia-stats.mjs
// Collects live statistics for every Wikipedia language edition and the sizes of its
// latest dump files. Uses only standard HTTPS requests (fetch), so it runs in Node 18+
// and, for the statistics part, in a browser console (the dumps server may not allow
// browser cross-origin HEAD requests; Node has no such limit).
// Prepared by Grok Bot for Richard Collins, The Internet Foundation, December 29, 2026.
// License: MIT.
//
// Usage: node collect-wikipedia-stats.mjs [output-directory]
// Politeness: about 1.5 requests per second, maxlag=5 on API calls, retries on 429/503/maxlag,
// and a User-Agent that identifies the research.

import fs from "node:fs";
import path from "node:path";

const UA = "TheInternetFoundation-Research/1.0 (Grok Bot for Richard Collins; https://richardcollins.org/) node/" + process.version;
const OUT = process.argv[2] || "raw";
const DELAY_MS = 650; // ~1.5 requests per second
fs.mkdirSync(OUT, { recursive: true });

const counters = { requests: 0, bytes: 0, retries: 0, errors: 0 };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let lastAt = 0;

async function polite(url, method = "GET") {
  for (let attempt = 0; attempt < 6; attempt++) {
    const wait = lastAt + DELAY_MS - Date.now();
    if (wait > 0) await sleep(wait);
    lastAt = Date.now();
    counters.requests++;
    try {
      const res = await fetch(url, { method, headers: { "User-Agent": UA, "Api-User-Agent": UA }, redirect: "follow" });
      if (method === "HEAD") {
        return { status: res.status, headers: Object.fromEntries(res.headers.entries()) };
      }
      const buf = Buffer.from(await res.arrayBuffer());
      counters.bytes += buf.length;
      const text = buf.toString("utf8");
      if (res.status === 429 || res.status === 503) {
        counters.retries++;
        const ra = Number(res.headers.get("retry-after")) || 5 * (attempt + 1);
        await sleep(ra * 1000);
        continue;
      }
      if (res.ok) {
        try {
          const j = JSON.parse(text);
          if (j && j.error && j.error.code === "maxlag") {
            counters.retries++;
            await sleep(5000 * (attempt + 1));
            continue;
          }
          return { status: res.status, json: j };
        } catch (e) {
          return { status: res.status, text };
        }
      }
      return { status: res.status, text };
    } catch (e) {
      counters.retries++;
      await sleep(3000 * (attempt + 1));
    }
  }
  counters.errors++;
  return { status: 0 };
}

const t0 = Date.now();
const startedUtc = new Date().toISOString();

// Step 1a: list all language editions from the site matrix on Meta-Wiki.
const smUrl = "https://meta.wikimedia.org/w/api.php?action=sitematrix&format=json&smtype=language&maxlag=5";
const sm = await polite(smUrl);
fs.writeFileSync(path.join(OUT, "sitematrix.json"), JSON.stringify(sm.json));
const matrix = sm.json.sitematrix;
const wikis = [];
for (const [k, v] of Object.entries(matrix)) {
  if (k === "count" || !v.site) continue;
  for (const s of v.site) {
    if (s.code !== "wiki") continue;
    wikis.push({
      code: v.code,
      dbname: s.dbname,
      url: s.url,
      name_local: v.name,
      name_english: v.localname,
      closed: s.closed !== undefined && s.closed !== false ? "yes" : "no",
      private: s.private !== undefined && s.private !== false ? "yes" : "no",
      dir: v.dir || "",
    });
  }
}
console.log("Wikipedias listed:", wikis.length);

// Step 1b: live statistics for each edition.
for (const w of wikis) {
  const u = w.url + "/w/api.php?action=query&meta=siteinfo&siprop=statistics&format=json&maxlag=5";
  const r = await polite(u);
  const st = r.json && r.json.query && r.json.query.statistics;
  w.stats_status = r.status;
  w.stats_url = u;
  if (st) Object.assign(w, { pages: st.pages, articles: st.articles, edits: st.edits, images: st.images, users: st.users, activeusers: st.activeusers, admins: st.admins, jobs: st.jobs });
  process.stdout.write(".");
}
console.log();

// Step 2: dump sizes by HTTP HEAD (no download).
async function headSize(url) {
  const r = await polite(url, "HEAD");
  if (!r || r.status !== 200) return { status: r ? r.status : 0 };
  return { status: 200, bytes: Number(r.headers["content-length"]), last_modified: r.headers["last-modified"] || "" };
}
for (const w of wikis) {
  const base = "https://dumps.wikimedia.org/" + w.dbname + "/latest/";
  const a = await headSize(base + w.dbname + "-latest-pages-articles.xml.bz2");
  w.articles_dump_url = base + w.dbname + "-latest-pages-articles.xml.bz2";
  w.articles_dump_status = a.status;
  w.articles_dump_bytes = a.bytes ?? "";
  w.articles_dump_last_modified = a.last_modified ?? "";
  const t = await headSize(base + w.dbname + "-latest-all-titles-in-ns0.gz");
  w.titles_ns0_url = base + w.dbname + "-latest-all-titles-in-ns0.gz";
  w.titles_ns0_status = t.status;
  w.titles_ns0_bytes = t.bytes ?? "";
  w.titles_ns0_last_modified = t.last_modified ?? "";
  process.stdout.write(".");
}
console.log();

const cols = ["code","dbname","url","name_local","name_english","closed","private","dir","pages","articles","edits","images","users","activeusers","admins","jobs","stats_status","articles_dump_bytes","articles_dump_last_modified","articles_dump_status","titles_ns0_bytes","titles_ns0_last_modified","titles_ns0_status","stats_url","articles_dump_url","titles_ns0_url"];
const clean = (x) => (x === undefined || x === null ? "" : String(x).replace(/[\t\r\n]/g, " "));
const lines = [cols.join("\t")];
for (const w of wikis) lines.push(cols.map((c) => clean(w[c])).join("\t"));
fs.writeFileSync(path.join(OUT, "wikipedia-stats-raw.tsv"), lines.join("\n") + "\n");

const summary = { started_utc: startedUtc, finished_utc: new Date().toISOString(), wall_seconds: Math.round((Date.now() - t0) / 1000), wikis: wikis.length, ...counters };
fs.writeFileSync(path.join(OUT, "collect-run-summary.json"), JSON.stringify(summary, null, 2));
console.log(JSON.stringify(summary));
