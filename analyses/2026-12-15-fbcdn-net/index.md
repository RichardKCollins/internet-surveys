Internet Surveys · Analysis

# fbcdn.net: Meta's media delivery domain, closed to every crawler by robots.txt

Richard Collins, The Internet Foundation, with GrokBot · Written December 15, 2026 · Text and data: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

Part of *Internet Surveys*, an open tool that records what a page sends to a first-time visitor: a fresh browser, no history, no clicks, no consent given or refused. These are observations from one visit, to be checked, not verdicts. Broader surveys are a hope, not a promise. Sections marked **Interpretation** go beyond the measurements.

## 1. The organization behind the page

**Who.** fbcdn.net is Meta Platforms, Inc.'s content delivery domain. The ownership evidence is direct ([domain-evidence.json](domain-evidence.json), checked Dec 15, 2026):

- The domain was registered on May 3, 2007, through RegistrarSafe, LLC, the registrar that also holds facebook.com. It is locked at both the registrar and the registry.
- It uses Meta's own name servers (a–d.ns.facebook.com).
- Its TLS certificate names "Meta Platforms, Inc., Menlo Park" and also covers fbsbx.com. The certificate on static.xx.fbcdn.net is the same wildcard that covers *.facebook.com and messenger.com.
- Its IPv6 addresses are in 2a03:2880::/29, which is registered to Meta Platforms Ireland Limited (RIPE).
- www.fbcdn.net is a CNAME for www.facebook.com.

