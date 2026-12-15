Internet Surveys · Analysis

# ezviz7.com: the #3 domain on the Tranco list has no website

Richard Collins, The Internet Foundation, with GrokBot · Written December 15, 2026 · Text and data: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

Part of *Internet Surveys*, an open tool that records what a page sends to a first-time visitor: a fresh browser, no history, no clicks, no consent given or refused. These are observations from one visit, to be checked, not verdicts. Broader surveys are a hope, not a promise. Sections marked **Interpretation** go beyond the measurements.

## 1. The organization behind the page

**Who runs the domain (verified as far as public records allow).** The registry record does not name an owner. RDAP shows only the registrar, Alibaba Cloud Computing (Beijing) Co., Ltd. (HiChina). The domain was registered on Jan 13, 2014, and its name servers are dns11 and dns12.hichina.com. Three other records point to the EZVIZ group (all in [domain-evidence.json](domain-evidence.json), checked Dec 15, 2026):

- The certificate served for www.ezviz7.com and us.ezviz7.com names *Hangzhou Ezviz Software Co., Ltd.* It is a GlobalSign organization-validated certificate, which means the certificate authority checked the organization. It expired on Nov 11, 2020.
- The domain's mail policy (SPF) authorizes 115.236.50.29. APNIC records that address as assigned to *Hangzhou Hikvision Digital Technology Co., Ltd.* ([APNIC RDAP](https://rdap.apnic.net/ip/115.236.50.29)).
- www.ezviz7.com redirects to ezvizlife.com, whose current certificate names *Hangzhou Ezviz Network Co., Ltd.* That site in turn redirects to ezviz.com.

EZVIZ's annual report lists Hangzhou EZVIZ Software as a wholly owned subsidiary ([EZVIZ 2025 annual report](https://static.cninfo.com.cn/finalpage/2026-04-11/1225095309.PDF), published Apr 11, 2026). **Conclusion, with stated uncertainty:** ezviz7.com is almost certainly operated by Hangzhou EZVIZ Network Co., Ltd. (EZVIZ, 萤石网络), but no public registrant record says so directly.

