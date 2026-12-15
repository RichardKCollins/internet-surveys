# Data formats

Internet Surveys keeps three layers of data, each made from the one before it:

1. **Raw evidence** in data/<survey-id>/raw/<nnnn>-<host>/. These are the files the browser and
   HTTP client saved: har.json.gz, meta.json, site.json, page.html.gz, text.txt.gz and screenshot.png.
   Raw folders are committed for the example surveys in data/ (see RAW-DATA-NOTICE.md); for other runs they stay on the machine that ran the survey unless shared.
2. **Canonical data**, which is lossless and versioned:
   - survey.json holds one survey's metadata. Its schema is [schema/survey.v1.schema.json](../schema/survey.v1.schema.json).
   - results.jsonl has one JSON object per site, one per line, UTF-8. Its schema is
     [schema/site-result.v1.schema.json](../schema/site-result.v1.schema.json).

   Every field is required. A value that could not be measured is null, not missing.
   additionalProperties is false, so a record with an unknown field fails validation.
   Every property has a description, a unit (x-unit) and an evidence path (x-evidence) that points into raw/.
   See [FIELDS.md](FIELDS.md) for the full table.
3. **Derived tables** for people and tools that compare many sites:
   - Parquet files: results.parquet, requests.parquet, cookies.parquet, technologies.parquet,
     redirects.parquet and survey.parquet. They are zstd-compressed and have explicit column types.
   - survey.sqlite, with the same tables: sites, requests, cookies, technologies, redirects and survey.
   - CSV files with the same tables, named results.csv, requests.csv and so on.
   - compare.html, a single static page with a sortable, filterable table of all sites.

The derived tables can always be rebuilt. To regenerate them:

    python -m isurvey.hstscheck data/<survey-id> # optional: Chromium HSTS preload list -> hsts_preload.json
    python -m isurvey.analyze data/<survey-id>   # raw -> results.jsonl (+ review.csv), validated against the schema
    python -m isurvey.export  data/<survey-id>   # results.jsonl + raw HAR -> Parquet, SQLite, CSV
    python -m isurvey.compare data/<survey-id>   # results.jsonl -> compare.html

## Conventions

- Bytes are octets. "Transferred" means the compressed response body as Playwright's HAR reports it
  (_transferSize). HTTP header bytes are not included.
- Times are milliseconds from navigation start unless the field says otherwise. Timestamps are ISO 8601
  with their UTC offset. Cookie lifetimes are in days of 86,400 seconds, counted from the end of the visit.
- Domains are compared by registrable domain (eTLD+1, using the Public Suffix List snapshot bundled with tldextract).
  Organizations come from the editable isurvey/signatures/organizations.json.
- Party is one of first, third-same-org or third-other-org.
- Classifier objects (challenge, consent, wall) always have value, confidence (high, medium or low) and evidence (a list of strings).
- In the Parquet, SQLite and CSV tables, the nested fields of results (arrays and objects) are stored as JSON text.
  This keeps the tables lossless, and the original structure can be recovered with a JSON parser.
- A new schema version (site-result.v2) will be created when a field changes meaning. Fields are never silently redefined.

## Tables

| Table | One row per | Key columns |
|---|---|---|
| sites (results.parquet, results.csv) | site | survey_id, n, site |
| requests | network request | survey_id, n, i |
| cookies | cookie present after load, before any interaction | survey_id, n, name, domain |
| technologies | detected technology per site | survey_id, n, technology |
| redirects | main-document redirect hop | survey_id, n, hop |
| survey | survey | survey_id |

Surveys from different machines can be combined by reading several folders at once. survey_id keeps their rows apart.

## Example queries: DuckDB

    -- all sites in all surveys on this machine, heaviest first
    SELECT survey_id, site, bytes_transfer, requests, third_party_other_org_domains, cookies
    FROM read_parquet('data/*/results.parquet') ORDER BY bytes_transfer DESC;

    -- long-lived cookies set before any interaction, and whether they are Secure
    SELECT site, name, domain, party, round(lifetime_days) AS days, secure, same_site_attribute, set_events
    FROM read_parquet('data/*/cookies.parquet') WHERE lifetime_days > 30 ORDER BY days DESC;

    -- bytes by request class and party
    SELECT site, class, party, count(*) AS n, sum(transfer_bytes) AS bytes
    FROM read_parquet('data/*/requests.parquet') GROUP BY ALL ORDER BY site, bytes DESC;

    -- telemetry endpoints across sites
    SELECT host, regexp_extract(url, '^[a-z]+://[^/]+([^?]*)', 1) AS path, count(*) AS n
    FROM read_parquet('data/*/requests.parquet') WHERE class = 'beacon' GROUP BY ALL ORDER BY n DESC;

    -- read nested fields from the canonical JSONL directly
    SELECT site, consent.value AS consent, wall.value AS wall
    FROM read_json('data/*/results.jsonl', format = 'newline_delimited');

## Example queries: SQLite

    sqlite3 data/<survey-id>/survey.sqlite

    SELECT site, page_kind, status, requests, bytes_transfer, cookies, challenge_value, consent_value, wall_value
    FROM sites ORDER BY n;

    SELECT site, name, round(lifetime_days, 1) AS days, secure, http_only, same_site_attribute
    FROM cookies ORDER BY days DESC;

    SELECT site, class, COUNT(*) AS n, SUM(transfer_bytes) AS bytes
    FROM requests GROUP BY site, class ORDER BY site, bytes DESC;

    -- nested JSON columns
    SELECT site, json_extract(hsts_preload, '$.preloaded') AS preloaded, hsts FROM sites;

## Python (pandas)

    import pandas as pd
    sites = pd.read_parquet("data/<survey-id>/results.parquet")
    reqs = pd.read_parquet("data/<survey-id>/requests.parquet")
