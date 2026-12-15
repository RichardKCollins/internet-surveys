# internet-surveys

An open, plain-program web survey engine from The Internet Foundation.

Give it a list of URLs. For each one it opens a fresh headless Chromium browser,
loads the page the way a first-time visitor would (no clicks, no consent, no
login), and saves the evidence: every network request (HAR), the main document's
headers, cookies set before any interaction, performance timings, page structure,
the visible text, and a screenshot. A separate step classifies that saved
evidence with ordinary rules, so the rules can be improved and re-run without
visiting the sites again.

The aim is to gather evidence of how organizations put knowledge online: open or
closed, machine-readable or not, complete or not, and what it costs a visitor to
get to it. Analyses built on these surveys (for example "State of Internet Pages"
and "My View Of The Internet") are planned as separate projects. All of this is a
plan and a hope, not a promise; it is early work.

There are no AI or LLM calls anywhere in the pipeline. Unclear cases are written
to \`review.csv\` for a person to decide.

## Install on Debian (12 or 13) or Ubuntu

    git clone <repo-url> internet-surveys
    cd internet-surveys
    ./install-debian.sh          # apt packages, ./.venv, Chromium, runs unit tests
    nano config.toml             # describe your machine, network and location

## Run a survey

    . .venv/bin/activate

    # Option A: the current Tranco top sites list (records the list ID)
    python lists/tranco.py --top 100
    python -m isurvey.crawl --list lists/tranco-<ID>-top100.txt --config config.toml

    # Option B: your own list, one URL or domain per line, # for comments
    python -m isurvey.crawl --list mysites.txt --config config.toml

    # then, any number of times (no network needed except hstscheck):
    python -m isurvey.hstscheck data/<survey-id>   # optional: Chromium HSTS preload list check
    python -m isurvey.analyze data/<survey-id>     # results.jsonl (validated) + review.csv
    python -m isurvey.export  data/<survey-id>     # Parquet, SQLite, CSV tables
    python -m isurvey.compare data/<survey-id>     # compare.html: sortable, filterable table of all sites
    python -m isurvey.report  data/<survey-id>     # report.md and report.html summary

Useful flags for \`crawl\`: \`--limit N\` (first N URLs), \`--concurrency N\`,
\`--runner NAME\`, \`--resume data/<survey-id>\` (continue an interrupted run;
finished sites are skipped).

Tests: \`python -m unittest discover -s tests\` (offline) and \`tests/smoke.sh\` (3 live sites).

## Data formats

The canonical, lossless data is results.jsonl (one JSON record per site) with survey.json, both
validated against versioned JSON Schemas in [schema/](schema/). Parquet files, an SQLite database, CSV and
compare.html are generated from it for people and tools that compare many sites. See
[docs/DATA-FORMATS.md](docs/DATA-FORMATS.md) (with DuckDB and SQLite examples) and [docs/FIELDS.md](docs/FIELDS.md)
(every field with its type, unit, description and evidence path).

## What gets saved

    data/<date>-<runner>-<list>/
      survey.json      when, which list (and Tranco ID), runner machine/network/location, browser, user agent, settings
      urls.txt         the exact list used
      crawl.log        progress log
      errors.log       every failure, retry and skip (tab-separated)
      results.jsonl    one JSON record per site with all derived fields and classifier outputs
      results.csv      the same, flattened
      review.csv       low-confidence or unclear classifications, with screenshot path, for a person
      report.md/.html  factual summary tables
      raw/<nnnn>-<host>/
        meta.json      page-level record: status, redirect chain, main headers, TLS, cookies, timings, DOM stats, JSON-LD, globals, JS coverage
        site.json      robots.txt, sitemap, security.txt, ads.txt fetches
        har.json.gz    full network log (bodies omitted)
        page.html.gz   rendered HTML after load
        text.txt.gz    visible text (innerText)
        screenshot.png viewport screenshot (1366x768)

The survey id contains the date and the runner name, so surveys of the same list
from different machines and networks can be compared side by side.

## How it behaves (politeness)

- One page per site. Default concurrency 2, so at most two different sites at a time.
- Checks robots.txt for the token \`InternetSurveys\` before loading; disallowed URLs are skipped and logged.
- The user agent is Chromium's own headless string plus \`InternetSurveys/<version> (+project URL)\`. Set your own contact URL in config.toml.
- Timeouts: 30 s to DOMContentLoaded, 20 s more for load, 10 s for network idle, then 2 s settle. One retry on browser errors.

## Classifiers (isurvey/analyze.py)

Each returns a value, a confidence (high, medium, low) and the evidence.

- **Technologies**: matched against \`isurvey/signatures/technologies.json\`, a small signature set in a subset of the Wappalyzer format (request URLs, headers, cookie names, window globals, meta tags, HTML). The larger community Wappalyzer fork (enthec/webappanalyzer) is GPL-3.0, so it is not bundled; you may place its JSON files in \`isurvey/signatures/external/\` and they will be loaded too.
- **Consent banner**: known consent platforms plus banner phrases in the page text. A platform that loads without visible banner text is marked "unclear" for review (banners can be region-dependent or inside iframes and shadow DOM).
- **Bot challenge / block**: Cloudflare, DataDome, HUMAN/PerimeterX, Akamai, Imperva, AWS WAF, Kasada, generic captcha pages, unexplained 401/403/429/503, and nearly empty pages. The engine also records:
  - the vendor and challenge type (for example, Cloudflare "Just a moment" interstitial, Turnstile, or error 1020 block page);
  - whether the screen cleared by itself, and how long it held the visitor. When it detects a challenge, the crawler waits up to `challenge_wait_s` (no clicks) and saves `challenge.html.gz` and `challenge.png`;
  - the Ray ID or similar request id;
  - how much of the visible text and of the first screen names the vendor.

  Fixture tests are in `tests/test_challenges.py`.
- **Login, registration and paywalls**: login redirects, visible password fields on thin pages, wall phrases, JSON-LD \`isAccessibleForFree: false\`, known paywall vendors.

## Analyses

Written analyses that use survey data. Each is an observation to check, not a verdict. Each starts with "The organization behind the page": owner, business model, financials, scale, impact and mission, with cited sources and as-of dates. It then ties the page findings to the business model, labeled as interpretation. See the rules in [docs/ANALYSIS-GUIDE.md](docs/ANALYSIS-GUIDE.md).

- [google.com: what a first-time visitor receives (re-run, Dec 15, 2026)](analyses/2026-12-15-google-com/index.html) ([Markdown](analyses/2026-12-15-google-com/index.md)); the [first visit](analyses/2026-12-15-google-com/first-visit.html) is kept unchanged
- [One visit to cloudflare.com, and Cloudflare as gatekeeper (Dec 15, 2026)](analyses/2026-12-15-cloudflare-com/index.html) ([Markdown](analyses/2026-12-15-cloudflare-com/index.md))
- [ezviz7.com: the #3 domain on the Tranco list has no website (Dec 15, 2026)](analyses/2026-12-15-ezviz7-com/index.html) ([Markdown](analyses/2026-12-15-ezviz7-com/index.md)): an EZVIZ (Hikvision group) device-cloud domain
- [amazonaws.com: Amazon's cloud address space, and the 25 MB sales page a visitor gets (Dec 15, 2026)](analyses/2026-12-15-amazonaws-com/index.html) ([Markdown](analyses/2026-12-15-amazonaws-com/index.md))
- [facebook.com: closed to this survey by robots.txt, open to 19 named crawlers (Dec 15, 2026)](analyses/2026-12-15-facebook-com/index.html) ([Markdown](analyses/2026-12-15-facebook-com/index.md))
- [fbcdn.net: Meta's media delivery domain, closed to every crawler by robots.txt (Dec 15, 2026)](analyses/2026-12-15-fbcdn-net/index.html) ([Markdown](analyses/2026-12-15-fbcdn-net/index.md))

## Known limits

- Top lists include infrastructure domains (device clouds, APIs) that have no website. Each result records public DNS answers (`dns_public`), so "no address" can be told apart from "connection failed". When the owner of a domain is unclear, `python tools/domain_evidence.py <domain> <out.json> [hosts...]` collects RDAP, DNS, IP registry, certificate and HTTP evidence (HTTP probes honor robots.txt). `python tools/robots_matrix.py <robots URL> <out.json>` turns a robots.txt into a policy table (which named crawlers may fetch which paths) with its size and hash.
- Each survey records whether its runner gets replies to plain http:// test requests (`plain_http` in survey.json). Some networks block port 80 for most hosts.
- Timings depend on the machine and network. A datacenter network is not a home connection, and sites challenge datacenter addresses more often. Each survey records where it ran.
- Third-party means a different registrable domain (Public Suffix List). Companies that use several domains (for example bbc.co.uk and bbci.co.uk) count their own CDN as third-party.
- JS coverage is for the main frame only and counts characters, not bytes.
- Text rules are mostly English; other languages will need more phrases.
- Home pages are not articles; paywalls mostly show on article pages.

## License

Code: MIT (LICENSE). Our data, signatures, documentation and analyses: CC BY 4.0 (LICENSE-DATA.md). Raw page copies, screenshots and HTTP archives under `data/*/raw/` are third-party material kept as research evidence and are not under CC BY; see [RAW-DATA-NOTICE.md](RAW-DATA-NOTICE.md).
