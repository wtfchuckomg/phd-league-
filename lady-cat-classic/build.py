#!/usr/bin/env python3
"""Lady Cat Classic pages. index.html is hand-edited and holds the shared head + top bar (score strip, menu).
This writes 2027-bracket/index.html from it: same head and bar, the standings in place of the home page body.
Run after editing index.html's head/bar or the records below:  python3 build.py"""
import os, re, html
HERE = os.path.dirname(os.path.abspath(__file__))

# 2027 field and current records (W, L). Update as the season goes.
FIELD = [   # 2027 field = the 2026 field (Chuck, 2026-12-24). Records (W, L): update as the season goes.
    ("Maize South",        "maize-south",        5, 2),
    ("Topeka Hayden",      "topeka-hayden",      6, 1),
    ("Kapaun Mt. Carmel",  "kapaun-mt-carmel",   5, 1),
    ("Mill Valley",        "mill-valley",        6, 1),
    ("Goddard",            "goddard",            0, 0),
    ("Gardner Edgerton",   "gardner-edgerton",   2, 0),
    ("El Dorado",          "el-dorado",          2, 4),
    ("Augusta",            "augusta",            3, 3),
]

def order(t):
    name, _, w, l = t
    unbeaten = l == 0 and w > 0
    pct = w / (w + l) if w + l else 0
    # undefeated first, by wins; then winning percentage; then alphabetical
    return (0 if unbeaten else 1, -w if unbeaten else 0, -pct, name)

def pct(w, l):
    if not w + l: return ".000"
    p = w / (w + l)
    return "1.000" if p == 1 else f"{p:.3f}"[1:]

import json as _js0
HAVE_YEARS = bool(_js0.load(open(os.path.join(HERE, "data", "results.json")))["years"])
if HAVE_YEARS: exec(open(os.path.join(HERE, "strip.py")).read())
src = open(os.path.join(HERE, "index.html")).read()
head_end = src.index('<div class="hm">')
tail = src[src.index("</body>"):]
page = src[:head_end]
page = page.replace("<title>Lady Cat Classic</title>", "<title>2027 Bracket · Lady Cat Classic</title>")
page = page.replace('<li><a href="/lady-cat-classic/" class="on">Home</a></li>', '<li><a href="/lady-cat-classic/">Home</a></li>')
page = page.replace('<li><a href="/lady-cat-classic/2027-bracket/">2027 Bracket</a></li>', '<li><a href="/lady-cat-classic/2027-bracket/" class="on">2027 Bracket</a></li>')
page = page.replace('src="logo.jpg"', 'src="/lady-cat-classic/logo.jpg"').replace('src="img/', 'src="/lady-cat-classic/img/')
page = page.replace('content="https://chaneymedia.org/lady-cat-classic/"', 'content="https://chaneymedia.org/lady-cat-classic/2027-bracket/"')

css = """<style>
.st-wrap{max-width:760px;margin:16px auto;padding:0 16px}
.st-h1{font:800 24px/1.2 var(--sans);margin:4px 0 12px}
.st{width:100%;border-collapse:collapse;background:var(--card);border-radius:5px;box-shadow:0 1px 3px rgba(0,0,0,.10);overflow:hidden;font:400 13px var(--sans)}
.st th{font:600 11px var(--sans);color:var(--muted);text-align:right;padding:10px 12px;border-bottom:1px solid var(--line);text-transform:uppercase}
.st th:first-child{text-align:left}
.st td{padding:9px 12px;border-bottom:1px solid var(--line);text-align:right;font-variant-numeric:tabular-nums}
.st tr:last-child td{border-bottom:0}
.st td.tm{text-align:left}
.st td.tm span{display:flex;align-items:center;gap:10px;font-weight:600;font-size:14px}
.st td.tm img{width:24px;height:24px;object-fit:contain;flex:none}
.st td.rk{color:var(--muted);width:18px;padding-right:0;text-align:left}
.st th.num,.st td.num{width:56px}
@media(max-width:720px){.st-wrap{padding:0 8px;margin:10px auto}.st-h1{font-size:20px}.st th.num,.st td.num{width:44px}}
</style>"""
rows = "".join(
    f'<tr><td class="rk">{i}</td><td class="tm"><span><img src="/lady-cat-classic/logos/{slug}.png" alt="" width="24" height="24">{html.escape(n)}</span></td>'
    f'<td class="num">{w}</td><td class="num">{l}</td><td class="num">{pct(w, l)}</td></tr>'
    for i, (n, slug, w, l) in enumerate(sorted(FIELD, key=order), 1))
body = f"""<div class="st-wrap"><h1 class="st-h1">2027 Lady Cat Classic</h1>
<table class="st"><thead><tr><th colspan="2">Team</th><th class="num">W</th><th class="num">L</th><th class="num">PCT</th></tr></thead>
<tbody>{rows}</tbody></table></div>
"""
page = page.replace("</head>", css + "\n</head>", 1) + body + tail
os.makedirs(os.path.join(HERE, "2027-bracket"), exist_ok=True)
open(os.path.join(HERE, "2027-bracket", "index.html"), "w").write(page)
print("\n".join(f"{n} {w}-{l}" for n, _, w, l in sorted(FIELD, key=order)))
exec(open(os.path.join(HERE, "history.py")).read())
exec(open(os.path.join(HERE, "home.py")).read())
