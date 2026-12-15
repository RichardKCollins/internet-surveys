#!/usr/bin/env python3
"""Build a verbatim, timestamped conversation log from an exported Grok Bot transcript.

Input : full-transcript.jsonl (JSON lines exported with ReadTranscript; non-JSON header lines are skipped)

Extraction rules
  * Richard: user turns containing <user_query> whose text does not start with
    [GROK_BOT_HIDDEN_PROMPT]. The [tNu] tag and <system_reminder> blocks are stripped; the attachment
    boilerplate the platform appends is replaced by "[image attached by Richard]". Card answers
    ("[Answering your question ...]") are Richard's messages. When a hidden prompt says
    "You asked the user this question and they replied in chat", the following <user_query> is
    Richard's real message and is included (the hidden prompt itself is not).
    A message replayed after a context reset (same [tNu] tag) is kept once.
  * Grok Bot: SendToUser 'content' whose tool result says "Message sent". Failed/Aborted results are
    excluded and listed under Limitations; a message with no recorded result is included but flagged.
    A byte-identical message at the identical second is kept once (replay duplicate).
  * Cards: SendQuestion calls and SendToUser widgets -> "Grok Bot asked (card)".
  * Times: America/Chicago. Richard's messages use the nearest preceding <timestamp> tag (date carried
    forward when a tag carries only a time). Grok Bot messages use the tool result's started_at (to the
    second); fallback is the nearest preceding <timestamp> tag.
  * Excluded: reasoning, other tool calls, task keys, subagent mechanics, memory blocks, summaries.

Usage
  build_log.py --src full-transcript.jsonl --from "2026-12-15 11:27" --to "2026-12-15 14:02:59" \
      --style repo --title "..." --intro intro.md --limits limits.md --decisions decisions.json \
      --placeholders placeholders.json --out log.md [--repo-root /path/to/repo --link-base ../]
  build_log.py --src ... --from ... --to ... --verify      # counts only
"""
import json, re, argparse, datetime as dt, collections, os, subprocess

