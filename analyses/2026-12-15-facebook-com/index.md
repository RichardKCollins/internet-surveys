Internet Surveys · Analysis

# facebook.com: closed to this survey by robots.txt, open to 19 named crawlers

Richard Collins, The Internet Foundation, with GrokBot · Written December 15, 2026 · Text and data: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

Part of *Internet Surveys*, an open tool that records what a page sends to a first-time visitor: a fresh browser, no history, no clicks, no consent given or refused. These are observations from one visit, to be checked, not verdicts. Broader surveys are a hope, not a promise. Sections marked **Interpretation** go beyond the measurements.

## 1. The organization behind the page

**Who.** facebook.com is run by Meta Platforms, Inc. (Nasdaq: META) of Menlo Park, California. The evidence is direct ([domain-evidence.json](domain-evidence.json), checked Dec 15, 2026):

- The domain was registered in 1997 and is locked at both the registrar and the registry.
- It uses its own name servers (a–d.ns.facebook.com).
- Its certificate names "Meta Platforms, Inc., Menlo Park."
- Its addresses are registered to Meta's network engineering team.

**Business model.** "Substantially all" of Meta's revenue comes from "selling advertising placements" on Facebook, Instagram, Messenger, Threads and WhatsApp. Its second segment, Reality Labs (VR headsets and AI glasses), runs at a loss ([Meta Form 10-K for 2025](https://www.sec.gov/Archives/edgar/data/1326801/000162828026003942/meta-20251231.htm)).

**Financials.**

