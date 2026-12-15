Internet Surveys · Analysis

# One visit to cloudflare.com: what a first-time visitor receives (Dec 15, 2026)

Richard Collins, The Internet Foundation, with GrokBot · Written December 15, 2026 · Text and data: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

Part of *Internet Surveys*, an open tool that records what a page sends to a first-time visitor: a fresh browser, no history, no clicks, no consent given or refused. These are observations from one visit, to be checked, not verdicts. Broader surveys are a hope, not a promise. Sections marked **Interpretation** go beyond the measurements.

## 1. The organization behind the page

**Who.** cloudflare.com is run by Cloudflare, Inc. (NYSE: NET). The company was incorporated in Delaware in July 2009 and is headquartered in San Francisco ([Form 10-K for 2025](https://www.sec.gov/Archives/edgar/data/1477333/000147733326000016/cloud-20251231.htm), filed February 2026).

**Business model.** Cloudflare sells network services by subscription: content delivery, DDoS and bot protection, DNS, Zero Trust access, and a developer platform (Workers). Small customers sign up through self-serve plans, and large ones through enterprise contracts. A free plan brings in many sites, and the 10-K lists "convert free customers to paying customers" among its business goals ([10-K, 2025](https://www.sec.gov/Archives/edgar/data/1477333/000147733326000016/cloud-20251231.htm)).

**Financials.**

- Fiscal 2025 revenue was $2,167.9 million, up 29.8%. The GAAP loss from operations was $207.2 million and the GAAP net loss $102.3 million; non-GAAP net income was $342.9 million ([results release, Feb 10, 2026](https://www.cloudflare.com/press/press-releases/2026/cloudflare-announces-fourth-quarter-and-fiscal-year-2025-financial-results/)).
- Third quarter 2026 (ended Sep 30, 2026): revenue $782.5 million, up 39% year over year, with a GAAP net loss of $34.1 million. The company guided full-year 2026 revenue to $2,963–2,964 million ([Q3 2026 results release](https://www.cloudflare.com/press/press-releases/2026/cloudflare-announces-third-quarter-2026-financial-results/)).
- 5,156 full-time employees as of Dec 31, 2025 ([10-K](https://www.sec.gov/Archives/edgar/data/1477333/000147733326000016/cloud-20251231.htm)).
- Market capitalization about $124.3 billion in December 2026, per a secondary aggregator ([companiesmarketcap.com](https://companiesmarketcap.com/cloudflare/marketcap/), read Dec 15, 2026).

**Scale and reach.** About 332,000 paying customers in more than 190 countries. The network spans more than 330 cities in over 125 countries and interconnects with over 13,000 networks ([10-K, as of Dec 31, 2025](https://www.sec.gov/Archives/edgar/data/1477333/000147733326000016/cloud-20251231.htm)). W3Techs reports Cloudflare as the reverse proxy for 31.3% of all websites, and 87.1% of those whose reverse proxy it knows ([W3Techs](https://w3techs.com/technologies/details/cn-cloudflare/), December 2026, read Dec 15, 2026). The home page itself claims "powering 20% of the Internet."

**Impact, positive and contested.**

- Positive: free DDoS protection and TLS for millions of small sites, and public services such as the 1.1.1.1 resolver.
- Outage: its size means its failures spread. On Nov 18, 2025 a bad configuration file in its bot-management system caused widespread errors for its customers' sites ([Cloudflare post-mortem, Nov 18, 2025](https://blog.cloudflare.com/18-november-2025-outage/)).
- Regulation: Italy's AGCOM fined it €14.2 million for refusing to block pirate sites on 1.1.1.1 under the Piracy Shield law. Cloudflare said it would contest the fine ([Ars Technica, Jan 9, 2026](https://arstechnica.com/tech-policy/2026/01/cloudflare-may-pull-servers-out-of-italy-over-order-that-it-block-pirate-sites/)).
- Content decisions: its role in deciding which sites stay reachable has been debated for years, as when it ended service to Kiwi Farms ([Cloudflare blog, Sep 3, 2022](https://blog.cloudflare.com/kiwifarms-blocked/)).

**Mission and motivations.** Its stated mission is "to help build a better Internet" ([10-K](https://www.sec.gov/Archives/edgar/data/1477333/000147733326000016/cloud-20251231.htm)). *Inference, not a stated fact:* a company that grows by turning free users into paying enterprise customers needs its public web site to generate and qualify sales leads. Its marketing site has reason to measure visitors closely, and its products have reason to be shown off on its own pages.

## 2. What this domain is and what a visitor gets

cloudflare.com is the company's main public web site: marketing, product pages, documentation links, sign-up and login. A visitor to `https://cloudflare.com/` is redirected (301) to `https://www.cloudflare.com/`. It gets a full marketing home page headed "Everything we learned from powering 20% of the Internet—yours by default", with a large background video and a cookie banner along the bottom.

![Screenshot of the cloudflare.com home page: orange hero reading 'Everything we learned from powering 20% of the Internet', with a cookie banner at the bottom offering Your Privacy Choices, Reject All and Accept Cookies.](screenshot.png)

*What the survey browser saw at 1366×768 after the page settled. Copy of [raw/0002-cloudflare.com/screenshot.png](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/raw/0002-cloudflare.com/screenshot.png).*

## 3. Method and conditions

| Item | Value |
|---|---|
| Page | https://cloudflare.com/ (301) → https://www.cloudflare.com/ (200) |
| Why this site | Rank 2 on [Tranco list Q2ZV4](https://tranco-list.eu/list/Q2ZV4/1000000) |
| When | Dec 15, 2026 1:13:07 PM CST to Dec 15, 2026 1:13:14 PM CST |
| Browser | chromium (Playwright, headless) 160.0.8195.19; fresh profile; 1366×768; locale en-US; no clicks |
| User agent | `Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/160.0.8195.19 Safari/537.36 InternetSurveys/0.1.0 (+https://github.com/RichardKCollins/internet-surveys)` |
| Network | Datacenter-style network, likely behind a proxy with synthetic DNS (198.18.x.x addresses). Timings and challenge rates are NOT representative of home users. Exit address checked at the start of the run with https://ifconfig.co/json: United States (Texas), AS13335 CLOUDFLARENET. **Not representative of a home user.** |
| Sample | One visit, one page, one moment |
| Tool | internet-surveys 0.1.0, commit `b542b10502cb` |
| Survey data | [compare.html](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/compare.html) · [results.jsonl](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/results.jsonl) (record n=2) |

## 4. Weight and composition

| Request class | Requests | Transferred bytes |
|---|---|---|
| media | 1 | 5,093,246 |
| script | 103 | 1,893,871 |
| image | 48 | 437,215 |
| document | 3 | 163,012 |
| stylesheet | 4 | 100,426 |
| fetch/xhr | 20 | 62,077 |
| font | 5 | 50,790 |
| beacon | 13 | 2,937 |
| **Total** | 197 | 7,803,574 |

| Measure | Value |
|---|---|
| Transferred (compressed bodies, headers excluded) | 7,803,574 bytes |
| Decoded | 14,209,923 bytes |
| JavaScript transferred / decoded | 1,893,871 / 5,210,437 bytes (24.3% of transferred) |
| JavaScript parsed in main frame / never executed | 5,294,072 chars / 63.8% |
| Images transferred | 437,215 bytes |
| Failed requests | 0 |
| Protocols | http/2.0: 192, http/1.1: 5 |
| DOM elements / scripts / iframes / images | 3,188 / 57 / 2 / 73 |
| Visible text | 10,025 characters, 1,580 words |
| Transferred bytes per visible word | 4,939 |

One file dominates the weight. The hero background video `/static/hero-background-video.mp4` (HTTP 206, video/mp4) is 5,093,246 bytes, about 65% of everything transferred, and it plays behind the headline. JavaScript is the next largest at 1,893,871 bytes transferred, and 63.8% of the parsed main-frame JavaScript never ran during the visit.

## 5. Timing

| Milestone (ms from navigation start) | ms |
|---|---|
| Redirects (HAR time of 3xx responses) | 57 |
| Navigation start to final-document fetch (redirects and setup) | 36 |
| First byte of final document, including redirects | 61 |
| First byte of final document, from its own fetch start | 25 |
| First contentful paint | 244 |
| Largest contentful paint (element: IMG) | 464 |
| DOMContentLoaded | 663 |
| Load event | 1,117 |
| Long tasks, total | 553 |
| Cumulative layout shift | 0.0 |
| Timeouts | none |

The page responded very quickly. The final document's first byte came 25 ms after its own fetch started, which fits a site served from the company's own edge network. Content painted at 244 ms.

## 6. Cookies before any choice

45 cookies were in the browser after the page settled, before any click: 20 first-party and 25 third-party (25 from other organizations). 38 live more than 30 days; the longest lives 400 days. 5 lack the Secure flag; 28 are SameSite=None. localStorage keys: 2. Each row was checked against the Set-Cookie headers in the HAR and the browser cookie store ([meta.json](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/raw/0002-cloudflare.com/meta.json)).

| Cookie | Domain | Party | Organization | Lifetime (days) | Secure | HttpOnly | SameSite (as sent) | Times set |
|---|---|---|---|---|---|---|---|---|
| `_mkto_trk` | .cloudflare.com | first | Cloudflare | 400 | no | no | not set | 0 |
| `_ga` | www.cloudflare.com | first | Cloudflare | 396 | no | no | not set | 1 |
| `cfz_google-analytics_v4` | www.cloudflare.com | first | Cloudflare | 396 | yes | yes | Lax | 7 |
| `cfz_adobe` | www.cloudflare.com | first | Cloudflare | 395 | yes | yes | Lax | 7 |
| `kndctr_8AD56F28618A50850A495FB6_AdobeOrg_identit` | www.cloudflare.com | first | Cloudflare | 395 | yes | no | Lax | 1 |
| `_cf_c` | www.cloudflare.com | first | Cloudflare | 390 | yes | yes | Lax | 1 |
| `_twpid` | .cloudflare.com | first | Cloudflare | 390 | yes | no | not set | 0 |
| `_twsid` | .cloudflare.com | first | Cloudflare | 390 | yes | no | not set | 0 |
| `OTGPPConsent` | .cloudflare.com | first | Cloudflare | 365 | no | no | not set | 0 |
| `OptanonConsent` | .cloudflare.com | first | Cloudflare | 365 | no | no | not set | 0 |
| `cfz_adobe` | .www.cloudflare.com | first | Cloudflare | 365 | yes | yes | Lax | 7 |
| `zaraz-consent` | .www.cloudflare.com | first | Cloudflare | 365 | no | no | not set | 0 |
| `cfz_facebook-pixel` | .www.cloudflare.com | first | Cloudflare | 365 | yes | yes | Lax | 3 |
| `cfz_reddit` | .www.cloudflare.com | first | Cloudflare | 365 | yes | yes | Lax | 4 |
| `cfz_google-analytics_v4` | .www.cloudflare.com | first | Cloudflare | 365 | yes | yes | Lax | 7 |
| `cfz_zaraz-analytics` | .www.cloudflare.com | first | Cloudflare | 365 | yes | yes | Lax | 5 |
| `_gcl_au` | .cloudflare.com | first | Cloudflare | 90 | yes | no | not set | 0 |
| `__cf_bm` | .cloudflare.com | first | Cloudflare | 0.0 | yes | yes | None | 1 |
| `__cf_bm` | .www.cloudflare.com | first | Cloudflare | 0.0 | yes | yes | None | 147 |
| `cfzs_google-analytics_v4` | .www.cloudflare.com | first | Cloudflare | session | yes | yes | Lax | 3 |
| `IDE` | .doubleclick.net | third-other-org | Google (Alphabet) | 400 | yes | yes | none | 1 |
| `muc_ads` | .t.co | third-other-org | X Corp | 400 | yes | no | None | 2 |
| `guest_id_marketing` | .twitter.com | third-other-org | X Corp | 400 | yes | no | None | 2 |
| `guest_id_ads` | .twitter.com | third-other-org | X Corp | 400 | yes | no | None | 2 |
| `personalization_id` | .twitter.com | third-other-org | X Corp | 400 | yes | no | None | 2 |
| `guest_id` | .twitter.com | third-other-org | X Corp | 400 | yes | no | None | 2 |
| `tv_UIDM` | .tremorhub.com | third-other-org | unknown | 400 | yes | no | None | 1 |
| `tuuid` | .company-target.com | third-other-org | unknown | 396 | yes | yes | None | 1 |
| `tuuid_lu` | .company-target.com | third-other-org | unknown | 396 | yes | yes | None | 1 |
| `rbu` | .reddit.com | third-other-org | unknown | 390 | yes | yes | None | 3 |
| `tvid` | .tremorhub.com | third-other-org | unknown | 365.2 | yes | no | None | 1 |
| `rlas3` | .rlcdn.com | third-other-org | unknown | 365 | yes | no | None | 2 |
| `CMID` | .casalemedia.com | third-other-org | unknown | 365 | yes | no | None | 2 |
| `audit_p` | .rubiconproject.com | third-other-org | unknown | 365 | yes | no | None | 1 |
| `khaos` | .rubiconproject.com | third-other-org | unknown | 365 | yes | no | None | 1 |
| `khaos_p` | .rubiconproject.com | third-other-org | unknown | 365 | yes | no | None | 1 |
| `audit` | .rubiconproject.com | third-other-org | unknown | 365 | yes | no | None | 1 |
| `CMPS` | .casalemedia.com | third-other-org | unknown | 90 | yes | no | None | 1 |
| `CMPRO` | .casalemedia.com | third-other-org | unknown | 90 | yes | no | None | 2 |
| `receive-cookie-deprecation` | .rubiconproject.com | third-other-org | unknown | 90 | yes | yes | None | 1 |
| `pxrc` | .rlcdn.com | third-other-org | unknown | 60 | yes | no | None | 2 |
| `KRTBCOOKIE_1571` | .pubmatic.com | third-other-org | unknown | 30 | yes | no | None | 1 |
| `PugT` | .pubmatic.com | third-other-org | unknown | 30 | yes | no | None | 1 |
| `__cf_bm` | .t.co | third-other-org | X Corp | 0.0 | yes | yes | None | 2 |
| `__cf_bm` | .twitter.com | third-other-org | X Corp | 0.0 | yes | yes | None | 2 |

The cookie banner was on screen, with "Reject All" and "Accept Cookies" buttons, and no choice had been made. Even so, 45 cookies were already set. 25 of them are third-party cookies from advertising and identity companies: Google DoubleClick (`IDE`, 400 days), X/Twitter (`guest_id_ads`, `personalization_id` and others, 400 days), Index Exchange (casalemedia.com), Magnite (rubiconproject.com), PubMatic, Tremor (tremorhub.com), LiveRamp (rlcdn.com), Demandbase (company-target.com) and Reddit.

Several first-party cookies are set by the site's own server for outside services: `cfz_google-analytics_v4`, `cfz_adobe`, `cfz_facebook-pixel` and `cfz_reddit`, each living about a year. These names fit Cloudflare's own server-side tag manager, Zaraz. The bot-management cookie `__cf_bm` (30 minutes) was set again on almost every response, about 150 times in one visit.

The banner text says "If we have detected an opt-out preference signal then it will be honored." The survey browser sent no such signal (no Global Privacy Control), so this visit cannot test that promise. The exit was in the United States, where opt-out rules generally apply rather than opt-in.

## 7. Telemetry requests

13 requests (2,937 bytes) were classed as beacons or telemetry: the browser ping type, collector-like paths, or empty 204 replies.

| Endpoint | Requests |
|---|---|
| `www.google.com/ccm/collect` | 3 |
| `insight.adsrvr.org/track/realtimeconversion` | 2 |
| `dsum-sec.casalemedia.com/rum` | 2 |
| `www.cloudflare.com/cdn-cgi/rum` | 1 |
| `ad.doubleclick.net/ccm/s/collect` | 1 |
| `www.google.com/rmkt/collect/972248548/` | 1 |
| `stats.g.doubleclick.net/g/collect` | 1 |
| `713-xsc-918.mktoresp.com/webevents/visitWebPage` | 1 |
| `segments.company-target.com/log` | 1 |

The telemetry goes to Google (`ccm/collect`, `rmkt/collect`, `g/collect`), The Trade Desk (`insight.adsrvr.org/track`), Index Exchange, Marketo (`mktoresp.com/webevents/visitWebPage`), Demandbase and Cloudflare's own Web Analytics endpoint (`/cdn-cgi/rum`).

## 8. Security headers and HSTS

| Item | Observed |
|---|---|
| HTTPS / TLS | TLS 1.3 |
| Strict-Transport-Security on final document | `max-age=31536000; includeSubDomains` |
| HSTS on redirect responses | max-age=15780000; includeSubDomains |
| Chromium HSTS preload list | preloaded via entry `cloudflare.com` (include_subdomains: yes); list commit `1fad90b693`, checked Dec 15, 2026 1:43:18 PM CST |
| Content-Security-Policy | enforced |
| Security headers present | strict-transport-security, content-security-policy, x-frame-options, x-content-type-options, referrer-policy, permissions-policy, cross-origin-opener-policy, cross-origin-resource-policy |
| Client hints requested (Accept-CH) | none |
| Server header | cloudflare |

This is the most complete security-header set among the sites surveyed so far. HSTS is sent on both the redirect and the page, the domain is in Chromium's preload list with subdomains included, an enforced Content-Security-Policy is present, and nosniff, Referrer-Policy, Permissions-Policy, COOP and CORP are all set.

## 9. Machine-readability

| Item | Observed |
|---|---|
| Title / lang | Cloudflare: Build for the agent era / en |
| Meta description / canonical | yes / yes |
| OpenGraph tags / JSON-LD blocks / microdata items | 5 / 3 / 0 |
| JSON-LD types | Organization (1), WebSite (1), SearchAction (1), WebPage (1) |
| RSS/Atom feeds | 0 |
| robots.txt | yes (1 sitemap lines) |
| Sitemap | sitemapindex (HTTP 200, 8 entries in first 512 KB) |
| security.txt with Contact | yes |
| ads.txt | no (0 records) |
| Links on the page | privacy: yes, terms: yes, license: no, cookies: yes, contact: yes, about: yes, accessibility: no, api: yes |

The page is well described for machines. It has a meta description, a canonical link, 5 OpenGraph tags, and JSON-LD for Organization, WebSite with a SearchAction, and WebPage. A sitemap index is linked from robots.txt, and a security.txt is present. There is no ads.txt, which is expected for a site that buys advertising rather than selling it.

## 10. Openness: walls, challenges, consent

| Classifier | Result (confidence) | Evidence |
|---|---|---|
| Login / registration / paywall | **open** (high) | no login redirect, password field, wall text or paywall marker |
| Bot challenge or block | **none** (high) | HTTP 200; text chars 10025; protection present: Cloudflare Bot Management |
| Consent banner | **banner** (high) | text: reject all; text: (site\|website) uses cookies; text: accept cookies; weak text: cookie (settings\|preferences\|policy\|notice); weak text: your privacy choices; vendor: OneTrust; vendor: GPP API (IAB) |

Page kind: **content**; HTTP status 200.

| Challenge detail | Value |
|---|---|
| Challenge vendor | — |
| Challenge type | — |
| Cleared by itself | — |
| Held (ms) | — |
| Ray ID or similar | — |
| Vendor names visible | — |
| Share of visible text naming a vendor | 0.0801 |
| Share of first screen naming a vendor | — |

— means not applicable, or not recorded by the engine version used for this crawl.

The page is open: no login, no wall, and no challenge. That holds even though Cloudflare's own bot management is active on the page and the survey announced itself as automated. The one console error came from the consent script ("Refused to get unsafe header X-OneTrust-IsBot").

## 11. Cloudflare as gatekeeper: challenge screens and Internet-wide defaults

Cloudflare sits in front of about a third of all websites (W3Techs, section 1). When it decides how to treat a visitor or a crawler, that decision reaches every customer site that keeps the default. This section sets out what those screens and policies are, what Richard Collins thinks of them, what the other side says, and what this survey can measure.

**What a visitor can meet.**

- **Challenges.** Cloudflare describes its challenges as checks that "verify whether a visitor to your site is a real human and not a bot." They evaluate signals from the browser, or ask for "minimal action such as checking a box." It says "most visitors will pass Challenges automatically" and that it no longer uses picture or text puzzles ([Cloudflare docs, Challenges](https://developers.cloudflare.com/cloudflare-challenges/), read Dec 15, 2026). The full-page version is the interstitial titled "Just a moment...", which often shows "Verify you are human", the site name, a Ray ID, and "Performance & security by Cloudflare." Site owners choose a Managed Challenge, a JS Challenge or an Interactive Challenge in their rules, and Cloudflare's bot products can also issue one.
- **Turnstile.** Turnstile is a widget a site can place on its own forms, and it works without the site using Cloudflare's network. It was announced on Sep 28, 2022 as a "privacy-preserving alternative to CAPTCHA" ([Cloudflare blog, Sep 28, 2022](https://blog.cloudflare.com/turnstile-private-captcha-alternative/)).
- **Block pages.** Error 1020 ("Access denied") means "a security rule with a Block action matched the request." Cloudflare tells the visitor to send the site owner a screenshot showing the Ray ID ([Cloudflare docs, Error 1020](https://developers.cloudflare.com/support/troubleshooting/http-status-codes/cloudflare-1xxx-errors/error-1020/), read Dec 15, 2026).
- **Single point of failure.** In the Nov 18, 2025 outage, Turnstile "failed to load," and most customers could not log in to Cloudflare's own dashboard because it depends on Turnstile ([post-mortem, Nov 18, 2025](https://blog.cloudflare.com/18-november-2025-outage/)).

**Policies applied across customer sites.**

- **One-click block for AI bots.** On Jul 3, 2024 Cloudflare added a one-click "block AI bots" setting for all customers, free ones included ([Cloudflare blog, Jul 3, 2024](https://blog.cloudflare.com/declaring-your-aindependence-block-ai-bots-scrapers-and-crawlers-with-a-single-click/)). Its press release says more than one million customers had turned it on by July 2025.
- **AI crawlers blocked by default, from Jul 1, 2025.** Every new domain is "asked if they want to allow AI crawlers" at sign-up, and starts from "the default of control" ([Cloudflare press release, Jul 1, 2025](https://www.cloudflare.com/press/press-releases/2025/cloudflare-just-changed-how-ai-crawlers-scrape-the-internet-at-large/)). The CEO called the day "Content Independence Day" and said the default would block AI crawlers "unless they pay creators for their content" ([Matthew Prince, Jul 1, 2025](https://blog.cloudflare.com/content-independence-day-no-ai-crawl-without-compensation/)). The change was covered by [Wired](https://www.wired.com/story/cloudflare-blocks-ai-crawlers-default/) and [The Verge](https://www.theverge.com/news/695501/cloudflare-block-ai-crawlers-default) (both Jul 1, 2025).
- **Pay per crawl.** Pay per crawl, in private beta, revives HTTP status 402 (Payment Required). A crawler either shows intent to pay through request headers or gets a 402 with a price ([Cloudflare blog, Jul 1, 2025](https://blog.cloudflare.com/introducing-pay-per-crawl/)). Cloudflare would stand between publishers and AI companies as the party that handles the payments.
- **Deciding which bots are legitimate.** On Aug 4, 2025 Cloudflare accused Perplexity of "stealth, undeclared crawlers." It removed Perplexity from its verified bots and added rules against it for all customers ([Cloudflare blog, Aug 4, 2025](https://blog.cloudflare.com/perplexity-is-using-stealth-undeclared-crawlers-to-evade-website-no-crawl-directives/)). A Perplexity spokesperson called the report a "publicity stunt" and said Cloudflare had confused bots with user-driven requests ([The Verge, Aug 2025](https://www.theverge.com/news/718319/perplexity-stealth-crawling-cloudflare-ai-bots-report)).
- **Older dispute.** In 2016 the Tor Project wrote that Cloudflare's IP-reputation system made "millions of people" face CAPTCHAs or blocks, and cited research finding at least 80% of Tor addresses blocked ([Tor Project, Apr 1, 2016](https://blog.torproject.org/trouble-cloudflare/)).

**Richard Collins's view** (his opinion, not a finding of this survey). He often meets Cloudflare challenge screens, and they look and behave differently from site to site. In his view, Cloudflare made Internet-wide policies on its own and applied them without asking the people affected. He finds the screens intrusive and self-promoting: they stop the visitor completely while Cloudflare's name is on the screen.

**The other side, fairly stated.**

- Sites face real floods of abuse, DDoS and scraping, and many could not afford protection without a shared service. Cloudflare's free plan gives that protection to millions of small sites.
- The site owner, not Cloudflare, usually chooses whether to challenge or block, and with what rule. The AI-crawler default is a question at sign-up that the owner can change.
- Cloudflare argues that AI answer engines take content without sending visitors back, and that a default block gives creators bargaining power they lacked.
- Showing a Ray ID and the vendor's name tells the visitor who stopped them and gives the owner a way to trace the block.

**Questions for the data to test.** The engine now records these for every site, starting with this release:

- Vendor (`challenge_vendor`) and type (`challenge_type`).
- Whether the screen cleared by itself, and after how long (`challenge_cleared`, `challenge_held_ms`).
- Any Ray ID or similar request id (`challenge_ray_id`).
- How much of the visible text and first screen names the vendor (`vendor_branding_text_share`, `vendor_branding_area_share`).

Across a sample, these can answer:

- What share of sites stop a first-time browser, and which vendors do it?
- How long are visitors held, and how many are never let through?
- How different are the screens from one site to the next?
- How prominent is the vendor's name compared with the site's own?
- Do results change between a home connection and a data-center exit?

**What this visit showed.** cloudflare.com itself showed no challenge. It did run its own Bot Management, though: the `__cf_bm` cookie was re-issued about 150 times during one page load (section 6). This box reaches the Internet through Cloudflare's own network (AS13335), so it is not a neutral vantage point for measuring Cloudflare's challenges (section 3).

## 12. Technologies and third parties

| Technology | Categories | Evidence |
|---|---|---|
| Adobe Experience Platform Web SDK | Analytics, Customer data platform | cookie kndctr_8AD56F28618A50850A495FB6_AdobeOrg_identity |
| Astro | Static site generator | meta generator=Astro v6.3.7 |
| Cloudflare | CDN | header server: cloudflare; cookie __cf_bm |
| Cloudflare Bot Management | Bot protection | cookie __cf_bm |
| Cloudflare Web Analytics | Analytics | request https://static.cloudflareinsights.com/beacon.min.js/vce701823e78c4301a35b7e07294d87301792088814092 |
| Cloudflare Zaraz | Tag manager | cookie cfz_google-analytics_v4; global zaraz |
| Demandbase | Advertising, Account-based marketing | request https://tag.demandbase.com/1be41a80498a5b73.min.js; cookie tuuid |
| GPP API (IAB) | Consent management | global __gpp |
| Google Ads conversion | Advertising | request https://googleads.g.doubleclick.net/pagead/viewthroughconversion/972248548/?random=1797361989956&cv=11&fst=1797361989956 |
| Google Analytics | Analytics | cookie _ga; global gtag |
| Google DoubleClick | Advertising | request https://ad.doubleclick.net/activity;src=9309168;type=a_pag0;cat=3_page;ord=2578951547932;u1=page_load;u2=www.cloudflare.; cookie IDE |
| Google Tag Manager | Tag manager | request https://www.googletagmanager.com/gtm.js?id=GTM-NDGPDFZ&gtg_health=1; global google_tag_manager |
| Index Exchange | Advertising | request https://dsum-sec.casalemedia.com/rum?cm_dsp_id=18&expiry=1813086790&external_user_id=e8d24eab-062c-4cf5-827f-aea6b06f6f0; cookie CMID |
| LiveRamp | Advertising, Identity resolution | request https://id.rlcdn.com/464526.gif; cookie rlas3 |
| Magnite (Rubicon Project) | Advertising | request https://pixel.rubiconproject.com/tap.php?v=1181926&nid=5578&put=e8d24eab-062c-4cf5-827f-aea6b06f6f01; cookie khaos |
| Marketo | Marketing automation | request https://munchkin.marketo.net/munchkin-beta.js; cookie _mkto_trk; global Munchkin |
| Microsoft Advertising (Bing UET) | Advertising | global uetq |
| OneTrust | Consent management | request https://cdn.cookielaw.org/logos/static/ot_close.svg; cookie OptanonConsent; global OneTrust,Optanon,OptanonWrapper |
| PubMatic | Advertising | request https://image2.pubmatic.com/AdServer/Pug?vcode=bz0yJnR5cGU9MSZjb2RlPTQyODQmdGw9NDMyMDA=&piggybackCookie=e8d24eab-062c-4c; cookie KRTBCOOKIE_1571 |
| Reddit Pixel | Advertising | request https://alb.reddit.com/rp.gif?event=PageVisit&id=t2_1upmecjq&ts=1797361989359&uuid=efb50755-c325-4943-9642-6156172aa6ef& |
| Tailwind CSS | UI framework | html …class="flex items-center justify-between gap-2 rounded-sm px… |
| The Trade Desk | Advertising | request https://js.adsrvr.org/up_loader.1.1.0.js |
| Tremor / Unruly | Advertising | request https://partners.tremorhub.com/sync?UIDM=e8d24eab-062c-4cf5-827f-aea6b06f6f01; cookie tvid |
| X (Twitter) Pixel | Advertising | request https://static.ads-twitter.com/uwt.js; global twq |

Third parties: 19 registrable domains, 45 requests, 141,492 bytes. Same organization as the final page's domain (cloudflare.com): 1 domains (1 requests). Other or unknown organizations: 18 domains (44 requests): google.com, doubleclick.net, adsrvr.org, reddit.com, company-target.com, demandbase.com, marketo.net, t.co, twitter.com, rlcdn.com, casalemedia.com, googletagmanager.com, cookielaw.org, ads-twitter.com, mktoresp.com.

The site is built with Astro and served by Cloudflare. The third-party list is mostly business-to-business marketing and advertising technology: account-based marketing (Demandbase), identity resolution (LiveRamp), marketing automation (Marketo), ad exchanges (Index Exchange, Magnite, PubMatic, Tremor) and ad pixels (Google, Microsoft, X, Reddit, The Trade Desk).

## 13. Interpretation: the page and the business model

**Interpretation.** The following connects the measurements to the organization's business model. It is reasoning, not measurement.

The page fits a company whose revenue depends on finding and converting business buyers.

- **Lead generation.** The account-based-marketing, identity-resolution and marketing-automation tools identify which organization a visitor belongs to and feed that into a sales pipeline. This matches the 10-K's stated aim of converting free users and attracting large customers.
- **Showing its own products.** Zaraz, Cloudflare's tag manager, runs some vendor tags from the site's own server. Bot Management and Web Analytics are also on the page, which suggests the home page doubles as a showcase.
- **Security as a product.** A security company is expected to model good security, and its headers and HSTS preload do.
- **Tension.** The same page sets 25 third-party advertising cookies before the visitor answers its own banner. That fits marketing needs better than the "privacy choices" the banner offers, and it is worth asking the company about. A US exit may explain why no opt-in was required.

## 14. Recommendations

- **Hold third-party advertising and identity cookies until the visitor chooses**, or until a clear notice period has passed. The banner offers "Reject All", but 25 third-party cookies are already set. Evidence: [section 6](#cookies).
- **Don't download a 5 MB background video on the first view**, or offer a still image to slow or metered connections. Evidence: [section 4](#weight).
- **Set `__cf_bm` once per visit rather than on about 150 responses.** Evidence: [section 6](#cookies).
- **Publish a plain list of the trackers and data partners** that the banner calls "social media, advertising and analytics partners." Evidence: [section 11](#tech).

### What is already good

- A complete, enforced set of security headers, with HSTS preloaded including subdomains.
- Structured data, a canonical link, a sitemap index and a security.txt.
- A very fast first byte and paint, and no wall or challenge for an openly automated visitor.
- A visible banner with an equally prominent "Reject All" button.

## 15. Limitations

- One sample: one visit, from one network, at one moment.
- Transferred bytes are compressed bodies as Playwright's HAR reports them; HTTP header bytes are not counted.
- The exit was a datacenter-style network (CLOUDFLARENET, United States). Timings, consent and bot treatment can differ at home and in other countries.
- Organization ownership comes from an editable hand-made map; domains not in it count as other or unknown organizations.
- Request bodies are not stored, so what beacons carried in their bodies is unknown.
- JavaScript coverage is for the main frame only and counts characters.
- **Vantage point bias.** This box exits through Cloudflare's own network, AS13335 (Cloudflare, Inc.). Requests to a Cloudflare-fronted site from inside Cloudflare may be routed, scored and challenged differently from those of a home user. This visit is not evidence of how Cloudflare treats ordinary visitors. The planned home-network runs on Debian servers will test that.
- This crawl predates the vendor-aware challenge fields. Hold time and vendor branding share are blank here and will be filled on the next crawl.
- The financial and market figures come from the cited sources, retrieved Dec 15, 2026. The market capitalization comes from a secondary aggregator and changes daily.
- The survey sent no Global Privacy Control signal, so the banner's promise to honor one was not tested.
- Cookies in the cfz_ family are attributed to Zaraz by name pattern only.

## 16. Files and evidence

| File | What it is |
|---|---|
| [survey.json](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/survey.json) | Survey metadata: time, list, browser, user agent, exit network |
| [results.jsonl](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/results.jsonl) · [results.parquet](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/results.parquet) · [survey.sqlite](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/survey.sqlite) | Canonical record and derived tables |
| [raw/0002-cloudflare.com/har.json.gz](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/raw/0002-cloudflare.com/har.json.gz) | Every request and response header (bodies omitted) |
| [meta.json](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/raw/0002-cloudflare.com/meta.json) · [site.json](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/raw/0002-cloudflare.com/site.json) | Page record; robots.txt, sitemap, security.txt, ads.txt fetches |
| [page.html.gz](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/raw/0002-cloudflare.com/page.html.gz) · [text.txt.gz](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/raw/0002-cloudflare.com/text.txt.gz) | Rendered HTML and visible text |

Raw files are third-party material kept as research evidence, not under CC BY; see [RAW-DATA-NOTICE.md](../../RAW-DATA-NOTICE.md).

Internet Surveys, The Internet Foundation. Text and data: CC BY 4.0. Code: MIT. The screenshot is a copy of the site's page, kept for review; its content belongs to the site.
