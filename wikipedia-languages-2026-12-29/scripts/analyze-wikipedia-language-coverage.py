#!/usr/bin/env python3
"""
analyze-wikipedia-language-coverage.py

Joins live Wikipedia statistics and dump sizes (raw/wikipedia-stats-raw.tsv, from
collect-wikipedia-stats.mjs) with Wikidata speaker counts, Wikidata official-language
and population data for countries, and World Bank Internet-use shares. Writes the
#-header TSV tables and rankings for the Wikipedia language coverage survey.

Prepared by Grok Bot for Richard Collins, The Internet Foundation, December 29, 2026.
License: MIT (code). Data: see each TSV header.

Usage: python3 analyze-wikipedia-language-coverage.py <raw-dir> <out-dir>
"""
import csv, json, sys, os, collections, datetime, re

RAW = sys.argv[1] if len(sys.argv) > 1 else "raw"
OUT = sys.argv[2] if len(sys.argv) > 2 else "out"
os.makedirs(OUT, exist_ok=True)
csv.field_size_limit(10**9)

def rd(p):
    with open(os.path.join(RAW, p), encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))

def lab(x):
    x = (x or "").strip()
    if x.startswith('"'):
        x = x[1:x.rfind('"')]
    return x

def qid(x):
    return (x or "").strip("<>").split("/")[-1]

def num(x):
    try:
        return float(x)
    except Exception:
        return None

def year(t):
    t = lab(t)
    m = re.match(r"(-?\d+)-", t)
    return int(m.group(1)) if m else None

CREATED = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-6))).strftime("%Y-%m-%d %H:%M CT (America/Chicago, UTC-6)")

def write_tsv(name, title, columns, rows, sources, notes=(), license_="CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/); underlying Wikipedia statistics CC BY-SA 4.0, Wikidata CC0, World Bank CC BY 4.0"):
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write("# format: TIF-Internet-Surveys-TSV-v1\n")
        f.write(f"# title: {title}\n")
        f.write(f"# license: {license_}\n")
        f.write("# owner: Richard Collins (@RichardKCollin2), The Internet Foundation\n")
        f.write("# prepared_by: Grok Bot\n")
        f.write(f"# created: {CREATED}\n")
        for s in sources:
            f.write(f"# source: {s}\n")
        f.write("# encoding: UTF-8\n")
        f.write("# delimiter: tab\n")
        f.write("# missing_value: NA means not available, not measured, or not applicable\n")
        for n in notes:
            f.write(f"# note: {n}\n")
        f.write(f"# columns: {', '.join(c for c, _ in columns)}\n")
        for c, d in columns:
            f.write(f"#   {c} = {d}\n")
        f.write(f"# rows: {len(rows)}\n")
        f.write("\t".join(c for c, _ in columns) + "\n")
        for r in rows:
            vals = []
            for c, _ in columns:
                v = r.get(c, "NA")
                if v is None or v == "":
                    v = "NA"
                if isinstance(v, float):
                    v = f"{v:.2f}" if abs(v) < 1e15 else str(v)
                vals.append(str(v).replace("\t", " ").replace("\n", " "))
            f.write("\t".join(vals) + "\n")
    return path

# ---------- Wikipedia statistics ----------
stats = list(csv.DictReader(open(os.path.join(RAW, "wikipedia-stats-raw.tsv"), encoding="utf-8"), delimiter="\t"))
for w in stats:
    for k in ["pages", "articles", "edits", "images", "users", "activeusers", "admins", "articles_dump_bytes", "titles_ns0_bytes"]:
        w[k] = int(w[k]) if w.get(k, "").strip().isdigit() else None

# ---------- edition -> language item ----------
ed = rd("wikidata-wikipedia-editions.tsv")
ed_by_db = collections.defaultdict(list)
for r in ed:
    ed_by_db[lab(r["?dbname"])].append((qid(r["?lang"]), lab(r["?langLabel"]), qid(r["?edition"])))

