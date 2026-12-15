# Survey data

Each folder is one survey: data/<date>-<runner>-<list>/. Summary files (survey.json, urls.txt,
results.jsonl, Parquet, SQLite, CSV, compare.html, report.md, report.html, errors.log, crawl.log) are committed.
For the surveys in this folder, raw/ (HAR without bodies, rendered HTML, visible text, screenshots) is
committed too, as evidence and as test data for anyone running these analyses: re-run the analysis step on
raw/ and compare. Raw files are third-party material, not under CC BY; see ../RAW-DATA-NOTICE.md.
Our measurements and derived files: CC BY 4.0.

Surveys here:
- 2026-12-15-grokbot-box-tranco-Q2ZV4-top1: Tranco #1 only (first pilot, older engine).
- 2026-12-15-grokbot-box-tranco-Q2ZV4-top5: Tranco #1-5, run one site at a time with --resume.
- 2026-12-15-grokbot-box-tranco-Q2ZV4-from6: Tranco #6 and up from the same list (Q2ZV4), started with
  --start 6 --limit 6 and extended one rank at a time with --resume DIR --start 6 --limit N.
  Raw folders keep the list position (raw/0006-fbcdn.net), so rank = folder number in every survey.
