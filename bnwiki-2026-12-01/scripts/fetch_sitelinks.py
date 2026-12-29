#!/usr/bin/env python3
"""Fetch Wikipedia sitelinks (and optionally selected claims) for Wikidata items with wbgetentities.

Batches of 50 ids, one request at a time, pause between requests, maxlag=5. Standard library only.
Usage: python3 fetch_sitelinks.py --ids ids.txt --sites bnwiki|enwiki|hiwiki --out sitelinks.tsv [--claims P31|P570]
ids.txt: one Q-id per line (or TSV whose first column is a Q-id).
"""
import argparse, json, sys, time, urllib.parse, urllib.request

UA = 'TheInternetFoundation-archival-research/1.0 (Richard Collins, The Internet Foundation; Grok Bot) python-urllib'
stats = {'requests': 0, 'bytes': 0, 'retries': 0}

def api(params):
    data = urllib.parse.urlencode(dict(params, format='json', maxlag='5')).encode()
    for attempt in range(6):
        try:
            stats['requests'] += 1
            with urllib.request.urlopen(urllib.request.Request('https://www.wikidata.org/w/api.php', data=data, headers={'User-Agent': UA}), timeout=120) as resp:
                body = resp.read()
            stats['bytes'] += len(body)
            d = json.loads(body)
            if 'error' in d:
                raise RuntimeError(d['error'].get('code'))
            time.sleep(1.0)
            return d
        except Exception as e:
            stats['retries'] += 1
            sys.stderr.write(f'retry: {e}\n'); sys.stderr.flush()
            time.sleep(20 * (attempt + 1))
    raise SystemExit('API failed repeatedly')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ids', required=True)
    ap.add_argument('--sites', required=True)
    ap.add_argument('--claims', default='')
    ap.add_argument('--out', required=True)
    ap.add_argument('--resume', action='store_true')
    a = ap.parse_args()
    ids = []
    for line in open(a.ids, encoding='utf-8'):
        q = line.split('\t')[0].strip()
        if q.startswith('Q') and q[1:].isdigit():
            ids.append(q)
    ids = list(dict.fromkeys(ids))
    sites = a.sites.split('|')
    props = 'sitelinks' + ('|claims' if a.claims else '')
    done = set()
    if a.resume:
        for line in list(open(a.out, encoding='utf-8'))[1:]:
            done.add(line.split('	')[0])
        ids = [q for q in ids if q not in done]
    with open(a.out, 'a' if a.resume else 'w', encoding='utf-8') as out:
      if not a.resume:
        out.write('qid\tmissing\t' + '\t'.join(sites) + ''.join('\t' + c for c in a.claims.split('|') if c) + '\n')
      for i in range(0, len(ids), 50):
          chunk = ids[i:i+50]
          d = api({'action': 'wbgetentities', 'ids': '|'.join(chunk), 'props': props, 'sitefilter': a.sites})
          for q in chunk:
              e = d['entities'].get(q, {})
              sl = e.get('sitelinks', {})
              row = [q, '1' if 'missing' in e else '0'] + [sl.get(s, {}).get('title', '').replace(' ', '_') for s in sites]
              for c in [c for c in a.claims.split('|') if c]:
                  vals = []
                  for st in e.get('claims', {}).get(c, []):
                      if st.get('rank') == 'deprecated':
                          continue
                      dv = st['mainsnak'].get('datavalue')
                      if not dv:
                          vals.append(st['mainsnak']['snaktype']); continue
                      v = dv['value']
                      if isinstance(v, dict) and 'id' in v:
                          vals.append(v['id'])
                      elif isinstance(v, dict) and 'time' in v:
                          vals.append(v['time'])
                      else:
                          vals.append(str(v))
                  row.append(';'.join(vals))
              out.write('\t'.join(row) + '\n')
          sys.stderr.write(f'{min(i+50, len(ids))}/{len(ids)}\n'); sys.stderr.flush()
    print(json.dumps(stats))

if __name__ == '__main__':
    main()
