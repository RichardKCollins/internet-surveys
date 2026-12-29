#!/usr/bin/env python3
"""Fetch page details for a list of wiki pages through the MediaWiki Action API (standard, public).

For each page: length in bytes, categories, external links, page properties, and the wikitext
(used to count references, sections and maintenance templates). Batches of 50 titles, one request
at a time with a pause, maxlag=5. Generic: --host chooses the wiki.

Usage: python3 fetch_page_details.py --host bn.wikipedia.org --titles sample.tsv --title-col title --out details.jsonl
"""
import argparse, json, sys, time, urllib.parse, urllib.request

UA = 'TheInternetFoundation-archival-research/1.0 (Richard Collins, The Internet Foundation; Grok Bot) python-urllib'
stats = {'requests': 0, 'bytes': 0, 'retries': 0}

def api(host, params):
    params = dict(params, format='json', formatversion='2', maxlag='5')
    data = urllib.parse.urlencode(params).encode()
    for attempt in range(6):
        try:
            stats['requests'] += 1
            with urllib.request.urlopen(urllib.request.Request(f'https://{host}/w/api.php', data=data, headers={'User-Agent': UA}), timeout=120) as resp:
                body = resp.read()
            stats['bytes'] += len(body)
            d = json.loads(body)
            if 'error' in d and d['error'].get('code') == 'maxlag':
                raise RuntimeError('maxlag')
            time.sleep(1.0)
            return d
        except Exception as e:
            stats['retries'] += 1
            sys.stderr.write(f'retry: {e}\n'); sys.stderr.flush()
            time.sleep(5 * (attempt + 1))
    raise SystemExit('API failed repeatedly')

def fetch(host, titles):
    """Return dict title -> details. Follows continuation for categories/extlinks."""
    out = {}
    base = {'action': 'query', 'prop': 'info|categories|extlinks|pageprops|revisions', 'inprop': 'url',
            'cllimit': 'max', 'ellimit': 'max', 'rvprop': 'content|ids|timestamp', 'rvslots': 'main'}
    cont = {}
    pending = list(titles)
    while True:
        params = dict(base, titles='|'.join(pending))
        params.update(cont)
        d = api(host, params)
        norm = {n['to']: n['from'] for n in d['query'].get('normalized', [])}
        for p in d['query']['pages']:
            key = norm.get(p['title'], p['title'])
            rec = out.setdefault(key, {'requested_title': key, 'categories': [], 'extlinks': []})
            for k in ('pageid', 'title', 'length', 'lastrevid', 'missing', 'redirect'):
                if k in p:
                    rec[k] = p[k]
            if 'pageprops' in p:
                rec['pageprops'] = p['pageprops']
            if 'revisions' in p:
                rec['wikitext'] = p['revisions'][0]['slots']['main'].get('content', '')
                rec['rev_timestamp'] = p['revisions'][0].get('timestamp')
            rec['categories'] += [c['title'] for c in p.get('categories', [])]
            rec['extlinks'] += [e['url'] for e in p.get('extlinks', [])]
        if 'continue' in d:
            cont = d['continue']
        else:
            break
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--host', required=True)
    ap.add_argument('--titles', required=True, help='TSV with a title column')
    ap.add_argument('--title-col', default='title')
    ap.add_argument('--out', required=True)
    ap.add_argument('--batch', type=int, default=50)
    a = ap.parse_args()
    lines = open(a.titles, encoding='utf-8').read().split('\n')
    header = None; titles = []
    for line in lines:
        if not line or line.startswith('#'):
            continue
        f = line.split('\t')
        if header is None:
            header = f; continue
        titles.append(f[header.index(a.title_col)])
    titles = list(dict.fromkeys(titles))
    with open(a.out, 'w', encoding='utf-8') as out:
        for i in range(0, len(titles), a.batch):
            res = fetch(a.host, titles[i:i+a.batch])
            for t in titles[i:i+a.batch]:
                out.write(json.dumps(res.get(t, {'requested_title': t, 'missing': True}), ensure_ascii=False) + '\n')
            sys.stderr.write(f'{min(i+a.batch, len(titles))}/{len(titles)} requests={stats["requests"]}\n'); sys.stderr.flush()
    print(json.dumps(stats))

if __name__ == '__main__':
    main()