# manual choices where an edition item lists more than one language of content
MULTI_CHOICE = {
    "arwiki": "Q13955",      # Arabic (edition also lists Modern Standard Arabic)
    "tlwiki": "Q34057",      # Tagalog (edition also lists Filipino)
    "nnwiki": "Q25164",      # Nynorsk
    "adywiki": "Q27776",     # Adyghe
    "nowiki": "Q25167",      # Bokmal
}
# editions whose Wikidata edition item was not typed as a Wikipedia language edition (Q10876391);
# matched by Wikimedia/ISO language code to the language item of the same name
FALLBACK = {
    "aawiki": ("Q27811", "Afar"), "akwiki": ("Q28026", "Akan"), "chowiki": ("Q32979", "Choctaw"),
    "crwiki": ("Q33390", "Cree"), "howiki": ("Q33617", "Hiri Motu"), "hzwiki": ("Q33315", "Herero"),
    "iiwiki": ("Q34235", "Nuosu"), "isvwiki": ("Q148971", "Interslavic"), "kjwiki": ("Q1405077", "Kwanyama"),
    "klwiki": ("Q25355", "Greenlandic"), "krwiki": ("Q36094", "Kanuri"), "lrcwiki": ("Q19933293", "Northern Luri"),
    "mhwiki": ("Q36280", "Marshallese"), "muswiki": ("Q523014", "Muscogee"), "nawiki": ("Q13307", "Nauruan"),
    "ngwiki": ("Q33900", "Ndonga"), "pihwiki": ("Q36554", "Pitkern"),
}
for w in stats:
    db = w["dbname"]
    if db in ed_by_db:
        cands = ed_by_db[db]
        pick = MULTI_CHOICE.get(db)
        c = [x for x in cands if x[0] == pick][0] if pick else cands[0]
        w["lang_qid"], w["lang_name"] = c[0], c[1]
        w["edition_qid"] = c[2]
        w["lang_match"] = "Wikidata edition item, language of work (P407)" + ("; chose one of several listed" if pick else "")
    elif db in FALLBACK:
        w["lang_qid"], w["lang_name"] = FALLBACK[db]
        w["edition_qid"] = ""
        w["lang_match"] = "language code match (edition item not typed Q10876391)"
    else:
        w["lang_qid"], w["lang_name"], w["edition_qid"], w["lang_match"] = "", "", "", "unmatched"

# ---------- speakers ----------
sp = rd("wikidata-speakers.tsv")
refs = rd("wikidata-speaker-refs.tsv")
ref_by_st = collections.defaultdict(list)
for r in refs:
    ref_by_st[r["?st"]].append(r)

L1 = {"first language", "native speaker"}
L2 = {"second language", "foreign language"}
TOTAL = {"", "whole", "worldwide", "sum", "speaker"}

statements = collections.defaultdict(list)
for r in sp:
    if "Deprecated" in r["?rank"]:
        continue
    part = lab(r["?partLabel"])
    kind = "L1" if part in L1 else "L2" if part in L2 else "total_or_unspecified" if part in TOTAL else "subset_or_other"
    st = {
        "lang": qid(r["?lang"]), "st": r["?st"], "n": num(r["?speakers"]), "year": year(r["?time"]),
        "part": part, "kind": kind, "preferred": "Preferred" in r["?rank"], "det": qid(r["?det"]),
    }
    if st["n"] is None:
        continue
    rs = ref_by_st.get(r["?st"], [])
    srcs = []
    for x in rs:
        s = lab(x["?statedInLabel"]) or (x["?refUrl"].strip("<>") if x["?refUrl"] else "")
        if s and s not in srcs:
            srcs.append(s)
    st["refs"] = "; ".join(srcs[:3])
    statements[st["lang"]].append(st)

def pick_recent(lst):
    if not lst:
        return None
    # preferred rank first if any preferred; then latest year (undated last); then largest
    pref = [s for s in lst if s["preferred"]]
    pool = pref if pref else lst
    return sorted(pool, key=lambda s: (s["year"] if s["year"] is not None else -9999, s["n"]), reverse=True)[0]

def speakers_for(lang):
    lst = statements.get(lang, [])
    usable = [s for s in lst if s["kind"] != "subset_or_other"]
    explicit = [s for s in usable if s["part"] in {"whole", "worldwide", "sum"}]
    l1 = pick_recent([s for s in lst if s["kind"] == "L1"])
    l2 = pick_recent([s for s in lst if s["kind"] == "L2"])
    unspec = pick_recent([s for s in lst if s["kind"] == "total_or_unspecified" and s not in explicit])
    recent = pick_recent(usable)
    head, basis = None, "no speaker count on Wikidata"
    if explicit:
        head, basis = pick_recent(explicit), "total (qualified whole, worldwide, or sum)"
    else:
        # L1 plus L2, only when both carry the same year, as an estimated total
        if l1 and l2 and l1["year"] and l1["year"] == l2["year"]:
            head = {"n": l1["n"] + l2["n"], "year": l1["year"], "part": "first + second language, same year", "preferred": False,
                    "refs": "; ".join(x for x in [l1["refs"], l2["refs"]] if x), "st": l1["st"] + " + " + l2["st"], "kind": "estimated_total"}
            basis = "estimated total = L1 + L2 of the same year"
        else:
            # otherwise the largest of the preferred/most recent L1 and unqualified statements
            cands = [s for s in (l1, unspec) if s]
            if cands:
                head = sorted(cands, key=lambda s: s["n"], reverse=True)[0]
                basis = "L1 (first language)" if head["kind"] == "L1" else "unqualified count (treated as total)"
                other = [s for s in cands if s is not head]
                if other:
                    basis += "; larger of L1 and unqualified counts"
            elif l2:
                head, basis = l2, "L2 only"
    return {"headline": head, "basis": basis, "l1": l1, "l2": l2, "total": explicit[0] if explicit else None, "recent": recent, "count": len(lst)}

