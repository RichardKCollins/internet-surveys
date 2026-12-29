#!/usr/bin/env python3
"""Deterministic random sample of wiki articles, reproducible in JavaScript.

Input: TSV with columns page_id and title (e.g. the output of parse_wiki_dumps.py).
Population: rows with is_redirect == 0, sorted by page_id ascending.
PRNG: mulberry32 seeded with the given 32-bit seed (same algorithm as sample_articles.js).
Sampling: partial Fisher-Yates shuffle; the first N positions are the sample.
The 100-article sample is the first 100 rows of the 1,000-article sample.

Usage: python3 seeded_sample.py --pages ns0_pages.tsv --seed 20261229 --sizes 100 1000 --out-prefix sample
"""
import argparse

def mulberry32(seed):
    a = seed & 0xFFFFFFFF
    def rnd():
        nonlocal a
        a = (a + 0x6D2B79F5) & 0xFFFFFFFF
        t = a
        t = ((t ^ (t >> 15)) * (t | 1)) & 0xFFFFFFFF
        t = ((t + (((t ^ (t >> 7)) * (t | 61)) & 0xFFFFFFFF)) & 0xFFFFFFFF) ^ t
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296
    return rnd

def load_population(path):
    rows = []
    with open(path, encoding='utf-8') as fh:
        header = fh.readline().rstrip('\n').split('\t')
        ix = {h: i for i, h in enumerate(header)}
        for line in fh:
            f = line.rstrip('\n').split('\t')
            if 'is_redirect' in ix and f[ix['is_redirect']] != '0':
                continue
            rows.append(f)
    rows.sort(key=lambda f: int(f[ix['page_id']]))
    return header, rows

def sample_order(n, k, seed):
    rnd = mulberry32(seed)
    idx = list(range(n))
    for i in range(min(k, n)):
        j = i + int(rnd() * (n - i))
        idx[i], idx[j] = idx[j], idx[i]
    return idx[:k]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pages', required=True)
    ap.add_argument('--seed', type=int, default=20261229)
    ap.add_argument('--sizes', type=int, nargs='+', default=[100, 1000])
    ap.add_argument('--out-prefix', default='sample')
    a = ap.parse_args()
    header, rows = load_population(a.pages)
    order = sample_order(len(rows), max(a.sizes), a.seed)
    for k in a.sizes:
        with open(f'{a.out_prefix}_{k}.tsv', 'w', encoding='utf-8', newline='\n') as out:
            out.write('sample_rank\tpopulation_index\t' + '\t'.join(header) + '\n')
            for rank, i in enumerate(order[:k], 1):
                out.write(f'{rank}\t{i}\t' + '\t'.join(rows[i]) + '\n')
    print(f'population={len(rows)} seed={a.seed} sizes={a.sizes}')

if __name__ == '__main__':
    main()
