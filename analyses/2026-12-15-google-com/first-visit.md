*Internet Surveys · Analysis*

# One visit to google.com: what a first-time visitor receives (Dec 15, 2026)

Richard Collins, The Internet Foundation, with GrokBot · Written December 15, 2026 · Text and data: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

This is the first written analysis from *Internet Surveys*, an open tool that records what a web page sends to a visitor who has never been there before. A browser with no history, no cookies and no logins loaded the page, clicked nothing, and saved everything it received. This page describes one such visit to `google.com`, the first domain on the Tranco top-sites list.

These are observations from one visit. They are meant to be checked, not taken as verdicts. Broader surveys of the top 100 sites and other lists are a hope, not a promise. They will run once the tool has been tested on home connections.

- **30** requests
- **893 KB** transferred (compressed bodies)
- **2.5 MB** after decompression
- **23** visible words
- **63%** of JavaScript never ran
- **3** cookies set before any choice

![Screenshot of the Google home page as the survey browser saw it: logo, search box, two buttons, a few links, no cookie banner.](screenshot-google-com.png)

*What the survey browser saw at 1366×768 after the page settled: no banner, no challenge, no login prompt. Copy of [raw/0001-google.com/screenshot.png](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top1/raw/0001-google.com/screenshot.png).*

A second visit to google.com, made with the improved engine, is part of the [Tranco top-5 survey](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/compare.html). This page describes only the first visit.

## 1. Method and conditions