**What it is for.** Meta describes the "Facebook Content Distribution Network (FBCDN)" as the system that "delivers photos and videos to people who use Facebook", built from layers of caches over its storage systems ([Meta Research, Apr 7, 2016](https://research.facebook.com/blog/2016/4/the-evolution-of-advanced-caching-in-the-facebook-cdn/)). Host names such as static.xx.fbcdn.net (page code and styles) and scontent.xx.fbcdn.net (user photos and video) carry that traffic. Every Facebook and Instagram page view pulls from them, which is why the domain ranks #6 on Tranco even though nobody visits it as a website. Tranco's sources include DNS-based popularity, so infrastructure domains rank high ([Tranco](https://tranco-list.eu/)).

**Company.** For Meta's business model, financials, scale, regulatory record and mission, see [the facebook.com analysis](../2026-12-15-facebook-com/). Its headline figures: 2025 revenue $201.0 billion, "substantially all" from advertising ([Meta Form 10-K for 2025](https://www.sec.gov/Archives/edgar/data/1326801/000162828026003942/meta-20251231.htm)), and 3.64 billion daily active people across its apps in September 2026 ([Q3 2026 results, Oct 21, 2026](https://investor.atmeta.com/investor-news/press-release-details/2026/Meta-Reports-Third-Quarter-2026-Results/)).

**Inferred motivation** (*inference, not a stated fact*): a separate media domain is standard engineering for speed and caching, and it keeps facebook.com cookies off media requests. Keeping all crawlers off its root also keeps the photos and video that people post, which are the content of Meta's ad business, from being indexed or collected outside Meta's apps.

## 2. What this domain is and what a visitor gets

**What happened.** The survey did not visit the page. fbcdn.net's robots.txt (3,400 bytes, 184 lines, 37 user-agent groups) disallows `/` for `User-agent: *`. Our crawler identifies itself as InternetSurveys, is not named, and so is excluded. The engine recorded `page_kind = robots-excluded`. The HTTP probes in the domain-evidence check, the sitemap, security.txt and ads.txt were skipped for the same reason. Public DNS, RDAP, IP registry and TLS certificates are not page fetches, so they were recorded.

**What the policy says** ([robots-matrix.json](robots-matrix.json), a policy table with the file's size and SHA-256; checked Dec 15, 2026):

- It opens with the same notice as facebook.com: "Collection of data on Facebook through automated means is prohibited unless you have express written permission from Facebook…".
- **No crawler may fetch the root page.** This differs from facebook.com, which allows 19 named search and preview crawlers onto `/`.
- **21 named crawlers may fetch three paths only:** `/map_tile.php`, `/static_map.php` and `/security/hsts-pixel.gif`. These include Googlebot (and its image, video and news crawlers), Bingbot, msnbot, Applebot, DuckDuckBot, Slurp, Seznam, Teoma, LinkedIn, Pinterest, Twitter, Telegram, Discord, Meta's own facebookexternalhit, and the SEO tools Screaming Frog, Lumar and DeepCrawl.
- **Refused everywhere:** GPTBot, ClaudeBot, PerplexityBot, Google-Extended, Applebot-Extended, Amazonbot, Brightbot, a token named `__usage_ai-training`, Yandex, PetalBot, Yeti, Scrapy, UptimeRobot, Viber and YaK, plus every unnamed agent.
- The sample photo path `/v/t39.30808-6/` and the code path `/rsrc.php/` are disallowed for every agent. As written, the policy keeps any media or code served from fbcdn.net itself out of every crawler's reach. Media on the scontent and static sub-hosts may have its own robots.txt; we did not check those files.

**Transport.** fbcdn.net is on Chromium's HSTS preload list (bulk-1-year entry, including subdomains), so browsers never use plain HTTP for it.

## 3. Method and conditions

| Item | Value |
|---|---|
| Page | https://fbcdn.net/ |
| Why this site | Rank 6 on [Tranco list Q2ZV4](https://tranco-list.eu/list/Q2ZV4/1000000) |
| When | Not visited (robots.txt disallows our agent); robots.txt and DNS checked Dec 15, 2026 1:54:21 PM CST |
| Browser | chromium (Playwright, headless) 160.0.8195.19; fresh profile; 1366×768; locale en-US; no clicks |
| User agent | `Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/160.0.8195.19 Safari/537.36 InternetSurveys/0.1.0 (+https://github.com/RichardKCollins/internet-surveys)` |
| Network | Datacenter-style network behind a proxy with synthetic DNS (198.18.x.x addresses). Exits via Cloudflare AS13335. Plain http:// (port 80) gets no reply from most hosts on this network. Timings and challenge rates are NOT representative of home users. Exit address checked at the start of the run with https://ifconfig.co/json: United States (Texas), AS13335 CLOUDFLARENET. **Not representative of a home user.** |
| Sample | One visit, one page, one moment |
| Tool | internet-surveys 0.1.0, commit `1ff808ca7329` |
| Survey data | [compare.html](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-from6/compare.html) · [results.jsonl](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-from6/results.jsonl) (record n=6) |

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

Not measured: the page was not visited. In structural terms fbcdn.net is a **delivery domain closed to every crawler by policy**. It is not meant to be browsed. Its contents are reachable only as embedded parts of Meta's own pages and apps.

## 5. Interpretation: the page and the business model

**Interpretation.** The following connects the measurements to the organization's business model. It is reasoning, not measurement.

- **Stricter than facebook.com.** facebook.com lets search and preview crawlers read its entry pages. fbcdn.net lets them reach only map images and an HSTS test pixel. That fits a design where Meta's pages are the only front door to the media. Search engines can index pages that link to photos, but cannot crawl the photo host itself. This is interpretation.
- **Infrastructure in a top-sites list.** Like amazonaws.com, fbcdn.net is in the top 10 because of the traffic it carries, not because people go there. A top-sites survey has to separate "places people visit" from "infrastructure every visit touches", or it will measure the wrong thing.
- **Cookies and domains.** Serving media from a separate domain is the usual way to keep facebook.com's cookies off image requests. We could not observe this domain's cookie behavior here.
- **Richard Collins's view** (opinion, not a finding): cookies began as an ad hoc, ad-driven mechanism that a few companies introduced and everyone else had to live with, including countless hand-written cookie challenges and no clear system-wide decision. A question for the data to test: in the pages that embed fbcdn.net, how many cookies and consent steps does a first-time visitor meet, and how many of them serve advertising?

## 6. Recommendations

- **For Meta:** publish a short human-readable page at fbcdn.net/ that says what the domain is and who runs it, instead of leaving it blank to robots. Publish security.txt at a path robots.txt allows.
- **For this project:** add a "domain role" label (website, CDN, API, DNS, tracking) to the organization map, so later reports can group infrastructure domains such as fbcdn.net, amazonaws.com, gstatic.com and akamai.net apart from visited sites. Measure fbcdn.net where it really appears: as a third party inside the pages that use it.

## 7. Limitations

- One sample: one visit, from one network, at one moment.
- Transferred bytes are compressed bodies as Playwright's HAR reports them; HTTP header bytes are not counted.
- The exit was a datacenter-style network (CLOUDFLARENET, United States). Timings, consent and bot treatment can differ at home and in other countries.
- Organization ownership comes from an editable hand-made map; domains not in it count as other or unknown organizations.
- Request bodies are not stored, so what beacons carried in their bodies is unknown.
- JavaScript coverage is for the main frame only and counts characters.
- **Not visited.** Nothing about the page itself (weight, cookies, headers) was measured.
- **Policy table.** It covers 6 sample paths for each named agent, matched under RFC 9309, the same matcher the engine uses. Real crawlers may interpret edge cases differently.
- **Sub-hosts.** Only fbcdn.net/robots.txt was read. static.xx and scontent.xx may publish different files.
- **Box network.** DNS and certificate checks came from this box, which exits via Cloudflare AS13335. Plain HTTP (port 80) does not work from this box.

## 8. Files and evidence

| File | What it is |
|---|---|
| [survey.json](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-from6/survey.json) | Survey metadata: time, list, browser, user agent, exit network |
| [results.jsonl](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-from6/results.jsonl) · [results.parquet](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-from6/results.parquet) · [survey.sqlite](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-from6/survey.sqlite) | Canonical record and derived tables |
| [meta.json](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-from6/raw/0006-fbcdn.net/meta.json) · [site.json](../../data/2026-12-15-grokbot-box-tranco-Q2ZV4-from6/raw/0006-fbcdn.net/site.json) | Page record; robots.txt, sitemap, security.txt, ads.txt fetches |
| [robots-matrix.json](robots-matrix.json) | fbcdn.net robots.txt as a policy table: size, SHA-256, notice, 37 agent groups, allowed/disallowed for 6 sample paths (python tools/robots_matrix.py) |
| [domain-evidence.json](domain-evidence.json) | RDAP, public DNS, IP registry and TLS certificates for fbcdn.net, www, static.xx and scontent.xx; HTTP probes skipped because robots.txt disallows them |

Raw files are third-party material kept as research evidence, not under CC BY; see [RAW-DATA-NOTICE.md](../../RAW-DATA-NOTICE.md).

Internet Surveys, The Internet Foundation. Text and data: CC BY 4.0. Code: MIT. The screenshot is a copy of the site's page, kept for review; its content belongs to the site.
