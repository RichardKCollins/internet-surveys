#!/usr/bin/env python3
"""Classify wiki articles into broad content classes using Wikidata P31 and the P279 subclass hierarchy.

Inputs (all TSV):
  --pages      output of parse_wiki_dumps.py (page_id, title, is_redirect, wikibase_item, disambiguation, ...)
  --claims     item, property, value  (P31, P27, P106) from fetch_wikidata_claims.py
  --parents    class, parent         (P279 edges) from fetch_class_hierarchy.py
  --labels     id, label_en, label_bn
  --mapping    broad-class mapping TSV (broad_class, root_qid, root_label, priority)
Each article gets ONE broad class: the mapped class with the best (lowest) priority among all
P31 values and their P279 ancestors. Output: per-article classes and counts.
Generic: works for any wiki whose pages were parsed the same way.
"""
import argparse, collections, csv

def read_tsv(path):
    with open(path, encoding='utf-8') as fh:
        lines = fh.read().split('\n')
    header = None
    rows = []
    for line in lines:
        if not line or line.startswith('#'):
            continue
        if header is None:
            header = line.split('\t'); continue
        rows.append(line.split('\t'))
    return header, rows

def load_parents(path):
    parents = collections.defaultdict(set)
    _, rows = read_tsv(path)
    for c, p in rows:
        parents[c].add(p)
    return parents

def ancestors(c, parents, cache):
    if c in cache:
        return cache[c]
    seen = {c}
    stack = [c]
    while stack:
        x = stack.pop()
        for p in parents.get(x, ()):
            if p not in seen:
                seen.add(p); stack.append(p)
    cache[c] = seen
    return seen

def load_mapping(path):
    _, rows = read_tsv(path)
    rules = []
    for r in rows:
        rules.append({'broad_class': r[0], 'root_qid': r[1], 'root_label': r[2], 'priority': int(r[3])})
    return rules

class Classifier:
    def __init__(self, parents, rules):
        self.parents = parents
        self.rules = rules
        self.cache = {}
        self.root_index = collections.defaultdict(list)
        for r in rules:
            self.root_index[r['root_qid']].append(r)

    def classify_classes(self, p31s):
        """Return (broad_class, matched_root) for a set of P31 qids."""
        best = None
        for c in p31s:
            for a in ancestors(c, self.parents, self.cache):
                for r in self.root_index.get(a, ()):
                    key = (r['priority'], r['broad_class'])
                    if best is None or key < best[0]:
                        best = (key, r['broad_class'], r['root_qid'])
        if best is None:
            return ('other (has P31, no mapped class)', '')
        return (best[1], best[2])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pages', required=True)
    ap.add_argument('--claims', required=True)
    ap.add_argument('--parents', required=True)
    ap.add_argument('--mapping', required=True)
    ap.add_argument('--enwiki', default=None)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    parents = load_parents(a.parents)
    rules = load_mapping(a.mapping)
    clf = Classifier(parents, rules)
    p31 = collections.defaultdict(set)
    _, rows = read_tsv(a.claims)
    for it, prop, v in rows:
        if prop == 'P31':
            p31[it].add(v)
    en = {}
    if a.enwiki:
        _, rows = read_tsv(a.enwiki)
        for r in rows:
            en[r[0]] = r[1]
    header, pages = read_tsv(a.pages)
    ix = {h: i for i, h in enumerate(header)}
    with open(a.out, 'w', encoding='utf-8', newline='\n') as out:
        out.write('page_id\ttitle\twikibase_item\tdisambiguation\tp31_qids\tbroad_class\tmatched_root\tenwiki_title\n')
        for f in pages:
            if f[ix['is_redirect']] != '0':
                continue
            q = f[ix['wikibase_item']]
            dis = f[ix['disambiguation']]
            cls = sorted(p31.get(q, ()), key=lambda x: int(x[1:]) if x[1:].isdigit() else 0) if q else []
            if dis == '1':
                bc, root = 'Wikimedia internal (disambiguation, list)', 'page_props:disambiguation'
            elif not q:
                bc, root = 'no Wikidata item', ''
            elif not cls:
                bc, root = 'Wikidata item but no P31', ''
            else:
                bc, root = clf.classify_classes(cls)
                if bc == 'Wikimedia internal (disambiguation, list)' and root == 'Q4167410':
                    pass
            out.write('\t'.join([f[ix['page_id']], f[ix['title']], q, dis, ';'.join(cls), bc, root, en.get(q, '') if q else '']) + '\n')

if __name__ == '__main__':
    main()
