#!/usr/bin/env python3
"""Rule-based needs-area classification of wiki articles (documented rules in need_area_rules.tsv).

Inputs:
  --list      TSV with columns title, wikibase_item (or qid), broad_class, enwiki_title (sample files)
  --details   JSONL from fetch_page_details.py (categories, extlinks, wikitext, length)
  --claims    TSV item, property, value (P31, P106, P27, P570, P17, P495 ...)
  --rules     need_area_rules.tsv
  --parents   P279 edges (class, parent) to detect human items
Output: one row per article with need area, matched rule, biography fields, quality proxies.
Rule order: Wikimedia internal and biographies first (by broad class / P31 human); then keyword rules on
title + categories + English sitelink title, in rule_order; then broad-class fallbacks; else 'other/unclear'.
Places are split into local (Bangladesh, or India with a Bengal-region category/title) vs other countries.
"""
import argparse, collections, json, re
from urllib.parse import urlparse

def read_tsv(path):
    rows = []
    header = None
    for line in open(path, encoding='utf-8'):
        line = line.rstrip('\n')
        if not line or line.startswith('#'):
            continue
        if header is None:
            header = line.split('\t'); continue
        rows.append(dict(zip(header, line.split('\t'))))
    return rows


import re as _re
BN = '\u0980-\u09ff'
def kw_hit(pat, text):
    """Keyword match. English patterns need word boundaries (so 'war' does not match 'award').
    Bangla patterns must not start inside a Bangla word; a few short patterns are blocked when they are
    part of a known longer word (listed in BLOCK)."""
    p = pat.lower()
    if _re.search('[a-z]', p):
        return _re.search(r'(?<![a-z])' + _re.escape(p) + r'(?![a-z])', text) is not None
    for m in _re.finditer(_re.escape(p), text):
        i = m.start()
        blocked = False
        for b in BLOCK.get(p, ()):
            j = text.find(b)
            while j != -1:
                if j <= i < j + len(b):
                    blocked = True; break
                j = text.find(b, j+1)
            if blocked: break
        if not blocked:
            return True
    return False
BLOCK = {
    'আইন': ('আইনস্টাইন',),
    'রোগ': ('প্রোগ্রাম', 'তাগানরোগ'),
    'ধর্ম': ('ধর্মাভরম',),
    'ইসলাম': ('ইসলামপুর', 'ইসলামাবাদ'),
    'school': ('school of thought', 'hanbali school', 'hanafi school', "shafi'i school", 'maliki school'),
    'সরকার': ('সরকারি ছুটি',),
    'ধর্ম': ('ধর্মাভরম', 'ধর্মনিরপেক্ষ'),
    'war': ('war deity',),
    'বাণিজ্য': ('যৌন বাণিজ্য', 'যৌন_বাণিজ্য'),
}

GOV_HINTS = ('.gov', '.gob.', 'gov.bd', '.nic.in', 'bangladesh.gov', 'india.gov', 'who.int', 'un.org', 'unesco.org',
             'worldbank.org', 'fao.org', 'unicef.org', 'undp.org', 'nih.gov', 'cdc.gov', 'banglapedia.org')