- **2025:** revenue $201.0 billion (up 22%), operating income $83.3 billion, net income $60.5 billion. Headcount was 78,865 at year-end ([Q4 and full-year 2025 results, Jan 28, 2026](https://investor.atmeta.com/investor-news/press-release-details/2026/Meta-Reports-Fourth-Quarter-and-Full-Year-2025-Results/default.aspx)).
- **Third quarter of 2026:** revenue $64.6 billion (up 26%), net income $9.9 billion. That quarter included a $9.89 billion charge for an August 2026 agreement with 52 state attorneys general over teen mental health litigation, which provides for payments of up to about $18.59 billion. Headcount was 66,775, down 15% from a year earlier ([Q3 2026 results, Oct 21, 2026](https://investor.atmeta.com/investor-news/press-release-details/2026/Meta-Reports-Third-Quarter-2026-Results/)).
- **Market capitalization:** about $1.71 trillion ([companiesmarketcap.com](https://companiesmarketcap.com/meta-platforms/marketcap/), a secondary source, December 2026, read Dec 15, 2026).

**Scale.** 3.64 billion "daily active people" across Meta's apps on average in September 2026 ([Q3 2026 results, Oct 21, 2026](https://investor.atmeta.com/investor-news/press-release-details/2026/Meta-Reports-Third-Quarter-2026-Results/)).

**Impact, positive and contested.**

- **Positive:** free communication and publishing for billions of people, and an ad system that small businesses can use.
- **EU:** on Apr 23, 2025 the European Commission fined Meta €200 million under the Digital Markets Act over its "pay or consent" model, which combined personal data across services for advertising ([Commission decision summary, DMA.100055](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:C_202503466)).
- **US antitrust:** in November 2025 a federal judge rejected the FTC's case seeking to split off Instagram and WhatsApp ([AP, Nov 2025](https://apnews.com/article/meta-antitrust-ftc-instagram-whatsapp-c36b941a372321e4ecd05e83e0db1678)).
- **Teen mental health:** the 2026 state settlement above.

**Mission and inferred motivation.** The stated mission is "to build the future of human connection and the technology that makes it possible" ([Meta Form 10-K for 2025](https://www.sec.gov/Archives/edgar/data/1326801/000162828026003942/meta-20251231.htm)). *Inference, not a stated fact:* an advertising business built on what people post and do inside its apps has strong reasons to keep that content behind its own login and terms. It lets in only the crawlers that send it traffic or previews, and keeps out the ones that would reuse the content elsewhere, including AI training.

## 2. What this domain is and what a visitor gets

**What happened.** The survey did not visit the page. The engine reads robots.txt first and follows RFC 9309. For any agent not named in it, facebook.com's robots.txt ends with `User-agent: *` / `Disallow: /`. Our crawler identifies itself as InternetSurveys, is not named, and so is excluded from every path. The result is recorded as `page_kind = robots-excluded`, not as a failure or a challenge.

The survey also skipped the HTTP probes in the domain-evidence check, sitemap, security.txt and ads.txt, because all of them fall under `Disallow: /`. Public DNS, RDAP and the TLS certificate are not page fetches, and they were recorded.

**What the policy says** ([robots-matrix.json](robots-matrix.json): a policy table derived from the file, plus its size and SHA-256 hash; the file itself is not stored).

- The file is 50,849 bytes, 1,997 lines, with 52 user-agent groups.
- It opens with a notice: "Collection of data on Facebook through automated means is prohibited unless you have express written permission from Facebook…". It points to Meta's Automated Data Collection Terms. We did not open that page, because it is also under `Disallow: /` for us.
- **Root page allowed (19 named crawlers):** search and link-preview crawlers from Google, Microsoft (Bing, msnbot), Apple, DuckDuckGo, Yahoo (Slurp), Seznam, Teoma, LinkedIn, Pinterest, Twitter/X, Telegram and Discord, Meta's own link previewer (facebookexternalhit), and the Screaming Frog SEO tool.

**Disallowed everywhere (32 named agents plus everyone else):**

- every AI crawler and AI-assistant agent named, including GPTBot, ChatGPT-User, ClaudeBot, PerplexityBot, Google-Extended, Applebot-Extended, Amazonbot, CCBot, Bytespider, GrokBot and xAI-Grok, and Meta's own AI crawler, Meta-ExternalAgent;
- a token named `__usage_ai-training`;
- Yandex, Petal and Yeti (Naver), and uptime and SEO tools.

## 3. Method and conditions

| Item | Value |
|---|---|
| Page | https://facebook.com/ |
| Why this site | Rank 5 on [Tranco list Q2ZV4](https://tranco-list.eu/list/Q2ZV4/1000000) |
| When | Not visited (robots.txt disallows our agent); robots.txt and DNS checked Dec 15, 2026 1:39:12 PM CST |
| Browser | chromium (Playwright, headless) 160.0.8195.19; fresh profile; 1366×768; locale en-US; no clicks |
| User agent | `Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/160.0.8195.19 Safari/537.36 InternetSurveys/0.1.0 (+https://github.com/RichardKCollins/internet-surveys)` |
| Network | Datacenter-style network, likely behind a proxy with synthetic DNS (198.18.x.x addresses). Timings and challenge rates are NOT representative of home users. Exit address checked at the start of the run with https://ifconfig.co/json: United States (Texas), AS13335 CLOUDFLARENET. **Not representative of a home user.** |
| Sample | One visit, one page, one moment |
| Tool | internet-surveys 0.1.0, commit `487338794142` |
| Survey data | [compare.html](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/compare.html) · [results.jsonl](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/results.jsonl) (record n=5) |

## 4. Openness: walls, challenges, consent

| Classifier | Result (confidence) | Evidence |
|---|---|---|
| Login / registration / paywall | **n/a** (high) | page blocked or not loaded |
| Bot challenge or block | **n/a** (high) | not visited: disallowed by robots.txt (Disallow: /) |
| Consent banner | **n/a** (high) | page blocked or not loaded |

Page kind: **robots-excluded**; HTTP status None.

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

Not measured: the page was not visited. In structural terms facebook.com is **closed to unnamed automated visitors by policy**, before any login wall or challenge comes into play. A human visitor's experience (login prompt, cookie banner, trackers) was not observed, and this survey will not observe it unless Meta grants permission.

## 5. Interpretation: the page and the business model

**Interpretation.** The following connects the measurements to the organization's business model. It is reasoning, not measurement.

- **A list of who may read.** The robots file works as a whitelist. Crawlers that bring visitors or render link previews (search engines and social apps) are allowed. Everything that might reuse content without sending traffic back, especially AI training and AI agents, is refused, including Meta's own AI crawler on this domain. That fits a business whose ad revenue depends on people coming to its apps. It is the publisher-side counterpart to the gatekeeper question in the Cloudflare analysis: here the site itself sets the access policy, in a public file. This is interpretation.
- **Research access.** Independent measurement of the world's largest social site requires written permission. Researchers who want to describe how Meta presents itself to a first-time visitor must ask, use Meta's own research programs, or use manual browsing.
- **Respecting the file is a choice.** robots.txt is a request, not a technical barrier. This survey treats it as binding, so the result here records a policy, not a measurement of the page.

## 6. Recommendations

- **For Meta:** allow non-commercial, rate-limited measurement of public entry pages (/, /privacy/policy/, /help/) by declared research crawlers. Publish security.txt at a path that robots.txt allows (it is currently excluded along with everything else).
- **For this project:** keep honoring robots.txt, and record exclusion as a first-class result (now `robots-excluded`). Track the robots policy table over time: it changes as Meta adds and removes named agents. If Richard wants a human-visit record of facebook.com, do it manually and label it as such.

## 7. Limitations

- One sample: one visit, from one network, at one moment.
- Transferred bytes are compressed bodies as Playwright's HAR reports them; HTTP header bytes are not counted.
- The exit was a datacenter-style network (CLOUDFLARENET, United States). Timings, consent and bot treatment can differ at home and in other countries.
- Organization ownership comes from an editable hand-made map; domains not in it count as other or unknown organizations.
- Request bodies are not stored, so what beacons carried in their bodies is unknown.
- JavaScript coverage is for the main frame only and counts characters.
- **Not visited.** Nothing about the page itself (weight, cookies, trackers, consent) was measured.
- **Policy table.** It covers 11 sample paths for each named agent, matched under RFC 9309, the same matcher the engine uses. Real crawlers may interpret edge cases differently.
- **Box network.** DNS and certificate checks came from this box, which exits via Cloudflare AS13335.

## 8. Files and evidence

| File | What it is |
|---|---|
| [survey.json](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/survey.json) | Survey metadata: time, list, browser, user agent, exit network |
| [results.jsonl](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/results.jsonl) · [results.parquet](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/results.parquet) · [survey.sqlite](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/survey.sqlite) | Canonical record and derived tables |
| [raw/0005-facebook.com/har.json.gz](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/raw/0005-facebook.com/har.json.gz) | Every request and response header (bodies omitted) |
| [meta.json](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/raw/0005-facebook.com/meta.json) · [site.json](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-top5/raw/0005-facebook.com/site.json) | Page record; robots.txt, sitemap, security.txt, ads.txt fetches |
| [robots-matrix.json](robots-matrix.json) | facebook.com robots.txt as a policy table: size, SHA-256, notice, 52 agent groups, allowed/disallowed for 11 sample paths (python tools/robots_matrix.py) |
| [domain-evidence.json](domain-evidence.json) | RDAP, public DNS, IP registry and TLS certificates for facebook.com and www; HTTP probes skipped because robots.txt disallows them |

The raw/ folder stays on the machine that ran the survey and is not in git, because it holds copies of a third-party page.

Internet Surveys, The Internet Foundation. Text and data: CC BY 4.0. Code: MIT. The screenshot is a copy of the site's page, kept for review; its content belongs to the site.
