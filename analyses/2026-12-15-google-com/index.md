Internet Surveys · Analysis

# google.com: what a first-time visitor receives (re-run, Dec 15, 2026)

Richard Collins, The Internet Foundation, with GrokBot · Written December 15, 2026 · Text and data: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

Part of *Internet Surveys*, an open tool that records what a page sends to a first-time visitor: a fresh browser, no history, no clicks, no consent given or refused. These are observations from one visit, to be checked, not verdicts. Broader surveys are a hope, not a promise. Sections marked **Interpretation** go beyond the measurements.

## 1. The organization behind the page

**Who.** google.com is run by Google LLC, a subsidiary of Alphabet Inc. (Nasdaq: GOOGL, GOOG). The evidence is direct ([domain-evidence.json](domain-evidence.json), checked Dec 15, 2026):

- The domain was registered in 1997 through MarkMonitor and uses Google's own name servers (ns1–ns4.google.com).
- Its certificates come from Google Trust Services.
- Every address found is registered to Google LLC.

**Business model.** Google earns mainly from advertising on Search, YouTube and partner sites ("Google Network"). It also sells subscriptions, devices and Google Cloud ([Alphabet Form 10-K for 2025](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000018/goog-20251231.htm)). In Q4 2025, Google advertising brought in $82.3 billion of Alphabet's $113.8 billion revenue, about 72% ([Q4 and fiscal 2025 results, Feb 4, 2026](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000012/googexhibit991q42025.htm)).

**Financials.**