# ---------- countries ----------
cr = rd("wikidata-countries-official-languages-broad.tsv")
EXCLUDE_COUNTRIES = {"Q756617", "Q17765809", "Q55"}  # Kingdom of Denmark (realm), Third Hellenic Republic (historic), Netherlands (constituent; Kingdom of the Netherlands Q29999 carries NLD)
countries = {}
for r in cr:
    c = qid(r["?country"])
    if c in EXCLUDE_COUNTRIES:
        continue
    d = countries.setdefault(c, {"qid": c, "name": lab(r["?countryLabel"]), "iso3": lab(r["?iso3"]), "iso2": lab(r["?iso2"]),
                                 "un_member": "yes" if "true" in r["?un"] else "no", "pops": [], "langs": {}})
    p = num(r["?pop"])
    if p is not None:
        d["pops"].append((year(r["?popTime"]) or -1, p, lab(r["?popTime"])[:10]))
    L = qid(r["?lang"])
    part = lab(r["?langTypeLabel"])
    d["langs"].setdefault(L, {"name": lab(r["?langLabel"]), "parts": set()})["parts"].add(part)

for d in countries.values():
    if d["pops"]:
        y, p, t = sorted(d["pops"])[-1]
        d["population"], d["population_date"] = int(p), t
    else:
        d["population"], d["population_date"] = None, ""
    nat = {L for L, v in d["langs"].items() if "" in v["parts"]}
    d["national_langs"] = nat

# World Bank internet use: latest non-empty value per economy
wb = json.load(open(os.path.join(RAW, "worldbank-internet-users-all.json"), encoding="utf-8"))
wb_latest = {}
for r in wb[1]:
    if r["value"] is None or not r["countryiso3code"]:
        continue
    k = r["countryiso3code"]
    if k not in wb_latest or r["date"] > wb_latest[k]["date"]:
        wb_latest[k] = {"date": r["date"], "value": r["value"], "name": r["country"]["value"]}
for d in countries.values():
    w = wb_latest.get(d["iso3"])
    d["internet_pct"] = w["value"] if w else None
    d["internet_year"] = w["date"] if w else ""
    d["internet_users_est"] = (d["population"] * w["value"] / 100.0) if (w and d["population"]) else None

# language aliases: official-language items that are variants of a Wikipedia language
ALIAS = {
    "Q56467": "Q13955",      # Modern Standard Arabic -> Arabic
    "Q33298": "Q34057",      # Filipino -> Tagalog (fil Wikipedia)
    "Q25167": "Q25167",
}
def canon(L):
    return ALIAS.get(L, L)

lang_countries = collections.defaultdict(lambda: {"national": [], "regional": []})
for d in countries.values():
    for L, v in d["langs"].items():
        key = canon(L)
        if "" in v["parts"]:
            lang_countries[key]["national"].append(d)
        else:
            lang_countries[key]["regional"].append((d, sorted(p for p in v["parts"] if p)))

