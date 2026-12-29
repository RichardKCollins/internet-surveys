#!/usr/bin/env python3
"""Fetch page length, redirect flag and Wikidata id for titles via the MediaWiki Action API (prop=info|pageprops).
Follows redirects (redirects=1) and records the resolved title. Batches of 50, polite.
Usage: python3 fetch_page_info.py --host bn.wikipedia.org --titles titles.tsv --out info.tsv
"""
import argparse, json, sys, time, urllib.parse, urllib.request
UA = 'TheInternetFoundation-archival-research/1.0 (Richard Collins, The Internet Foundation; Grok Bot) python-urllib'
stats = {'requests': 0, 'bytes': 0, 'retries': 0}

def api(host, params):
    data = urllib.parse.urlencode(dict(params, format='json', formatversion='2', maxlag='5')).encode()
    for attempt in range(6):
        try:
            stats['requests'] += 1
            with urllib.request.urlopen(urllib.request.Request(f'https://{host}/w/api.php', data=data, headers={'User-Agent': UA}), timeout=120) as resp:
                body = resp.read()
            stats['bytes'] += len(body)
            d = json.loads(body)
            if 'error' in d:
                raise RuntimeError(d['error'].get('code'))
            time.sleep(1.0)
            return d
        except Exception as e:
            stats['retries'] += 1
            sys.stderr.write(f'retry: {e}\n'); time.sleep(15 * (attempt + 1))
    raise SystemExit('API failed repeatedly')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--host', required=True)
    ap.add_argument('--titles', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    titles = [l.rstrip('\n').split('\t')[0] for l in list(open(a.titles, encoding='utf-8'))[1:] if l.strip()]
    titles = list(dict.fromkeys(titles))
    with open(a.out, 'w', encoding='utf-8') as out:
        out.write('requested_title\tresolved_title\tpageid\tlength\twas_redirect\tmissing\twikibase_item\n')
        for i in range(0, len(titles), 50):
            chunk = titles[i:i+50]
            d = api(a.host, {'action': 'query', 'prop': 'info|pageprops', 'ppprop': 'wikibase_item', 'redirects': '1',
                             'titles': '|'.join(t.replace('_', ' ') for t in chunk)})
            qq = d['query']
            norm = {n['to']: n['from'] for n in qq.get('normalized', [])}
            redir = {}
            for r in qq.get('redirects', []):
                redir[r['to']] = r['from']
            pages = {p['title']: p for p in qq['pages']}
            # map resolved title back to requested title
            back = {}
            for p in qq['pages']:
                t = p['title']
                src = t
                # walk back through redirects and normalization
                seen = 0
                while seen < 5:
                    if src in redir:
                        src = redir[src]
                    elif src in norm:
                        src = norm[src]
                    else:
                        break
                    seen += 1
                back[src.replace(' ', '_')] = p
            for t in chunk:
                p = back.get(t)
                if p is None:
                    out.write(f'{t}\t\t\t\t\t1\t\n'); continue
                was_redir = '1' if p['title'].replace(' ', '_') != t and any(True for _ in [0]) and t in [x.replace(' ', '_') for x in redir.values()] else '0'
                out.write('\t'.join([t, p['title'].replace(' ', '_'), str(p.get('pageid', '')), str(p.get('length', '')),
                                      was_redir, '1' if p.get('missing') else '0', p.get('pageprops', {}).get('wikibase_item', '')]) + '\n')
            sys.stderr.write(f'{min(i+50, len(titles))}/{len(titles)}\n'); sys.stderr.flush()
    print(json.dumps(stats))

if __name__ == '__main__':
    main()
