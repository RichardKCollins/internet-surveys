# Survey data

Each folder is one survey: data/<date>-<runner>-<list>/. Summary files (survey.json, urls.txt,
results.jsonl, results.csv, review.csv, report.md, report.html, errors.log, crawl.log) are committed.
The raw/ folders (HAR, HTML, text, screenshots) are kept out of git because they grow large and contain
copies of third-party pages; they stay on the machine that ran the survey and can be shared separately.
Data license: CC BY 4.0.
