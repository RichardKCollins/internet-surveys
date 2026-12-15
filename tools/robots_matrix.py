"""Summarize a robots.txt as a policy table: which crawlers may fetch which paths.

Usage: python tools/robots_matrix.py <robots.txt URL or file> <out.json> [path ...]

Stores the policy, not the file: size, SHA-256, the leading comment notice, the
named user-agent groups, and for each agent token whether each sample path is
allowed under RFC 9309 (same matcher the survey engine uses).
"""
import datetime as dt
import hashlib
import json
import sys

import requests

from isurvey.sitefetch import parse_robots, robots_decision

DEFAULT_PATHS = ["/", "/login/", "/help/", "/privacy/policy/", "/policies/", "/legal/", "/about/", "/pages/", "/groups/", "/watch/", "/marketplace/"]


def main():
    src, out = sys.argv[1], sys.argv[2]
    paths = sys.argv[3:] or DEFAULT_PATHS
    if src.startswith("http"):
        r = requests.get(src, timeout=20, headers={"User-Agent": "InternetSurveys/0.1.0 (+https://github.com/RichardKCollins/internet-surveys)"})
        text, status, origin = r.text, r.status_code, src.rsplit("/", 1)[0]
    else:
        text, status, origin = open(src, encoding="utf-8").read(), None, "https://example.invalid"
    groups = parse_robots(text)
    notice = []
    for line in text.splitlines():
        if line.startswith("#"):
            notice.append(line.lstrip("# ").rstrip())
        elif line.strip():
            break
    agents = []
    for g in groups:
        for a in g["agents"]:
            if a not in agents:
                agents.append(a)
    table = {}
    for a in agents:
        token = "*" if a == "*" else a
        table[a] = {p: robots_decision(text, origin + p, token)[0] for p in paths}
    res = {"source": src, "status": status, "checked": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
           "bytes": len(text.encode("utf-8")), "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
           "lines": len(text.splitlines()), "groups": len(groups), "agents": len(agents),
           "notice": notice[:12], "paths": paths, "allowed": table}
    with open(out, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, ensure_ascii=False)
    print(out)


if __name__ == "__main__":
    main()
