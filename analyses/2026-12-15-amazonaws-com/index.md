Internet Surveys · Analysis

# amazonaws.com: Amazon's cloud address space, and the 25 MB sales page a visitor gets

Richard Collins, The Internet Foundation, with GrokBot · Written December 15, 2026 · Text and data: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

Part of *Internet Surveys*, an open tool that records what a page sends to a first-time visitor: a fresh browser, no history, no clicks, no consent given or refused. These are observations from one visit, to be checked, not verdicts. Broader surveys are a hope, not a promise. Sections marked **Interpretation** go beyond the measurements.

## 1. The organization behind the page

**Who.** amazonaws.com belongs to Amazon.com, Inc. (Nasdaq: AMZN), through its cloud business, Amazon Web Services (AWS). The ownership evidence is direct ([domain-evidence.json](domain-evidence.json), checked Dec 15, 2026):

- The domain was registered in 2005 and is locked at both the registrar and the registry.
- It uses AWS's own name servers (awsdns), and its DNS zone names hostmaster.amazon.com as the contact.
- Its certificate is issued by Amazon's own certificate authority.
- All of its addresses are registered to Amazon.

**Business model.** Amazon has three segments: North America, International (retail, subscriptions and advertising) and AWS. AWS rents "compute, storage, database, and other services" to start-ups, enterprises, government agencies and academic institutions, mostly paid by use ([Amazon Form 10-K for 2025](https://www.sec.gov/Archives/edgar/data/1018724/000101872426000004/amzn-20251231.htm), filed Feb 2026).

**Financials.**

- **2025:** Amazon's net sales were $716.9 billion and net income $77.7 billion. AWS had sales of $128.7 billion (up 20%) and operating income of $45.6 billion. That is 18% of Amazon's sales but 57% of its $80.0 billion operating income ([Q4 and full-year 2025 results release](https://ir.aboutamazon.com/news-release/news-release-details/2026/Amazon-com-Announces-Fourth-Quarter-Results/default.aspx)).
- **Third quarter of 2026:** AWS sales grew 39% to $46.0 billion, with $17.8 billion in operating income ([Q3 2026 results, Oct 29, 2026](https://ir.aboutamazon.com/news-release/news-release-details/2026/Amazon-com-Announces-Third-Quarter-Results/)).
- **Employees:** about 1,576,000 at the end of 2025, for all of Amazon ([Amazon Form 10-K for 2025](https://www.sec.gov/Archives/edgar/data/1018724/000101872426000004/amzn-20251231.htm), filed Feb 2026).
- **Market capitalization:** about $2.75 trillion ([companiesmarketcap.com](https://companiesmarketcap.com/amazon/marketcap/), a secondary source, December 2026, read Dec 15, 2026).

**Scale.** Synergy Research puts AWS's share of the worldwide cloud infrastructure market at 26% in Q3 2026, ahead of Microsoft at 19% and Google at 16% ([Synergy Research, Oct 29, 2026](https://www.srgresearch.com/articles/cloud-market-growth-rate-surges-to-well-over-50-per-year-q3-revenues-reach-168-billion)). Names under amazonaws.com, such as storage buckets (s3.amazonaws.com), server hostnames and service endpoints, are what customers' software looks up. That is why the domain ranks near the top of DNS-based lists.

**Impact, positive and contested.**

- **Positive:** rented infrastructure lowered the cost of starting and scaling online services, from small start-ups to governments.
- **Concentration risk:** on Oct 19–20, 2025, an empty DNS record for DynamoDB's us-east-1 endpoint, caused by a "latent race condition" in automation, set off failures across many customers' services for about 14 hours ([AWS post-event summary](https://aws.amazon.com/message/101925/)).
- **Market power:** the UK Competition and Markets Authority found the infrastructure-as-a-service market "highly concentrated," with AWS and Microsoft each at 30–40% of UK supply in 2024. It recommended investigating both for "strategic market status" ([CMA final decision, Jul 31, 2025](https://assets.publishing.service.gov.uk/media/688b20e6ff8c05468cb7b120/summary_of_final_decision.pdf)).
- **Consumer practices:** at the parent level, Amazon agreed in September 2025 to pay $2.5 billion to settle FTC claims that it enrolled customers in Prime without clear consent and made cancelling hard. It did not admit wrongdoing ([Reuters, Sep 25, 2025](https://www.reuters.com/world/amazon-pay-25-billion-settle-prime-deception-allegations-2025-09-25/)).

**Mission and inferred motivation.** The 10-K says Amazon seeks "to be Earth's most customer-centric company." *Inference, not a stated fact:* AWS earns most of Amazon's operating profit, and cloud customers tend to stay once their systems are built on it. The public AWS site therefore has strong reasons to win new sign-ups ("Start free with AWS") and to identify the companies whose staff are browsing it.

## 2. What this domain is and what a visitor gets

**What this domain is.** amazonaws.com is the namespace of AWS's services, not a website. Customers' software reaches buckets, servers and APIs under names such as s3.amazonaws.com and dynamodb.us-east-1.amazonaws.com. Like ezviz7.com, its Tranco rank reflects machine lookups counted by DNS-based sources. That is interpretation, based on the [Tranco methodology](https://tranco-list.eu/methodology).

**What a visitor gets.** Typing amazonaws.com gives an immediate 301 redirect from an AWS load balancer (`awselb/2.0`) to `https://aws.amazon.com/`, the AWS sales and marketing home page. So the survey measured the AWS home page. s3.amazonaws.com likewise redirects to the S3 product page ([domain-evidence.json](domain-evidence.json)). The amazonaws.com redirect itself sends no HSTS header.

![Screenshot of the AWS home page at aws.amazon.com: navigation bar, the headline 'Scale with the largest, most extensive global infrastructure', and colored geometric shapes; no cookie banner](screenshot.png)

*What the survey browser saw at 1366×768 after the page settled. Copy of [raw/0004-amazonaws.com/screenshot.png](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/raw/0004-amazonaws.com/screenshot.png).*

## 3. Method and conditions

| Item | Value |
|---|---|
| Page | https://amazonaws.com/ (301) → https://aws.amazon.com/ (200) |
| Why this site | Rank 4 on [Tranco list Q2ZV4](https://tranco-list.eu/list/Q2ZV4/1000000) |
| When | Dec 15, 2026 1:34:28 PM CST to Dec 15, 2026 1:34:39 PM CST |
| Browser | chromium (Playwright, headless) 160.0.8195.19; fresh profile; 1366×768; locale en-US; no clicks |
| User agent | `Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/160.0.8195.19 Safari/537.36 InternetSurveys/0.1.0 (+https://github.com/RichardKCollins/internet-surveys)` |
| Network | Datacenter-style network, likely behind a proxy with synthetic DNS (198.18.x.x addresses). Timings and challenge rates are NOT representative of home users. Exit address checked at the start of the run with https://ifconfig.co/json: United States (Texas), AS13335 CLOUDFLARENET. **Not representative of a home user.** |
| Sample | One visit, one page, one moment |
| Tool | internet-surveys 0.1.0, commit `d89881ce7493` |
| Survey data | [compare.html](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/compare.html) · [results.jsonl](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/results.jsonl) (record n=4) |

## 4. Weight and composition

| Request class | Requests | Transferred bytes |
|---|---|---|
| image | 53 | 15,065,544 |
| script | 55 | 6,031,666 |
| fetch/xhr | 98 | 3,038,567 |
| other | 2 | 903,945 |
| stylesheet | 14 | 341,415 |
| font | 4 | 284,771 |
| document | 3 | 73,290 |
| beacon | 61 | 19,681 |
| **Total** | 290 | 25,758,879 |

| Measure | Value |
|---|---|
| Transferred (compressed bodies, headers excluded) | 25,758,879 bytes |
| Decoded | 53,903,344 bytes |
| JavaScript transferred / decoded | 6,031,932 / 26,241,519 bytes (23.4% of transferred) |
| JavaScript parsed in main frame / never executed | 26,184,697 chars / 43.6% |
| Images transferred | 15,065,544 bytes |
| Failed requests | 1 |
| Protocols | http/2.0: 263, blob: 21, http/1.1: 6 |
| DOM elements / scripts / iframes / images | 2,319 / 34 / 1 / 33 |
| Visible text | 5,463 characters, 836 words |
| Transferred bytes per visible word | 30,812.1 |

This was the heaviest page so far: 290 requests, 25.8 MB transferred and 53.9 MB after decompression, for 836 words of visible text. That is about 31 KB per word.

- **Images:** 15.1 MB. PNG responses alone total 14.2 MB, the largest 1.0–1.8 MB each, from d1.awsstatic.com (re:Invent cards, "compass" customer stories, navigation promos).
- **Scripts:** 6.0 MB transferred (26.2 MB decoded). Two builds of the same "hero-image" template script, with different hashes, were both loaded, at about 1.2 MB each.
- **Animation:** a 2.0 MB interactive animation file (Rive format).

Nearly all bytes come from Amazon's own other domains (awsstatic.com and others), which count as third-party by registrable domain but same organization.

## 5. Timing

| Milestone (ms from navigation start) | ms |
|---|---|
| Redirects (HAR time of 3xx responses) | 140 |
| Navigation start to final-document fetch (redirects and setup) | 80 |
| First byte of final document, including redirects | 752 |
| First byte of final document, from its own fetch start | 672 |
| First contentful paint | 1,784 |
| Largest contentful paint (element: H1) | 5,824 |
| DOMContentLoaded | 2,225 |
| Load event | 2,365 |
| Long tasks, total | 2,336 |
| Cumulative layout shift | 0.0 |
| Timeouts | none |

The redirect took 80 ms. The AWS page's first byte came 672 ms after its own request started, and first content appeared at 1.8 s. The largest content element appeared at 5.8 s, well after the load event (2.4 s), because the large images and animations keep arriving.

## 6. Cookies before any choice

19 cookies were in the browser after the page settled, before any click: 17 first-party and 2 third-party (2 from other organizations). 12 live more than 30 days; the longest lives 400 days. 6 lack the Secure flag; 7 are SameSite=None. localStorage keys: 6. Each row was checked against the Set-Cookie headers in the HAR and the browser cookie store ([meta.json](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/raw/0004-amazonaws.com/meta.json)).

| Cookie | Domain | Party | Organization | Lifetime (days) | Secure | HttpOnly | SameSite (as sent) | Times set |
|---|---|---|---|---|---|---|---|---|
| `aws-vid` | .aws.amazon.com | first | Amazon | 400 | yes | no | not set | 0 |
| `kndctr_7742037254C95E840A4C98A6_AdobeOrg_identit` | .amazon.com | first | Amazon | 395 | yes | no | not set | 0 |
| `aws-target-data` | .amazon.com | first | Amazon | 390 | yes | no | not set | 0 |
| `aws-priv` | .aws.amazon.com | first | Amazon | 365 | yes | no | not set | 5 |
| `aws-target-visitor-id` | .amazon.com | first | Amazon | 365 | yes | no | not set | 0 |
| `AMCV_7742037254C95E840A4C98A6%40AdobeOrg` | .amazon.com | first | Amazon | 365 | no | no | not set | 0 |
| `_mkto_trk` | .aws.amazon.com | first | Amazon | 365 | no | no | not set | 0 |
| `awsd2c-token` | .aws.amazon.com | first | Amazon | 365 | yes | no | None | 2 |
| `aws-token-a` | .aws.amazon.com | first | Amazon | 365 | yes | no | None | 9 |
| `kndctr_7742037254C95E840A4C98A6_AdobeOrg_consent` | .amazon.com | first | Amazon | 180 | yes | no | not set | 0 |
| `awsccc` | .aws.amazon.com | first | Amazon | 1 | yes | no | not set | 0 |
| `aws-target-session-id` | .amazon.com | first | Amazon | 0.0 | yes | no | not set | 0 |
| `kndctr_7742037254C95E840A4C98A6_AdobeOrg_cluster` | .amazon.com | first | Amazon | 0.0 | yes | no | not set | 0 |
| `aws_lang` | .amazon.com | first | Amazon | session | no | no | not set | 1 |
| `AMCVS_7742037254C95E840A4C98A6%40AdobeOrg` | .amazon.com | first | Amazon | session | no | no | not set | 0 |
| `aws-mkto-trk` | .amazon.com | first | Amazon | session | no | no | not set | 4 |
| `s_cc` | .amazon.com | first | Amazon | session | no | no | not set | 0 |
| `demdex` | .demdex.net | third-other-org | Adobe | 180 | yes | no | None | 2 |
| `dpm` | .dpm.demdex.net | third-other-org | Adobe | 180 | yes | no | None | 1 |

19 cookies were set before any choice. No consent banner was shown to this US visitor.

- Most are first-party cookies on .amazon.com: Adobe Analytics (`s_cc`, `AMCV_…`), Adobe Experience Platform (`kndctr_…`), Adobe Target personalization (`aws-target-visitor-id`, `aws-target-data`), Marketo lead tracking (`_mkto_trk`, `aws-mkto-trk`), and AWS's own visitor and advertising tokens (`aws-vid`, `aws-token-a`, `awsd2c-token`).
- Two third-party cookies come from Adobe Audience Manager (`demdex`, `dpm`), with 180-day lifetimes.
- **Cookie sync.** The visitor ID was passed to Adobe Advertising Cloud (cm.everesttech.net). That server sent `everest_g_v2` with a two-year expiry, but the browser did not keep it, because it lacked the SameSite=None attribute needed for a third-party cookie.

## 7. Telemetry requests

61 requests (19,681 bytes) were classed as beacons or telemetry: the browser ping type, collector-like paths, or empty 204 replies.

| Endpoint | Requests |
|---|---|
| `d2c.aws.amazon.com/csds/collector/v1/events/batch` | 39 |
| `insights.builderprofile.aws.dev/v1/events` | 3 |
| `112-tzm-766.mktoresp.com/webevents/visitWebPage` | 1 |
| `d2c.aws.amazon.com/csds/v2/metrics` | 1 |
| `amazonwebservices.d2.sc.omtrdc.net/b/ss/awsamazonallprod1/1/JS-2.22.0/s26717694527558` | 1 |
| `amazonwebservices.d2.sc.omtrdc.net/b/ss/awsamazonallprod1/1/JS-2.22.0/s26767291063764` | 1 |
| `amazonwebservices.d2.sc.omtrdc.net/b/ss/awsamazonallprod1/1/JS-2.22.0/s24192519389450` | 1 |
| `amazonwebservices.d2.sc.omtrdc.net/b/ss/awsamazonallprod1/1/JS-2.22.0/s26412441184417` | 1 |
| `amazonwebservices.d2.sc.omtrdc.net/b/ss/awsamazonallprod1/1/JS-2.22.0/s25362741031513` | 1 |
| `edge.adobedc.net/ee/va6/v1/collect` | 1 |
| `amazonwebservices.d2.sc.omtrdc.net/b/ss/awsamazonallprod1/1/JS-2.22.0/s24592808450601` | 1 |
| `amazonwebservices.d2.sc.omtrdc.net/b/ss/awsamazonallprod1/1/JS-2.22.0/s27500736020235` | 1 |
| `amazonwebservices.d2.sc.omtrdc.net/b/ss/awsamazonallprod1/1/JS-2.22.0/s27237758504223` | 1 |
| `amazonwebservices.d2.sc.omtrdc.net/b/ss/awsamazonallprod1/1/JS-2.22.0/s26502393331462` | 1 |
| `amazonwebservices.d2.sc.omtrdc.net/b/ss/awsamazonallprod1/1/JS-2.22.0/s21294917441749` | 1 |
| `amazonwebservices.d2.sc.omtrdc.net/b/ss/awsamazonallprod1/1/JS-2.22.0/s22348314191886` | 1 |
| `amazonwebservices.d2.sc.omtrdc.net/b/ss/awsamazonallprod1/1/JS-2.22.0/s24706794419568` | 1 |
| `amazonwebservices.d2.sc.omtrdc.net/b/ss/awsamazonallprod1/1/JS-2.22.0/s25000778392889` | 1 |
| `amazonwebservices.d2.sc.omtrdc.net/b/ss/awsamazonallprod1/1/JS-2.22.0/s29316584010802` | 1 |
| `amazonwebservices.d2.sc.omtrdc.net/b/ss/awsamazonallprod1/1/JS-2.22.0/s29362917465515` | 1 |
| `amazonwebservices.d2.sc.omtrdc.net/b/ss/awsamazonallprod1/1/JS-2.22.0/s25750046753054` | 1 |

61 requests (21% of all) were telemetry:

- 39 event batches went to AWS's own collector (d2c.aws.amazon.com/csds/collector).
- 16 were Adobe Analytics beacons.
- Smaller numbers went to Marketo (visitWebPage), the AWS Builder ID insights endpoint, and Adobe Experience Platform.

The total was only 19.7 KB, but each request reports on the visit.

## 8. Security headers and HSTS

| Item | Observed |
|---|---|
| HTTPS / TLS | TLS 1.3 |
| Strict-Transport-Security on final document | `max-age=47304000; includeSubDomains` |
| HSTS on redirect responses | absent |
| Chromium HSTS preload list | not preloaded; list commit `1fad90b693`, checked Dec 15, 2026 1:43:18 PM CST |
| Content-Security-Policy | absent |
| Security headers present | strict-transport-security, x-frame-options, x-content-type-options |
| Client hints requested (Accept-CH) | none |
| Server header | Server |

aws.amazon.com sends HSTS for 547 days with includeSubDomains, but it is not in Chromium's preload list. It also sends X-Frame-Options and X-Content-Type-Options, but no Content-Security-Policy. The first hop (amazonaws.com → aws.amazon.com) sends no HSTS. There were 12 console errors:

- a 403 from the Shortbread cookie-consent API;
- a blocked CORS request to a marketing chatbot health check;
- telemetry configuration errors.

## 9. Machine-readability

| Item | Observed |
|---|---|
| Title / lang | Cloud Computing & AI Services - Amazon Web Services (AWS) / en-US |
| Meta description / canonical | yes / yes |
| OpenGraph tags / JSON-LD blocks / microdata items | 7 / 3 / 0 |
| JSON-LD types | ListItem (12), ItemList (2), WebSite (1), Organization (1), ImageObject (1) |
| RSS/Atom feeds | 0 |
| robots.txt | yes (3 sitemap lines) |
| Sitemap | sitemapindex (HTTP 200, 20 entries in first 512 KB) |
| security.txt with Contact | yes |
| ads.txt | no (0 records) |
| Links on the page | privacy: yes, terms: yes, license: no, cookies: yes, contact: yes, about: yes, accessibility: yes, api: no |

The page is good for machines: a meta description, a canonical link, 7 Open Graph tags, and JSON-LD (Organization, WebSite, ItemList). robots.txt lists 3 sitemaps, the sitemap is an index, and security.txt has a contact. Legal links include privacy, terms, cookies and accessibility.

## 10. Openness: walls, challenges, consent

| Classifier | Result (confidence) | Evidence |
|---|---|---|
| Login / registration / paywall | **open** (high) | no login redirect, password field, wall text or paywall marker |
| Bot challenge or block | **none** (high) | HTTP 200; text chars 5463 |
| Consent banner | **unclear** (low) | weak text: cookie (settings\|preferences\|policy\|notice); weak text: your privacy choices; vendor: AWS Shortbread (cookie consent); CMP loaded but no banner text in main-document innerText |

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

No login wall, no challenge. Consent was classed *unclear* and checked by hand against the screenshot: no banner appeared. AWS's consent library, "Shortbread" (cookie `awsccc`), loaded and logged "checkForCookieConsent." Its API answered 403. The page offers "Cookie Preferences" and "Your Privacy Choices" links at the bottom. In the EU or UK a banner would be expected, but this was not tested from there.

## 11. Technologies and third parties

| Technology | Categories | Evidence |
|---|---|---|
| AWS Shortbread (cookie consent) | Consent management | request https://prod.log.shortbread.aws.dev/1x1.png?severity=info&message=checkForCookieConsent&payload=%7B%22timestamp%22%3A179; cookie awsccc |
| Adobe Advertising Cloud | Advertising | request https://cm.everesttech.net/cm/dd?d_uuid=58087721291829354808261055149239724621 |
| Adobe Analytics | Analytics | request https://amazonwebservices.d2.sc.omtrdc.net/id?d_visid_ver=4.4.0&d_fieldgroup=A&mcorgid=7742037254C95E840A4C98A6%40AdobeO; cookie s_cc; global AppMeasurement,s_c_il |
| Adobe Audience Manager | Data management platform, Advertising | request https://dpm.demdex.net/id?d_visid_ver=4.4.0&d_fieldgroup=MC&d_rtbd=json&d_ver=2&d_orgid=7742037254C95E840A4C98A6%40Adobe; cookie demdex |
| Adobe Experience Platform Web SDK | Analytics, Customer data platform | request https://edge.adobedc.net/ee/v1/privacy/set-consent?configId=391977e8-1cda-4370-9374-2ce9b691cf05&requestId=bb511624-dfb9; cookie kndctr_7742037254C95E840A4C98A6_AdobeOrg_identity |
| Adobe Target | A/B testing, Personalization | request https://amazonwebservicesinc.tt.omtrdc.net/rest/v1/delivery?client=amazonwebservicesinc&sessionId=2efd42cd-5c03-402d-a90 |
| Amazon CloudFront | CDN | header x-amz-cf-id: C_PoX7Wsm4c-9o3r_4z2W8G_uXukiTQa9P8aJv2bNJJjyl25w_6_0Q== |
| CLRT (clrt.ai) | Analytics | request https://8810.clrt.ai/9b80aa69f632165ef1caa9c242416f97?isIgnored=false |
| Marketo | Marketing automation | request https://112-tzm-766.mktoresp.com/webevents/visitWebPage?_mchNc=1797363270958&_mchCn=&_mchId=112-TZM-766&_mchTk=_mch-aws.; cookie _mkto_trk; global Munchkin |
| React | JavaScript framework | html …data-reactroot… |
| jQuery | JavaScript library | global jQuery |

Third parties: 11 registrable domains, 213 requests, 25,651,422 bytes. Same organization as the final page's domain (amazon.com): 5 domains (179 requests). Other or unknown organizations: 6 domains (34 requests): omtrdc.net, adobedc.net, demdex.net, everesttech.net, clrt.ai, mktoresp.com.

Signatures added during this check: Adobe Audience Manager, Adobe Advertising Cloud, Adobe Target, AWS Shortbread, and CLRT (clrt.ai), an analytics endpoint whose operator we could not identify. The organization map now treats api.aws, aws.dev, a2z.com and awsstatic.com as Amazon, and lists Adobe's domains.

## 12. Interpretation: the page and the business model

**Interpretation.** The following connects the measurements to the organization's business model. It is reasoning, not measurement.

- **A sales funnel on a machine domain.** A name that exists for software is redirected to a marketing page. That page then runs Adobe's full marketing stack (analytics, audience management, ad-platform sync, personalization) plus Marketo lead tracking. That fits a business where identifying and converting companies is worth a great deal. This is interpretation.
- **Weight as a statement.** 25 MB of mostly decorative imagery under the headline "Scale with the largest, most extensive global infrastructure" costs the visitor time and data, but little for a company that owns the CDN.
- **Consent by geography.** Without a banner for a US visitor, tracking starts on load. That is legal in most US states, but it contrasts with the "Your Privacy Choices" link on the same page.

## 13. Recommendations

- Serve compressed modern image formats (WebP or AVIF) at display size, and lazy-load images below the first screen. The PNGs alone are 14 MB.
- Load one build of the 1.2 MB hero-image script, not two.
- Send HSTS on the amazonaws.com redirect, and consider preloading.
- Add a Content-Security-Policy, at least in report-only mode.
- Honor Global Privacy Control, and defer Adobe Audience Manager and ad-platform syncs until the visitor chooses.

### What is already good

- A clean single redirect, full machine-readable metadata, sitemaps, security.txt, clear legal links, and no wall or challenge.

## 14. Limitations

- One sample: one visit, from one network, at one moment.
- Transferred bytes are compressed bodies as Playwright's HAR reports them; HTTP header bytes are not counted.
- The exit was a datacenter-style network (CLOUDFLARENET, United States). Timings, consent and bot treatment can differ at home and in other countries.
- Organization ownership comes from an editable hand-made map; domains not in it count as other or unknown organizations.
- Request bodies are not stored, so what beacons carried in their bodies is unknown.
- JavaScript coverage is for the main frame only and counts characters.
- **US exit.** The visit came from a US exit through Cloudflare (AS13335). Consent behavior in other countries is untested.
- **Box network.** This box gets no reply to plain http:// from most hosts (example.com, neverssl.com, google.com), but amazonaws.com answered over port 80. See [domain-evidence.json](domain-evidence.json).
- **Unidentified operator.** We could not identify the operator of clrt.ai.
- **Figures.** Financial figures are Amazon-wide unless they are labeled AWS.

## 15. Files and evidence

| File | What it is |
|---|---|
| [survey.json](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/survey.json) | Survey metadata: time, list, browser, user agent, exit network |
| [results.jsonl](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/results.jsonl) · [results.parquet](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/results.parquet) · [survey.sqlite](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/survey.sqlite) | Canonical record and derived tables |
| [raw/0004-amazonaws.com/har.json.gz](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/raw/0004-amazonaws.com/har.json.gz) | Every request and response header (bodies omitted) |
| [meta.json](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/raw/0004-amazonaws.com/meta.json) · [site.json](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/raw/0004-amazonaws.com/site.json) | Page record; robots.txt, sitemap, security.txt, ads.txt fetches |
| [page.html.gz](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/raw/0004-amazonaws.com/page.html.gz) · [text.txt.gz](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/raw/0004-amazonaws.com/text.txt.gz) | Rendered HTML and visible text |
| [domain-evidence.json](domain-evidence.json) | RDAP, public DNS, IP registry, TLS certificates and HTTP probes for amazonaws.com, www and s3.amazonaws.com |

Raw files are third-party material kept as research evidence, not under CC BY; see [RAW-DATA-NOTICE.md](../../RAW-DATA-NOTICE.md).

Internet Surveys, The Internet Foundation. Text and data: CC BY 4.0. Code: MIT. The screenshot is a copy of the site's page, kept for review; its content belongs to the site.
