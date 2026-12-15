"""Export a survey's canonical results to Parquet, SQLite and CSV.

Usage:
    python -m isurvey.export data/<survey-id>      # needs results.jsonl (run analyze first)
    python -m isurvey.export --write-schema         # (re)write schema/*.schema.json from isurvey/fields.py

Canonical data is results.jsonl (one JSON object per site, schema/site-result.v1.schema.json)
plus survey.json (schema/survey.v1.schema.json). Everything here is generated from those
and from the raw HAR files, and can be regenerated at any time.

Tables (same names in Parquet files, SQLite and CSV):
  sites         one row per site; scalar fields as typed columns, nested fields as JSON text
  requests      one row per network request (from raw HAR)
  cookies       one row per cookie present after load, before any interaction
  technologies  one row per detected technology per site
  redirects     one row per main-document redirect hop
  survey        one row of survey metadata (JSON text in nested columns)
"""
import argparse
import csv
import json
import sqlite3
import sys
from pathlib import Path

from .analyze import jl, load_organizations, request_rows
from .domains import site_of
from .fields import FIELDS, SURVEY_SCHEMA, json_schema

ROOT = Path(__file__).resolve().parent.parent

PA = {"integer": "int64", "number": "float64", "string": "string", "boolean": "bool"}

SITE_EXTRA = [("challenge_value", "string"), ("challenge_confidence", "string"), ("consent_value", "string"),
              ("consent_confidence", "string"), ("consent_vendors", "string"), ("wall_value", "string"),
              ("wall_confidence", "string"), ("technology_names", "string")]

TABLES = {
    "requests": [("survey_id", "string"), ("n", "int64"), ("site", "string"), ("i", "int64"), ("url", "string"), ("host", "string"),
                 ("domain", "string"), ("organization", "string"), ("party", "string"), ("method", "string"), ("status", "int64"),
                 ("class", "string"), ("resource_type", "string"), ("mime", "string"), ("http_version", "string"),
                 ("transfer_bytes", "int64"), ("decoded_bytes", "int64"), ("time_ms", "float64"), ("started", "string"),
                 ("server_ip", "string"), ("telemetry_reason", "string"), ("redirect_url", "string"), ("set_cookie_count", "int64")],
    "cookies": [("survey_id", "string"), ("n", "int64"), ("site", "string"), ("name", "string"), ("domain", "string"),
                ("party", "string"), ("organization", "string"), ("lifetime_days", "float64"), ("secure", "bool"),
                ("http_only", "bool"), ("same_site", "string"), ("same_site_attribute", "string"), ("set_events", "int64")],
    "technologies": [("survey_id", "string"), ("n", "int64"), ("site", "string"), ("technology", "string"),
                     ("categories", "string"), ("confidence", "string"), ("evidence", "string")],
    "redirects": [("survey_id", "string"), ("n", "int64"), ("site", "string"), ("hop", "int64"), ("url", "string"),
                  ("method", "string"), ("status", "int64"), ("location", "string"), ("started", "float64"),
                  ("response_start_ms", "int64")],
    "survey": [("survey_id", "string"), ("started", "string"), ("finished", "string"), ("tool_version", "string"),
               ("git_commit", "string"), ("runner", "string"), ("network_exit", "string"), ("browser", "string"),
               ("user_agent", "string"), ("list", "string"), ("crawl_settings", "string")],
}


def site_columns():
    cols = []
    for name, typ, *_ in FIELDS:
        cols.append((name, PA.get(typ, "string")))  # arrays/objects become JSON text
    return cols + SITE_EXTRA


def site_row(r):
    row = {}
    for name, typ, *_ in FIELDS:
        v = r.get(name)
        row[name] = json.dumps(v, ensure_ascii=False) if (typ in ("array", "object") and v is not None) else v
    row.update(challenge_value=r["challenge"]["value"], challenge_confidence=r["challenge"]["confidence"],
               consent_value=r["consent"]["value"], consent_confidence=r["consent"]["confidence"],
               consent_vendors=" ".join(r["consent"].get("vendors") or []),
               wall_value=r["wall"]["value"], wall_confidence=r["wall"]["confidence"],
               technology_names="; ".join(r["technologies"].keys()))
    return row


