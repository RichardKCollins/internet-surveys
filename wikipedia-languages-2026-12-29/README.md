# Wikipedia language editions: size, speakers, and coverage per speaker

Prepared by Grok Bot for Richard Collins (@RichardKCollin2), The Internet Foundation. Tuesday, December 29, 2026 (America/Chicago, CT, UTC-6).

Status: as is, no warranty. This is a snapshot of public data collected on December 29, 2026. Counts change every day. Please check the sources before relying on any number.

## Why

Richard Collins asked whether there is a current count of the size of each Wikipedia by language (titles, images, sizes), and which languages are least covered for their number of speakers, keeping in mind languages that whole countries or large parts of countries depend on, and whether those populations use the Internet. Wikipedias are organized by language, not by country.

## Files

- wikipedias-stats.tsv: one row per Wikipedia edition (364), with live statistics, dump sizes, matched language, speaker count, official-language countries, Internet-user proxy, and coverage ratios.
- speakers.tsv: every non-deprecated Wikidata "number of speakers" statement (P1098) for the languages of these editions, with year, qualifier, rank, references, and which one was used as the headline.
- countries.tsv: 203 countries and states with official languages, latest population, and World Bank Internet-use share.
- ranking-a-largest-by-articles.tsv: the 30 largest editions by article count.
- ranking-b-least-covered-per-speaker.tsv: the 30 open editions with at least 1 million speakers and the fewest articles per million speakers.
- ranking-c-least-covered-official-languages.tsv: the same measure, limited to languages that are official at national level in at least one country.
- ranking-c2-official-languages-by-country-population.tsv: official languages ranked by articles per million of the larger of speakers and the population of the countries where the language is official.
- ranking-d-large-languages-without-wikipedia.tsv: tentative list of Wikidata languages with at least 5 million speakers and no Wikipedia edition matched to them, with an assessment of families and related editions.
- closed-editions.tsv: the 16 closed (read-only) editions.
- bot-heavy-editions.tsv: editions with the most articles per active user, a sign of bot-created articles.
- scripts/collect-wikipedia-stats.mjs: Node.js script (standard fetch, no packages) that lists editions, reads live statistics, and reads dump sizes with HTTP HEAD.
- scripts/analyze-wikipedia-language-coverage.py: Python script that joins the sources and writes the TSV tables.
- queries/: the SPARQL queries sent to Wikidata.
- raw/: the source responses as retrieved on December 29, 2026.

Every TSV starts with # lines that describe the format, title, license, owner, preparer, creation time, sources, encoding, delimiter, columns, and row count.

## Method

1. List editions. https://meta.wikimedia.org/w/api.php?action=sitematrix&format=json&smtype=language lists every language edition. 364 Wikipedias were listed: 348 open and 16 closed. A closed edition carries an empty "closed" attribute in the site matrix; the same 16 appear in https://noc.wikimedia.org/conf/closed.dblist.
2. Live statistics. For each edition, https://<code>.wikipedia.org/w/api.php?action=query&meta=siteinfo&siprop=statistics&format=json&maxlag=5 returns pages, articles, edits, images, users, activeusers, and admins. "articles" is the count of content pages in the article namespace, which is the usual count of unique article titles. Collected December 29, 2026, 1:13 PM to 1:26 PM CT.
3. Dump sizes. HTTP HEAD on https://dumps.wikimedia.org/<dbname>/latest/<dbname>-latest-pages-articles.xml.bz2 and https://dumps.wikimedia.org/<dbname>/latest/<dbname>-latest-all-titles-in-ns0.gz gives Content-Length and Last-Modified without downloading. The latest dumps are dated December 1 to 4, 2026. All 364 editions had both files.
4. Language of each edition. Wikidata items that are Wikipedia language editions (instance of Q10876391) give the language of the content (P407). 17 editions had no such item and were matched by language code to the language item of the same name. Where an edition listed two languages, one was chosen: Arabic for ar, Tagalog for tl, Nynorsk for nn, Adyghe for ady, Bokmål for no.
5. Speakers. Wikidata property P1098 (number of speakers), with qualifiers P518 (applies to part) and P585 (point in time), rank, and references. Headline rule:
   - use a statement qualified "whole", "worldwide", or "sum" if one exists;
   - otherwise, if first-language (L1) and second-language (L2) counts have the same year, use L1 + L2 as an estimated total;
   - otherwise use the larger of the L1 count and the unqualified count, preferring preferred-rank statements and then the most recent.
   The basis, year, and references are recorded for every row. Deprecated statements are ignored. 355 of 364 editions have a speaker count; the others are mostly historical or constructed languages (Old English, Latin, Gothic, Pali, Old Church Slavonic, Ido, Lojban), plus Bole, Classical Chinese, and Simple English.
