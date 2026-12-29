#!/usr/bin/env python3
"""Fetch Wikidata subclass-of (P279) edges upward from a set of classes, plus English and Bangla labels.

Input: class ids, either a claims TSV (item, property, value; rows with property P31) or a CSV
(class,count) as returned by a SPARQL GROUP BY. Standard library only. Polite and resumable.

Usage: python3 fetch_class_hierarchy.py --claims wd/item_claims.tsv --sparql-csv ql_en_p31.csv --outdir wd
"""
import argparse, csv, io, json, os, sys, time, urllib.parse, urllib.request

UA = 'TheInternetFoundation-archival-research/1.0 (Richard Collins, The Internet Foundation; Grok Bot) python-urllib'
ENDPOINT = 'https://query.wikidata.org/sparql'
API = 'https://www.wikidata.org/w/api.php'
stats = {'requests': 0, 'bytes': 0, 'retries': 0}

def post(url, params, accept):
    data = urllib.parse.urlencode(params).encode()
    for attempt in range(6):
        req = urllib.request.Request(url, data=data, headers={'User-Agent': UA, 'Accept': accept})
        try:
            stats['requests'] += 1
            with urllib.request.urlopen(req, timeout=120) as resp:
                body = resp.read()
            stats['bytes'] += len(body)
            time.sleep(1.0)
            return body.decode('utf-8')
        except Exception as e:
            stats['retries'] += 1
            wait = 10 * (attempt + 1)
            sys.stderr.write(f'retry after error: {e}; sleeping {wait}s\n'); sys.stderr.flush()
            time.sleep(wait)
    raise SystemExit('request failed repeatedly')

def qid(uri):
    return uri.rsplit('/', 1)[1]

def is_qid(s):
    return s.startswith('Q') and s[1:].isdigit()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--claims', action='append', default=[])
    ap.add_argument('--sparql-csv', action='append', default=[])
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--batch', type=int, default=400)
    a = ap.parse_args()
    classes = set()
    extra_labels = set()
    for p in a.claims:
        for line in list(open(p, encoding='utf-8'))[1:]:
            it, prop, v = line.rstrip('\n').split('\t')
            if prop == 'P31' and is_qid(v):
                classes.add(v)
            if prop in ('P27', 'P106') and is_qid(v):
                extra_labels.add(v)
    for p in a.sparql_csv:
        for r in csv.DictReader(open(p, encoding='utf-8')):
            c = qid(r['class'])
            if is_qid(c):
                classes.add(c)
    edges = set()
    seen = set()
    frontier = set(classes)
    level = 0
    while frontier:
        level += 1
        todo = sorted(frontier, key=lambda q: int(q[1:]))
        seen |= frontier
        nxt = set()
        for i in range(0, len(todo), a.batch):
            vals = ' '.join('wd:' + q for q in todo[i:i+a.batch])
            q = 'PREFIX wdt: <http://www.wikidata.org/prop/direct/> PREFIX wd: <http://www.wikidata.org/entity/> SELECT ?c ?p WHERE { VALUES ?c { ' + vals + ' } ?c wdt:P279 ?p . }'
            for r in csv.DictReader(io.StringIO(post(ENDPOINT, {'query': q}, 'text/csv'))):
                c, p = qid(r['c']), qid(r['p'])
                if is_qid(p):
                    edges.add((c, p))
                    if p not in seen:
                        nxt.add(p)
        sys.stderr.write(f'level {level}: {len(todo)} classes, {len(nxt)} new parents, edges {len(edges)}\n'); sys.stderr.flush()
        frontier = nxt
    with open(os.path.join(a.outdir, 'class_parents_p279.tsv'), 'w', encoding='utf-8') as out:
        out.write('class\tparent\n')
        for c, p in sorted(edges, key=lambda e: (int(e[0][1:]), int(e[1][1:]))):
            out.write(f'{c}\t{p}\n')
    need = sorted(seen | extra_labels | classes, key=lambda q: int(q[1:]))
    with open(os.path.join(a.outdir, 'class_labels.tsv'), 'w', encoding='utf-8') as out:
        out.write('id\tlabel_en\tlabel_bn\n')
        for i in range(0, len(need), 50):
            chunk = need[i:i+50]
            txt = post(API, {'action': 'wbgetentities', 'ids': '|'.join(chunk), 'props': 'labels', 'languages': 'en|bn', 'format': 'json', 'maxlag': '5'}, 'application/json')
            d = json.loads(txt)
            for q in chunk:
                e = d.get('entities', {}).get(q, {})
                lab = e.get('labels', {})
                en = lab.get('en', {}).get('value', '').replace('\t', ' ')
                bn = lab.get('bn', {}).get('value', '').replace('\t', ' ')
                out.write(f'{q}\t{en}\t{bn}\n')
    json.dump(stats, open(os.path.join(a.outdir, 'hierarchy_fetch_stats.json'), 'w'))
    print(json.dumps({'classes': len(classes), 'closure': len(seen), 'edges': len(edges), 'labels': len(need), **stats}))

if __name__ == '__main__':
    main()
