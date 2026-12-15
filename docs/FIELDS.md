# Fields of a site result (site-result.v1)

Generated from isurvey/fields.py by python -m isurvey.export --write-schema. Every field is present in every record; null means not measured.

| Field | Type | Unit | Description | Evidence (in raw/<dir>/) |
|---|---|---|---|---|
| schema_version | string | text | Schema id of this record, e.g. site-result.v1 | derived by isurvey/analyze.py |
| survey_id | string | text | Survey folder name: <date>-<runner>-<list> | survey.json: survey_id |
| n | integer | count | Position of the URL in the input list (1-based) | meta.json: n |
| dir | string | text | Raw folder name under raw/ | folder name |
| input_url | string | url | URL as given in the list | meta.json: input_url |
| final_url | string | url | URL of the page after redirects | meta.json: final_url |
| site | string | text | The list entry as given (host of input_url), e.g. amazonaws.com even when it redirects elsewhere | meta.json: input_url |
| final_host | string | text | Host of final_url after redirects (null if nothing loaded) | meta.json: final_url |
| final_registrable_domain | string | text | Registrable domain (eTLD+1, Public Suffix List) of final_url: the first party for cookie and request party labels (null if nothing loaded) | meta.json: final_url |
| organization | string | text | Organization operating the first-party domain, from signatures/organizations.json (null if not listed) | derived by isurvey/analyze.py |
| ok | boolean | flag | True if the browser got a response or a page | meta.json: ok |
| status | integer | count | HTTP status of the final main document | meta.json: status |
| error | string | text | Navigation error or skip reason | meta.json: error / skipped |
| attempt | integer | count | Attempt number that produced this record (1 = first try) | meta.json: attempt |
| dns_public | object | record | Public DNS-over-HTTPS answers for the input host: resolver, a, aaaa, cname, rcode, has_address, checked | site.json: dns_public |
| dns_public_has_address | boolean | flag | Public DNS returned an A or AAAA address for the input host (null if not checked) | site.json: dns_public.has_address |
| page_kind | string | text | content / empty / http-error / challenge / non-html / not-loaded / robots-excluded (not visited because robots.txt disallows our agent) | derived by isurvey/analyze.py |
| offsite_redirect | boolean | flag | Final registrable domain differs from the input's | derived by isurvey/analyze.py |
| screenshot | string | text | Path of the viewport screenshot (raw/<dir>/screenshot.png) | screenshot.png |
| redirects | integer | count | Number of main-document redirects | meta.json: redirect_hops |
| redirect_hops | array | list | Each main-document hop: url, method, status, location, started (epoch ms), response_start_ms (ms after hop start) | meta.json: redirect_hops |
| redirect_ms | number | ms | Sum of HAR time of 3xx main-document responses | har.json.gz: log.entries[*] (document, 3xx) |
| requests | integer | count | Network requests in the HAR (data: URLs excluded) | har.json.gz: log.entries[*] |
| bytes_transfer | integer | bytes | Sum of compressed response body bytes (Playwright _transferSize; HTTP headers not included) | har.json.gz: log.entries[*].response._transferSize |
| bytes_decoded | integer | bytes | Sum of decoded (uncompressed) response body bytes | har.json.gz: log.entries[*].response.content.size |
| failed_requests | integer | count | Requests with status 0 or >= 400 | har.json.gz: log.entries[*].response.status |
| requests_by_type | object | count | Requests per class: document, script, stylesheet, image, font, media, fetch/xhr, beacon, websocket, manifest, other | har.json.gz: log.entries[*] |
| bytes_by_type | object | bytes | Transferred bytes per request class | har.json.gz: log.entries[*] |
| js_bytes | integer | bytes | Transferred bytes of responses with a JavaScript MIME type | har.json.gz: log.entries[*] |
| js_bytes_decoded | integer | bytes | Decoded bytes of responses with a JavaScript MIME type | har.json.gz: log.entries[*] |
| image_bytes | integer | bytes | Transferred bytes of image requests | har.json.gz: log.entries[*] |
| formats | object | count | Responses with a body, per MIME type | har.json.gz: log.entries[*].response.content.mimeType |
| protocols | object | count | Requests per HTTP version | har.json.gz: log.entries[*].response.httpVersion |
| third_party_requests | integer | count | Requests to a registrable domain other than the site | har.json.gz: log.entries[*] |
| third_party_bytes | integer | bytes | Transferred bytes of third-party requests | har.json.gz: log.entries[*] |
| third_party_domains | integer | count | Distinct third-party registrable domains | har.json.gz: log.entries[*] |
| third_party_top | array | list | Up to 15 third-party domains, most requests first | har.json.gz: log.entries[*] |
| third_party_same_org_requests | integer | count | Third-party requests to domains of the same organization (organizations.json) | har.json.gz: log.entries[*] |
| third_party_same_org_bytes | integer | bytes | Transferred bytes of same-organization third-party requests | har.json.gz: log.entries[*] |
| third_party_same_org_domains | integer | count | Distinct same-organization third-party domains | har.json.gz: log.entries[*] |
| third_party_other_org_requests | integer | count | Third-party requests to domains of other or unknown organizations | har.json.gz: log.entries[*] |
| third_party_other_org_bytes | integer | bytes | Transferred bytes of other-organization third-party requests | har.json.gz: log.entries[*] |
| third_party_other_org_domains | integer | count | Distinct other-organization third-party domains | har.json.gz: log.entries[*] |
| third_party_other_org_top | array | list | Up to 15 other-organization domains, most requests first | har.json.gz: log.entries[*] |
| telemetry_requests | integer | count | Requests classed as beacon/telemetry (ping type, known collector paths, or empty 204 replies) | har.json.gz: log.entries[*] |
| telemetry_bytes | integer | bytes | Transferred bytes of telemetry requests | har.json.gz: log.entries[*] |
| telemetry_endpoints | array | list | Telemetry endpoints (host + path) with counts | har.json.gz: log.entries[*] |
| cookies | integer | count | Cookies in the browser store after load, before any interaction | meta.json: cookies |
| cookies_third_party | integer | count | Cookies whose domain is not the site's registrable domain | meta.json: cookies |
| cookies_third_party_other_org | integer | count | Third-party cookies from other or unknown organizations | meta.json: cookies |
| cookies_session | integer | count | Cookies without an expiry (end with the browser session) | meta.json: cookies[*].expires |
| cookies_long_lived | integer | count | Cookies that live more than 30 days | meta.json: cookies[*].expires |
| cookies_max_days | number | days | Longest cookie lifetime from the end of the visit | meta.json: cookies[*].expires, finished |
| cookies_not_secure | integer | count | Cookies without the Secure flag | meta.json: cookies[*].secure |
| cookies_samesite_none | integer | count | Cookies with SameSite=None | meta.json: cookies[*].sameSite |
| cookie_domains | array | list | Distinct cookie domains | meta.json: cookies[*].domain |
| cookie_details | array | list | Each cookie: name, domain, party, organization, lifetime_days, secure, http_only, same_site, same_site_attribute (as sent, null if absent), set_events (Set-Cookie headers seen) | meta.json: cookies; har.json.gz: log.entries[*].response.headers[set-cookie] |
| local_storage_keys | integer | count | localStorage keys after load | meta.json: page.local_storage_keys |
| server | string | text | Server header of the final document | meta.json: main_headers.server |
| content_type | string | text | Content-Type of the final document | meta.json: main_headers |
| content_encoding | string | text | Content-Encoding of the final document | meta.json: main_headers |
| cache_control | string | text | Cache-Control of the final document | meta.json: main_headers |
| security_headers | array | list | Security headers present on the final document | meta.json: main_headers |
| hsts | string | text | Strict-Transport-Security value on the final document (null if absent) | meta.json: main_headers |
| hsts_on_redirects | array | list | HSTS value on each redirect hop response (null where absent) | har.json.gz: log.entries[*] (document, 3xx) |
| hsts_preload | object | record | Chromium HSTS preload result for the final host: preloaded, entry, include_subdomains, list commit (null if hstscheck was not run) | hsts_preload.json (python -m isurvey.hstscheck) |
| csp_enforced | boolean | flag | A Content-Security-Policy header (enforcing) is present | meta.json: main_headers |
| csp_report_only | boolean | flag | A Content-Security-Policy-Report-Only header is present | meta.json: main_headers |
| accept_ch | array | list | Client hints requested via Accept-CH | har.json.gz: log.entries[*] (final document headers) |
| tls_protocol | string | text | TLS protocol of the final document | meta.json: tls.protocol |
| server_ip | string | text | Server address the browser connected to (may be a proxy or synthetic DNS address) | meta.json: server_addr.ipAddress |
| ttfb_ms | number | ms | Time to first byte of the final document from navigation start, including redirects | meta.json: page.nav_timing.ttfb |
| ttfb_final_doc_ms | number | ms | Time to first byte of the final document from its own fetch start (excludes redirects) | meta.json: page.nav_timing.ttfb - fetch_start |
| pre_fetch_ms | number | ms | Navigation start to final-document fetch start (redirects and setup) | meta.json: page.nav_timing.fetch_start |
| fcp_ms | number | ms | First contentful paint | meta.json: page.paint |
| lcp_ms | number | ms | Largest contentful paint (last candidate before measurement) | meta.json: page.vitals.lcp |
| lcp_element | string | text | Tag of the LCP element | meta.json: page.vitals.lcp_element |
| cls | number | ratio | Cumulative layout shift | meta.json: page.vitals.cls |
| dcl_ms | number | ms | DOMContentLoaded end | meta.json: page.nav_timing.dom_content_loaded |
| load_ms | number | ms | Load event end | meta.json: page.nav_timing.load |
| long_task_ms | number | ms | Total duration of long tasks (> 50 ms) | meta.json: page.vitals.long_task_ms |
| main_protocol | string | text | Protocol of the final document (h2, h3, http/1.1) | meta.json: page.nav_timing.protocol |
| js_coverage_total_chars | integer | chars | JavaScript parsed in the main frame | meta.json: js_coverage |
| js_coverage_used_chars | integer | chars | JavaScript executed at least once during the visit | meta.json: js_coverage |
| js_coverage_unused_pct | number | percent | Share of parsed main-frame JavaScript never executed | meta.json: js_coverage |
| timeouts | array | list | Wait stages that timed out: nav_timeout, load_timeout, networkidle_timeout | meta.json |
| console_errors | integer | count | Console errors and uncaught page errors (max 50 kept) | meta.json: console_errors |
| title | string | text | Document title | meta.json: page.title |
| lang | string | text | html lang attribute | meta.json: page.lang |
| elements | integer | count | DOM elements | meta.json: page.counts.elements |
| dom_depth | integer | count | Maximum DOM depth | meta.json: page.counts.max_depth |
| scripts | integer | count | script elements | meta.json: page.counts.scripts |
| scripts_external | integer | count | script elements with src | meta.json: page.counts.scripts_external |
| iframes | integer | count | iframe elements | meta.json: page.counts.iframes |
| images | integer | count | img elements | meta.json: page.counts.images |
| images_no_alt | integer | count | img elements without alt | meta.json: page.counts.images_no_alt |
| links | integer | count | a[href] elements | meta.json: page.counts.links |
| forms | integer | count | form elements | meta.json: page.counts.forms |
| shadow_hosts | integer | count | Elements with an open shadow root | meta.json: page.counts.shadow_hosts |
| text_chars | integer | chars | Visible text length (body.innerText) | meta.json: page.text_chars; text.txt.gz |
| text_words | integer | count | Whitespace-separated words in visible text | meta.json: page.text_words |
| html_chars | integer | chars | Length of the rendered HTML | meta.json: page.html_chars; page.html.gz |
| text_chars_per_kb | number | ratio | Visible text characters per transferred kilobyte | derived by isurvey/analyze.py |
| bytes_per_word | number | bytes | Transferred bytes per visible word | derived by isurvey/analyze.py |
| meta_description | boolean | flag | meta name=description present and non-empty | meta.json: page.meta.description |
| canonical | boolean | flag | link rel=canonical present | meta.json: page.canonical |
| hreflang | integer | count | link rel=alternate hreflang elements | meta.json: page.hreflang_count |
| opengraph | integer | count | OpenGraph meta tags | meta.json: page.opengraph_count |
| jsonld_blocks | integer | count | JSON-LD script blocks | meta.json: page.jsonld |
| jsonld_types | object | count | @type values in JSON-LD | meta.json: page.jsonld |
| microdata_items | integer | count | Elements with itemscope | meta.json: page.microdata_items |
| feeds | integer | count | RSS/Atom alternate links | meta.json: page.feeds |
| robots_txt | boolean | flag | robots.txt returned 200 and looks like robots rules | site.json: robots |
| robots_sitemaps | integer | count | Sitemap lines in robots.txt | site.json: robots.sitemaps |
| sitemap_status | integer | count | HTTP status of the sitemap fetch | site.json: sitemap.status |
| sitemap_kind | string | text | urlset / sitemapindex / rss/atom / html / other / none | site.json: sitemap.kind |
| sitemap_entries | integer | count | <loc> entries in the first 512 KB of the sitemap | site.json: sitemap.loc_count_in_first_512KB |
| security_txt | boolean | flag | /.well-known/security.txt with a Contact line | site.json: security_txt |
| ads_txt | boolean | flag | /ads.txt with at least one record | site.json: ads_txt |
| ads_txt_records | integer | count | Records in ads.txt | site.json: ads_txt.records |
| legal_links | object | flag | Presence of links: privacy, terms, license, cookies, contact, about, accessibility, api | meta.json: page.legal_links |
| manifest | boolean | flag | Web app manifest link present | meta.json: page.manifest |
| service_worker | boolean | flag | Page controlled by a service worker | meta.json: page.service_worker_controlled |
| technologies | object | record | Detected technologies: name -> {cats, confidence, evidence} | signatures/technologies.json applied to HAR, headers, cookies, globals, meta, HTML |
| tech_categories | array | list | Categories of detected technologies | derived by isurvey/analyze.py |
| challenge | object | record | Bot challenge / block classifier: value, confidence, evidence, protection, captcha_widgets | page.html.gz, meta.json |
| challenge_vendor | string | text | Vendor of a bot challenge or block page (Cloudflare, Akamai, DataDome, HUMAN (PerimeterX), Imperva, AWS WAF, Kasada); null if none | page.html.gz, challenge.html.gz, meta.json: challenge_watch, main_headers.server |
| challenge_type | string | text | Kind of challenge, e.g. interstitial (Just a moment), block-page (error 1020), captcha interstitial, press-and-hold captcha | page.html.gz, challenge.html.gz |
| challenge_cleared | boolean | flag | Whether the challenge went away by itself within challenge_wait_s with no clicks (null if no challenge) | meta.json: challenge_watch.cleared_s |
| challenge_held_ms | number | ms | Navigation start until the challenge cleared by itself (null if it never cleared or there was none) | meta.json: challenge_watch |
| challenge_ray_id | object | record | Vendor request id shown or sent: {id, evidence} (Cloudflare Ray ID, Akamai Reference #, DataDome cid, Imperva Incident ID) | page text/HTML, cf-ray header |
| vendor_branding_visible | boolean | flag | Visible elements on the final page name a security/CDN/captcha vendor (includes a vendor's own site) | meta.json: page.branding |
| vendor_branding_vendors | array | list | Vendor names found in visible elements | meta.json: page.branding |
| vendor_branding_text_share | number | ratio | Share of visible text characters on lines that name a vendor | text.txt.gz |
| vendor_branding_area_share | number | ratio | Share of the first viewport covered by visible elements naming a vendor (boxes summed, capped at 1) | meta.json: page.branding, viewport |
| consent | object | record | Consent banner classifier: value (banner/unclear/none/n/a), confidence, evidence, vendors | text.txt.gz, technologies |
| wall | object | record | Login / registration / paywall classifier: value, confidence, evidence | text.txt.gz, meta.json |
