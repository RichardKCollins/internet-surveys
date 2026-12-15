"""Crawl a URL list with headless Chromium and save raw evidence for each page.

Usage:
    python -m isurvey.crawl --list lists/example.txt --config config.toml [--limit N] [--resume DIR]

Each URL gets a fresh browser context (no cookies, no storage, no consent
clicks). Raw evidence goes to data/<survey-id>/raw/<nnnn>-<host>/ so the
analysis step can be re-run any time without crawling again.
"""
import argparse
import asyncio
import datetime as dt
import gzip
import json
import logging
import os
import platform
import re
import shutil
import socket
import sys
import time
import traceback
from pathlib import Path
from urllib.parse import urlsplit

from playwright.async_api import async_playwright, Error as PWError, TimeoutError as PWTimeout

from . import PROJECT_URL, __version__
from . import sitefetch
from .config import apply_redaction, load_config

AGENT_TOKEN = "InternetSurveys"

INIT_JS = r"""
(() => {
  const s = {lcp: null, lcp_element: null, cls: 0, long_tasks: 0, long_task_ms: 0};
  Object.defineProperty(window, '__isurvey', {value: s, enumerable: false});
  try { new PerformanceObserver(l => { for (const e of l.getEntries()) { s.lcp = e.startTime; s.lcp_element = e.element ? e.element.tagName : null; } }).observe({type: 'largest-contentful-paint', buffered: true}); } catch (e) {}
  try { new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) s.cls += e.value; }).observe({type: 'layout-shift', buffered: true}); } catch (e) {}
  try { new PerformanceObserver(l => { for (const e of l.getEntries()) { s.long_tasks++; s.long_task_ms += e.duration; } }).observe({type: 'longtask', buffered: true}); } catch (e) {}
})();
"""

