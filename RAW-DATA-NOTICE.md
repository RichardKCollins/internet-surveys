# Raw data notice

The `data/<survey-id>/raw/` folders hold what the survey browser received from each site, kept as research evidence so that anyone can check and reproduce the results:

- page HTML (`page.html.gz`, `challenge.html.gz`) and visible text (`text.txt.gz`);
- screenshots (`screenshot.png`, `challenge.png`);
- HTTP archives (`har.json.gz`): request and response headers, including cookie values the sites set for the survey's throwaway browser profile;
- fetched site files such as robots.txt, sitemaps, security.txt and ads.txt (`site.json`).

**This material belongs to the sites that served it. It is not covered by this repository's CC BY 4.0 data license or its MIT code license.** Its copyright and other rights stay with its owners. It is published unchanged, only as evidence for the measurements in `results.jsonl` and the analyses, under the research and commentary uses that the law of the reader's country allows. Do not reuse it for any other purpose without the owner's permission.

What *is* CC BY 4.0: the measurements, derived tables, schemas, documentation and analyses written for this project.

Notes:

- The surveys in this repository ran from a cloud machine whose traffic exits through Cloudflare (AS13335); the exit IP recorded in `survey.json` belongs to that network, not to a person.
- Nothing was logged into, and no consent was given or refused. Cookies were set for a fresh, throwaway profile and identify no person.
- Pages can echo the visitor's IP address or location. Home runners can set `redact_exit_ip = true` in their config; it removes the exact exit IP, city and hostname from `survey.json` only, not from raw pages, which may echo the visitor's IP.
- Site owners who want a raw file removed can open an issue or contact The Internet Foundation. The measurements will stay; the copy can go.
