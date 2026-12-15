"""Field definitions for one site result: the single source of truth for the JSON Schema,
the documentation table and the flat CSV/Parquet columns.

Each field: (name, json type, unit, description, evidence).
- json type: integer, number, string, boolean, array, object (all nullable unless in NOT_NULL)
- unit: bytes, ms, count, chars, days, percent, ratio, flag, text, url, list, record
- evidence: where in raw/<dir>/ the value comes from
"""
SCHEMA_VERSION = "site-result.v1"

H = "har.json.gz: log.entries[*]"
M = "meta.json"
P = "meta.json: page"
S = "site.json"
D = "derived by isurvey/analyze.py"

FIELDS = [
    # identity
    ("schema_version", "string", "text", "Schema id of this record, e.g. site-result.v1", D),
    ("survey_id", "string", "text", "Survey folder name: <date>-<runner>-<list>", "survey.json: survey_id"),
    ("n", "integer", "count", "Position of the URL in the input list (1-based)", M + ": n"),
    ("dir", "string", "text", "Raw folder name under raw/", "folder name"),
    ("input_url", "string", "url", "URL as given in the list", M + ": input_url"),
    ("final_url", "string", "url", "URL of the page after redirects", M + ": final_url"),
    ("site", "string", "text", "The list entry as given (host of input_url), e.g. amazonaws.com even when it redirects elsewhere", M + ": input_url"),
    ("final_host", "string", "text", "Host of final_url after redirects (null if nothing loaded)", M + ": final_url"),
    ("final_registrable_domain", "string", "text", "Registrable domain (eTLD+1, Public Suffix List) of final_url: the first party for cookie and request party labels (null if nothing loaded)", M + ": final_url"),
    ("organization", "string", "text", "Organization operating the first-party domain, from signatures/organizations.json (null if not listed)", D),
    ("ok", "boolean", "flag", "True if the browser got a response or a page", M + ": ok"),
    ("status", "integer", "count", "HTTP status of the final main document", M + ": status"),
    ("error", "string", "text", "Navigation error or skip reason", M + ": error | skipped"),
    ("attempt", "integer", "count", "Attempt number that produced this record (1 = first try)", M + ": attempt"),
    ("dns_public", "object", "record", "Public DNS-over-HTTPS answers for the input host: resolver, a, aaaa, cname, rcode, has_address, checked", S + ": dns_public"),
    ("dns_public_has_address", "boolean", "flag", "Public DNS returned an A or AAAA address for the input host (null if not checked)", S + ": dns_public.has_address"),
    ("page_kind", "string", "text", "content | empty | http-error | challenge | non-html | not-loaded | robots-excluded (not visited because robots.txt disallows our agent)", D),
    ("offsite_redirect", "boolean", "flag", "Final registrable domain differs from the input's", D),
    ("screenshot", "string", "text", "Path of the viewport screenshot (raw/<dir>/screenshot.png)", "screenshot.png"),
    # redirects
    ("redirects", "integer", "count", "Number of main-document redirects", M + ": redirect_hops"),
    ("redirect_hops", "array", "list", "Each main-document hop: url, method, status, location, started (epoch ms), response_start_ms (ms after hop start)", M + ": redirect_hops"),
    ("redirect_ms", "number", "ms", "Sum of HAR time of 3xx main-document responses", H + " (document, 3xx)"),
    # requests
    ("requests", "integer", "count", "Network requests in the HAR (data: URLs excluded)", H),
    ("bytes_transfer", "integer", "bytes", "Sum of compressed response body bytes (Playwright _transferSize; HTTP headers not included)", H + ".response._transferSize"),
    ("bytes_decoded", "integer", "bytes", "Sum of decoded (uncompressed) response body bytes", H + ".response.content.size"),
    ("failed_requests", "integer", "count", "Requests with status 0 or >= 400", H + ".response.status"),
    ("requests_by_type", "object", "count", "Requests per class: document, script, stylesheet, image, font, media, fetch/xhr, beacon, websocket, manifest, other", H),
    ("bytes_by_type", "object", "bytes", "Transferred bytes per request class", H),
    ("js_bytes", "integer", "bytes", "Transferred bytes of responses with a JavaScript MIME type", H),
    ("js_bytes_decoded", "integer", "bytes", "Decoded bytes of responses with a JavaScript MIME type", H),
    ("image_bytes", "integer", "bytes", "Transferred bytes of image requests", H),
    ("formats", "object", "count", "Responses with a body, per MIME type", H + ".response.content.mimeType"),
    ("protocols", "object", "count", "Requests per HTTP version", H + ".response.httpVersion"),
    # third parties
    ("third_party_requests", "integer", "count", "Requests to a registrable domain other than the site", H),
    ("third_party_bytes", "integer", "bytes", "Transferred bytes of third-party requests", H),
    ("third_party_domains", "integer", "count", "Distinct third-party registrable domains", H),
    ("third_party_top", "array", "list", "Up to 15 third-party domains, most requests first", H),
    ("third_party_same_org_requests", "integer", "count", "Third-party requests to domains of the same organization (organizations.json)", H),
    ("third_party_same_org_bytes", "integer", "bytes", "Transferred bytes of same-organization third-party requests", H),
    ("third_party_same_org_domains", "integer", "count", "Distinct same-organization third-party domains", H),
    ("third_party_other_org_requests", "integer", "count", "Third-party requests to domains of other or unknown organizations", H),
    ("third_party_other_org_bytes", "integer", "bytes", "Transferred bytes of other-organization third-party requests", H),
    ("third_party_other_org_domains", "integer", "count", "Distinct other-organization third-party domains", H),
    ("third_party_other_org_top", "array", "list", "Up to 15 other-organization domains, most requests first", H),
    # telemetry
    ("telemetry_requests", "integer", "count", "Requests classed as beacon/telemetry (ping type, known collector paths, or empty 204 replies)", H),
    ("telemetry_bytes", "integer", "bytes", "Transferred bytes of telemetry requests", H),
    ("telemetry_endpoints", "array", "list", "Telemetry endpoints (host + path) with counts", H),
    # cookies
    ("cookies", "integer", "count", "Cookies in the browser store after load, before any interaction", M + ": cookies"),
    ("cookies_third_party", "integer", "count", "Cookies whose domain is not the site's registrable domain", M + ": cookies"),
    ("cookies_third_party_other_org", "integer", "count", "Third-party cookies from other or unknown organizations", M + ": cookies"),
    ("cookies_session", "integer", "count", "Cookies without an expiry (end with the browser session)", M + ": cookies[*].expires"),
    ("cookies_long_lived", "integer", "count", "Cookies that live more than 30 days", M + ": cookies[*].expires"),
    ("cookies_max_days", "number", "days", "Longest cookie lifetime from the end of the visit", M + ": cookies[*].expires, finished"),
    ("cookies_not_secure", "integer", "count", "Cookies without the Secure flag", M + ": cookies[*].secure"),
    ("cookies_samesite_none", "integer", "count", "Cookies with SameSite=None", M + ": cookies[*].sameSite"),
    ("cookie_domains", "array", "list", "Distinct cookie domains", M + ": cookies[*].domain"),
    ("cookie_details", "array", "list", "Each cookie: name, domain, party, organization, lifetime_days, secure, http_only, same_site, same_site_attribute (as sent, null if absent), set_events (Set-Cookie headers seen)", M + ": cookies; " + H + ".response.headers[set-cookie]"),
    ("local_storage_keys", "integer", "count", "localStorage keys after load", P + ".local_storage_keys"),
    # headers
    ("server", "string", "text", "Server header of the final document", M + ": main_headers.server"),
    ("content_type", "string", "text", "Content-Type of the final document", M + ": main_headers"),
    ("content_encoding", "string", "text", "Content-Encoding of the final document", M + ": main_headers"),
    ("cache_control", "string", "text", "Cache-Control of the final document", M + ": main_headers"),
    ("security_headers", "array", "list", "Security headers present on the final document", M + ": main_headers"),
    ("hsts", "string", "text", "Strict-Transport-Security value on the final document (null if absent)", M + ": main_headers"),
    ("hsts_on_redirects", "array", "list", "HSTS value on each redirect hop response (null where absent)", H + " (document, 3xx)"),
    ("hsts_preload", "object", "record", "Chromium HSTS preload result for the final host: preloaded, entry, include_subdomains, list commit (null if hstscheck was not run)", "hsts_preload.json (python -m isurvey.hstscheck)"),
    ("csp_enforced", "boolean", "flag", "A Content-Security-Policy header (enforcing) is present", M + ": main_headers"),
    ("csp_report_only", "boolean", "flag", "A Content-Security-Policy-Report-Only header is present", M + ": main_headers"),
    ("accept_ch", "array", "list", "Client hints requested via Accept-CH", H + " (final document headers)"),
    ("tls_protocol", "string", "text", "TLS protocol of the final document", M + ": tls.protocol"),
    ("server_ip", "string", "text", "Server address the browser connected to (may be a proxy or synthetic DNS address)", M + ": server_addr.ipAddress"),
    # performance
    ("ttfb_ms", "number", "ms", "Time to first byte of the final document from navigation start, including redirects", P + ".nav_timing.ttfb"),
    ("ttfb_final_doc_ms", "number", "ms", "Time to first byte of the final document from its own fetch start (excludes redirects)", P + ".nav_timing.ttfb - fetch_start"),
    ("pre_fetch_ms", "number", "ms", "Navigation start to final-document fetch start (redirects and setup)", P + ".nav_timing.fetch_start"),
    ("fcp_ms", "number", "ms", "First contentful paint", P + ".paint"),
    ("lcp_ms", "number", "ms", "Largest contentful paint (last candidate before measurement)", P + ".vitals.lcp"),
    ("lcp_element", "string", "text", "Tag of the LCP element", P + ".vitals.lcp_element"),
    ("cls", "number", "ratio", "Cumulative layout shift", P + ".vitals.cls"),
    ("dcl_ms", "number", "ms", "DOMContentLoaded end", P + ".nav_timing.dom_content_loaded"),
    ("load_ms", "number", "ms", "Load event end", P + ".nav_timing.load"),
    ("long_task_ms", "number", "ms", "Total duration of long tasks (> 50 ms)", P + ".vitals.long_task_ms"),
    ("main_protocol", "string", "text", "Protocol of the final document (h2, h3, http/1.1)", P + ".nav_timing.protocol"),
    ("js_coverage_total_chars", "integer", "chars", "JavaScript parsed in the main frame", M + ": js_coverage"),
    ("js_coverage_used_chars", "integer", "chars", "JavaScript executed at least once during the visit", M + ": js_coverage"),
    ("js_coverage_unused_pct", "number", "percent", "Share of parsed main-frame JavaScript never executed", M + ": js_coverage"),
    ("timeouts", "array", "list", "Wait stages that timed out: nav_timeout, load_timeout, networkidle_timeout", M),
    ("console_errors", "integer", "count", "Console errors and uncaught page errors (max 50 kept)", M + ": console_errors"),
    # DOM and content
    ("title", "string", "text", "Document title", P + ".title"),
    ("lang", "string", "text", "html lang attribute", P + ".lang"),
    ("elements", "integer", "count", "DOM elements", P + ".counts.elements"),
    ("dom_depth", "integer", "count", "Maximum DOM depth", P + ".counts.max_depth"),
    ("scripts", "integer", "count", "script elements", P + ".counts.scripts"),
    ("scripts_external", "integer", "count", "script elements with src", P + ".counts.scripts_external"),
    ("iframes", "integer", "count", "iframe elements", P + ".counts.iframes"),
    ("images", "integer", "count", "img elements", P + ".counts.images"),
    ("images_no_alt", "integer", "count", "img elements without alt", P + ".counts.images_no_alt"),
    ("links", "integer", "count", "a[href] elements", P + ".counts.links"),
    ("forms", "integer", "count", "form elements", P + ".counts.forms"),
    ("shadow_hosts", "integer", "count", "Elements with an open shadow root", P + ".counts.shadow_hosts"),
    ("text_chars", "integer", "chars", "Visible text length (body.innerText)", P + ".text_chars; text.txt.gz"),
    ("text_words", "integer", "count", "Whitespace-separated words in visible text", P + ".text_words"),
    ("html_chars", "integer", "chars", "Length of the rendered HTML", P + ".html_chars; page.html.gz"),
    ("text_chars_per_kb", "number", "ratio", "Visible text characters per transferred kilobyte", D),
    ("bytes_per_word", "number", "bytes", "Transferred bytes per visible word", D),
    # machine-readability
    ("meta_description", "boolean", "flag", "meta name=description present and non-empty", P + ".meta.description"),
    ("canonical", "boolean", "flag", "link rel=canonical present", P + ".canonical"),
    ("hreflang", "integer", "count", "link rel=alternate hreflang elements", P + ".hreflang_count"),
    ("opengraph", "integer", "count", "OpenGraph meta tags", P + ".opengraph_count"),
    ("jsonld_blocks", "integer", "count", "JSON-LD script blocks", P + ".jsonld"),
    ("jsonld_types", "object", "count", "@type values in JSON-LD", P + ".jsonld"),
    ("microdata_items", "integer", "count", "Elements with itemscope", P + ".microdata_items"),
    ("feeds", "integer", "count", "RSS/Atom alternate links", P + ".feeds"),
    ("robots_txt", "boolean", "flag", "robots.txt returned 200 and looks like robots rules", S + ": robots"),
    ("robots_sitemaps", "integer", "count", "Sitemap lines in robots.txt", S + ": robots.sitemaps"),
    ("sitemap_status", "integer", "count", "HTTP status of the sitemap fetch", S + ": sitemap.status"),
    ("sitemap_kind", "string", "text", "urlset | sitemapindex | rss/atom | html | other | none", S + ": sitemap.kind"),
    ("sitemap_entries", "integer", "count", "<loc> entries in the first 512 KB of the sitemap", S + ": sitemap.loc_count_in_first_512KB"),
    ("security_txt", "boolean", "flag", "/.well-known/security.txt with a Contact line", S + ": security_txt"),
    ("ads_txt", "boolean", "flag", "/ads.txt with at least one record", S + ": ads_txt"),
    ("ads_txt_records", "integer", "count", "Records in ads.txt", S + ": ads_txt.records"),
    ("legal_links", "object", "flag", "Presence of links: privacy, terms, license, cookies, contact, about, accessibility, api", P + ".legal_links"),
    ("manifest", "boolean", "flag", "Web app manifest link present", P + ".manifest"),
    ("service_worker", "boolean", "flag", "Page controlled by a service worker", P + ".service_worker_controlled"),
    # classifiers
    ("technologies", "object", "record", "Detected technologies: name -> {cats, confidence, evidence}", "signatures/technologies.json applied to HAR, headers, cookies, globals, meta, HTML"),
    ("tech_categories", "array", "list", "Categories of detected technologies", D),
    ("challenge", "object", "record", "Bot challenge / block classifier: value, confidence, evidence, protection, captcha_widgets", "page.html.gz, " + M),
    ("challenge_vendor", "string", "text", "Vendor of a bot challenge or block page (Cloudflare, Akamai, DataDome, HUMAN (PerimeterX), Imperva, AWS WAF, Kasada); null if none", "page.html.gz, challenge.html.gz, " + M + ": challenge_watch, main_headers.server"),
    ("challenge_type", "string", "text", "Kind of challenge, e.g. interstitial (Just a moment), block-page (error 1020), captcha interstitial, press-and-hold captcha", "page.html.gz, challenge.html.gz"),
    ("challenge_cleared", "boolean", "flag", "Whether the challenge went away by itself within challenge_wait_s with no clicks (null if no challenge)", M + ": challenge_watch.cleared_s"),
    ("challenge_held_ms", "number", "ms", "Navigation start until the challenge cleared by itself (null if it never cleared or there was none)", M + ": challenge_watch"),
    ("challenge_ray_id", "object", "record", "Vendor request id shown or sent: {id, evidence} (Cloudflare Ray ID, Akamai Reference #, DataDome cid, Imperva Incident ID)", "page text/HTML, cf-ray header"),
    ("vendor_branding_visible", "boolean", "flag", "Visible elements on the final page name a security/CDN/captcha vendor (includes a vendor's own site)", P + ".branding"),
    ("vendor_branding_vendors", "array", "list", "Vendor names found in visible elements", P + ".branding"),
    ("vendor_branding_text_share", "number", "ratio", "Share of visible text characters on lines that name a vendor", "text.txt.gz"),
    ("vendor_branding_area_share", "number", "ratio", "Share of the first viewport covered by visible elements naming a vendor (boxes summed, capped at 1)", P + ".branding, viewport"),
    ("consent", "object", "record", "Consent banner classifier: value (banner|unclear|none|n/a), confidence, evidence, vendors", "text.txt.gz, technologies"),
    ("wall", "object", "record", "Login / registration / paywall classifier: value, confidence, evidence", "text.txt.gz, " + M),
]