- **2025:** revenue $402.8 billion (up 15%), operating income $129.0 billion, net income $132.2 billion. There were 190,820 employees at year-end ([Q4 and fiscal 2025 results, Feb 4, 2026](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000012/googexhibit991q42025.htm); [Alphabet Form 10-K for 2025](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000018/goog-20251231.htm)).
- **Third quarter of 2026:** revenue $127.6 billion (up 25%), with Google Cloud up 103% to $30.7 billion ([Q3 2026 results, Oct 28, 2026](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000080/googexhibit991q32026.htm)).
- **Market capitalization:** about $3.21 trillion ([companiesmarketcap.com](https://companiesmarketcap.com/alphabet-google/marketcap/), a secondary source, December 2026, read Dec 15, 2026).

**Scale.** Google had 91.07% of worldwide search-engine referrals in November 2026 by StatCounter's count ([StatCounter data via rankings.watch](https://rankings.watch/r/search-engines), read Dec 15, 2026). That makes this home page the front door of most of the web's search.

**Impact, positive and contested.**

- **Positive:** free search, maps, mail and video for billions of people, and a referral system that much of the open web depends on for traffic.
- **US search case:** on Sep 2, 2025, a federal court barred Google from exclusive contracts for distributing Search, Chrome, Assistant and Gemini. It also ordered Google to share certain search index and user-interaction data with rivals ([US Department of Justice, Sep 2, 2025](https://www.justice.gov/opa/pr/department-justice-wins-significant-remedies-against-google)).
- **EU ad-tech fine:** on Sep 5, 2025 the European Commission fined Google €2.95 billion over its advertising technology practices ([Commission press release IP/25/1992](https://ec.europa.eu/commission/presscorner/api/files/document/print/en/ip_25_1992/IP_25_1992_EN.pdf)).

**Mission and inferred motivation.** The stated mission is "to organize the world's information and make it universally accessible and useful" ([Alphabet Form 10-K for 2025](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000018/goog-20251231.htm)). *Inference, not a stated fact:* a business paid by advertisers for attention and measurable results has strong reasons to keep its front page fast and minimal, and to measure every visit with its own tools rather than outside ones. That is what this page shows.

## 2. What this domain is and what a visitor gets

**What this domain is.** google.com is Google's main web domain. `https://google.com/` redirects (301) to `https://www.google.com/`, the search home page.

**This is a re-run.** The [first visit](first-visit.html) (an earlier engine, top-1 survey) is kept unchanged at [first-visit.html](first-visit.html) ([Markdown](first-visit.md)), with its figures and corrections. This page describes a third visit, at 1:43 PM CST, on the current engine. A second visit at 1:13 PM was replaced by this one. Compared field by field, the page was essentially the same:

- **Same structure:** 30 requests (the second visit had 31, one extra fetch), the same request types, the same 3 cookies, 11 beacons, 23 visible words and the same classifier results.
- **Bytes:** 898,792 transferred, against 892,562 on the first visit (+0.7%). Most of the growth was in fetch/XHR and beacon responses (6.1 KB to 11.7 KB, and 3.0 KB to 3.8 KB). JavaScript was the same to within 0.1%. Unused JavaScript was 62.9%, against 63.0%.
- **Timing:** differences are within normal run-to-run noise. First byte 346 ms against 294 ms, largest content 492 ms against 480 ms. Onload was faster (869 ms against 1,102 ms), and long tasks were shorter (144 ms against 347 ms).
- **Measured now, not on the first visit:** redirect time measured separately (131 ms) and first byte of the final document (214 ms); public DNS; HSTS preload status (not preloaded); and the vendor-branding and challenge fields (none).
- **Server addresses:** 198.18.128.48 against 198.18.128.7. These are this box's synthetic proxy addresses, not Google's.

![Screenshot of the Google home page as the survey browser saw it: logo, search box, two buttons, a few links, no cookie banner.](screenshot.png)

*What the survey browser saw at 1366×768 after the page settled. Copy of [raw/0001-google.com/screenshot.png](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/raw/0001-google.com/screenshot.png).*

## 3. Method and conditions

| Item | Value |
|---|---|
| Page | https://google.com/ (301) → https://www.google.com/ (200) |
| Why this site | Rank 1 on [Tranco list Q2ZV4](https://tranco-list.eu/list/Q2ZV4/1000000) |
| When | Dec 15, 2026 1:43:11 PM CST to Dec 15, 2026 1:43:15 PM CST |
| Browser | chromium (Playwright, headless) 160.0.8195.19; fresh profile; 1366×768; locale en-US; no clicks |
| User agent | `Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/160.0.8195.19 Safari/537.36 InternetSurveys/0.1.0 (+https://github.com/RichardKCollins/internet-surveys)` |
| Network | Datacenter-style network, likely behind a proxy with synthetic DNS (198.18.x.x addresses). Timings and challenge rates are NOT representative of home users. Exit address checked at the start of the run with https://ifconfig.co/json: United States (Texas), AS13335 CLOUDFLARENET. **Not representative of a home user.** |
| Sample | One visit, one page, one moment |
| Tool | internet-surveys 0.1.0, commit `d9b60af31882` |
| Survey data | [compare.html](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/compare.html) · [results.jsonl](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/results.jsonl) (record n=1) |

## 4. Weight and composition

| Request class | Requests | Transferred bytes |
|---|---|---|
| script | 8 | 812,653 |
| document | 2 | 66,320 |
| fetch/xhr | 7 | 11,651 |
| stylesheet | 2 | 4,400 |
| beacon | 11 | 3,768 |
| **Total** | 30 | 898,792 |

| Measure | Value |
|---|---|
| Transferred (compressed bodies, headers excluded) | 898,792 bytes |
| Decoded | 2,522,324 bytes |
| JavaScript transferred / decoded | 813,722 / 2,272,566 bytes (90.5% of transferred) |
| JavaScript parsed in main frame / never executed | 2,391,014 chars / 62.9% |
| Images transferred | 0 bytes |
| Failed requests | 0 |
| Protocols | http/2.0: 30 |
| DOM elements / scripts / iframes / images | 357 / 19 / 0 / 6 |
| Visible text | 147 characters, 23 words |
| Transferred bytes per visible word | 39,077.9 |

Thirty requests delivered a page whose visible text is 147 characters, 23 words: the links *About, Store, Gmail, Images, Sign in, Advertising, Business, How Search works, Privacy, Terms, Settings* and one promotional line. Almost all the weight is JavaScript: 813,722 bytes on the wire, 2.27 MB decoded.

The unused-code figure comes from Chromium's precise code coverage for the main frame, measured in characters. Code that runs later, after a click or a keystroke, counts as unused here. That is normal for a search box, so the figure measures what the first view needs, not waste in the absolute sense.

## 5. Timing

| Milestone (ms from navigation start) | ms |
|---|---|
| Redirects (HAR time of 3xx responses) | 131 |
| Navigation start to final-document fetch (redirects and setup) | 131 |
| First byte of final document, including redirects | 346 |
| First byte of final document, from its own fetch start | 214 |
| First contentful paint | 476 |
| Largest contentful paint (element: A) | 492 |
| DOMContentLoaded | 654 |
| Load event | 869 |
| Long tasks, total | 144 |
| Cumulative layout shift | 0 |
| Timeouts | none |

By ordinary web measures this page is fast. Content was painted in under half a second, and nothing moved after it appeared.

## 6. Cookies before any choice

3 cookies were in the browser after the page settled, before any click: 3 first-party and 0 third-party (0 from other organizations). 2 live more than 30 days; the longest lives 183 days. 1 lack the Secure flag; 0 are SameSite=None. localStorage keys: 1. Each row was checked against the Set-Cookie headers in the HAR and the browser cookie store ([meta.json](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/raw/0001-google.com/meta.json)).

| Cookie | Domain | Party | Organization | Lifetime (days) | Secure | HttpOnly | SameSite (as sent) | Times set |
|---|---|---|---|---|---|---|---|---|
| `NID` | .google.com | first | Google (Alphabet) | 183 | no | yes | not set | 3 |
| `AEC` | .google.com | first | Google (Alphabet) | 180 | yes | yes | lax | 1 |
| `__Secure-STRP` | .google.com | first | Google (Alphabet) | 0.0 | yes | yes | strict | 8 |

The visitor made no choice and saw no banner. Three cookies were set anyway, all by `.google.com` itself. No third-party cookies were set.

- `NID` is a 183-day identifier. It is sent without the `Secure` attribute and without `SameSite`, and it was re-issued three times in one visit.
- `AEC` lasts 180 days and is Secure, HttpOnly and SameSite=Lax.
- `__Secure-STRP` expires five minutes after it is set. Its Set-Cookie header appeared 8 times.

(A correction carried over from the first visit: none of these is a session cookie, but only `NID` and `AEC` are long-lived.)

## 7. Telemetry requests

11 requests (3,768 bytes) were classed as beacons or telemetry: the browser ping type, collector-like paths, or empty 204 replies.

| Endpoint | Requests |
|---|---|
| `www.google.com/gen_204` | 8 |
| `www.google.com/client_204` | 2 |
| `play.google.com/log` | 1 |

Eleven of the 30 requests were measurement beacons, 3,768 bytes in total: 8 to `gen_204`, 2 to `client_204` and 1 to `play.google.com/log`. The engine now classifies these itself; on the first visit they were counted by hand. This is ordinary performance measurement. It is not documented on the page, the visitor was not asked, and the request bodies are not stored.

## 8. Security headers and HSTS

| Item | Observed |
|---|---|
| HTTPS / TLS | TLS 1.3 |
| Strict-Transport-Security on final document | **absent** |
| HSTS on redirect responses | absent |
| Chromium HSTS preload list | not preloaded; list commit `1fad90b693`, checked Dec 15, 2026 1:43:18 PM CST |
| Content-Security-Policy | report-only |
| Security headers present | content-security-policy-report-only, x-frame-options, permissions-policy, cross-origin-opener-policy |
| Client hints requested (Accept-CH) | Sec-CH-Prefers-Color-Scheme, Downlink, RTT, Sec-CH-UA-Form-Factors, Sec-CH-UA-Platform, Sec-CH-UA-Platform-Version, Sec-CH-UA-Full-Version, Sec-CH-UA-Arch, Sec-CH-UA-Model, Sec-CH-UA-Bitness, Sec-CH-UA-Full-Version-List, Sec-CH-UA-WoW64 |
| Server header | gws |

**HSTS.** Neither response sent an HSTS header. The engine's preload check, against Chromium commit `1fad90b`, finds **no preload entry for google.com or www.google.com**, though about 50 google.com subdomains (mail, accounts, docs, drive and others) are preloaded individually. The first visit also checked hstspreload.org, which returned "unknown" for both. So a browser is not forced to use HTTPS for the bare domain or www, and is not told to remember it. The CSP is report-only. Google may have reasons, such as hosts that still need plain HTTP, but this data cannot tell. This box cannot test plain `http://google.com`, because port 80 gets no reply from it here ([domain-evidence.json](domain-evidence.json)).

## 9. Machine-readability

| Item | Observed |
|---|---|
| Title / lang | Google / en |
| Meta description / canonical | no / no |
| OpenGraph tags / JSON-LD blocks / microdata items | 0 / 0 / 1 |
| JSON-LD types | none |
| RSS/Atom feeds | 0 |
| robots.txt | yes (1 sitemap lines) |
| Sitemap | sitemapindex (HTTP 200, 24 entries in first 512 KB) |
| security.txt with Contact | yes |
| ads.txt | no (0 records) |
| Links on the page | privacy: yes, terms: yes, license: no, cookies: no, contact: no, about: yes, accessibility: no, api: no |

The page has no meta description, no canonical link, no Open Graph tags and no JSON-LD. It does have one microdata item. robots.txt is detailed and points to a sitemap index (24 entries), and security.txt has a contact.

## 10. Openness: walls, challenges, consent

| Classifier | Result (confidence) | Evidence |
|---|---|---|
| Login / registration / paywall | **open** (high) | no login redirect, password field, wall text or paywall marker |
| Bot challenge or block | **none** (high) | HTTP 200; text chars 147 |
| Consent banner | **none** (high) | no CMP and no banner text |

Page kind: **content**; HTTP status 200.

| Challenge detail | Value |
|---|---|
| Challenge vendor | — |
| Challenge type | — |
| Cleared by itself | — |
| Held (ms) | — |
| Ray ID or similar | — |
| Vendor names visible | False |
| Share of visible text naming a vendor | 0.0 |
| Share of first screen naming a vendor | 0.0 |

— means not applicable, or not recorded by the engine version used for this crawl.

- **No wall.** There was no login redirect and no password field; "Sign in" is offered, not required.
- **No bot challenge.** The response was HTTP 200 and no bot-protection vendor was detected, although the visitor openly identified itself as an automated survey.
- **No consent banner**, with a US exit (now recorded: Cloudflare AS13335, Texas). Visitors in Europe usually see Google's consent page, so this result is only about this location.

## 11. Technologies and third parties

| Technology | Categories | Evidence |
|---|---|---|
| Google Closure / Wiz | JavaScript framework | global WIZ_global_data,_F_toggles |
| Google Front End | Web server, CDN | header server: gws |

Third parties: 1 registrable domains, 2 requests, 98,448 bytes. Same organization as the final page's domain (google.com): 1 domains (2 requests). Other or unknown organizations: 0 domains (0 requests).

No outside analytics, advertising, tag-manager or consent-platform code was found. Everything came from Google's own domains. The organization map now counts gstatic.com as Google; the first visit had to correct that by hand.

## 12. Interpretation: the page and the business model

**Interpretation.** The following connects the measurements to the organization's business model. It is reasoning, not measurement.

- **All measurement stays in-house.** Unlike cloudflare.com and aws.amazon.com, which load Adobe, Marketo or other vendors' trackers, Google's page uses only Google's own telemetry and cookies. For a company that sells measurement to advertisers, owning the whole measurement chain is consistent with its business. This is interpretation.
- **A minimal page, a heavy toolkit.** 23 words and about 0.9 MB of script fit a front door whose value lies in what happens after the first keystroke.

## 13. Recommendations

Offered as suggestions to consider, each tied to its evidence above.

- **Ship less JavaScript for a minimal first view.** About 2.27 MB of decoded script arrives for 23 words, and 62.9% did not run. Loading the search-assist code when the box is focused would shrink the first visit.
- **Ask before setting long-lived cookies, and mark every cookie Secure.** `NID` lacks `Secure` and `SameSite`, and is re-issued three times.
- **Document the telemetry:** what gen_204, client_204 and play.google.com/log carry, and how long it is kept.
- **Add basic page metadata**: a meta description, a canonical link, and a JSON-LD `WebSite` block with a `SearchAction`, the formats Google recommends to others.
- **Finish the security headers.** Send HSTS on google.com and www, or preload them. Move the CSP from report-only to enforced. Add `X-Content-Type-Options` and a `Referrer-Policy`.

### What is already good

- Fast: content painted in under half a second, with no layout shift.
- Open: no wall, no challenge, and no trackers from other companies.
- A clear, detailed robots.txt with a sitemap index, and a security.txt with a contact and expiry.
- Modern transport: TLS 1.3 and HTTP/2, with HTTP/3 offered.

## 14. Limitations

- One sample: one visit, from one network, at one moment.
- Transferred bytes are compressed bodies as Playwright's HAR reports them; HTTP header bytes are not counted.
- The exit was a datacenter-style network (CLOUDFLARENET, United States). Timings, consent and bot treatment can differ at home and in other countries.
- Organization ownership comes from an editable hand-made map; domains not in it count as other or unknown organizations.
- Request bodies are not stored, so what beacons carried in their bodies is unknown.
- JavaScript coverage is for the main frame only and counts characters.
- **Header bytes.** "Transferred" excludes header bytes; see the [first visit](first-visit.html) for the small unexplained gap between the HAR and the browser's timing API on the main document.
- **Region.** Google serves different pages by region, experiment and time.
- **Fixed since the first visit:** the ownership map (gstatic.com), exit network recording, beacon classification, and separate redirect timing are now part of the engine.

### Closing note

One page cannot show a pattern. Still, the cookies here are worth a second look. A 183-day identifier is set without the Secure flag and re-issued three times, beside a five-minute cookie, and none of this is announced to a US visitor. It reads less like a designed policy and more like layers of fixes added over the years. Our hypothesis, to be tested and not assumed, is that cookie handling across major sites has grown this way: by accretion rather than by systematic review.

## 15. Files and evidence

| File | What it is |
|---|---|
| [survey.json](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/survey.json) | Survey metadata: time, list, browser, user agent, exit network |
| [results.jsonl](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/results.jsonl) · [results.parquet](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/results.parquet) · [survey.sqlite](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/survey.sqlite) | Canonical record and derived tables |
| [raw/0001-google.com/har.json.gz](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/raw/0001-google.com/har.json.gz) | Every request and response header (bodies omitted) |
| [meta.json](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/raw/0001-google.com/meta.json) · [site.json](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/raw/0001-google.com/site.json) | Page record; robots.txt, sitemap, security.txt, ads.txt fetches |
| [page.html.gz](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/raw/0001-google.com/page.html.gz) · [text.txt.gz](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/raw/0001-google.com/text.txt.gz) | Rendered HTML and visible text |
| [first-visit.html](first-visit.html) | The first written analysis (first visit, earlier engine), kept unchanged with figures.json and make_figures.py |
| [domain-evidence.json](domain-evidence.json) | RDAP, public DNS, IP registry, TLS certificates and HTTP probes for google.com and www |

Raw files are third-party material kept as research evidence, not under CC BY; see [RAW-DATA-NOTICE.md](../../RAW-DATA-NOTICE.md).

Internet Surveys, The Internet Foundation. Text and data: CC BY 4.0. Code: MIT. The screenshot is a copy of the site's page, kept for review; its content belongs to the site.