**Ownership.** EZVIZ has been listed on Shanghai's STAR Market (688475) since 2022. At the end of 2025, Hikvision held 48.00% of its shares and Hangzhou Qianmo Qinghe Equity Investment Partnership held 32.00%. The report names the state-owned China Electronics Technology Group (CETC) as EZVIZ's actual controller ([EZVIZ 2025 annual report](https://static.cninfo.com.cn/finalpage/2026-04-11/1225095309.PDF), published Apr 11, 2026).

**Business model and financials (fiscal 2025, RMB).** EZVIZ sells home security cameras, smart locks and other devices, plus cloud services for them, mainly subscriptions such as cloud video storage and AI features ([EZVIZ 2025 annual report](https://static.cninfo.com.cn/finalpage/2026-04-11/1225095309.PDF), published Apr 11, 2026):

- Revenue: 5,901.2 million, up 8.44%.
- Net profit attributable to shareholders: 566.6 million, up 12.43%.
- Smart-home products: 4,663.1 million.
- Cloud platform services: 1,204.9 million, at a 71.05% gross margin.
- Outside China: 2,337.7 million, up 22.27%.
- Employees: 4,520 at year-end.
- Market capitalization: about RMB 25.2 billion ([stockanalysis.com](https://stockanalysis.com/quote/sha/688475/), a secondary source, read Dec 15, 2026).

**Scale.** At the end of 2025, the EZVIZ cloud had 367.6 million connected devices, 235.7 million registered users and 77.9 million monthly active users, served from more than 120 data sites worldwide ([EZVIZ 2025 annual report](https://static.cninfo.com.cn/finalpage/2026-04-11/1225095309.PDF), published Apr 11, 2026, operating data table, in units of 10,000).

**Impact, positive and contested.** EZVIZ brings low-cost cameras and remote viewing to many households. Its parent is contested:

- The US Commerce Department added Hikvision to the Entity List in 2019. The rule said the listed entities were "implicated in human rights violations and abuses" in Xinjiang ([84 FR 54002, Oct 9, 2019](https://www.federalregister.gov/documents/2019/10/09/2019-22210/addition-of-certain-entities-to-the-entity-list)).
- The FCC's Covered List includes Hikvision's video surveillance and telecommunications equipment, and the FCC applies those determinations to subsidiaries and affiliates. A 2025 FCC advisory lists both Hangzhou Ezviz Network and Hangzhou EZVIZ Software among the Hikvision affiliates that Hikvision itself disclosed ([FCC National Security Advisory DA 25-927, Oct 14, 2025](https://docs.fcc.gov/public/attachments/DA-25-927A1.txt)).

**Mission and inferred motivation.** The annual report states the aim to be "a world-leading smart visual IoT service provider" (translated from Chinese). *Inference, not a stated fact:* cloud services earn far higher margins than the devices, so the company has every reason to keep each device connected to its own cloud. Hundreds of millions of devices doing so could explain why an infrastructure domain ranks among the world's top three.

## 2. What this domain is and what a visitor gets

**What a visitor gets: no page at all.** Each address below gets a different result:

- **ezviz7.com** (the name on the list) has no address in public DNS. Google Public DNS answers "no error, no data" for A, AAAA and CNAME (`dns_public` in results.jsonl; [domain-evidence.json](domain-evidence.json)). A home browser would report that the name cannot be resolved. This survey box reported `ERR_CONNECTION_CLOSED` instead, which is an artifact of the box (see Limitations).
- **www.ezviz7.com** resolves through us.ezviz7.com to an Amazon load balancer in Amazon's US East (Northern Virginia) region, us-east-1 (Amazon addresses per RDAP). It presents a certificate that expired on Nov 11, 2020, so every current browser stops on a full-page security warning.
- A visitor who clicks past that warning gets a 302 redirect to `http://www.ezvizlife.com/`, which is unencrypted. That site then sends visitors to https://www.ezviz.com/. Those last steps were observed with a client that does not check certificates and does not follow redirects, not with the survey browser.

**Why it is #3.** Tranco averages five source rankings. Three of them, Cisco Umbrella, Cloudflare Radar and Farsight, rank domains by DNS lookups, and they include "infrastructural domains" as well as websites. Umbrella also adds the lookups of all subdomains into the parent domain's count ([Tranco methodology](https://tranco-list.eu/methodology), read Dec 15, 2026). ezviz7.com ranked between 3 and 7 on all 36 daily Tranco lists from Nov 9 to Dec 14, 2026 ([Tranco API](https://tranco-list.eu/api/ranks/domain/ezviz7.com)). *Interpretation:* the rank most likely measures EZVIZ cameras and apps looking up names under ezviz7.com. That is machine traffic, not people visiting a site. This survey did not observe device traffic, so this remains inference.

## 3. Method and conditions

| Item | Value |
|---|---|
| Page | https://ezviz7.com/ |
| Why this site | Rank 3 on [Tranco list Q2ZV4](https://tranco-list.eu/list/Q2ZV4/1000000) |
| When | Not recorded in meta.json (failed visit, engine before the fix); public DNS checked Dec 15, 2026 1:27:26 PM CST |
| Browser | chromium (Playwright, headless) 160.0.8195.19; fresh profile; 1366×768; locale en-US; no clicks |
| User agent | `Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/160.0.8195.19 Safari/537.36 InternetSurveys/0.1.0 (+https://github.com/RichardKCollins/internet-surveys)` |
| Network | Datacenter-style network, likely behind a proxy with synthetic DNS (198.18.x.x addresses). Timings and challenge rates are NOT representative of home users. Exit address checked at the start of the run with https://ifconfig.co/json: United States (Texas), AS13335 CLOUDFLARENET. **Not representative of a home user.** |
| Sample | One visit, one page, one moment |
| Tool | internet-surveys 0.1.0, commit `40448d54ecde` |
| Survey data | [compare.html](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/compare.html) · [results.jsonl](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/results.jsonl) (record n=3) |

## 4. Openness: walls, challenges, consent

| Classifier | Result (confidence) | Evidence |
|---|---|---|
| Login / registration / paywall | **n/a** (high) | page blocked or not loaded |
| Bot challenge or block | **not-loaded** (high) | attempt 2: Error: Page.goto: net::ERR_CONNECTION_CLOSED at https://ezviz7.com/; public DNS has no A/AAAA address for the host |
| Consent banner | **n/a** (high) | page blocked or not loaded |

Page kind: **not-loaded**; HTTP status None.

| Challenge detail | Value |
|---|---|
| Challenge vendor | — |
| Challenge type | — |
| Cleared by itself | — |
| Held (ms) | — |
| Ray ID or similar | — |
| Vendor names visible | — |
| Share of visible text naming a vendor | — |
| Share of first screen naming a vendor | — |

— means not applicable, or not recorded by the engine version used for this crawl.

The open/closed classifiers do not apply. There was no page. The engine records the reason with its evidence: the navigation error, plus "public DNS has no A/AAAA address for the host." It also leaves robots.txt, sitemap, security.txt and ads.txt as *unknown* rather than *absent*, because none of them could be fetched.

## 5. Interpretation: the page and the business model

**Interpretation.** The following connects the measurements to the organization's business model. It is reasoning, not measurement.

- **A top-ranked domain is not always a website.** A survey of "the top sites" that skips this would count EZVIZ's device cloud as a failed web page. The engine now records public DNS and tells "no address" apart from "connection failed," and the analysis labels the domain as infrastructure.
- **Neglected web face, active machine face.** The mail and DNS records are maintained (SOA serial from August 2026; RDAP last changed Dec 30, 2025). The only reachable web host, however, presents a certificate that expired six years ago and downgrades to plain HTTP. That pattern fits a company whose revenue comes from devices and subscriptions, not from visitors to this domain. This is interpretation.
- **Where it runs.** The web front for www.ezviz7.com sits on Amazon Web Services in the United States, while the company and its mail sit in Hangzhou. The survey cannot tell where device data is stored.

## 6. Recommendations

- **For EZVIZ:** either remove www.ezviz7.com or serve it with a valid certificate. Redirect over HTTPS, not to http://. Publish a short page or a security.txt on the domain saying what it is for and whom to contact about it.
- **For survey users:** flag infrastructure domains in top lists before counting "sites." Use `dns_public_has_address` and `page_kind` to separate "no website" from "website failed."
- **For list makers:** a label distinguishing websites from device or API domains would help people who read ranks as popularity with humans.

## 7. Limitations

- One sample: one visit, from one network, at one moment.
- Transferred bytes are compressed bodies as Playwright's HAR reports them; HTTP header bytes are not counted.
- The exit was a datacenter-style network (CLOUDFLARENET, United States). Timings, consent and bot treatment can differ at home and in other countries.
- Organization ownership comes from an editable hand-made map; domains not in it count as other or unknown organizations.
- Request bodies are not stored, so what beacons carried in their bodies is unknown.
- JavaScript coverage is for the main frame only and counts characters.
- **Box artifacts.** This box resolves every name to a synthetic proxy address and gets no reply to plain http:// (port 80) from most hosts. Control requests to neverssl.com, example.com and google.com also failed, although amazonaws.com later answered over port 80 ([domain-evidence.json](domain-evidence.json)). The browser's ERR_CONNECTION_CLOSED, is an artifact of the box, and the failed http:// probes cannot be trusted. The public DNS answer is the real result.
- **Ownership evidence.** The registrant is not public. Ownership rests on certificates (one expired in 2020), mail configuration, IP registry data and the company's own report.
- **Translation.** Figures from the Chinese-language annual report were read directly from the PDF tables; translations are ours.
- **Box network.** This box exits via Cloudflare AS13335.

## 8. Files and evidence

| File | What it is |
|---|---|
| [survey.json](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/survey.json) | Survey metadata: time, list, browser, user agent, exit network |
| [results.jsonl](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/results.jsonl) · [results.parquet](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/results.parquet) · [survey.sqlite](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/survey.sqlite) | Canonical record and derived tables |
| [raw/0003-ezviz7.com/har.json.gz](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/raw/0003-ezviz7.com/har.json.gz) | Every request and response header (bodies omitted) |
| [meta.json](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/raw/0003-ezviz7.com/meta.json) · [site.json](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/raw/0003-ezviz7.com/site.json) | Page record; robots.txt, sitemap, security.txt, ads.txt fetches |
| [domain-evidence.json](domain-evidence.json) | RDAP, public DNS, IP registry, TLS certificates and HTTP probes for ezviz7.com, www, us.ezviz7.com and www.ezvizlife.com (python tools/domain_evidence.py ezviz7.com ... us.ezviz7.com www.ezvizlife.com) |

Raw files are third-party material kept as research evidence, not under CC BY; see [RAW-DATA-NOTICE.md](../../RAW-DATA-NOTICE.md).

Internet Surveys, The Internet Foundation. Text and data: CC BY 4.0. Code: MIT. The screenshot is a copy of the site's page, kept for review; its content belongs to the site.