SERVICE_HINTS = ('service', 'seba', 'portal', 'apply', 'form', 'helpline', 'hospital', 'admission', 'result')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--list', required=True)
    ap.add_argument('--details', required=True)
    ap.add_argument('--claims', required=True)
    ap.add_argument('--rules', required=True)
    ap.add_argument('--parents', required=True)
    ap.add_argument('--labels', default=None)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()

    rules = sorted(read_tsv(a.rules), key=lambda r: int(r['rule_order']))
    claims = collections.defaultdict(lambda: collections.defaultdict(set))
    for r in read_tsv(a.claims):
        claims[r['item']][r['property']].add(r['value'])
    parents = collections.defaultdict(set)
    for r in read_tsv(a.parents):
        parents[r['class']].add(r['parent'])
    def anc(c):
        seen = {c}; st = [c]
        while st:
            x = st.pop()
            for p in parents.get(x, ()):
                if p not in seen:
                    seen.add(p); st.append(p)
        return seen

    labels = {}
    if a.labels:
        for r in read_tsv(a.labels):
            labels[r['id']] = (r.get('label_en', '') + ' ' + r.get('label_bn', '')).lower()
    details = {}
    for line in open(a.details, encoding='utf-8'):
        d = json.loads(line)
        details[d['requested_title']] = d

    lst = read_tsv(a.list)
    cols = ['need_area', 'need_rule', 'matched_text', 'place_scope', 'bio_living', 'bio_origin', 'bio_role',
            'length_bytes', 'wikitext_bytes', 'ref_count', 'section_count', 'has_enwiki', 'stub_tag', 'unreferenced_tag',
            'more_refs_tag', 'translation_tag', 'neutrality_or_promotion_tag', 'orphan_tag', 'extlinks_count',
            'practical_resource_links', 'practical_resource_domains']
    header_in = list(lst[0].keys())
    out = open(a.out, 'w', encoding='utf-8', newline='\n')
    out.write('\t'.join(header_in + cols) + '\n')

    role_rules = [
        ('politician', {'Q82955', 'Q193391', 'Q2285706', 'Q30461', 'Q83307'}),
        ('sportsperson', set()),
        ('entertainer', {'Q33999', 'Q10800557', 'Q10798782', 'Q177220', 'Q639669', 'Q2526255', 'Q3282637', 'Q28389', 'Q245068', 'Q4610556', 'Q947873', 'Q2259451', 'Q753110', 'Q488205', 'Q2405480', 'Q3455803', 'Q36834', 'Q2722764'}),
        ('scholar/scientist/writer', {'Q36180', 'Q1622272', 'Q49757', 'Q169470', 'Q170790', 'Q901', 'Q593644', 'Q864503', 'Q1650915', 'Q6625963', 'Q1930187', 'Q4964182', 'Q201788', 'Q81096', 'Q1234713', 'Q121594', 'Q40348', 'Q37226', 'Q333634', 'Q11900058', 'Q15980158', 'Q189290', 'Q214917', 'Q2306091', 'Q11063'}),
        ('religious', {'Q4263842', 'Q1234713x', 'Q191808', 'Q2259532', 'Q152002', 'Q3391743', 'Q161598', 'Q250867', 'Q486748', 'Q1069736'}),
        ('business', {'Q43845', 'Q131524', 'Q557880'}),
    ]
    sport_occ_roots = {'Q2066131', 'Q50995749'}

    for row in lst:
        title = row['title']
        q = row.get('wikibase_item') or row.get('qid') or ''
        bc = row.get('broad_class', '')
        d = details.get(title, {})
        p31 = claims[q]['P31'] if q else set()
        cats = [c.replace('বিষয়শ্রেণী:', '') for c in d.get('categories', [])]
        en = row.get('enwiki_title', '')
        text = ' '.join([title.replace('_', ' '), en.replace('_', ' ')] + cats)  # used for place/origin hints
        kw_text = ' '.join([title.replace('_', ' '), en.replace('_', ' ')])  # keyword rules: titles only
        low = kw_text.lower()
        # classes describing the item: P31 values, or P279 values when the item itself is a class (no P31)
        item_classes = set(p31) | (set(claims[q]['P279']) if q and not p31 else set())
        is_human = 'Q5' in p31 or bc == 'people (human)'
        need = ''; rule = ''; matched = ''
        if bc.startswith('Wikimedia internal') or 'disambiguation' in d.get('pageprops', {}):
            need, rule = 'Wikimedia internal (disambiguation and list pages)', '1'
        elif is_human:
            need, rule = 'biography (people)', '2'
        else:
            for r in rules:
                if False:
                    roots = set(r['pattern'].split(';'))
                    hit = [c for c in item_classes if anc(c) & roots]
                    if hit:
                        need, rule, matched = r['need_area'], r['rule_order'], 'class:' + ';'.join(sorted(hit))
                        break
                elif r['match_field'] == 'title':
                    for pat in r['pattern'].split(';'):
                        if pat and kw_hit(pat, low):
                            need, rule, matched = r['need_area'], r['rule_order'], pat
                            break
                if need:
                    break
            if not need and item_classes:
                lab = ' '.join(labels.get(c, '') for c in item_classes)
                for r in rules:
                    if r['match_field'] == 'title':
                        for pat in r['pattern'].split(';'):
                            if pat and kw_hit(pat, lab):
                                need, rule, matched = r['need_area'], 'label-' + r['rule_order'], 'classlabel:' + pat
                                break
                    if need:
                        break
            if not need:
                fallback = {
                    'places and geography': 'local geography/places/admin units',
                    'works (films, books, music, TV, art)': 'culture/arts/film/music/entertainment',
                    'sports': 'sports',
                    'animals and other organisms (taxa)': 'science',
                    'materials, chemicals, substances': 'science',
                    'health, medicine, anatomy, biology': 'health/medicine',
                    'astronomical objects': 'space/astronomy',
                    'food and drink': 'food/nutrition',
                    'languages': 'culture/arts/film/music/entertainment',
                    'religion, mythology, fictional characters': 'religion',
                    'science, disciplines, concepts': 'science',
                    'organizations': 'organizations (no need keyword)',
                    'events and time periods': 'events and time periods (no need keyword)',
                }
                if bc in fallback:
                    need, rule = fallback[bc], 'fallback:' + bc
                else:
                    need, rule = 'other/unclear', 'none'
        # sports broad class overrides keyword rules except biography
        if bc == 'sports' and need != 'biography (people)' and not need.startswith('Wikimedia'):
            need, rule, matched = 'sports', '3', ''

        place_scope = ''
        if need == 'local geography/places/admin units' or bc == 'places and geography':
            ctry = claims[q]['P17'] if q else set()
            bengal = any(k in text for k in ('পশ্চিমবঙ্গ', 'ত্রিপুরা', 'বাংলা', 'West Bengal', 'Tripura', 'Bengal'))
            if 'Q902' in ctry or (not ctry and 'বাংলাদেশ' in text):
                place_scope = 'Bangladesh'
            elif 'Q668' in ctry and bengal:
                place_scope = 'India, Bengal region (West Bengal/Tripura/Bengal in title or categories)'
            elif 'Q668' in ctry:
                place_scope = 'India, other states'
            elif not ctry:
                place_scope = 'country unknown'
            else:
                place_scope = 'other countries'
            if need == 'local geography/places/admin units' and place_scope in ('India, other states', 'other countries'):
                need = 'other countries/world geography'

        bio_living = bio_origin = bio_role = ''
        if need == 'biography (people)':
            bio_living = 'dead' if claims[q]['P570'] else ('living' if 'জীবিত ব্যক্তি' in cats else 'no death date recorded')
            cit = claims[q]['P27']
            pob_text = text
            if 'Q902' in cit:
                bio_origin = 'Bangladesh'
            elif cit & {'Q668', 'Q129286', 'Q1775277'}:
                bio_origin = 'India (incl. British Raj/Dominion of India)'
                if any(k in pob_text for k in ('পশ্চিমবঙ্গ', 'কলকাতা', 'West Bengal', 'Kolkata', 'Calcutta', 'ত্রিপুরা')):
                    bio_origin = 'India, Bengal region'
            elif not cit:
                bio_origin = 'citizenship not recorded'
            else:
                bio_origin = 'other countries'
            occ = claims[q]['P106']
            roles = []
            for name, ids in role_rules:
                if occ & ids:
                    roles.append(name)
            if any(anc(o) & sport_occ_roots for o in occ) or 'Q12299841' in occ or 'Q937857' in occ:
                roles.append('sportsperson')
            bio_role = ';'.join(dict.fromkeys(roles)) if roles else ('other' if occ else 'occupation not recorded')

        wt = d.get('wikitext', '')
        ref_count = len(re.findall(r'<ref[\s>]', wt)) + len(re.findall(r'\{\{\s*(?:sfn|Sfn|harvnb|harv|হাভার্ড)', wt))
        sections = len(re.findall(r'^==[^=].*?==\s*$', wt, flags=re.M))
        cattext = ' | '.join(cats)
        tmpl = ' '.join(re.findall(r'\{\{\s*([^\n\|}{]+)', wt))
        stub = '1' if ('অসম্পূর্ণ' in cattext or 'stub' in tmpl.lower() or 'অসম্পূর্ণ' in tmpl) else '0'
        unref = '1' if ('উৎসবিহীন' in cattext or 'উৎসহীন' in tmpl or 'উৎসবিহীন' in tmpl) else '0'
        morerefs = '1' if ('তথ্যসূত্র প্রয়োজন' in cattext or 'তথ্যসূত্র প্রয়োজন' in tmpl or 'আরও তথ্যসূত্র' in tmpl or 'নির্ভরযোগ্য উৎসের অভাব' in cattext or 'একটি উৎস' in tmpl) else '0'
        transl = '1' if ('অনুবাদ' in cattext and ('অপর্যালোচিত' in cattext or 'অনুবাদ করা প্রয়োজন' in cattext or 'নিরীক্ষণ' in cattext) or 'যান্ত্রিক অনুবাদ' in tmpl or 'রুক্ষ অনুবাদ' in tmpl) else '0'
        neutral = '1' if any(k in cattext for k in ('নিরপেক্ষ দৃষ্টিভঙ্গি', 'বিজ্ঞাপনধর্মী', 'প্রচারণা', 'বিজ্ঞাপনী')) or any(k in tmpl for k in ('বিজ্ঞাপন', 'প্রচারধর্মী', 'নিরপেক্ষ')) else '0'
        orphan = '1' if 'অনাথ' in cattext else '0'
        ext = d.get('extlinks', [])
        prac = []
        for u in set(ext):
            h = urlparse(u).netloc.lower()
            if any(g in h for g in GOV_HINTS):
                prac.append(h)
        vals = [need, rule, matched, place_scope, bio_living, bio_origin, bio_role,
                str(d.get('length', '')), str(len(wt.encode('utf-8'))), str(ref_count), str(sections),
                '1' if en else '0', stub, unref, morerefs, transl, neutral, orphan, str(len(set(ext))),
                str(len(prac)), ';'.join(sorted(set(prac)))]
        out.write('\t'.join([row.get(h, '') for h in header_in] + vals) + '\n')
    out.close()

if __name__ == '__main__':
    main()
