"""Check each surveyed host against Chromium's built-in HSTS preload list.

Usage:
    python -m isurvey.hstscheck data/<survey-id> [--list-file path]

Downloads net/http/transport_security_state_static.json from Chromium's main
branch once (about 11 MB), records the commit it came from, and writes
hsts_preload.json in the survey folder. analyze.py merges it into each record.
A host counts as preloaded if the list has an entry for the host itself, or for a
parent name with include_subdomains (this includes whole TLDs such as .dev).
"""
import argparse
import datetime as dt
import json
import re
from pathlib import Path

import requests

RAW_URL = "https://raw.githubusercontent.com/chromium/chromium/main/net/http/transport_security_state_static.json"
COMMITS_API = "https://api.github.com/repos/chromium/chromium/commits?path=net/http/transport_security_state_static.json&per_page=1"


def load_entries(text):
    text = re.sub(r"(?m)^\s*//.*$", "", text)  # the file has // comment lines
    return {e["name"].lower(): e for e in json.loads(text)["entries"]}


def lookup(entries, host):
    host = host.lower().rstrip(".")
    labels = host.split(".")
    for i in range(len(labels)):
        name = ".".join(labels[i:])
        e = entries.get(name)
        if not e:
            continue
        if e.get("mode") != "force-https":
            continue  # pinning-only entries do not force HTTPS
        if i == 0 or e.get("include_subdomains"):
            return {"preloaded": True, "entry": name, "include_subdomains": bool(e.get("include_subdomains")),
                    "policy": e.get("policy")}
    return {"preloaded": False, "entry": None, "include_subdomains": None, "policy": None}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("survey_dir")
    ap.add_argument("--list-file", help="use a local copy of transport_security_state_static.json")
    a = ap.parse_args()
    out = Path(a.survey_dir)
    commit = None
    if a.list_file:
        text = Path(a.list_file).read_text(encoding="utf-8")
        source = a.list_file
    else:
        text = requests.get(RAW_URL, timeout=120).text
        source = RAW_URL
        try:
            c = requests.get(COMMITS_API, timeout=30).json()[0]
            commit = {"sha": c["sha"], "date": c["commit"]["committer"]["date"]}
        except Exception:
            pass
    entries = load_entries(text)
    hosts = set()
    for d in sorted((out / "raw").iterdir()):
        m = d / "meta.json"
        if m.exists():
            meta = json.loads(m.read_text(encoding="utf-8"))
            for u in [meta.get("input_url"), meta.get("final_url")] + [h.get("url") for h in meta.get("redirect_hops") or []]:
                if u and "://" in u:
                    hosts.add(u.split("/")[2].split(":")[0].lower())
    checked = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    res = {"source": source, "chromium_commit": commit, "checked": checked, "entries_in_list": len(entries),
           "hosts": {h: dict(lookup(entries, h), list_commit=(commit or {}).get("sha"), checked=checked) for h in sorted(hosts)}}
    (out / "hsts_preload.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    for h, v in res["hosts"].items():
        print(f"{h}: {'preloaded via ' + v['entry'] if v['preloaded'] else 'not preloaded'}")


if __name__ == "__main__":
    main()