TAG = re.compile(r'<timestamp>(.*?)</timestamp>', re.S)
FULL = re.compile(r'^\w+day, (\w{3}) (\d+), (\d{4}), (\d+):(\d+) (AM|PM)')
TIMEONLY = re.compile(r'^(\d+):(\d+) (AM|PM)')
MON = {m: i + 1 for i, m in enumerate('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split())}
HIDDEN = '[GROK_BOT_HIDDEN_PROMPT]'

def parse_tag(s, cur):
    s = s.strip()
    m = FULL.match(s)
    if m:
        return dt.datetime(int(m[3]), MON[m[1]], int(m[2]), int(m[4]) % 12 + (12 if m[6] == 'PM' else 0), int(m[5]))
    m = TIMEONLY.match(s)
    if m and cur:
        return cur.replace(hour=int(m[1]) % 12 + (12 if m[3] == 'PM' else 0), minute=int(m[2]), second=0)
    return None

def load(path):
    rows = []
    for l in open(path, encoding='utf-8'):
        try: rows.append(json.loads(l))
        except Exception: pass
    return rows

def clean_user(t):
    m = re.search(r'<user_query>(.*)', t, re.S)
    if not m: return None
    b = re.sub(r'</user_query>.*', '', m.group(1), flags=re.S)
    b = re.sub(r'<system_reminder>.*?</system_reminder>', '', b, flags=re.S)
    tag = None
    m2 = re.match(r'\s*\[(t\d+u)\]', b)
    if m2: tag = m2.group(1); b = b[m2.end():]
    attach = False
    m3 = re.search(r"\n*The user attached a file\..*", b, re.S)
    if m3: b = b[:m3.start()]; attach = True
    return tag, b.strip(), attach

def extract(rows):
    results = {}
    for r in rows:
        for x in r['message']['content']:
            if x.get('type') == 'tool_result': results[x['tool_use_id']] = x
    ev = []; cur = None; seen_tags = set(); stats = collections.Counter(); reply_prompt = None
    for i, r in enumerate(rows):
        row_image = any(x.get('type') == 'text' and x['text'].strip() == '[Image]' for x in r['message']['content']) if r['role'] == 'user' else False
        for x in r['message']['content']:
            t = x.get('type')
            if r['role'] == 'user' and t == 'text':
                txt = x['text']
                for tg in TAG.findall(txt):
                    p = parse_tag(tg, cur)
                    if p: cur = p
                uq = txt.count('<user_query>'); stats['user_query_blocks'] += uq
                cu = clean_user(txt)
                if cu is None: continue
                tag, body, attach = cu
                if body.startswith(HIDDEN):
                    stats['hidden_prompts'] += 1
                    if 'replied in chat instead of answering on the card' in body:
                        mq = re.search(r'card:\s*-\s*(.*?)(?:\n|\s\(they may|\s+1\.)', body, re.S)
                        reply_prompt = (mq.group(1).strip() if mq else None) or ''
                        stats['card_reply_hidden_prompts'] += 1
                    continue
                if tag:
                    if tag in seen_tags: stats['replayed_user_duplicates_dropped'] += 1; continue
                    seen_tags.add(tag)
                if attach or row_image: body = (body + '\n\n[image attached by Richard]').strip()
                e = {'kind': 'user', 'row': i, 'when': cur, 'tag': tag, 'card_answer': body.startswith('[Answering your question'), 'text': body}
                if reply_prompt is not None: e['replied_in_chat_to'] = reply_prompt; reply_prompt = None
                ev.append(e)
            elif r['role'] == 'assistant' and t == 'tool_use' and x['name'] in ('SendToUser', 'SendQuestion'):
                res = results.get(x['id']); rs = json.dumps(res['result']) if res else ''
                status = 'sent' if 'Message sent' in rs else ('failed' if res and ('Failed' in rs or 'Aborted' in rs) else 'unconfirmed')
                when = cur
                if res and res.get('started_at'): when = dt.datetime.fromisoformat(res['started_at']).replace(tzinfo=None)
                inp = x['input']
                base = {'row': i, 'when': when, 'turn_tag_time': cur, 'status': status, 'result': (rs[-200:] if rs else 'no tool result recorded in the export')}
                def opts(lst): return [o['label'] if isinstance(o, dict) else o for o in lst]
                if x['name'] == 'SendQuestion':
                    for q in inp.get('questions', []):
                        ev.append({**base, 'kind': 'card', 'prompt': q['prompt'], 'options': opts(q.get('options', [])), 'allowCustom': q.get('allowCustom', False)})
                elif 'widget' in inp:
                    w = inp['widget']
                    ev.append({**base, 'kind': 'card', 'prompt': w['prompt'], 'options': opts(w.get('options', [])), 'allowCustom': w.get('allowCustom', False)})
                elif 'content' not in inp and 'url' in inp:
                    ev.append({**base, 'kind': 'grok', 'text': '', 'images': [{'url': inp['url'], 'alt': inp.get('alt', '')}]})
                else:
                    ev.append({**base, 'kind': 'grok', 'text': inp.get('content', ''), 'images': inp.get('images', []), 'cards': inp.get('cards', [])})
    out = []; seen = set()
    for e in ev:
        if e['kind'] == 'grok':
            k = (e['text'], str(e['when']))
            if k in seen: stats['replayed_grok_duplicates_dropped'] += 1; continue
            seen.add(k)
        out.append(e)
    return out, stats

def fmt(d):  return f"{d.strftime('%b')} {d.day}, {d.year}, {int(d.strftime('%I'))}:{d.strftime('%M %p')} CT"
def quote(text): return '\n'.join(('> ' + l if l.strip() else '>') for l in text.split('\n'))

def tracked(repo_root):
    if not repo_root: return set()
    return set(subprocess.run(['git', 'ls-files'], cwd=repo_root, capture_output=True, text=True).stdout.splitlines())

def build(ev, args):
    ph = json.load(open(args.placeholders)) if args.placeholders else []
    order = list(ev)
    for p in ph:
        pe = {'kind': 'placeholder', 'when': dt.datetime.fromisoformat(p['when']), 'tag': p.get('tag'), 'text': p['text'], 'note': p.get('note', '')}
        idx = max([i for i, e in enumerate(order) if e['when'] <= pe['when']] or [-1])
        order.insert(idx + 1, pe)
    ev = order
    files = tracked(args.repo_root); counts = collections.Counter(); body = []
    last_day = None; cards_by_prompt = {}
    for n, e in enumerate(ev, 1):
        e['anchor'] = f'm{n:03d}'
        if e['kind'] == 'card': cards_by_prompt[e['prompt']] = e
    for e in ev:
        if e['kind'] == 'user' and e.get('replied_in_chat_to'):
            c = next((c for p, c in cards_by_prompt.items() if p.startswith(e['replied_in_chat_to'][:40])), None)
            if c: c['answer_anchor'] = e['anchor']; c['answer_how'] = 'typed'
        if e['kind'] == 'user' and e.get('card_answer'):
            mq = re.search(r'"([^"]+)"\s*:\s*"([^"]+)"', e['text'])
            for p, c in cards_by_prompt.items():
                if mq and p.startswith(mq.group(2)[:40]): c['answer_anchor'] = e['anchor']; c['answer_how'] = 'answered on the card'
    for e in ev:
        day = e['when'].strftime('%A, %B ') + str(e['when'].day) + e['when'].strftime(', %Y')
        if day != last_day:
            body.append(f"## {day}\n"); last_day = day
        a = f'<a id="{e["anchor"]}"></a>'
        if e['kind'] in ('user', 'placeholder'):
            counts['Richard Collins'] += 1
            if e['kind'] == 'user' and e.get('card_answer'): counts['card answers'] += 1
            body.append(f"### {a}**Richard Collins** · {fmt(e['when'])}\n")
            body.append(quote(e['text']) + (f"\n\n*{e['note']}*" if e.get('note') else '') if e['kind'] in ('user', 'placeholder') and e.get('note', None) is not None else quote(e['text']))
        elif e['kind'] == 'card':
            counts['Grok Bot'] += 1; counts['cards'] += 1
            body.append(f"### {a}Grok Bot · {fmt(e['when'])}\n")
            o = '\n'.join(f"{i}. {x}" for i, x in enumerate(e['options'], 1)) + ('\n\n(Richard could also type his own answer.)' if e['allowCustom'] else '')
            s = f"*Grok Bot asked (card):* **{e['prompt']}**\n\nOptions:\n\n{o}"
            if e.get('answer_anchor') and e['answer_how'] == 'typed': s += f"\n\n*The card was not used. Richard's next message, typed in chat, is [here](#{e['answer_anchor']}); the system passed it to Grok Bot as a possible answer.*"
            elif e.get('answer_anchor'): s += f"\n\n*Richard's answer, given on the card: see [his message](#{e['answer_anchor']}).*"
            else: s += "\n\n*No answer to this card is recorded; Richard's next message follows.*"
            body.append(s)
        else:
            counts['Grok Bot'] += 1
            body.append(f"### {a}Grok Bot · {fmt(e['when'])}\n")
            parts = []
            if e['text']: parts.append(e['text'])
            for im in e.get('images', []):
                url = im.get('url', '') if isinstance(im, dict) else str(im); alt = im.get('alt', '') if isinstance(im, dict) else ''
                path = url.replace('file://', ''); rel = None
                if args.repo_root and path.startswith(args.repo_root.rstrip('/') + '/'):
                    r = path[len(args.repo_root.rstrip('/')) + 1:]
                    if r in files: rel = r
                parts.append(f"[image: {alt}]" + (f" ([file in this repo]({args.link_base}{rel}))" if rel else " *(image file is not stored in this repo)*"))
            if e.get('cards'): parts.append('*(A link-preview card was attached to this message.)*')
            if e['status'] == 'unconfirmed': parts.append("*(Delivery receipt missing from the export; see Limitations.)*")
            body.append('\n\n'.join(parts))
        body.append('\n---\n')
    return ev, counts, body

def decisions_md(ev, path):
    if not path: return ''
    lines = []
    for it in json.load(open(path)):
        key = it['key']
        m = next((e for e in ev if e.get('tag') == key or (key.startswith('text:') and e['kind'] == 'user' and key[5:] in e['text']) or (key.startswith('grok:') and e['kind'] in ('grok', 'card') and (e.get('text') or e.get('prompt', '')).startswith(key[5:]))), None)
        if not m: raise SystemExit(f'decision key not found: {key}')
        lines.append(f"- **{fmt(m['when'])}**: [{it['label']}](#{m['anchor']}). {it.get('note', '')}".rstrip())
    return '\n'.join(lines)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True); ap.add_argument('--from', dest='fr', required=True); ap.add_argument('--to', required=True)
    ap.add_argument('--verify', action='store_true'); ap.add_argument('--dump')
    ap.add_argument('--style', choices=['repo', 'site'], default='repo')
    ap.add_argument('--title'); ap.add_argument('--intro'); ap.add_argument('--limits'); ap.add_argument('--decisions')
    ap.add_argument('--placeholders'); ap.add_argument('--out'); ap.add_argument('--repo-root'); ap.add_argument('--link-base', default='../')
    ap.add_argument('--front-date'); ap.add_argument('--tags', default='"conversation", "grok-bot"')
    args = ap.parse_args()
    rows = load(args.src); ev, stats = extract(rows)
    lo, hi = dt.datetime.fromisoformat(args.fr), dt.datetime.fromisoformat(args.to)
    inrange = [e for e in ev if lo <= e['when'] <= hi]
    sel = [e for e in inrange if not (e['kind'] in ('grok', 'card') and e['status'] == 'failed')]
    failed = [e for e in inrange if e['kind'] in ('grok', 'card') and e['status'] == 'failed']
    rr = [e['row'] for e in inrange if e['kind'] == 'user']
    r0, r1 = (min(rr) if rr else 0), (max(rr) if rr else 0)
    uq = hid = dup = 0; seen = set()
    for i in range(r0, r1 + 1):
        if rows[i]['role'] != 'user': continue
        for x in rows[i]['message']['content']:
            if x['type'] != 'text' or '<user_query>' not in x['text']: continue
            cu = clean_user(x['text']); uq += 1
            if cu[1].startswith(HIDDEN): hid += 1
            elif cu[0] in seen: dup += 1
            else:
                if cu[0]: seen.add(cu[0])
    extracted = sum(1 for e in sel if e['kind'] == 'user')
    print(f'VERIFY rows {r0}-{r1}: <user_query> blocks={uq}, hidden prompts={hid}, replay duplicates={dup}, expected Richard messages={uq-hid-dup}, extracted={extracted}', 'OK' if uq - hid - dup == extracted else 'MISMATCH')
    print('Grok Bot sent:', sum(1 for e in sel if e['kind'] == 'grok' and e['status'] == 'sent'), '| unconfirmed:', sum(1 for e in sel if e.get('status') == 'unconfirmed'), '| cards:', sum(1 for e in sel if e['kind'] == 'card'), '| failed:', len(failed), '| stats:', dict(stats))
    if args.dump: json.dump({'events': sel, 'failed': failed}, open(args.dump, 'w'), default=str, indent=1, ensure_ascii=False)
    if args.verify or not args.out: return
    sel2, counts, body = build(sel, args)
    first, last = sel2[0]['when'], sel2[-1]['when']
    intro = open(args.intro).read().strip() if args.intro else ''
    limits = open(args.limits).read().strip() if args.limits else ''
    dec = decisions_md(sel2, args.decisions)
    nph = sum(1 for e in sel2 if e['kind'] == 'placeholder')
    summary = (f"- Richard Collins: {counts['Richard Collins']} messages, of which {counts['card answers']} answered a card" + (f" and {nph} was recovered from Grok Bot's conversation summary because it is missing from the raw export" if nph else '') + "\n"
               f"- Grok Bot: {counts['Grok Bot']} messages, of which {counts['cards']} are question cards\n"
               f"- Time range: {fmt(first)} to {fmt(last)}\n"
               f"- Messages the record shows as failed (excluded, kept in the appendix): {len(failed)}")
    out = []
    if args.style == 'site':
        out.append(f'---\ntitle: "{args.title}"\ndate: "{args.front_date}"\nauthor: "Richard Collins"\nhandle: "@RichardKCollin2"\ntags: [{args.tags}]\n---\n')
    else:
        out.append(f'# {args.title}\n')
    out.append(intro + '\n')
    out.append('**Participants:** Richard Collins (@RichardKCollin2) and Grok Bot (an AI assistant).  \n'
               f'**Date range:** {fmt(first)} to {fmt(last)}.  \n'
               '**Source:** exported from the Grok Bot chat record; verbatim; times in America/Chicago (Central Time).\n')
    out.append('## Decisions and outcomes\n\nEach item links to the message where it happened. Times are Central.\n\n' + dec + '\n')
    out.append('## What this log contains\n\n' + summary + '\n')
    out.append('## The conversation\n')
    out += body
    out.append('## Limitations\n\n' + limits + '\n')
    if failed:
        out.append('### Appendix: messages the record shows as not delivered\n\nKept here so nothing is lost. These were **not** counted above.\n')
        for e in failed:
            out.append(f"<details><summary>Grok Bot, {fmt(e['when'])}, result: aborted</summary>\n\n{e.get('text') or e.get('prompt')}\n\n</details>\n")
    out.append("*Preserved from the Grok Bot chat. Source: the saved chat record, Richard Collins's messages and Grok Bot's delivered replies only. Generated by build_log.py (extraction rules in its header).*\n")
    open(args.out, 'w', encoding='utf-8').write('\n'.join(out))
    print('wrote', args.out, summary.replace('\n', ' | '))

if __name__ == '__main__': main()
