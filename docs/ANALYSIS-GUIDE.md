# Writing a site analysis

Every analysis in `analyses/` follows these rules.

## 1. Start with "The organization behind the page"

The first section, about 250–450 words, describes the company or group behind the domain. Data about a page means more once you know the organization, its actions and its incentives. Cover:

- who owns and runs the domain;
- the business model and where the revenue comes from;
- key financials, with the period stated: revenue, profit or loss, employees, market cap;
- scale and reach, such as share of web traffic or number of sites served;
- economic and social impact, both positive and contested: regulatory actions, controversies, policy positions;
- the stated mission, and the motivations inferred from the business model, **labeled as inference**.

Sourcing rules:

- Prefer primary sources: SEC 10-K or annual reports, investor relations pages, official statements. Add reputable reporting where it helps.
- Cite every number with a link and an as-of date.
- Never invent figures.
- If the owner is unclear, say what can be verified (WHOIS/RDAP, TLS certificates, the company's own site) and be explicit about what is uncertain.

## 2. Tie the findings to the business model, as interpretation

Where the evidence supports it, connect what the page does (trackers, cookies before consent, telemetry, walls, challenges) to how the organization makes money. Put this in a section marked **Interpretation**, kept apart from the measurements.

## 3. Keep opinions labeled

Richard Collins's own views appear only under a heading such as **"Richard Collins's view"**, or as questions for the data to test. State counterarguments fairly. Do not present an opinion as a finding.

## 4. Say where the data came from

Each analysis states the browser, the exit network (IP owner and ASN) and the time. It also says how the vantage point may bias the results. For example, a box that exits through Cloudflare (AS13335) is not neutral when it measures Cloudflare challenges.

## 5. Format

Write bare-bones HTML (`index.html`) with a Markdown twin (`index.md`, from `tools/html2md.py`). Generate both with `analyses/build_site_analysis.py <survey-dir> <n> <analysis-dir>` from the canonical results plus a hand-written `notes.json`. Link raw files by relative path. Times are in US Central time.
