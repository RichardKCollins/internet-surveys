#!/usr/bin/env python3
"""Parse Wikimedia SQL dumps (page, page_props) and all-titles-in-ns0 for one wiki.

Generic: works for any Wikimedia wiki; pass the wiki's dump files.
Standard library only. Streaming parser for mysqldump INSERT statements.

Usage:
  python3 parse_wiki_dumps.py --titles bnwiki-latest-all-titles-in-ns0.gz \
      --page bnwiki-latest-page.sql.gz --page-props bnwiki-latest-page_props.sql.gz \
      --out articles.tsv

Output: one row per namespace-0 page: page_id, title, is_redirect, wikibase_item, disambiguation, in_titles_file
"""
import argparse, gzip, sys
from collections import Counter

def open_any(path):
    return gzip.open(path, 'rb') if path.endswith('.gz') else open(path, 'rb')

def iter_rows(path):
    """Yield tuples (list of python values) from INSERT INTO ... VALUES (...),(...); lines."""
    esc = {ord('0'): 0, ord('n'): 10, ord('r'): 13, ord('t'): 9, ord('Z'): 26,
           ord('b'): 8, ord('\\'): 92, ord("'"): 39, ord('"'): 34}
    # mysqldump writes "INSERT INTO `t` VALUES" on its own line, then one row per line.
    # Join each INSERT block into one buffer so rows split across lines are handled too.
    blocks = []
    with open_any(path) as fh:
        cur = None
        for line in fh:
            if line.startswith(b'INSERT INTO'):
                cur = [line]
                blocks.append(cur)
            elif cur is not None:
                cur.append(line)
                if line.rstrip().endswith(b';'):
                    cur = None
    for blk in blocks:
            line = b''.join(blk)
            i = line.index(b' VALUES') + 7
            n = len(line)
            while i < n:
                c = line[i]
                if c == 40:  # '('
                    i += 1
                    row = []
                    while True:
                        if line[i] == 39:  # quoted string
                            i += 1
                            buf = bytearray()
                            while True:
                                c = line[i]
                                if c == 92:  # backslash
                                    nx = line[i+1]
                                    buf.append(esc.get(nx, nx))
                                    i += 2
                                elif c == 39:
                                    if i + 1 < n and line[i+1] == 39:  # doubled quote
                                        buf.append(39); i += 2
                                    else:
                                        i += 1; break
                                else:
                                    buf.append(c); i += 1
                            row.append(bytes(buf))
                        else:
                            j = i
                            while line[j] not in (44, 41):
                                j += 1
                            tok = line[i:j]
                            row.append(None if tok == b'NULL' else tok.decode('ascii'))
                            i = j
                        if line[i] == 44:
                            i += 1; continue
                        if line[i] == 41:
                            i += 1; break
                    yield row
                else:
                    i += 1

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--titles', required=True)
    ap.add_argument('--page', required=True)
    ap.add_argument('--page-props', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--summary', default=None)
    a = ap.parse_args()

    titles = set()
    with open_any(a.titles) as fh:
        for k, line in enumerate(fh):
            t = line.rstrip(b'\n').rstrip(b'\r')
            if k == 0 and t == b'page_title':
                continue
            titles.add(t)

    pages = {}   # page_id -> (title, is_redirect)
    ns_counts = Counter()
    for row in iter_rows(a.page):
        pid = int(row[0]); ns = int(row[1])
        ns_counts[ns] += 1
        if ns == 0:
            pages[pid] = (row[2], int(row[3]))

    qid = {}; disamb = set(); prop_counts = Counter()
    for row in iter_rows(a.page_props):
        pid = int(row[0]); name = row[1].decode('utf-8', 'replace')
        if pid in pages:
            prop_counts[name] += 1
            if name == 'wikibase_item':
                qid[pid] = row[2].decode('ascii')
            elif name == 'disambiguation':
                disamb.add(pid)

    page_titles = {t for t, _ in pages.values()}
    stats = Counter()
    stats['titles_file_rows'] = len(titles)
    stats['ns0_pages_in_page_table'] = len(pages)
    stats['titles_file_not_in_page_table'] = len(titles - page_titles)
    stats['page_table_ns0_not_in_titles_file'] = len(page_titles - titles)
    with open(a.out, 'w', encoding='utf-8', newline='\n') as out:
        out.write('page_id\ttitle\tis_redirect\twikibase_item\tdisambiguation\tin_titles_file\n')
        for pid in sorted(pages):
            t, r = pages[pid]
            q = qid.get(pid, '')
            d = 1 if pid in disamb else 0
            out.write(f"{pid}\t{t.decode('utf-8')}\t{r}\t{q}\t{d}\t{1 if t in titles else 0}\n")
            stats['redirect' if r else 'nonredirect'] += 1
            if not r:
                stats['nonredirect_with_qid' if q else 'nonredirect_without_qid'] += 1
                if d: stats['nonredirect_disambiguation'] += 1
            else:
                stats['redirect_with_qid' if q else 'redirect_without_qid'] += 1
                if d: stats['redirect_disambiguation'] += 1
    lines = [f'{k}\t{v}' for k, v in sorted(stats.items())]
    lines += [f'namespace_{k}_pages\t{v}' for k, v in sorted(ns_counts.items())]
    lines += [f'ns0_page_prop_{k}\t{v}' for k, v in sorted(prop_counts.items())]
    text = '\n'.join(lines) + '\n'
    if a.summary:
        open(a.summary, 'w').write(text)
    sys.stdout.write(text)

if __name__ == '__main__':
    main()