| Item | Value |
|---|---|
| Page | `https://google.com/`, which redirected (HTTP 301) to `https://www.google.com/` |
| Why this site | Rank 1 on [Tranco list Q2ZV4](https://tranco-list.eu/list/Q2ZV4/1000000), a research ranking of popular domains |
| When | December 15, 2026. The first request was at 11:51:37 AM CST and the last at 11:51:39 AM CST. The visit ended at 11:51:42 AM CST, after a 2-second settle. |
| Browser | Headless Chromium 160.0.8195.19, driven by Playwright. Fresh profile, 1366×768 viewport, locale en-US, no clicks, no consent given or refused. |
| User agent | Chromium's own headless string plus `InternetSurveys/0.1.0 (+https://github.com/RichardKCollins/internet-surveys)`. It does not pretend to be a person. |
| Network | A cloud datacenter-style network behind a proxy with synthetic DNS (the server address recorded was 198.18.128.48). The page itself labeled the visitor as US (the About link carried `utm_source=google-US`), but the exit country was not recorded by the tool. **Not representative of a home user.** |
| Sample | One visit, one page, one moment |
| Tool | internet-surveys 0.1.0, local commit `f5a6d04`. Raw data, analysis rules and this page's figures ([make_figures.py](make_figures.py)) are all re-runnable without visiting the site again. |
| robots.txt | Checked before loading. The home page `/` is allowed (no rule matches it). |

## 2. Weight and composition

Thirty requests in about two seconds delivered a page whose visible text is 147 characters, 23 words: the links *About, Store, Gmail, Images, Sign in, Advertising, Business, How Search works, Privacy, Terms, Settings* and one promotional line.

| Request type | Requests | Transferred (bytes) | Decoded (bytes) |
|---|---|---|---|
| script | 8 | 812,954 | 2,261,906 |
| document (redirect + page) | 2 | 66,440 | 215,546 |
| fetch/xhr | 9 | 7,076 | 25,763 |
| stylesheet | 2 | 4,101 | 12,831 |
| ping (beacons) | 9 | 1,991 | 0 |
| Total | 30 | 892,562 | 2,516,046 |

![Bar chart: decoded bytes by request type; script dominates at 2,261,906 bytes.](bytes-decoded.svg)

*Decoded bytes by request type, drawn from the HAR by make_figures.py.*

| Measure | Value |
|---|---|
| JavaScript, transferred (by MIME type, including 1 script fetched by XHR) | 813,996 B, 91.2% of all bytes |
| JavaScript, decoded | 2,272,565 B, 90.3% of decoded bytes |
| JavaScript the main page parsed (27 scripts, including inline) | 2,386,663 characters |
| Of that, never executed during the visit | 63.0% (883,591 characters ran) |
| Images | 0 bytes. The logo is inline SVG; the 6 `<img>` tags are hidden. |
| Rendered HTML | 255,379 characters, 357 elements, 43 style blocks |
| Bytes per visible word | 38,807 transferred; 109,393 decoded |

"Never executed" comes from Chromium's precise code coverage for the main frame, measured in characters. Code that runs later, after a click or a keystroke, counts as unused here. That is normal for a search box, so the figure measures what the first view needs, not waste in the absolute sense.

## 3. Timing

| Milestone (from navigation start) | ms |
|---|---|
| Redirect google.com → www.google.com (HAR) | 112 |
| First byte of the page (includes the redirect) | 294 |
| First contentful paint | 472 |
| Largest contentful paint (element: a link) | 480 |
| DOMContentLoaded | 805 |
| Load event | 1,102 |
| Network idle (wall clock) | ≈1,730 |
| Long tasks (2) blocking the main thread | 347 total |
| Cumulative layout shift | 0 |

![Bar chart of page milestones: TTFB 294, first paint 472, LCP 480, DOM ready 805, load 1102 ms.](timeline.svg)

*Milestones from the browser's own timing APIs. A datacenter network was used, so absolute times will differ at home.*

By ordinary web measures this page is fast. Content was painted in under half a second, and nothing moved after it appeared.

## 4. Cookies set before any choice

The visitor made no choice and saw no banner. Three cookies were set anyway, all by `.google.com` itself. I checked each one again against the raw `Set-Cookie` response headers in the HAR and against the browser's cookie store ([meta.json](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top1/raw/0001-google.com/meta.json)).

| Cookie | Set by | Lifetime | Secure | HttpOnly | SameSite |
|---|---|---|---|---|---|
| `NID` | www.google.com page response (re-issued twice more, by `/async/hpba` and `/client_204`) | 183 days (expires Jun 16, 2027) | **No** | Yes | Not set (browser treats it as Lax) |
| `AEC` | www.google.com page response | 180 days (expires Jun 13, 2027) | Yes | Yes | Lax |
| `__Secure-STRP` | www.google.com page response | 5 minutes | Yes | Yes | Strict |

One localStorage key was also written. No third-party cookies were set.

`NID` is a long-lived identifier cookie. It was sent without the `Secure` attribute, so the browser may send it over plain HTTP to any google.com host that is not forced to HTTPS (see [section 6](#security)). It also has no `SameSite` attribute.

Correction to the earlier short summary: it said "none are session cookies", which is true, but it made all three sound long-lived. `__Secure-STRP` expires five minutes after it is set. The long-lived ones are `NID` (183 days) and `AEC` (180 days).

## 5. Telemetry requests

Eleven of the 30 requests were measurement beacons. Together they transferred 2,957 bytes.

| Endpoint | Count | Method / status | What the URL itself carries |
|---|---|---|---|
| `www.google.com/gen_204` | 8 | POST beacon / 204 | Event id (`ei`), timing values such as `rt=wsrt.294,…`, page section |
| `www.google.com/client_204` | 2 | 1 POST beacon, 1 GET / 204 | Viewport and pixel ratio (`biw=1366&bih=768&dpr=1`) |
| `play.google.com/log` | 1 | POST / 200 | Body not recorded (the tool omits bodies) |

This is ordinary performance measurement. It is not documented on the page itself, and the visitor was not asked. The contents of the `play.google.com/log` body are unknown from this data.

## 6. Security headers and HSTS

| Header on the www.google.com response | Value observed |
|---|---|
| Strict-Transport-Security (HSTS) | **Absent**, on both the google.com redirect and the www.google.com page |
| Content-Security-Policy | Only `Content-Security-Policy-Report-Only`: nonce + `'strict-dynamic'`, `object-src 'none'`, `base-uri 'self'`, with `'unsafe-eval' 'unsafe-inline' https: http:` fallbacks. It reports violations but enforces nothing. |
| X-Frame-Options | `SAMEORIGIN` |
| Cross-Origin-Opener-Policy | `same-origin-allow-popups` |
| Permissions-Policy | `unload=()` only |
| X-Content-Type-Options, Referrer-Policy | Absent |
| X-XSS-Protection | `0` (disables an obsolete filter, which is the current advice) |
| P3P | `CP="This is not a P3P policy! See g.co/p3phelp for more info."` |
| Accept-CH | Asks the browser for 12 client hints, including platform version, device model, CPU architecture, bitness and full browser version list |
| TLS / protocol | TLS 1.3, HTTP/2 on all 30 requests; HTTP/3 offered via `alt-svc` |

### Is google.com on the HSTS preload list?

A missing HSTS header matters less if the browser already forces HTTPS from its built-in preload list, so I checked that separately on December 15, 2026 at about 12:51 PM CST:

- **Chromium source.** `net/http/transport_security_state_static.json` on the Chromium `main` branch (last changed in commit `1fad90b`, Dec 14, 2026) has **no entry for `google.com` or `www.google.com`**. It does list about 50 individual google.com subdomains under the policy "google", forced to HTTPS with subdomains included: `mail`, `accounts`, `docs`, `drive`, `calendar` and others. `youtube.com` is preloaded as a whole domain.
- **hstspreload.org API** (`/api/v2/status`) returns status `"unknown"` for both `google.com` and `www.google.com`, meaning not preloaded and not pending.
So in Chromium, neither the bare domain nor `www` is forced to HTTPS by the preload list, and this response did not send an HSTS header to make a browser remember it. This survey requested `https://` directly and did not test what a plain `http://google.com` request does. Google may have reasons for this, such as services on google.com hosts that still need plain HTTP. This data cannot tell.

## 7. Machine-readability

| Item | Observed |
|---|---|
| Meta description | None (re-checked in the saved HTML) |
| Canonical link, OpenGraph, hreflang, RSS/Atom | None |
| Structured data | No JSON-LD; one microdata item, `<html itemscope itemtype="http://schema.org/WebPage">` |
| robots.txt | Present: 497 lines, 12,526 bytes, clear and detailed; declares one sitemap |
| Sitemap | `https://www.google.com/sitemap.xml`, a sitemap index with 24 entries |
| security.txt | Present at `/.well-known/security.txt`, with Contact and Expires |
| ads.txt | 404 Not Found |
| Links found on the page | Privacy, Terms, About: yes. License, Contact, Accessibility, API/developers: none on this page. |

## 8. Openness

- **No wall.** There was no login redirect and no password field; "Sign in" is offered, not required.
- **No bot challenge.** The response was HTTP 200 and no bot-protection vendor was detected, although the visitor openly identified itself as an automated survey.
- **No consent banner**, with a US exit. Visitors in Europe usually see Google's consent page, so this result is only about this location.
## 9. Technologies

| Technology | Evidence |
|---|---|
| Google Front End (web server) | Header `server: gws` |
| Google Closure / Wiz (JavaScript framework) | Page globals `WIZ_global_data`, `_F_toggles` |

No outside analytics, advertising, tag-manager or consent-platform code was found. Everything came from Google's own domains: google.com, play.google.com, ogads-pa.clients6.google.com and gstatic.com.

## 10. Recommendations to the domain owners

Offered as suggestions to consider, each tied to its evidence above.

**Ship less JavaScript for a minimal first view.** About 2.27 MB of decoded JavaScript (813,996 bytes on the wire) arrives for 23 words, and 63% of the parsed script did not run. Loading the search-assist code when the box is focused would shrink the first visit.

Evidence: [section 2](#weight); coverage in meta.json.

**Ask before setting long-lived cookies, and mark every cookie Secure.** `NID` (183 days) and `AEC` (180 days) are set before any choice. `NID` lacks `Secure` and `SameSite`, and it is re-issued three times in one visit.

Evidence: [section 4](#cookies); Set-Cookie headers in har.json.gz.

**Document the telemetry.** Eleven beacons (gen_204, client_204, play.google.com/log) are a normal part of the page. A short public description of what they carry and how long it is kept would let visitors and researchers understand them.

Evidence: [section 5](#telemetry).

**Add basic page metadata and structured data.** A meta description, a canonical link and a small JSON-LD `WebSite` block with a `SearchAction` would describe the page to machines in the open formats Google itself recommends to others.

Evidence: [section 7](#machine).

**Finish the security headers.** Since neither google.com nor www.google.com is HSTS-preloaded, an HSTS header on these responses is what would protect a returning visitor who types `google.com`, and would protect the non-Secure `NID` cookie. Moving the CSP from report-only to enforced, and adding `X-Content-Type-Options: nosniff` and a `Referrer-Policy`, would complete the set.

Evidence: [section 6](#security).

### What is already good

- Fast: content painted in under half a second, with no layout shift.
- Open: no wall, no challenge, and no third-party trackers from other companies.
- A clear, detailed robots.txt that points to a sitemap index.
- A security.txt with a contact and an expiry date.
- Modern transport: TLS 1.3, HTTP/2, with HTTP/3 offered.
## 11. Limitations

- **One sample.** One visit, from one place, at one moment. Google serves different pages by region, experiment and time.
- **Header bytes not counted.** Playwright's HAR leaves out HTTP header sizes, so "transferred" means compressed body bytes. It is slightly below what browser DevTools would show. On the main document the HAR says 66,220 bytes and the browser's timing API says 64,750; that gap is not yet explained.
- **Who owns a domain.** The tool counts any different registrable domain as third-party, so it counted gstatic.com (2 requests, 98,448 bytes) as third-party. gstatic.com belongs to Google. This page treats it as Google's own, and the tool needs an ownership map.
- **Redirect time is folded into the first-byte time.** The 294 ms includes the 112 ms google.com → www redirect. The browser hides the redirect's DNS and connection details across origins.
- **Exit country not recorded.** "US" is inferred from a parameter in a Google link, not measured. The consent result depends on it.
- **Beacons not yet classified by the tool.** The telemetry counts in section 5 were made for this analysis from the HAR. The tool itself does not yet label them.
- **Datacenter network.** Timings and bot treatment may differ from a home connection.
- **Request bodies not stored**, so what the beacons sent in their bodies is unknown.
## 12. Closing note

One page cannot show a pattern. Still, the cookies on this page are worth a second look. A 183-day identifier is set without the Secure flag and re-issued three times. A five-minute cookie sits beside it, and none of this is announced to a US visitor. It reads less like a designed policy and more like layers of fixes added over the years, each sensible when it was made. Our hypothesis, to be tested and not assumed, is that cookie handling across major sites has grown this way: by accretion rather than by systematic review. Internet Surveys hopes to test that across the Tranco top 100 and other lists, from home connections as well as this one. The aim is to show what is received, so that people and organizations can decide for themselves whether anything should change.

## 13. Files and evidence

| File | What it is |
|---|---|
| [survey.json](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top1/survey.json) | Survey metadata: time, list ID, browser, user agent, runner and network description |
| [results.jsonl](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top1/results.jsonl) · [results.csv](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top1/results.csv) | All derived fields and classifier outputs with evidence |
| [report.html](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top1/report.html) | The tool's factual summary tables |
| [raw/…/har.json.gz](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top1/raw/0001-google.com/har.json.gz) | Every request and response header (bodies omitted) |
| [raw/…/meta.json](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top1/raw/0001-google.com/meta.json) | Page record: headers, cookies, timings, DOM counts, JS coverage |
| [raw/…/site.json](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top1/raw/0001-google.com/site.json) | robots.txt, sitemap, security.txt, ads.txt fetches |
| [raw/…/page.html.gz](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top1/raw/0001-google.com/page.html.gz) · [text.txt.gz](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top1/raw/0001-google.com/text.txt.gz) | Rendered HTML and visible text |
| [figures.json](figures.json) · [make_figures.py](make_figures.py) | The numbers and charts on this page, recomputed from the raw files |

The `raw/` folder is now committed with the survey as research evidence (third-party material, not under CC BY; see [RAW-DATA-NOTICE.md](../../RAW-DATA-NOTICE.md)). This sentence was updated on Dec 15, 2026; it first said the folder was not in git.

Part of **Internet Surveys** by The Internet Foundation. Text and data: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code: MIT. The screenshot is a copy of Google's page, kept for review; its content belongs to Google.