PAGE_JS = r"""
() => {
  const q = s => Array.from(document.querySelectorAll(s));
  const meta = n => { const m = document.querySelector('meta[name="' + n + '" i], meta[property="' + n + '" i]'); return m ? (m.getAttribute('content') || '') : null; };
  const nav = performance.getEntriesByType('navigation')[0] || {};
  const paint = {}; for (const p of performance.getEntriesByType('paint')) paint[p.name] = p.startTime;
  const all = q('*');
  const links = q('a[href]');
  const pick = re => links.filter(a => re.test((a.textContent || '') + ' ' + (a.getAttribute('href') || ''))).slice(0, 5)
      .map(a => ({text: (a.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 80), href: a.href}));
  const vis = el => { const r = el.getBoundingClientRect(); const cs = getComputedStyle(el); return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none'; };
  let maxDepth = 0;
  const depth = (el, d) => { if (d > maxDepth) maxDepth = d; if (d < 200) for (const c of el.children) depth(c, d + 1); };
  if (document.documentElement) depth(document.documentElement, 1);
  const text = document.body ? (document.body.innerText || '') : '';
  const sameOrigin = links.filter(a => { try { return new URL(a.href).hostname === location.hostname; } catch (e) { return false; } }).length;
  let ls = null, ss = null;
  try { ls = localStorage.length; } catch (e) {}
  try { ss = sessionStorage.length; } catch (e) {}
  return {
    url: location.href,
    title: document.title,
    lang: document.documentElement ? document.documentElement.getAttribute('lang') : null,
    dir: document.documentElement ? document.documentElement.getAttribute('dir') : null,
    charset: document.characterSet,
    doctype: document.doctype ? document.doctype.name : null,
    meta: {description: meta('description'), robots: meta('robots'), viewport: meta('viewport'), generator: meta('generator'),
           author: meta('author'), keywords: meta('keywords') ? meta('keywords').slice(0, 300) : null,
           published: meta('article:published_time'), modified: meta('article:modified_time')},
    canonical: (document.querySelector('link[rel="canonical"]') || {}).href || null,
    hreflang_count: q('link[rel="alternate"][hreflang]').length,
    opengraph_count: q('meta[property^="og:"]').length,
    twitter_card_count: q('meta[name^="twitter:"]').length,
    jsonld: q('script[type="application/ld+json"]').slice(0, 20).map(s => (s.textContent || '').slice(0, 20000)),
    microdata_items: q('[itemscope]').length,
    rdfa_nodes: q('[typeof], [vocab]').length,
    feeds: q('link[rel~="alternate"][type*="rss"], link[rel~="alternate"][type*="atom"]').map(l => l.href).slice(0, 20),
    manifest: (document.querySelector('link[rel="manifest"]') || {}).href || null,
    counts: {
      elements: all.length, max_depth: maxDepth,
      scripts: q('script').length, scripts_external: q('script[src]').length,
      scripts_module: q('script[type="module"]').length,
      iframes: q('iframe').length, images: q('img').length, images_lazy: q('img[loading="lazy"]').length,
      images_no_alt: q('img:not([alt])').length, picture: q('picture').length, svg: q('svg').length,
      video: q('video').length, audio: q('audio').length, canvas: q('canvas').length,
      links: links.length, links_same_host: sameOrigin, forms: q('form').length, inputs: q('input').length,
      buttons: q('button').length, stylesheets: q('link[rel="stylesheet"]').length, style_blocks: q('style').length,
      headings: q('h1,h2,h3,h4,h5,h6').length, h1: q('h1').length, tables: q('table').length,
      shadow_hosts: all.filter(e => e.shadowRoot).length, custom_elements: all.filter(e => e.tagName.includes('-')).length,
      noscript: q('noscript').length,
    },
    password_inputs: q('input[type="password"]').length,
    password_inputs_visible: q('input[type="password"]').filter(vis).length,
    email_inputs_visible: q('input[type="email"], input[autocomplete="username"], input[name*="email" i]').filter(vis).length,
    text_chars: text.length,
    text_words: text.split(/\s+/).filter(Boolean).length,
    html_chars: document.documentElement ? document.documentElement.outerHTML.length : 0,
    legal_links: {
      privacy: pick(/privacy|datenschutz|confidentialit|privacidad|privacit/i),
      terms: pick(/terms|conditions|\blegal\b|nutzungsbedingungen|impressum|imprint|condiciones/i),
      license: pick(/licen[cs]e|creative ?commons|\bcc[- ]by\b/i),
      cookies: pick(/cookie/i),
      contact: pick(/contact|kontakt|contacto/i),
      about: pick(/\babout\b|über uns|acerca/i),
      accessibility: pick(/accessibility|barrierefrei/i),
      api: pick(/\bapi\b|developers?\b/i),
    },
    nav_timing: {
      start_time: nav.startTime, redirect_start: nav.redirectStart, redirect_end: nav.redirectEnd,
      fetch_start: nav.fetchStart, request_start: nav.requestStart,
      ttfb: nav.responseStart, response_end: nav.responseEnd,
      dom_interactive: nav.domInteractive, dom_content_loaded: nav.domContentLoadedEventEnd, load: nav.loadEventEnd,
      transfer_size: nav.transferSize, encoded_body: nav.encodedBodySize, decoded_body: nav.decodedBodySize,
      protocol: nav.nextHopProtocol, redirect_count: nav.redirectCount,
      dns_ms: nav.domainLookupEnd - nav.domainLookupStart, connect_ms: nav.connectEnd - nav.connectStart,
      tls_ms: nav.secureConnectionStart > 0 ? nav.connectEnd - nav.secureConnectionStart : null,
    },
    paint: paint,
    vitals: window.__isurvey || null,
    resource_count_perf_api: performance.getEntriesByType('resource').length,
    local_storage_keys: ls, session_storage_keys: ss,
    service_worker_controlled: !!(navigator.serviceWorker && navigator.serviceWorker.controller),
    window_globals: Object.keys(window).slice(0, 5000),
    branding: (() => {
      const re = /cloudflare|akamai|datadome|perimeterx|human security|imperva|incapsula|aws waf|kasada|hcaptcha|recaptcha/i;
      const out = [];
      for (const el of all) {
        if (out.length >= 30) break;
        const own = Array.from(el.childNodes).filter(n => n.nodeType === 3).map(n => n.textContent).join(' ');
        const href = el.tagName === 'A' ? (el.getAttribute('href') || '') : '';
        const alt = el.getAttribute('alt') || el.getAttribute('aria-label') || '';
        const hit = (own.match(re) || href.match(re) || alt.match(re));
        if (!hit) continue;
        const r = el.getBoundingClientRect(); const cs = getComputedStyle(el);
        if (r.width <= 0 || r.height <= 0 || cs.visibility === 'hidden' || cs.display === 'none') continue;
        out.push({vendor: hit[0].toLowerCase(), tag: el.tagName, text: (own || alt || href).trim().replace(/\s+/g, ' ').slice(0, 120),
                  x: Math.round(r.left), y: Math.round(r.top + window.scrollY), w: Math.round(r.width), h: Math.round(r.height)});
      }
      return out;
    })(),
    viewport: {w: window.innerWidth, h: window.innerHeight},
  };
}
"""