NOT_NULL = {"schema_version", "survey_id", "n", "dir", "input_url", "site", "ok", "page_kind"}
NAMES = [f[0] for f in FIELDS]


def json_schema():
    props = {}
    for name, typ, unit, desc, ev in FIELDS:
        t = typ if name in NOT_NULL else [typ, "null"]
        props[name] = {"type": t, "description": desc, "x-unit": unit, "x-evidence": ev}
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": "https://github.com/RichardKCollins/internet-surveys/schema/site-result.v1.schema.json",
        "title": "Internet Surveys: one site result (" + SCHEMA_VERSION + ")",
        "description": "One line of results.jsonl. Units are in x-unit; x-evidence says where in raw/<dir>/ the value comes from. Bytes are octets; ms are milliseconds; days are 86400 s.",
        "type": "object",
        "required": NAMES,
        "additionalProperties": False,
        "properties": props,
    }


SURVEY_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "$id": "https://github.com/RichardKCollins/internet-surveys/schema/survey.v1.schema.json",
    "title": "Internet Surveys: survey metadata (survey.v1)",
    "type": "object",
    "required": ["survey_id", "tool", "tool_version", "started", "runner", "browser", "user_agent", "list", "crawl_settings"],
    "properties": {
        "survey_id": {"type": "string", "description": "<date>-<runner>-<list>"},
        "tool": {"type": "string"}, "tool_version": {"type": "string"}, "project_url": {"type": "string"},
        "git_commit": {"type": ["string", "null"], "description": "Commit of the tool that ran the crawl, if known"},
        "started": {"type": "string", "description": "ISO 8601 with offset"},
        "finished": {"type": ["string", "null"], "description": "ISO 8601 with offset"},
        "runner": {"type": "object", "description": "Runner name, machine, network, location, notes (from config)"},
        "host": {"type": "object", "description": "hostname, platform, python, cpus"},
        "plain_http": {"type": "object", "description": "Whether this runner gets replies to plain http:// (port 80) test requests: tests, works, checked. If works is false, http:// failures may be runner artifacts"},
        "network_exit": {"type": "object", "description": "Exit IP lookup at start: service, ip, country, country_iso, region, city, asn, asn_org, checked; ip and city are null, and redacted lists them, when the runner set redact_exit_ip"},
        "browser": {"type": "object"}, "user_agent": {"type": "string"}, "http_user_agent": {"type": "string"},
        "list": {"type": "object", "description": "List file, name, count, and source metadata (e.g. tranco_list_id, ranks)"},
        "crawl_settings": {"type": "object"}, "license": {"type": "string"},
    },
}
