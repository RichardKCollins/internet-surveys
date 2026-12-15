#!/usr/bin/env python3
"""Fetch the current Tranco top-sites list and write the top N as a URL list.

Tranco (https://tranco-list.eu) is a research ranking of popular domains that
combines several sources over 30 days. Each published list has a stable ID, so
a survey can say exactly which list it used.

Usage:
    python lists/tranco.py --top 100            # writes lists/tranco-<ID>-top100.txt and .json
    python lists/tranco.py --top 100 --id Q2ZV4 # a specific, citable list

Each domain becomes https://<domain>/ . Many Tranco entries are infrastructure
domains (CDNs, APIs) with no home page; the survey records what they return.
"""
import argparse
import datetime as dt
import json
import sys
from pathlib import Path

import requests

BASE = "https://tranco-list.eu"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--top", type=int, default=100)
    ap.add_argument("--id", help="Tranco list ID (default: latest)")
    ap.add_argument("--out-dir", default=str(Path(__file__).resolve().parent))
    a = ap.parse_args()
    s = requests.Session()
    s.headers["User-Agent"] = "InternetSurveys/0.1 (tranco list fetch)"
    list_id = a.id or s.get(f"{BASE}/top-1m-id", timeout=30).text.strip()
    if not list_id.isalnum():
        sys.exit(f"unexpected list id: {list_id!r}")
    r = s.get(f"{BASE}/download/{list_id}/{a.top}", timeout=60)
    r.raise_for_status()
    domains = []
    for line in r.text.splitlines():
        parts = line.strip().split(",")
        if len(parts) == 2 and parts[0].isdigit():
            domains.append((int(parts[0]), parts[1].strip().lower()))
    if len(domains) < a.top:
        print(f"warning: got {len(domains)} domains, asked for {a.top}", file=sys.stderr)
    stem = Path(a.out_dir) / f"tranco-{list_id}-top{a.top}"
    fetched = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    lines = [f"# Tranco list {list_id}, top {a.top}, fetched {fetched}",
             f"# {BASE}/list/{list_id}/1000000 ; rank in comments", ""]
    lines += [f"https://{d}/" for _, d in domains]
    stem.with_suffix(".txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    meta = {"source": "tranco", "tranco_list_id": list_id, "tranco_list_url": f"{BASE}/list/{list_id}/1000000",
            "top_n": a.top, "fetched": fetched, "ranks": {d: rank for rank, d in domains},
            "citation": "Le Pochat et al., Tranco: A Research-Oriented Top Sites Ranking Hardened Against Manipulation, NDSS 2019"}
    stem.with_suffix(".json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(stem.with_suffix(".txt"))


if __name__ == "__main__":
    main()