CHALLENGE_JS = r"""
() => {
  const h = document.documentElement ? document.documentElement.outerHTML.slice(0, 400000).toLowerCase() : '';
  const t = (document.title || '').toLowerCase();
  const marks = [];
  if (/just a moment|attention required|un instant|einen moment/.test(t) || /_cf_chl_opt|cf-chl-|challenge-platform\/h\//.test(h)) marks.push('cloudflare');
  if (/captcha-delivery\.com/.test(h)) marks.push('datadome');
  if (/px-captcha|press (&amp;|&) hold/.test(h)) marks.push('perimeterx');
  if (/access denied/.test(t) && /reference\s*#/.test(h)) marks.push('akamai');
  if (/_incapsula_resource|incapsula incident/.test(h)) marks.push('imperva');
  if (/awswaf|gokuprops/.test(h)) marks.push('aws-waf');
  if (/verify you are human|are you a robot|checking your browser|checking if the site connection is secure/.test(h)) marks.push('generic');
  return marks;
}
"""

log = logging.getLogger("isurvey")


def git_commit():
    """Commit of this tool's checkout, if it is a git checkout (recorded in survey.json)."""
    import subprocess
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"], cwd=Path(__file__).resolve().parent.parent,
                             capture_output=True, text=True, timeout=10)
        dirty = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=Path(__file__).resolve().parent.parent,
                               capture_output=True, text=True, timeout=10).stdout.strip()
        return (out.stdout.strip() + ("+dirty" if dirty else "")) or None
    except (OSError, subprocess.SubprocessError):
        return None


def read_url_list(path):
    urls = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "://" not in line:
            line = f"https://{line}/"
        urls.append(line)
    return urls


def safe_name(url):
    host = urlsplit(url).hostname or "unknown"
    return re.sub(r"[^a-z0-9.-]", "_", host.lower())[:80]


def coverage_summary(entries):
    """Used vs total JS characters from CDP precise block coverage (main frame only)."""
    total = used = scripts = 0
    for s in entries:
        ranges = [r for f in s.get("functions", []) for r in f.get("ranges", [])]
        if not ranges:
            continue
        length = max(r["endOffset"] for r in ranges)
        if length <= 0:
            continue
        arr = bytearray(length)
        for r in sorted(ranges, key=lambda r: (r["startOffset"], -r["endOffset"])):
            a, b = r["startOffset"], r["endOffset"]
            arr[a:b] = (b"\x01" if r["count"] > 0 else b"\x00") * (b - a)
        scripts += 1
        total += length
        used += arr.count(1)
    return {"scripts": scripts, "total_chars": total, "used_chars": used,
            "unused_pct": round(100 * (total - used) / total, 1) if total else None}


def gz_write(path, data):
    if isinstance(data, str):
        data = data.encode("utf-8", "replace")
    with gzip.open(path, "wb", compresslevel=6) as f:
        f.write(data)


