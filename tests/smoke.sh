#!/usr/bin/env bash
# Smoke test: crawl 3 well-known pages, analyze, report. Needs network.
set -euo pipefail
cd "$(dirname "$0")/.."
. .venv/bin/activate
tmp=$(mktemp -d)
printf 'https://example.com/\nhttps://www.wikipedia.org/\nhttps://www.debian.org/\n' > "$tmp/smoke.txt"
dir=$(python -m isurvey.crawl --list "$tmp/smoke.txt" --runner smoke --data-dir "$tmp/data" | tail -1)
python -m isurvey.analyze "$dir"
python -m isurvey.report "$dir"
n=$(wc -l < "$dir/results.jsonl")
[ "$n" -eq 3 ] || { echo "expected 3 results, got $n"; exit 1; }
grep -q '"page_kind": "content"' "$dir/results.jsonl" || { echo "no page loaded"; exit 1; }
echo "smoke test OK: $dir"