# ---------- per-edition rows ----------
rows = []
for w in stats:
    s = speakers_for(w["lang_qid"]) if w["lang_qid"] else {"headline": None, "basis": "language not matched", "l1": None, "l2": None, "total": None, "recent": None, "count": 0}
    lc = lang_countries.get(w["lang_qid"], {"national": [], "regional": []})
    nat = lc["national"]
    sole = [d for d in nat if len(d["national_langs"]) == 1]
    pop = sum(d["population"] or 0 for d in nat)
    inet = sum(d["internet_users_est"] or 0 for d in nat)
    head = s["headline"]
    spk = head["n"] if head else None
    art = w["articles"]
    r = dict(w)
    r.update({
        "speakers": int(spk) if spk else None,
        "speakers_basis": s["basis"],
        "speakers_year": head["year"] if head and head["year"] else "NA",
        "speakers_part": (head["part"] or "none") if head else "NA",
        "speakers_preferred_rank": ("yes" if head["preferred"] else "no") if head else "NA",
        "speakers_references": (head["refs"] or "none recorded") if head else "NA",
        "speakers_l1": int(s["l1"]["n"]) if s["l1"] else None,
        "speakers_l1_year": s["l1"]["year"] if s["l1"] and s["l1"]["year"] else "NA",
        "speakers_l2": int(s["l2"]["n"]) if s["l2"] else None,
        "speakers_l2_year": s["l2"]["year"] if s["l2"] and s["l2"]["year"] else "NA",
        "speaker_statements": s["count"],
        "official_countries_national": len(nat),
        "official_country_names": "; ".join(sorted(d["name"] for d in nat)) or "none",
        "sole_official_countries": len(sole),
        "sole_official_country_names": "; ".join(sorted(d["name"] for d in sole)) or "none",
        "regional_official_countries": len(lc["regional"]),
        "regional_official_detail": "; ".join(sorted(f"{d['name']} ({', '.join(p)})" for d, p in lc["regional"])) or "none",
        "official_countries_population": pop if nat else None,
        "official_countries_internet_users_proxy": int(inet) if nat else None,
        "articles_per_million_speakers": (art / spk * 1e6) if (spk and art is not None) else None,
        "active_users_per_million_speakers": (w["activeusers"] / spk * 1e6) if (spk and w["activeusers"] is not None) else None,
        "articles_dump_mb": (w["articles_dump_bytes"] / 1e6) if w["articles_dump_bytes"] else None,
        "dump_mb_per_million_speakers": (w["articles_dump_bytes"] / 1e6 / spk * 1e6) if (spk and w["articles_dump_bytes"]) else None,
        "articles_per_active_user": (art / w["activeusers"]) if w["activeusers"] else None,
        "articles_per_page": (art / w["pages"]) if w["pages"] else None,
    })
    rows.append(r)