class Crawler:
    def __init__(self, cfg, out_dir, browser, base_ua, baseline_globals, errlog):
        self.cfg = cfg
        self.c = cfg["crawl"]
        self.out = out_dir
        self.browser = browser
        suffix = self.c.get("user_agent_suffix") or f"{AGENT_TOKEN}/{__version__} (+{PROJECT_URL})"
        self.ua = f"{base_ua} {suffix}".strip()
        self.http_ua = suffix
        self.baseline = baseline_globals
        self.errlog = errlog
        self.session = sitefetch.make_session(self.http_ua)

    def err(self, n, url, msg):
        line = f"{dt.datetime.now().astimezone().isoformat(timespec='seconds')}\t{n}\t{url}\t{msg}"
        self.errlog.write(line + "\n")
        self.errlog.flush()
        log.warning("%s %s: %s", n, url, msg)

    async def site_fetches(self, url):
        origin = sitefetch.origin_of(url)
        loop = asyncio.get_running_loop()
        robots_rec, robots_text = await loop.run_in_executor(None, sitefetch.fetch_robots, self.session, origin)
        allowed, why = sitefetch.robots_allows(robots_rec, robots_text, url, AGENT_TOKEN,
                                               self.c.get("robots_unreachable", "allow"))
        return origin, robots_rec, allowed, why

    async def more_site_fetches(self, origin, robots_rec):
        loop = asyncio.get_running_loop()
        sm, sec, ads = await asyncio.gather(
            loop.run_in_executor(None, sitefetch.fetch_sitemap, self.session, origin, robots_rec.get("sitemaps", [])),
            loop.run_in_executor(None, sitefetch.fetch_security_txt, self.session, origin),
            loop.run_in_executor(None, sitefetch.fetch_ads_txt, self.session, origin),
        )
        return {"sitemap": sm, "security_txt": sec, "ads_txt": ads}

    async def visit(self, n, url, site_dir):
        """One attempt: fresh context, load, collect. Returns the meta dict."""
        c = self.c
        har_path = site_dir / "har.json"
        ctx = await self.browser.new_context(
            user_agent=self.ua,
            viewport={"width": c["viewport_width"], "height": c["viewport_height"]},
            locale="en-US",
            record_har_path=str(har_path),
            record_har_content="omit",
            ignore_https_errors=False,
        )
        await ctx.add_init_script(INIT_JS)
        page = await ctx.new_page()
        meta = {"n": n, "input_url": url, "started": dt.datetime.now().astimezone().isoformat(timespec="seconds")}
        timings = {}
        cdp = None
        console_errors = []
        page.on("console", lambda m: console_errors.append(m.text[:300]) if m.type == "error" and len(console_errors) < 50 else None)
        page.on("pageerror", lambda e: console_errors.append(("pageerror: " + str(e))[:300]) if len(console_errors) < 50 else None)
        try:
            if c.get("js_coverage", True):
                try:
                    cdp = await ctx.new_cdp_session(page)
                    await cdp.send("Profiler.enable")
                    await cdp.send("Profiler.startPreciseCoverage", {"callCount": False, "detailed": True})
                except PWError as e:
                    cdp = None
                    meta["coverage_error"] = str(e)[:200]
            t0 = time.monotonic()
            resp = None
            try:
                resp = await page.goto(url, wait_until="domcontentloaded", timeout=c["nav_timeout_s"] * 1000)
            except PWTimeout:
                meta["nav_timeout"] = True
            timings["domcontentloaded_wall_s"] = round(time.monotonic() - t0, 3)
            for state, key in (("load", "load_timeout_s"), ("networkidle", "idle_timeout_s")):
                try:
                    await page.wait_for_load_state(state, timeout=c[key] * 1000)
                    timings[f"{state}_wall_s"] = round(time.monotonic() - t0, 3)
                except PWTimeout:
                    meta[f"{state}_timeout"] = True
            await page.wait_for_timeout(int(c["settle_s"] * 1000))
            # Challenge watch: if an interstitial is showing, keep polling (no clicks) to see
            # whether it clears by itself, and how long it holds the visitor.
            try:
                marks = await page.evaluate(CHALLENGE_JS)
            except PWError:
                marks = []
            if marks:
                watch = {"first_seen_s": round(time.monotonic() - t0, 3), "markers": marks, "cleared_s": None, "polls": 0}
                try:
                    gz_write(site_dir / "challenge.html.gz", await page.content())
                    await page.screenshot(path=str(site_dir / "challenge.png"), timeout=15000)
                except PWError:
                    pass
                limit = time.monotonic() + float(c.get("challenge_wait_s", 20))
                while time.monotonic() < limit:
                    await page.wait_for_timeout(1000)
                    watch["polls"] += 1
                    try:
                        still = await page.evaluate(CHALLENGE_JS)
                    except PWError:
                        still = marks  # navigation in progress
                    if not still:
                        watch["cleared_s"] = round(time.monotonic() - t0, 3)
                        try:
                            await page.wait_for_load_state("load", timeout=c["load_timeout_s"] * 1000)
                        except PWTimeout:
                            pass
                        await page.wait_for_timeout(int(c["settle_s"] * 1000))
                        break
                meta["challenge_watch"] = watch
            timings["total_wall_s"] = round(time.monotonic() - t0, 3)
            meta["wall_timings"] = timings

            if resp is not None:
                # Every hop of the main-document redirect chain, with status and timing.
                hops = []
                rq = resp.request
                while rq is not None:
                    hop = {"url": rq.url, "method": rq.method, "status": None, "location": None, "timing": None}
                    try:
                        rr = await rq.response()
                        if rr is not None:
                            hop["status"] = rr.status
                            hop["location"] = (await rr.all_headers()).get("location")
                        hop["timing"] = rq.timing
                    except PWError as e:
                        hop["error"] = str(e)[:200]
                    hops.append(hop)
                    rq = rq.redirected_from
                hops.reverse()
                meta["redirect_hops"] = hops
                meta["redirect_chain"] = [h["url"] for h in hops[:-1]]
                meta["status"] = resp.status
                meta["status_text"] = resp.status_text
                meta["main_headers"] = await resp.all_headers()
                try:
                    meta["server_addr"] = await resp.server_addr()
                except PWError:
                    meta["server_addr"] = None
                try:
                    meta["tls"] = await resp.security_details()
                except PWError:
                    meta["tls"] = None
            meta["final_url"] = page.url
            try:
                stats = await page.evaluate(PAGE_JS)
                stats["window_globals"] = [g for g in stats.get("window_globals", []) if g not in self.baseline and not g.isdigit()][:1500]
                meta["page"] = stats
            except PWError as e:
                meta["page_error"] = str(e)[:300]
            meta["frames"] = [f.url[:300] for f in page.frames][:100]
            cookies = await ctx.cookies()
            meta["cookies"] = [{k: ck.get(k) for k in ("name", "domain", "path", "expires", "httpOnly", "secure", "sameSite")}
                               for ck in cookies]
            if cdp is not None:
                try:
                    cov = await cdp.send("Profiler.takePreciseCoverage")
                    meta["js_coverage"] = coverage_summary(cov.get("result", []))
                except PWError as e:
                    meta["coverage_error"] = str(e)[:200]
            if c.get("save_screenshot", True):
                try:
                    await page.screenshot(path=str(site_dir / "screenshot.png"), timeout=15000)
                except PWError as e:
                    meta["screenshot_error"] = str(e)[:200]
            if c.get("save_html", True):
                try:
                    gz_write(site_dir / "page.html.gz", await page.content())
                except PWError as e:
                    meta["html_error"] = str(e)[:200]
            if c.get("save_text", True):
                try:
                    gz_write(site_dir / "text.txt.gz", await page.evaluate("() => document.body ? document.body.innerText : ''"))
                except PWError as e:
                    meta["text_error"] = str(e)[:200]
            meta["console_errors"] = console_errors
            meta["ok"] = resp is not None or "page" in meta
        finally:
            await ctx.close()  # writes the HAR
        if har_path.exists():
            with open(har_path, "rb") as src, gzip.open(str(har_path) + ".gz", "wb", compresslevel=6) as dst:
                shutil.copyfileobj(src, dst)
            har_path.unlink()
        meta["finished"] = dt.datetime.now().astimezone().isoformat(timespec="seconds")
        return meta

    async def run_one(self, n, url):
        site_dir = self.out / "raw" / f"{n:04d}-{safe_name(url)}"
        done = site_dir / "meta.json"
        if done.exists():
            log.info("%04d skip (already done) %s", n, url)
            return
        site_dir.mkdir(parents=True, exist_ok=True)
        site = {}
        try:
            site["dns_public"] = await asyncio.get_running_loop().run_in_executor(
                None, sitefetch.public_dns, self.session, (urlsplit(url).hostname or ""))
        except Exception as e:
            site["dns_public"] = {"error": str(e)[:200]}
        try:
            origin, robots_rec, allowed, why = await self.site_fetches(url)
            site["robots"] = robots_rec
            site["robots_decision"] = why
        except Exception as e:  # never let a site fetch stop the survey
            allowed, why, origin = True, f"robots check failed: {e}", sitefetch.origin_of(url)
            site["robots_decision"] = why
        if self.c.get("respect_robots", True) and not allowed:
            meta = {"n": n, "input_url": url, "ok": False, "skipped": "robots", "reason": why,
                    "checked": dt.datetime.now().astimezone().isoformat(timespec="seconds")}
            self.err(n, url, f"skipped: {why}")
        else:
            meta = None
            started = dt.datetime.now().astimezone().isoformat(timespec="seconds")
            attempts = 1 + int(self.c.get("retries", 1))
            for attempt in range(1, attempts + 1):
                try:
                    meta = await self.visit(n, url, site_dir)
                    meta["attempt"] = attempt
                    break
                except Exception as e:
                    msg = f"attempt {attempt}: {type(e).__name__}: {str(e).splitlines()[0][:300] if str(e) else ''}"
                    self.err(n, url, msg)
                    meta = {"n": n, "input_url": url, "ok": False, "error": msg, "attempt": attempt, "started": started,
                            "finished": dt.datetime.now().astimezone().isoformat(timespec="seconds")}
                    har = site_dir / "har.json"  # a failed attempt leaves its HAR uncompressed
                    if har.exists():
                        with open(har, "rb") as src, gzip.open(str(har) + ".gz", "wb", compresslevel=6) as dst:
                            shutil.copyfileobj(src, dst)
                        har.unlink()
                    if attempt < attempts:
                        await asyncio.sleep(5)
            try:
                site.update(await self.more_site_fetches(origin, site.get("robots", {})))
            except Exception as e:
                site["error"] = str(e)[:300]
        (site_dir / "site.json").write_text(json.dumps(site, indent=1, default=str), encoding="utf-8")
        meta["tool_version"], meta["tool_commit"] = __version__, git_commit()
        done.write_text(json.dumps(meta, indent=1, default=str), encoding="utf-8")
        log.info("%04d %s -> %s %s", n, url, meta.get("status", "-"), "ok" if meta.get("ok") else meta.get("error", meta.get("skipped", "fail")))


