# Bangla Wikipedia balance and content survey, dump 2026-12-01

Prepared by Grok Bot for Richard Collins (@RichardKCollin2), The Internet Foundation. Tuesday, December 29, 2026 (America/Chicago, CT, UTC-6).

Status: as is, no warranty. Snapshot of public data. Wikipedias are organized by language, not by country.

License: files compiled here are CC BY 4.0. Wikipedia text is CC BY-SA 4.0. Wikidata data is CC0.

Readable report: https://richardcollins.org/articles/bangla-wikipedia-balance/

Living survey page: https://richardcollins.org/surveys/bangla-wikipedia/

## Sources (raw dumps are not committed)

1. https://dumps.wikimedia.org/bnwiki/20261201/bnwiki-20261201-all-titles-in-ns0.gz — 3,260,803 bytes — md5 9d16929eee433c175549255372dcdaf3 — sha1 bf6ac126b63a35d3a8255c74c1bf7ad1ce85ba50
2. https://dumps.wikimedia.org/bnwiki/20261201/bnwiki-20261201-page.sql.gz — 49,999,694 bytes — md5 9e5e36a765c48787350546508976d09e — sha1 b4dd929897b844ca9a836d4899ea36ff667ac959
3. https://dumps.wikimedia.org/bnwiki/20261201/bnwiki-20261201-page_props.sql.gz — 10,155,628 bytes — md5 367c425d27bfab508fd4b7b390bf2e09 — sha1 31a7efe94e4aac606e53268ed2721efea770e351
4. Wikidata SPARQL https://query.wikidata.org/sparql and API https://www.wikidata.org/w/api.php, retrieved December 29, 2026.
5. QLever Wikidata mirror https://qlever.dev/api/wikidata for grouped English and Bangla P31 counts (Wikidata Query Service timed out on the English grouped query).
6. Wikimedia pageviews: https://wikimedia.org/api/rest_v1/metrics/pageviews/top/bn.wikipedia/all-access/2026/09/all-days and the same for 2026/10 and 2026/11.
7. Meta vital articles: https://meta.wikimedia.org/wiki/Wikipedia:Vital_articles and the expanded level-4 lists.
8. Bangla Banglapedia: https://bn.banglapedia.org/
9. Peer edition statistics: ../wikipedia-languages-2026-12-29/wikipedias-stats.tsv

Checksum lists published by Wikimedia are in counts/dump_md5sums.txt and counts/dump_sha1sums.txt.

## Main counts (measured from the dump)

1. Namespace 0 pages in the page table: 447,554. The titles file has 447,561 rows; 7 titles are absent from the page table (titles dump a little later than page.sql).
2. Redirects: 254,156.
3. Non-redirect pages: 193,398.
4. Non-redirect pages with a Wikidata item: 190,832. Without: 2,566.
5. Non-redirect disambiguation pages: 2,592.
6. Non-redirect articles with an English Wikipedia sitelink: 169,158 (87.47%).
7. Articles whose Wikidata item has at least one P31: 178,261. Distinct P31 values: 12,489.

Titles can contain double quotes. Read these TSV files by splitting on tabs, or with Python csv and quoting=csv.QUOTE_NONE. The default csv reader merges rows and undercounts.

## Classification

Each non-redirect article gets one broad class. The class is the mapped root with the lowest priority among the item's P31 values and their P279 ancestors. Disambiguation from page_props overrides. Mapping: counts/broad_class_mapping.tsv. Per article: counts/article_classes.tsv. Counts: counts/broad_class_counts.tsv.

People (human): 65,327 articles, 33.78%. Places and geography: 34,693, 17.94%. Works: 18,837, 9.74%.

The English comparison is multi-label: each P31 pair is counted, so an article with several P31 values counts more than once. Bangla is shown the same way in counts/english_comparison_multilabel.tsv. Do not mix those shares with the one-class-per-article counts.

## Samples

Population: 193,398 non-redirect namespace 0 pages, sorted by page_id. Seed 20261229. Generator: mulberry32, partial Fisher-Yates. Python (scripts/seeded_sample.py) and JavaScript (scripts/sample_articles.js) produced byte-identical samples. The 100-article sample is the prefix of the 1,000-article sample.

## Needs and lenses

Need areas are rule-based (needs/need_area_rules.tsv). Grok Bot hand-checked sample ranks 1 to 100: 72 of 100 agreed, and all 33 biographies in that subset agreed. Treat non-biography need areas as approximate.

Lenses are kept side by side and are not combined into one score. The Meta vital list is one lens, made mostly by English-Wikipedia-oriented editors, and has a known Western and English bias. Coverage against it is not a score of worth.

## Files

1. counts/ — dump counts, classes, top P31, human occupations and citizenships, English comparison, dump checksums.
2. samples/ — seeded samples of 100 and 1,000.
3. needs/ — rules, sample classification, hand check, practical topic list.
4. lenses/ — pageviews top 300, demand vs supply, vital lists, NCTB subjects, Banglapedia title matches.
5. scripts/ — small scripts, parameterized by host or wiki where they call an API.

## Follow-up, December 29, 2026, about 3:00 PM CT

1. needs/sample100_hand_check_confusion.tsv: the 28 disagreements in the 72/100 hand check, grouped by rule category and hand category, with example titles.
2. needs/sample100_hand_check_agreement_by_category.tsv: agreement by hand category and by rule category.
3. lenses/banglapedia_bn_title_match_normalized.tsv: per-title original and normalized Banglapedia matches, with redirects followed.
4. lenses/banglapedia_match_summary.tsv: match floors. Original floor 4,117 of 6,769 counts redirect titles and disambiguation pages. Excluding disambiguation pages, the original floor is 4,022. The normalized pass finds 4,036 articles or redirects to articles. All of these are lower bounds.