def write_schema():
    (ROOT / "schema").mkdir(exist_ok=True)
    (ROOT / "schema/site-result.v1.schema.json").write_text(json.dumps(json_schema(), indent=1), encoding="utf-8")
    (ROOT / "schema/survey.v1.schema.json").write_text(json.dumps(SURVEY_SCHEMA, indent=1), encoding="utf-8")
    lines = ["# Fields of a site result (site-result.v1)", "",
             "Generated from isurvey/fields.py by python -m isurvey.export --write-schema. Every field is present in every record; null means not measured.", "",
             "| Field | Type | Unit | Description | Evidence (in raw/<dir>/) |", "|---|---|---|---|---|"]
    for name, typ, unit, desc, ev in FIELDS:
        lines.append(f"| {name} | {typ} | {unit} | {desc.replace('|', '/')} | {ev.replace('|', '/')} |")
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs/FIELDS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote schema/site-result.v1.schema.json, schema/survey.v1.schema.json, docs/FIELDS.md")


def build_tables(out: Path):
    survey = json.loads((out / "survey.json").read_text(encoding="utf-8"))
    results = [json.loads(l) for l in (out / "results.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    orgs = load_organizations()
    sid = survey["survey_id"]
    t = {"sites": [site_row(r) for r in results], "requests": [], "cookies": [], "technologies": [], "redirects": []}
    for r in results:
        key = {"survey_id": sid, "n": r["n"], "site": r["site"]}
        har_path = out / "raw" / r["dir"] / "har.json.gz"
        if har_path.exists():
            har = json.loads(jl(har_path) or "{}")
            first = site_of(r["final_url"] or r["input_url"])
            for q in request_rows((har.get("log") or {}).get("entries", []), first, orgs):
                t["requests"].append({**key, **q})
        for c in r["cookie_details"] or []:
            t["cookies"].append({**key, **c})
        for name, v in (r["technologies"] or {}).items():
            t["technologies"].append({**key, "technology": name, "categories": json.dumps(v["cats"]),
                                      "confidence": v["confidence"], "evidence": json.dumps(v["evidence"], ensure_ascii=False)})
        for i, h in enumerate(r["redirect_hops"] or []):
            t["redirects"].append({**key, "hop": i, **{k: h.get(k) for k in ("url", "method", "status", "location", "started", "response_start_ms")}})
    t["survey"] = [{"survey_id": sid, "started": survey.get("started"), "finished": survey.get("finished"),
                    "tool_version": survey.get("tool_version"), "git_commit": survey.get("git_commit"),
                    **{k: json.dumps(survey.get(k), ensure_ascii=False) for k in ("runner", "network_exit", "browser", "list", "crawl_settings")},
                    "user_agent": survey.get("user_agent")}]
    cols = {"sites": site_columns(), **TABLES}
    return t, cols


def write_parquet(out, t, cols):
    import pyarrow as pa
    import pyarrow.parquet as pq
    for name, rows in t.items():
        schema = pa.schema([(c, pa.bool_() if typ == "bool" else getattr(pa, typ)()) for c, typ in cols[name]])
        data = {c: [row.get(c) for row in rows] for c, _ in cols[name]}
        table = pa.table(data, schema=schema)
        fname = "results.parquet" if name == "sites" else f"{name}.parquet"
        pq.write_table(table, out / fname, compression="zstd")


SQLT = {"int64": "INTEGER", "float64": "REAL", "string": "TEXT", "bool": "INTEGER"}


def write_sqlite(out, t, cols):
    db = out / "survey.sqlite"
    if db.exists():
        db.unlink()
    con = sqlite3.connect(db)
    for name, rows in t.items():
        cs = cols[name]
        con.execute(f'CREATE TABLE "{name}" (' + ", ".join(f'"{c}" {SQLT[typ]}' for c, typ in cs) + ")")
        con.executemany(f'INSERT INTO "{name}" VALUES (' + ",".join("?" * len(cs)) + ")",
                        [[(int(row.get(c)) if isinstance(row.get(c), bool) else row.get(c)) for c, _ in cs] for row in rows])
    con.execute('CREATE INDEX req_site ON requests(site)')
    con.commit()
    con.close()


def write_csv(out, t, cols):
    for name, rows in t.items():
        fname = "results.csv" if name == "sites" else f"{name}.csv"
        with open(out / fname, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow([c for c, _ in cols[name]])
            for row in rows:
                w.writerow([row.get(c) for c, _ in cols[name]])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("survey_dir", nargs="?")
    ap.add_argument("--write-schema", action="store_true")
    a = ap.parse_args()
    if a.write_schema:
        write_schema()
    if a.survey_dir:
        out = Path(a.survey_dir)
        t, cols = build_tables(out)
        write_csv(out, t, cols)
        write_sqlite(out, t, cols)
        try:
            write_parquet(out, t, cols)
        except ImportError:
            print("pyarrow not installed: Parquet skipped", file=sys.stderr)
        print(", ".join(f"{k}: {len(v)} rows" for k, v in t.items()))


if __name__ == "__main__":
    main()