async def main_async(args):
    cfg = load_config(args.config)
    if args.runner:
        cfg["runner"]["name"] = args.runner
    if args.concurrency:
        cfg["crawl"]["concurrency"] = args.concurrency
    urls = read_url_list(args.list)
    if args.limit:
        urls = urls[: args.limit]
    # --start N: begin at list position N; raw folders keep the list position (e.g. 0006-...)
    first = max(1, args.start or 1)
    urls = urls[first - 1:]
    runner = re.sub(r"[^A-Za-z0-9_-]", "-", cfg["runner"]["name"])
    list_name = args.list_name or Path(args.list).stem
    if args.resume:
        out = Path(args.resume)
        survey = json.loads((out / "survey.json").read_text(encoding="utf-8"))
    else:
        sid = f"{dt.date.today().isoformat()}-{runner}-{list_name}"
        out = Path(args.data_dir) / sid
        if out.exists():
            raise SystemExit(f"{out} exists; use --resume {out} or remove it")
        survey = None
    (out / "raw").mkdir(parents=True, exist_ok=True)
    list_meta_path = Path(args.list).with_suffix(".json")
    list_meta = json.loads(list_meta_path.read_text(encoding="utf-8")) if list_meta_path.exists() else {}
    (out / "urls.txt").write_text("\n".join(urls) + "\n", encoding="utf-8")  # exactly the URLs used

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        handlers=[logging.StreamHandler(sys.stdout), logging.FileHandler(out / "crawl.log", encoding="utf-8")])
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        # Baseline of browser-defined globals, from an empty page in a secure
        # (https) context, served locally by route() so nothing goes on the network.
        probe_ctx = await browser.new_context()
        probe = await probe_ctx.new_page()
        await probe.route("https://baseline.invalid/", lambda route: route.fulfill(status=200, content_type="text/html", body="<!doctype html><title>b</title>"))
        await probe.goto("https://baseline.invalid/")
        base_ua = await probe.evaluate("navigator.userAgent")
        baseline = set(await probe.evaluate("Object.keys(window)"))
        await probe_ctx.close()
        with open(out / "errors.log", "a", encoding="utf-8") as errlog:
            cr = Crawler(cfg, out, browser, base_ua, baseline, errlog)
            if survey is None:
                survey = {
                    "survey_id": out.name,
                    "tool": "internet-surveys", "tool_version": __version__, "project_url": PROJECT_URL,
                    "git_commit": git_commit(),
                    "started": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
                    "runner": cfg["runner"],
                    "host": {"hostname": socket.gethostname(), "platform": platform.platform(),
                             "python": platform.python_version(), "cpus": os.cpu_count()},
                    "browser": {"name": "chromium (Playwright, headless)", "version": browser.version},
                    "user_agent": cr.ua, "http_user_agent": cr.http_ua,
                    "network_exit": await asyncio.get_running_loop().run_in_executor(None, sitefetch.exit_info, cr.session),
                    "plain_http": await asyncio.get_running_loop().run_in_executor(None, sitefetch.plain_http_check, cr.session),
                    "list": {"file": str(args.list), "name": list_name, "count": len(urls), "start": first, **list_meta},
                    "crawl_settings": cfg["crawl"],
                    "license": "Data: CC BY 4.0",
                }
            if args.resume:  # the list may have been extended with --limit; record the commit of each run
                survey["list"]["count"] = len(urls)
                survey["list"]["start"] = first
                survey.setdefault("resumed", []).append({"at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
                                                         "git_commit": git_commit(), "count": len(urls),
                                                         "plain_http": await asyncio.get_running_loop().run_in_executor(None, sitefetch.plain_http_check, cr.session)})
            apply_redaction(survey, cfg)
            (out / "survey.json").write_text(json.dumps(survey, indent=1), encoding="utf-8")
            sem = asyncio.Semaphore(int(cfg["crawl"]["concurrency"]))

            async def guarded(n, u):
                async with sem:
                    try:
                        await cr.run_one(n, u)
                    except Exception:
                        cr.err(n, u, "unexpected: " + traceback.format_exc().replace("\n", " | ")[:800])

            await asyncio.gather(*(guarded(i + 1, u) for i, u in enumerate(urls, start=first - 1)))
        await browser.close()
    survey["finished"] = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    (out / "survey.json").write_text(json.dumps(survey, indent=1), encoding="utf-8")
    print(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", required=True, help="text file, one URL or domain per line; # comments allowed")
    ap.add_argument("--list-name", help="short name used in the survey id (default: list file stem)")
    ap.add_argument("--config", help="TOML config (see config.example.toml)")
    ap.add_argument("--runner", help="runner name (overrides config)")
    ap.add_argument("--data-dir", default="data")
    ap.add_argument("--limit", type=int, help="only the first N URLs")
    ap.add_argument("--concurrency", type=int)
    ap.add_argument("--start", type=int, help="begin at this list position (1-based); with --limit N the run covers positions start..N")
    ap.add_argument("--resume", help="existing survey directory to continue")
    asyncio.run(main_async(ap.parse_args()))


if __name__ == "__main__":
    main()