# bot-heavy flag: articles per active user far above the median
apu = sorted(r["articles_per_active_user"] for r in rows if r["articles_per_active_user"])
median_apu = apu[len(apu) // 2]
for r in rows:
    a = r["articles_per_active_user"]
    r["bot_heavy_flag"] = "yes" if (a and a > 10 * median_apu) else "no"
    r["status"] = "closed" if r["closed"] == "yes" else "open"
    r["median_articles_per_active_user"] = median_apu

json.dump({"median_articles_per_active_user": median_apu}, open(os.path.join(OUT, "analysis-notes.json"), "w"))

SRC_STATS = [
    "Wikipedia list: https://meta.wikimedia.org/w/api.php?action=sitematrix&format=json&smtype=language (retrieved 2026-12-29)",
    "Live statistics: https://<code>.wikipedia.org/w/api.php?action=query&meta=siteinfo&siprop=statistics&format=json (retrieved 2026-12-29)",
    "Dump sizes: HTTP HEAD https://dumps.wikimedia.org/<dbname>/latest/<dbname>-latest-pages-articles.xml.bz2 and -latest-all-titles-in-ns0.gz (retrieved 2026-12-29)",
    "Edition language: Wikidata SPARQL, Wikipedia language editions (instance of Q10876391) with language of work P407 (retrieved 2026-12-29)",
    "Speakers: Wikidata P1098 number of speakers with P518 and P585 qualifiers, rank, and references (retrieved 2026-12-29)",
    "Countries: Wikidata UN members (P463 Q1065), sovereign states (Q3624078), countries (Q6256), official language P37 with P518, population P1082 (retrieved 2026-12-29)",
    "Internet use: World Bank indicator IT.NET.USER.ZS, https://api.worldbank.org/v2/country/all/indicator/IT.NET.USER.ZS?format=json&per_page=20000 (retrieved 2026-12-29; database last updated 2026-12-16)",
]

cols = [
    ("code", "Wikipedia language code as used in the site address"),
    ("dbname", "Wikimedia database name"),
    ("url", "edition address"),
    ("name_english", "language name in English from the site matrix"),
    ("name_local", "language name in its own language from the site matrix"),
    ("closed", "closed flag from the site matrix (closed key present)"),
    ("status", "open or closed; closed editions are read-only and listed separately"),
    ("lang_qid", "Wikidata item of the language"),
    ("lang_name", "Wikidata English label of the language"),
    ("lang_match", "how the edition was matched to its language item"),
    ("articles", "content pages counted as articles by siteinfo statistics (unique article titles in namespace 0)"),
    ("pages", "all pages including talk, user, project, and redirect pages"),
    ("edits", "all edits"),
    ("images", "files uploaded locally to this edition; most media is on Wikimedia Commons and is not counted here"),
    ("users", "registered users"),
    ("activeusers", "active users (edited in the last 30 days)"),
    ("admins", "administrators"),
    ("articles_dump_bytes", "size in bytes of latest pages-articles XML dump, bzip2 compressed"),
    ("articles_dump_mb", "same size in megabytes (1 MB = 1,000,000 bytes)"),
    ("articles_dump_last_modified", "Last-Modified of that dump file"),
    ("titles_ns0_bytes", "size in bytes of latest all-titles-in-ns0.gz"),
    ("titles_ns0_last_modified", "Last-Modified of the titles file"),
    ("speakers", "headline speaker count from Wikidata"),
    ("speakers_basis", "whether the headline is a total or an L1 count"),
    ("speakers_year", "point in time (P585) of the headline statement"),
    ("speakers_part", "applies-to-part (P518) qualifier of the headline statement"),
    ("speakers_preferred_rank", "whether the headline statement has preferred rank"),
    ("speakers_references", "references of the headline statement (stated in, or reference URL)"),
    ("speakers_l1", "most recent or preferred L1 speaker count, if any"),
    ("speakers_l1_year", "year of that L1 count"),
    ("speakers_l2", "most recent or preferred L2 speaker count, if any"),
    ("speakers_l2_year", "year of that L2 count"),
    ("speaker_statements", "number of non-deprecated P1098 statements on the language item"),
    ("official_countries_national", "countries and states where the language is an official language at national level"),
    ("official_country_names", "their names"),
    ("sole_official_countries", "of those, countries where it is the only national official language"),
    ("sole_official_country_names", "their names"),
    ("regional_official_countries", "countries where it is official only in a region or part"),
    ("regional_official_detail", "those countries and regions"),
    ("official_countries_population", "sum of latest Wikidata populations of the national-level countries"),
    ("official_countries_internet_users_proxy", "upper-bound proxy: sum over those countries of population times World Bank Internet-use share"),
    ("articles_per_million_speakers", "articles divided by headline speakers, times 1,000,000"),
    ("active_users_per_million_speakers", "active users divided by headline speakers, times 1,000,000"),
    ("dump_mb_per_million_speakers", "articles dump MB divided by headline speakers, times 1,000,000"),
    ("articles_per_active_user", "articles divided by active users"),
    ("bot_heavy_flag", "yes if articles per active user is more than 10 times the median across editions"),
]
rows_sorted = sorted(rows, key=lambda r: -(r["articles"] or 0))
write_tsv("wikipedias-stats.tsv", "Wikipedia language editions: live size, dump sizes, speakers, countries, and coverage ratios, December 29, 2026", cols, rows_sorted, SRC_STATS,
          notes=["Local file counts understate media because most images are stored on Wikimedia Commons; Commons files were not counted per language.",
                 "Speaker counts are third-party values recorded on Wikidata, often from Ethnologue or censuses; they are not measured here.",
                 "The Internet-users proxy counts everyone online in countries where the language is official, including people who do not speak it, so it is an upper bound.",
                 "Simple English, Taraskievica Belarusian, and similar editions share a language with another edition; each edition is kept as its own row."])

# speakers table: one row per edition with all speaker statements
srows = []
for r in rows_sorted:
    for s in statements.get(r["lang_qid"], []):
        srows.append({"code": r["code"], "lang_qid": r["lang_qid"], "lang_name": r["lang_name"], "speakers": int(s["n"]),
                      "year": s["year"] or "NA", "applies_to_part": s["part"] or "none", "kind": s["kind"],
                      "rank": "preferred" if s["preferred"] else "normal", "references": s["refs"] or "none recorded",
                      "statement": s["st"].strip("<>"), "used_as_headline": "yes" if (speakers_for(r["lang_qid"])["headline"] or {}).get("st") == s["st"] else "no"})
write_tsv("speakers.tsv", "Wikidata number-of-speakers statements (P1098) for the languages of Wikipedia editions", [
    ("code", "Wikipedia language code"), ("lang_qid", "Wikidata language item"), ("lang_name", "language name"),
    ("speakers", "number of speakers"), ("year", "point in time year"), ("applies_to_part", "P518 qualifier"),
    ("kind", "L1, L2, total_or_unspecified, or subset_or_other"), ("rank", "statement rank"),
    ("references", "stated in or reference URL"), ("statement", "Wikidata statement URI"),
    ("used_as_headline", "yes if this statement is the headline speaker count used in the rankings")], srows,
    ["Wikidata SPARQL https://query.wikidata.org/sparql, properties P1098, P518, P585, references P248 and P854 (retrieved 2026-12-29)"],
    license_="CC0 1.0 (Wikidata)")

# countries table
crows = []
for d in sorted(countries.values(), key=lambda d: d["name"]):
    natnames = sorted(d["langs"][L]["name"] for L in d["national_langs"])
    reg = sorted(f"{v['name']} ({', '.join(sorted(p for p in v['parts'] if p))})" for L, v in d["langs"].items() if "" not in v["parts"])
    crows.append({"country_qid": d["qid"], "country": d["name"], "iso3": d["iso3"] or "NA", "un_member": d["un_member"],
                  "population": d["population"], "population_date": d["population_date"] or "NA",
                  "internet_use_pct": d["internet_pct"], "internet_use_year": d["internet_year"] or "NA",
                  "internet_users_est": int(d["internet_users_est"]) if d["internet_users_est"] else None,
                  "national_official_languages": "; ".join(natnames) or "none",
                  "national_official_language_qids": "; ".join(sorted(d["national_langs"])) or "none",
                  "regional_official_languages": "; ".join(reg) or "none"})
write_tsv("countries.tsv", "Countries and states with official languages, population, and Internet-use share", [
    ("country_qid", "Wikidata item"), ("country", "English label"), ("iso3", "ISO 3166-1 alpha-3"), ("un_member", "member of the United Nations"),
    ("population", "latest Wikidata population (P1082)"), ("population_date", "date of that population"),
    ("internet_use_pct", "World Bank IT.NET.USER.ZS, latest non-empty year"), ("internet_use_year", "year of that share"),
    ("internet_users_est", "population times Internet-use share, estimate"),
    ("national_official_languages", "official languages with no applies-to-part qualifier"),
    ("national_official_language_qids", "their Wikidata items"),
    ("regional_official_languages", "official languages limited to a region or part")], crows,
    SRC_STATS[4:], notes=["Excluded as duplicates or historical: Kingdom of Denmark (Q756617), Third Hellenic Republic (Q17765809), Netherlands (Q55; the Kingdom of the Netherlands Q29999 carries ISO code NLD)."])

# ---------- rankings ----------
rank_cols = [
    ("rank", "position in this list"), ("code", "Wikipedia code"), ("language", "language name in English"),
    ("articles", "articles"), ("speakers", "headline speakers"), ("speakers_basis", "total or L1"), ("speakers_year", "year of speaker count"),
    ("articles_per_million_speakers", "articles per million headline speakers"),
    ("activeusers", "active users"), ("active_users_per_million_speakers", "active users per million speakers"),
    ("articles_dump_mb", "compressed articles dump size in MB"),
    ("official_countries_national", "countries where official at national level"), ("official_country_names", "their names"),
    ("sole_official_country_names", "countries where it is the sole national official language"),
    ("official_countries_population", "population of those countries"),
    ("official_countries_internet_users_proxy", "Internet-user upper-bound proxy"),
    ("articles_per_active_user", "articles per active user"), ("bot_heavy_flag", "bot-heavy flag"),
]
def rank_rows(lst):
    out = []
    for i, r in enumerate(lst, 1):
        d = dict(r); d["rank"] = i; d["language"] = r["name_english"]
        out.append(d)
    return out

largest = rows_sorted[:30]
write_tsv("ranking-a-largest-by-articles.tsv", "Ranking (a): the 30 largest Wikipedia editions by article count", rank_cols, rank_rows(largest), SRC_STATS)

elig = [r for r in rows if r["speakers"] and r["speakers"] >= 1_000_000 and r["articles"] is not None and r["status"] == "open"]
b = sorted(elig, key=lambda r: (r["articles_per_million_speakers"], -r["speakers"]))[:30]
write_tsv("ranking-b-least-covered-per-speaker.tsv", "Ranking (b): 30 editions with at least 1 million speakers and the fewest articles per million speakers", rank_cols, rank_rows(b), SRC_STATS,
          notes=["Languages with several editions (for example Belarusian) are counted per edition."])

# (c) weighted toward languages official in countries: score = speakers + official-country population, among official languages, lowest articles per million of that combined base
c_elig = [r for r in rows if r["status"] == "open" and r["official_countries_national"] and r["articles"] is not None and ((r["speakers"] or 0) >= 1_000_000 or (r["official_countries_population"] or 0) >= 1_000_000)]
for r in c_elig:
    base = max(r["speakers"] or 0, r["official_countries_population"] or 0)
    r["coverage_base"] = base
    r["articles_per_million_of_base"] = r["articles"] / base * 1e6 if base else None
c_spk = sorted([r for r in c_elig if r["articles_per_million_speakers"] is not None], key=lambda r: (r["articles_per_million_speakers"], -r["speakers"]))[:30]
c = sorted([r for r in c_elig if r["articles_per_million_of_base"] is not None], key=lambda r: r["articles_per_million_of_base"])[:30]
ccols = rank_cols[:8] + [("coverage_base", "larger of headline speakers and population of countries where the language is official"),
                         ("articles_per_million_of_base", "articles per million of coverage_base")] + rank_cols[8:]
write_tsv("ranking-c-least-covered-official-languages.tsv", "Ranking (c): 30 open editions of languages official at national level in at least one country, fewest articles per million speakers", rank_cols, rank_rows(c_spk), SRC_STATS,
          notes=["Same measure as ranking (b), restricted to languages that are official at national level in at least one country or state, so languages that countries depend on are weighted in.",
                 "Official status on Wikidata includes co-official and national minority languages (for example Romani in Sweden, and 16 official languages of Zimbabwe), so official does not always mean the main language of a country."])
ccols = rank_cols[:8] + [("coverage_base", "larger of headline speakers and population of countries where the language is official"),
                         ("articles_per_million_of_base", "articles per million of coverage_base")] + rank_cols[8:]
write_tsv("ranking-c2-official-languages-by-country-population.tsv", "Ranking (c2): 30 open editions of languages official in at least one country, fewest articles per million of the larger of speakers and official-country population", ccols, rank_rows(c), SRC_STATS,
          notes=["Using the larger of speakers and official-country population gives weight to languages that whole countries depend on, even when the Wikidata speaker count is an L1-only or dated figure.",
                 "Where a country has many official languages, its whole population is counted for each of them, so this is an upper-bound weighting."])
closed_rows = sorted([r for r in rows if r["status"] == "closed"], key=lambda r: -(r["speakers"] or 0))
write_tsv("closed-editions.tsv", "Closed (read-only) Wikipedia editions, with speakers and countries", rank_cols, rank_rows(closed_rows), SRC_STATS,
          notes=["Closed editions are listed in Wikimedia's closed.dblist and carry an empty closed attribute in the site matrix."])

# (d) languages with >= 5 million speakers and no open Wikipedia
wiki_langs = {r["lang_qid"] for r in rows}
codes = rd("wikidata-language-codes.tsv")
names = {}
for r in codes:
    names[qid(r["?lang"])] = lab(r["?langLabel"])
# languages that have a Wikimedia code but whose wiki is not a Wikipedia? Use P424 presence as 'has some Wikimedia project' info
p424 = collections.defaultdict(set)
for r in rd("wikidata-wikimedia-language-codes.tsv"):
    p424[qid(r["?lang"])].add(lab(r["?wm"]))
d_rows = []
for L, lst in statements.items():
    if L in wiki_langs:
        continue
    s = speakers_for(L)
    h = s["headline"]
    if not h or h["n"] < 5_000_000:
        continue
    nm = names.get(L, L)
    d_rows.append({"lang_qid": L, "language": nm, "speakers": int(h["n"]), "speakers_basis": s["basis"], "speakers_year": h["year"] or "NA",
                   "speakers_references": h["refs"] or "none recorded", "wikimedia_codes_on_item": "; ".join(sorted(p424.get(L, []))) or "none",
                   "official_countries_national": len(lang_countries.get(L, {"national": []})["national"]),
                   "official_country_names": "; ".join(sorted(d["name"] for d in lang_countries.get(L, {"national": []})["national"])) or "none"})
classes = rd("wikidata-language-classes.tsv")
cls_of = collections.defaultdict(set)
parents = collections.defaultdict(set)
labels = dict(names)
for r in classes:
    i = qid(r["?item"])
    labels[i] = lab(r["?itemLabel"]) or labels.get(i, i)
    if r["?class"]:
        cls_of[i].add(lab(r["?classLabel"]))
    if r["?parent"]:
        parents[i].add(qid(r["?parent"]))
children = collections.defaultdict(set)
for i, ps in parents.items():
    for pp in ps:
        children[pp].add(i)
wiki_lang_codes = collections.defaultdict(list)
for r in rows:
    wiki_lang_codes[r["lang_qid"]].append(r["code"] + (" (closed)" if r["status"] == "closed" else ""))
code_to_wiki = {r["code"]: r for r in rows}
MANUAL_RELATED = {
    "Q7976": "English (en)",
    "Q110620923": "Indonesian (id)",
    "Q36778": "Southern Min / Minnan (zh-min-nan)",
    "Q262828": "Chinese (zh)",
    "Q979914": "French (fr)",
    "Q665624": "English (en)",
    "Q7258609": "Spanish (es)",
    "Q56573": "Arabic (ar), as an Arabic variety",
    "Q56592": "Arabic (ar) or Egyptian Arabic (arz), as an Arabic variety",
    "Q56578": "Arabic (ar), as an Arabic variety",
    "Q56579": "Arabic (ar), as an Arabic variety",
    "Q56608": "Arabic (ar), as an Arabic variety",
}
GROUP = {"language family", "macrofamily", "language group", "dialect group", "dialect cluster", "dialect continuum", "language phylum"}
for d in d_rows:
    L = d["lang_qid"]
    d["language"] = labels.get(L, d["language"])
    anc, stack = set(), list(parents[L])
    while stack:
        x = stack.pop()
        if x in anc:
            continue
        anc.add(x)
        stack += list(parents[x])
    related = []
    for a in sorted(anc):
        if a in wiki_lang_codes:
            related.append("variety or part of " + labels.get(a, a) + " (" + ", ".join(wiki_lang_codes[a]) + ")")
    for c in sorted(children[L]):
        if c in wiki_lang_codes:
            related.append("includes " + labels.get(c, c) + " (" + ", ".join(wiki_lang_codes[c]) + ")")
    for c in sorted(p424.get(L, [])):
        if c in code_to_wiki and code_to_wiki[c]["lang_qid"] != L:
            related.append("Wikimedia code " + c + " is the " + code_to_wiki[c]["name_english"] + " edition")
    if cls_of[L] & GROUP:
        d["assessment"] = "language family or group, not a single language"
    elif related:
        d["assessment"] = "served by a related edition: " + "; ".join(related)
    elif L in MANUAL_RELATED:
        d["assessment"] = "served by a related edition: " + MANUAL_RELATED[L] + " (manual check)"
    elif "dialect" in cls_of[L] and not (cls_of[L] & {"modern language", "natural language", "language"}):
        d["assessment"] = "dialect; check which edition serves it"
    else:
        d["assessment"] = "no related Wikipedia edition found (tentative)"
    d["wikidata_classes"] = "; ".join(sorted(cls_of[L])) or "NA"
d_rows.sort(key=lambda r: -r["speakers"])
write_tsv("ranking-d-large-languages-without-wikipedia.tsv", "Ranking (d), tentative: Wikidata languages with at least 5 million speakers and no Wikipedia edition matched to them", [
    ("lang_qid", "Wikidata item"), ("language", "English label"), ("speakers", "headline speakers"), ("speakers_basis", "total or L1"),
    ("speakers_year", "year"), ("speakers_references", "references"), ("wikimedia_codes_on_item", "Wikimedia language codes recorded on the item"),
    ("wikidata_classes", "instance-of classes on Wikidata"), ("assessment", "whether the item is a family, is served by a related edition, or appears to have no Wikipedia"),
    ("official_countries_national", "countries where official at national level"), ("official_country_names", "their names")], d_rows,
    SRC_STATS[3:5], notes=["Tentative: the list includes language families, macrolanguages, dialect groups, and varieties whose speakers are also counted under a language that does have a Wikipedia. Each row needs a human check."])

# bot-heavy list
bh = sorted([r for r in rows if r["articles_per_active_user"]], key=lambda r: -r["articles_per_active_user"])[:25]
write_tsv("bot-heavy-editions.tsv", "Editions with the most articles per active user, a sign of bot-created articles", rank_cols, rank_rows(bh), SRC_STATS,
          notes=[f"Median articles per active user across editions: {median_apu:.1f}. Flag threshold: more than 10 times the median."])

summary = {
    "editions": len(rows),
    "closed": sum(1 for r in rows if r["closed"] == "yes"),
    "with_stats": sum(1 for r in rows if r["articles"] is not None),
    "with_speakers": sum(1 for r in rows if r["speakers"]),
    "total_articles": sum(r["articles"] or 0 for r in rows),
    "total_pages": sum(r["pages"] or 0 for r in rows),
    "total_local_files": sum(r["images"] or 0 for r in rows),
    "total_dump_bytes": sum(r["articles_dump_bytes"] or 0 for r in rows),
    "dump_missing": [r["code"] for r in rows if not r["articles_dump_bytes"]],
    "titles_missing": [r["code"] for r in rows if not r["titles_ns0_bytes"]],
    "median_apu": median_apu,
    "countries": len(countries),
    "unmatched_lang": [r["code"] for r in rows if not r["lang_qid"]],
    "no_speakers": [(r["code"], r["lang_name"]) for r in rows if not r["speakers"]],
}
json.dump(summary, open(os.path.join(OUT, "summary.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(summary, ensure_ascii=False, indent=1))