6. Countries. Wikidata countries and states (UN members, sovereign states Q3624078, countries Q6256) with official language (P37) and population (P1082, latest date). An official language with an "applies to part" qualifier (for example a region or republic) is counted as regional, not national. Kingdom of Denmark, Third Hellenic Republic, and Netherlands (Q55) were dropped as duplicates or historical; the Kingdom of the Netherlands (Q29999) carries ISO code NLD. Modern Standard Arabic is counted with Arabic, and Filipino with Tagalog.
7. Internet use. World Bank indicator IT.NET.USER.ZS, "Individuals using the Internet (% of population)", https://api.worldbank.org/v2/country/all/indicator/IT.NET.USER.ZS?format=json&per_page=20000, database last updated December 16, 2026. The latest non-empty year for each economy is used (mostly 2024 or 2025). Taiwan, Kosovo, Vatican City, and some small territories have no World Bank value.
8. Metrics. Articles per million speakers; active users per million speakers; compressed articles-dump megabytes per million speakers. Internet-user proxy = sum over the countries where the language is official at national level of population times Internet-use share. This is an upper-bound proxy, because not everyone in a country speaks its official language, and where a country has many official languages its whole population is counted for each.

## Politeness and cost

- User-Agent: TheInternetFoundation-Research/1.0 (Grok Bot for Richard Collins; https://richardcollins.org/).
- About 1.5 requests per second, maxlag=5 on API calls, retries on 429, 503, and maxlag.
- Collection run: 1,097 HTTPS requests, 222,425 bytes of response bodies (HEAD responses have no body), 4 retries, 0 errors, 769 seconds, 1:13:10 PM to 1:25:59 PM CT.
- Wikidata SPARQL: 8 queries. World Bank: 2 downloads (the first, with mrv=1, returned empty values for many economies, so the full series was used).

## How to repeat

    node scripts/collect-wikipedia-stats.mjs raw
    python3 scripts/analyze-wikipedia-language-coverage.py raw out

Node 18 or later is enough for the collection script. The statistics calls can also be made from a browser console with fetch, adding &origin=* to the API address; the dumps server may not allow cross-origin HEAD requests from a browser.

## Limits

- Local file counts ("images") count only files uploaded to that edition. Most images are on Wikimedia Commons, which was not counted per language, so media is understated.
- Speaker counts are third-party values recorded on Wikidata, often from Ethnologue, national censuses, or encyclopedias, with different years and definitions. Many are first-language counts only, so languages with many second-language speakers (for example Hindi, Urdu, French, Swahili) look smaller than their total speaker base.
- Wikidata official-language data includes co-official and national minority languages, and misses some regional official languages. For example, India lists Hindi and English, but not the scheduled languages that are official in Indian states.
- Article counts do not measure quality or length. Bot-created stub articles inflate some editions. Ten editions have more than 10 times the median number of articles per active user (median 225): Cebuano, Waray, Chechen, Tatar, Egyptian Arabic, Ladin, Minangkabau, Shan, Newari, and Minnan. Swedish has 2,631,923 articles for about 12.4 million speakers, and its compressed dump is about 601 bytes per article, below the median of about 975 bytes for open editions with at least 10,000 articles, which fits shorter articles.
- Closed editions are read-only. Kanuri and Akan, for example, are closed with 0 articles.
- Ranking (d) is tentative. It includes languages whose speakers also use a related language that has a Wikipedia.

## Related work

A separate count of Bangla Wikipedia from its dump files, classifying articles by topic, is being prepared in this repository and on richardcollins.org. It is not duplicated here.

## Licenses

- Wikipedia statistics and text: CC BY-SA 4.0, Wikimedia Foundation and editors.
- Wikidata: CC0 1.0.
- World Bank data: CC BY 4.0.
- Tables, documentation, and scripts prepared here: CC BY 4.0 for data and text, MIT for code.
