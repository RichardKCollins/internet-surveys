#!/usr/bin/env python3
"""Convert a bare-bones analysis index.html to Markdown (index.md). Usage: python tools/html2md.py <index.html>"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

BT = chr(96)


class P(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True)
        s.out, s.buf, s.href, s.table, s.row, s.cell, s.skip = [], "", [], None, None, None, 0

    def w(s, t):
        if s.skip:
            return
        if s.cell is not None:
            s.cell += t
        else:
            s.buf += t

    def flush(s, prefix=""):
        t = re.sub(r"\s+", " ", s.buf).strip()
        if t:
            s.out.append(prefix + t)
        s.buf = ""

    def handle_starttag(s, tag, a):
        a = dict(a)
        if tag in ("style", "title", "nav", "svg"):
            s.skip += 1
            return
        if tag in ("h1", "h2", "h3", "p", "li", "figcaption"):
            s.flush()
        if tag in ("strong", "b"):
            s.w("**")
        elif tag == "em":
            s.w("*")
        elif tag == "code":
            s.w(BT)
        elif tag == "a":
            s.href.append(a.get("href", ""))
            s.w("[")
        elif tag == "img":
            s.flush()
            s.out.append("![%s](%s)" % (a.get("alt", ""), a.get("src")))
        elif tag == "table":
            s.flush()
            s.table = []
        elif tag == "tr":
            s.row = []
        elif tag in ("td", "th"):
            s.cell = ""

    def handle_endtag(s, tag):
        if tag in ("style", "title", "nav", "svg"):
            s.skip -= 1
            return
        if s.skip:
            return
        if tag in ("strong", "b"):
            s.w("**")
        elif tag == "em":
            s.w("*")
        elif tag == "code":
            s.w(BT)
        elif tag == "a":
            s.w("](%s)" % s.href.pop())
        elif tag in ("td", "th"):
            s.row.append(re.sub(r"\s+", " ", s.cell).strip().replace("|", "\\|"))
            s.cell = None
        elif tag == "tr":
            s.table.append(s.row)
        elif tag == "table":
            t = s.table
            s.out.append("| " + " | ".join(t[0]) + " |")
            s.out.append("|" + "---|" * len(t[0]))
            for row in t[1:]:
                s.out.append("| " + " | ".join(row) + " |")
            s.out.append("")
            s.table = None
        elif tag in ("h1", "h2", "h3"):
            s.flush("#" * int(tag[1]) + " ")
        elif tag == "li":
            s.flush("- ")
        elif tag == "figcaption":
            t = re.sub(r"\s+", " ", s.buf).strip()
            s.buf = ""
            if t:
                s.out.append("*" + t + "*")
        elif tag in ("p", "div", "ul", "ol", "footer"):
            s.flush()

    def handle_data(s, d):
        s.w(d)


src = Path(sys.argv[1])
p = P()
p.feed(src.read_text(encoding="utf-8"))
p.flush()
lines = []
for l in p.out:
    lines.append(l)
    if not l.startswith("|") and not l.startswith("- "):
        lines.append("")
md = re.sub(r"\n{3,}", "\n\n", "\n".join(lines))
md = re.sub(r"(\n- [^\n]*)\n(?=[^-\n])", r"\1\n\n", md)
src.with_suffix(".md").write_text(md.strip() + "\n", encoding="utf-8")
print(src.with_suffix(".md"))
