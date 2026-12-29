#!/usr/bin/env python3
"""Fetch Wikidata P31 (instance of), P27 (country of citizenship), P106 (occupation) and the
English Wikipedia sitelink for a list of Wikidata items, via the Wikidata Query Service (SPARQL).

Generic: the item list comes from any wiki's page_props dump (column wikibase_item).
Standard library only. Polite: one request at a time, pause between requests, retries with backoff.

Usage:
  python3 fetch_wikidata_claims.py --pages ns0_pages.tsv --outdir wd --batch 3000
"""
import argparse, csv, io, json, os, sys, time, urllib.parse, urllib.request

UA = 'TheInternetFoundation-archival-research/1.0 (Richard Collins, The Internet Foundation; Grok Bot) python-urllib'
ENDPOINT = 'https://query.wikidata.org/sparql'
stats = {'requests': 0, 'bytes': 0, 'retries': 0}

def sparql(query, pause):
    data = urllib.parse.urlencode({'query': query}).encode()
    for attempt in range(6):
        req = urllib.request.Request(ENDPOINT, data=data, headers={'User-Agent': UA, 'Accept': 'text/csv'})
        try:
            stats['requests'] += 1
            with urllib.request.urlopen(req, timeout=120) as resp:
                body = resp.read()
            stats['bytes'] += len(body)
            text = body.decode('utf-8')
            if 'TimeoutException' in text or not text.startswith(('item', '?')) and ',' not in text.split('\n')[0]:
                raise RuntimeError('bad or timed-out response')
            time.sleep(pause)
            return text
        except Exception as e:
            stats['retries'] += 1
            wait = 10 * (attempt + 1)
            if hasattr(e, 'headers') and e.headers and e.headers.get('Retry-After'):
                try: wait = max(wait, int(e.headers.get('Retry-After')))
                except ValueError: pass
            sys.stderr.write(f'retry after error: {e}; sleeping {wait}s\n'); sys.stderr.flush()
            time.sleep(wait)
    raise SystemExit('SPARQL failed repeatedly')

def qid(uri):
    return uri.rsplit('/', 1)[1] if uri else ''

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pages', required=True)
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--batch', type=int, default=3000)
    ap.add_argument('--pause', type=float, default=1.5)
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    items = []
    with open(a.pages, encoding='utf-8') as fh:
        header = fh.readline().rstrip('\n').split('\t')
        iq, ir = header.index('wikibase_item'), header.index('is_redirect')
        for line in fh:  # plain split: titles may contain quote characters
            f = line.rstrip('\n').split('\t')
            if f[iq] and f[ir] == '0':
                items.append(f[iq])
    items = sorted(set(items), key=lambda q: int(q[1:]))
    claims_path = os.path.join(a.outdir, 'item_claims.tsv')
    en_path = os.path.join(a.outdir, 'item_enwiki.tsv')
    done_path = os.path.join(a.outdir, 'batches_done.txt')
    done = set(open(done_path).read().split()) if os.path.exists(done_path) else set()
    mode = 'a' if done else 'w'
    fc = open(claims_path, mode, encoding='utf-8')
    fe = open(en_path, mode, encoding='utf-8')
    if not done:
        fc.write('item\tproperty\tvalue\n'); fe.write('item\tenwiki_title\n')
    nb = (len(items) + a.batch - 1) // a.batch
    t0 = time.time()
    for b in range(nb):
        if str(b) in done:
            continue
        chunk = items[b*a.batch:(b+1)*a.batch]
        vals = ' '.join('wd:' + q for q in chunk)
        q1 = ('SELECT ?item ?p ?v WHERE { VALUES ?item { ' + vals + ' } '
              'VALUES ?p { wdt:P31 wdt:P27 wdt:P106 } ?item ?p ?v . }')
        rows = list(csv.DictReader(io.StringIO(sparql(q1, a.pause))))
        for r in rows:
            fc.write(f"{qid(r['item'])}\t{qid(r['p'])}\t{qid(r['v'])}\n")
        q2 = ('SELECT ?item ?enName WHERE { VALUES ?item { ' + vals + ' } '
              '?en schema:about ?item ; schema:isPartOf <https://en.wikipedia.org/> ; schema:name ?enName . }')
        rows2 = list(csv.DictReader(io.StringIO(sparql(q2, a.pause))))
        for r in rows2:
            fe.write(f"{qid(r['item'])}\t{r['enName'].replace(chr(9), ' ')}\n")
        fc.flush(); fe.flush()
        with open(done_path, 'a') as fd:
            fd.write(f'{b}\n')
        sys.stderr.write(f'batch {b+1}/{nb} claims_rows={len(rows)} en_rows={len(rows2)} elapsed={time.time()-t0:.0f}s requests={stats["requests"]}\n'); sys.stderr.flush()
    fc.close(); fe.close()
    json.dump(stats, open(os.path.join(a.outdir, 'fetch_stats.json'), 'w'))
    print(json.dumps(stats))

if __name__ == '__main__':
    main()
