import re
#!/usr/bin/env python3
"""History pages: history/index.html (every champion) and history/<year>/index.html (every game that year).
Data: data/results.json, parsed by ~/Desktop/phd league/bluestem-data/parse.py from Chuck's text (results-raw.txt).
Run by build.py; or alone: python3 history.py"""
import os, json, html
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "data", "results.json")))["years"]
LOGO = json.load(open(os.path.join(HERE, "data", "logos.json")))
CHAMP = {2021: "Manhattan CHIEF"}   # no title game in 2021 (COVID); his note: CHIEF selected as champion
ROUND_ORDER = ["Semifinals", "Second Round", "Consolation", "Quarterfinals", "First Round"]
PLACE = {1: "Championship", 3: "3rd Place", 5: "5th Place", 7: "7th Place"}
e = html.escape

def ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1:'st',2:'nd',3:'rd'}.get(n % 10, 'th')}"

def logo(t, size=24):
    s = LOGO.get(t)
    if s: return f'<img src="/bluestem-classic/logos/{s}.png" alt="" width="{size}" height="{size}">'
    return f'<i class="nologo" style="width:{size}px;height:{size}px">{e(t[0])}</i>'

def champ_of(Y):
    if Y["year"] in CHAMP: return CHAMP[Y["year"]], None
    g = next((g for g in Y["medal"] if g["place"] == 1), None)
    return (g["w"], g) if g else (None, None)

src = open(os.path.join(HERE, "index.html")).read()
top = src[:src.index('<div class="hm">')]
tail = src[src.index("</body>"):]
top = top.replace('<li><a href="/bluestem-classic/" class="on">Home</a></li>', '<li><a href="/bluestem-classic/">Home</a></li>')
top = top.replace('<li class="has-drop"><button', '<li class="has-drop"><button class="on"', 1)
top = top.replace('src="logo.jpg"', 'src="/bluestem-classic/logo.jpg"').replace('src="img/', 'src="/bluestem-classic/img/')

CSS = """<style>
.hx{max-width:1000px;margin:16px auto;padding:0 16px}
.hx-k{font:700 12px var(--sans);color:var(--red);text-transform:uppercase;letter-spacing:.04em;margin:0}
.hx-h1{font:800 24px/1.2 var(--sans);margin:2px 0 14px}
.card.pad{padding:0 0 4px}
.champ{display:flex;align-items:center;gap:16px;padding:16px}
.champ img,.champ .nologo{width:64px;height:64px;flex:none}
.champ .lab{font:700 11px var(--sans);color:var(--muted);text-transform:uppercase;letter-spacing:.04em}
.champ .nm{font:800 22px/1.15 var(--sans)}
.champ .sc{font:500 13px var(--sans);color:var(--muted);margin-top:2px}
.mvp{border-top:1px solid var(--line);margin:0 16px;padding:10px 0 12px;font:400 13px var(--sans)}
.mvp b{font-weight:700;color:var(--muted);font-size:11px;text-transform:uppercase;letter-spacing:.04em;margin-right:8px}
.note{margin:0 16px;padding:10px 0;border-top:1px solid var(--line);font:400 13px/1.45 var(--sans);color:var(--ink)}
.rd{margin-top:14px}
.rd .hd{margin:0 12px}.rdt{font-weight:400;color:#6c6d6f;text-transform:none;letter-spacing:0}
.gms{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 24px;padding:4px 12px 6px}
.gm{padding:9px 0;border-bottom:1px solid var(--line)}
.gm .st{display:flex;justify-content:space-between;font:600 11px var(--sans);color:var(--ink);margin-bottom:4px}
.gm .st span{font-weight:400;color:var(--muted)}
.gm .row{display:flex;align-items:center;gap:8px;height:24px;font:600 13px var(--sans)}
.gm .row img,.gm .row .nologo{width:20px;height:20px;flex:none}
.gm .row .t{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.gm .row .p{font-weight:700;min-width:26px;text-align:right;font-variant-numeric:tabular-nums}
.gm .row.l{font-weight:400;color:var(--muted)}.gm .row.l .p{font-weight:400}
.gm .w{width:0;height:0;border:5px solid transparent;border-right:6px solid var(--ink);border-left:0;margin-left:4px}
.gm .row.l .w{visibility:hidden}
.bxl{display:inline-block;margin-top:5px;font:600 11px var(--sans);color:#06C;text-decoration:none}.bxl:hover{text-decoration:underline}
.nologo{display:inline-flex;align-items:center;justify-content:center;border-radius:50%;background:#C9CACC;color:#fff;font:700 11px var(--sans);font-style:normal}
.ch{width:100%;border-collapse:collapse;font:400 13px var(--sans)}
.ch th{font:600 11px var(--sans);color:var(--muted);text-align:left;padding:10px 12px;border-bottom:1px solid var(--line);text-transform:uppercase}
.ch td{padding:8px 12px;border-bottom:1px solid var(--line);vertical-align:middle}
.ch tr:last-child td{border-bottom:0}
.ch td.y a{font-weight:700;color:var(--ink);text-decoration:none}.ch td.y a:hover{text-decoration:underline}
.ch td.ed{color:var(--muted);width:50px}
.ch .tm{display:flex;align-items:center;gap:8px;font-weight:600}
.ch .tm img,.ch .tm .nologo{width:22px;height:22px;flex:none}
.ch td.sc{font-variant-numeric:tabular-nums;white-space:nowrap}
.ch td.ru{color:var(--muted)}
.ch tbody tr{cursor:pointer}.ch tbody tr:hover td{background:#F7F7F8}
.bk-nav{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:12px;margin:4px 0 14px}
.bk-nav .bk-top{margin:0}.bk-nav .hx-h1{margin:2px 0 0}.bk-nav>div{text-align:center}
.bk-nav .pv,.bk-nav .nx{font:600 14px var(--sans)}.bk-nav .nx{text-align:right}
.bk-nav a{color:var(--ink);text-decoration:none}.bk-nav a:hover{text-decoration:underline}
@media(max-width:720px){.bk-nav{gap:6px}.bk-nav .pv,.bk-nav .nx{font-size:12px}.bk-nav .bk-top img{display:none}.bk-nav .bk-h1{font-size:17px}}
.yrs{display:flex;justify-content:space-between;margin:14px 0 4px;font:600 13px var(--sans)}
.yrs a{color:var(--ink);text-decoration:none}.yrs a:hover{text-decoration:underline}
@media(max-width:720px){.hx{padding:0 8px;margin:10px auto}.hx-h1{font-size:20px}.gms{grid-template-columns:1fr}.ch .hide{display:none}.champ .nm{font-size:19px}}
</style>"""

exec(open(os.path.join(HERE, "bracket.py")).read())   # bracket_ok(), bracket()

def page(title, url, body, css=""):
    p = top.replace("<title>Bluestem Classic</title>", f"<title>{e(title)} · Bluestem Classic</title>")
    p = p.replace('content="https://chaneymedia.org/bluestem-classic/"', f'content="https://chaneymedia.org/bluestem-classic/{url}"')
    return p.replace("</head>", CSS + css + "\n</head>", 1) + body + tail

def game(g, label):
    if g.get("cancelled"):
        rows = "".join(f'<div class="row l">{logo(t, 20)}<span class="t">{e(t)}</span><span class="p"></span><i class="w"></i></div>' for t in (g["a"], g["b"]))
        return f'<div class="gm"><div class="st">Cancelled<span>{e(label)}</span></div>{rows}</div>'
    tie = g["ws"] == g["ls"]
    st = "Final" + (f"/{g['ot']}" if g["ot"] else "")
    rows = (f'<div class="row{" l" if tie else ""}">{logo(g["w"], 20)}<span class="t">{e(g["w"])}</span><span class="p">{g["ws"]}</span><i class="w"></i></div>'
            f'<div class="row l">{logo(g["l"], 20)}<span class="t">{e(g["l"])}</span><span class="p">{g["ls"]}</span><i class="w"></i></div>')
    bl = f'<a class="bxl" href="{g["box"]}">Box Score</a>' if g.get("box") else ""
    return f'<div class="gm"><div class="st">{st}<span>{e(label)}</span></div>{rows}{bl}</div>'

RDATES = {1978: {"First Round": "Jan. 31", "Second Round": "Feb. 2", "Medal Round": "Feb. 4"},
          1982: {"First Round": "Jan. 21", "Semifinals": "Jan. 22", "Medal Round": "Jan. 23"}}   # years without a bracket (Chuck)
def round_card(name, games, when=""):
    return f'<div class="card rd"><div class="hd">{e(name)}' + (f' <span class="rdt">· {e(when)}</span>' if when else "") + f'</div><div class="gms">{"".join(games)}</div></div>'

SLUG = {"Championship": (1, "championship"), "3rd Place": (3, "3rd-place"), "5th Place": (5, "5th-place"), "7th Place": (7, "7th-place")}
BOXES = []
for f in sorted(os.listdir(os.path.join(HERE, "data", "box"))):
    if not f.endswith(".json"): continue
    B = json.load(open(os.path.join(HERE, "data", "box", f)))
    Y = next(y for y in R if y["year"] == B["year"]); TN = {t["name"] for t in B["teams"]}
    if B["game"] in SLUG:
        place, slug = SLUG[B["game"]]; g = next(g for g in Y["medal"] if g["place"] == place)
    else:   # a round game: find it by its two teams; slug like semifinals-augusta-wichita-south
        g = next(g for r in Y["rounds"] if r["name"] == B["game"] for g in r["games"] if {g["w"], g["l"]} == TN)
        slug = "-".join([re.sub(r"[^a-z0-9]+", "-", B["game"].lower()).strip("-")] + [re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-") for n in (g["w"], g["l"])])
    assert {g["w"], g["l"]} == {t["name"] for t in B["teams"]}, f
    g["box"] = f"/bluestem-classic/history/{B['year']}/{slug}/"; BOXES.append((B, g, Y))
years = sorted(R, key=lambda Y: Y["year"])
ATEAMS = json.load(open(os.path.join(HERE, "data", "alltourney.json"))) if os.path.exists(os.path.join(HERE, "data", "alltourney.json")) else {}
os.makedirs(os.path.join(HERE, "history"), exist_ok=True)
for i, Y in enumerate(years):
    y = Y["year"]; champ, cg = champ_of(Y)
    sc = f'{cg["ws"]}-{cg["ls"]}{" " + cg["ot"] if cg["ot"] else ""} over {e(cg["l"])}' if cg else ""
    mv = " / ".join(e(m["name"]) + (f', {e(m["school"])}' if m["school"] else "") for m in Y["mvp"])
    head = f'<div class="card pad"><div class="champ">{logo(champ, 64)}<div><div class="lab">Champion</div><div class="nm">{e(champ)}</div>' + (f'<div class="sc">{sc}</div>' if sc else "") + '</div></div>'
    head += (f'<div class="mvp"><b>MVP</b>{mv}</div>' if mv else "")
    head += "".join(f'<div class="note">{e(n)}</div>' for n in Y["notes"]) + "</div>"
    cards = []
    if Y["medal"]:
        cards.append(round_card("Medal Round", [game(g, PLACE.get(g["place"], ordinal(g["place"]) + " Place")) for g in sorted(Y["medal"], key=lambda g: g["place"])], RDATES.get(y, {}).get("Medal Round", "")))
    rounds = Y["rounds"]
    named = [r for r in rounds if r["name"] in ROUND_ORDER]
    if len(named) == len(rounds):
        rounds = sorted(rounds, key=lambda r: ROUND_ORDER.index(r["name"]))
    else:
        rounds = list(reversed(rounds))      # 2021/2022 rounds are dates: newest first, like the medal round
    for r in rounds:
        cards.append(round_card(r["name"], [game(g, "") for g in r["games"]], RDATES.get(y, {}).get(r["name"], "")))
    prev = f'<a href="/bluestem-classic/history/{years[i-1]["year"]}/">‹ {years[i-1]["year"]}</a>' if i else "<span></span>"
    nxt = f'<a href="/bluestem-classic/history/{years[i+1]["year"]}/">{years[i+1]["year"]} ›</a>' if i + 1 < len(years) else "<span></span>"
    yrs = f'<div class="yrs">{prev}<a href="/bluestem-classic/history/">All Years</a>{nxt}</div>'
    at_card = ""
    AT = ATEAMS.get(str(y))
    if AT:   # all-tournament team, from data/alltourney.json
        AT = {f"_{i}": AT[""][i * 5:(i + 1) * 5] for i in range(2)} if list(AT) == [""] else AT   # one unsplit list: two columns, no headers
        rows = '<div class="at-g">' + "".join(f'<div class="at-c">' + ("" if k.startswith("_") else f'<div class="at-h">{e(k)}</div>') + "".join(f'<div class="at-r">{logo(sch, 20)}<b>{e(n)}</b><span>{e(sch)}</span></div>' for n, sch in v) + '</div>' for k, v in AT.items()) + '</div>'
        at_card = f'<div class="card rd at-t"><div class="hd">All-Tournament Team</div>{rows}</div>'
    if bracket_ok(Y):
        bcss, bhtml = bracket(Y, logo, e, ordinal)
        extra = (f'<div class="mvp"><b>MVP</b>{mv}</div>' if mv else "") + "".join(f'<div class="note">{e(n)}</div>' for n in Y["notes"])
        R2 = {r["name"]: r["games"] for r in Y["rounds"]}
        first = "Quarterfinals" if "Quarterfinals" in R2 else "First Round"
        res = [round_card(n, [game(g, "") for g in R2[n]]) for n in (first, "Consolation", "Semifinals")]
        res.append(round_card("Medal Round", [game(g, PLACE.get(g["place"], ordinal(g["place"]) + " Place")) for g in sorted(Y["medal"], key=lambda g: g["place"])]))
        assert bhtml.count('<div class="bk-top">') == 1 and bhtml.count('</div><div class="card" id="bkc">') == 1
        bhtml = bhtml.replace('<div class="bk-top">', f'<div class="bk-nav"><span class="pv">{prev}</span><div class="bk-top">', 1)
        bhtml = bhtml.replace('</div><div class="card" id="bkc">', f'</div><span class="nx">{nxt}</span></div><div class="card" id="bkc">', 1)
        if at_card: res.insert(0, at_card)
        body = bhtml + f'<div class="bk">' + (f'<div class="card pad xtra">{extra}</div>' if extra else "") + f'<div class="res">{"".join(res)}</div></div>\n'
        css = bcss + "<style>.res .card{padding:0;overflow:visible}.res .rd:first-child{margin-top:14px}.xtra{padding:2px 0}.xtra .mvp:first-child,.xtra .note:first-child{border-top:0}.at-h{font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.04em;color:#6c6d6f;padding:10px 14px 4px}.at-r{display:flex;align-items:center;gap:8px;padding:6px 14px;font-size:13px}.at-r span{color:#6c6d6f;margin-left:0}.at-g{display:grid;grid-template-columns:1fr 1fr;padding-bottom:6px}.at-r{padding:4px 14px}@media(max-width:720px){.at-g{grid-template-columns:1fr}}.at-t{padding-bottom:6px}</style>"
    else:
        body = (f'<div class="hx"><div class="bk-nav"><span class="pv">{prev}</span><div><p class="hx-k">{ordinal(Y["edition"])} Annual</p><h1 class="hx-h1">{y} Bluestem Classic</h1></div><span class="nx">{nxt}</span></div>'
                f'{head}{at_card}{"".join(cards)}</div>\n')
        css = "<style>.at-t{padding:0}.at-h{font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.04em;color:#6c6d6f;padding:10px 14px 4px}.at-r{display:flex;align-items:center;gap:8px;padding:4px 14px;font-size:13px}.at-r span{color:#6c6d6f}.at-g{display:grid;grid-template-columns:1fr 1fr;padding-bottom:6px}@media(max-width:720px){.at-g{grid-template-columns:1fr}}</style>" if at_card else ""
    d = os.path.join(HERE, "history", str(y)); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w").write(page(f"{y} Results", f"history/{y}/", body, css))

BCSS2 = """<style>
.clp{margin-top:14px}.clp-in{display:flex;flex-wrap:wrap;gap:12px;padding:12px}.clp-in a{display:block;border:1px solid var(--line);background:#fff}.clp-in img{display:block;height:220px;width:auto;max-width:100%;object-fit:contain}.clp-in a:hover{border-color:#999}
.bxs{max-width:1000px;margin:16px auto;padding:0 16px}
.bxs .bk-nav{margin-bottom:12px}
.sb{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;padding:18px 20px}
.sb .tm{display:flex;align-items:center;gap:14px}.sb .tm.h{flex-direction:row-reverse;text-align:right}
.sb .tm img,.sb .tm .nologo{width:56px;height:56px;flex:none}
.sb .tm .nm{font:700 18px/1.15 var(--sans)}.sb .tm .sc{font:800 34px var(--sans);font-variant-numeric:tabular-nums;margin:0 6px}
.sb .tm.l .nm,.sb .tm.l .sc{color:var(--muted);font-weight:500}
.sb .mid{font:700 12px var(--sans);text-align:center;color:var(--ink);padding:0 18px}
.fin{font:700 12px var(--sans);margin-bottom:6px}
.ls{width:auto;margin:0 auto;border-collapse:collapse;font:400 13px var(--sans)}
.ls th{font:600 11px var(--sans);color:var(--muted);padding:4px 10px;border-bottom:1px solid var(--line);text-align:center}
.ls td{padding:5px 10px;text-align:center;font-variant-numeric:tabular-nums;border-bottom:1px solid var(--line)}
.ls tr:last-child td{border-bottom:0}.ls td:first-child,.ls th:first-child{text-align:left}.ls td.t{font-weight:700}
.ls .tmn{display:flex;align-items:center;gap:8px;font-weight:600}.ls .tmn img,.ls .tmn .nologo{width:20px;height:20px}
.tms{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:14px;align-items:start}.pl{margin-top:0}
.pl .hd{display:flex;align-items:center;gap:8px}.pl .hd img,.pl .hd .nologo{width:20px;height:20px}
.pt{width:100%;border-collapse:collapse;font:400 13px var(--sans)}
.pt th{font:600 11px var(--sans);color:var(--muted);text-align:right;padding:9px 12px;border-bottom:1px solid var(--line);text-transform:uppercase}
.pt th:first-child{text-align:left}
.pt td{padding:5px 12px;border-bottom:1px solid var(--line);text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.bxs .sb+.card{margin-top:12px}
.pt td:first-child{text-align:left;font-weight:600}
.pt tr.tot td{font-weight:700;border-bottom:0}
.pt th.n,.pt td.n{width:46px}
.tf{padding:8px 12px 12px;font:400 12px var(--sans);color:var(--muted)}
@media(max-width:720px){.tms{grid-template-columns:1fr}.bxs{padding:0 8px}.sb{padding:14px 10px}.sb .tm{gap:8px}.sb .tm img,.sb .tm .nologo{width:36px;height:36px}.sb .tm .nm{font-size:14px}.sb .tm .sc{font-size:26px}.sb{grid-template-columns:1fr 1fr;row-gap:12px}.sb .mid{grid-column:1/-1;order:3;padding:0}.pt th.n,.pt td.n{width:48px}}
</style>"""
def dv(x): return "–" if x is None else x          # None = not in any source
def ft(m, a): return "–" if m is None and a is None else f"{dv(m)}-{dv(a)}"
for B, g, Y in BOXES:
    y = B["year"]; T = {t["name"]: t for t in B["teams"]}
    A, H = T[g["w"]], T[g["l"]]                 # winner on the left
    nq = len(A["quarters"])
    def side(t, cls): return f'<div class="tm {cls}">{logo(t["name"], 56)}<div class="nm">{e(t["name"])}</div><div class="sc">{t["pts"]}</div></div>'
    qh = "".join(f"<th>{i if i <= 4 else ('OT' if nq == 5 else f'OT{i - 4}')}</th>" for i in range(1, nq + 1))
    ls = "".join(f'<tr><td><span class="tmn">{logo(t["name"], 20)}{e(t["name"])}</span></td>' + "".join(f"<td>{dv(q)}</td>" for q in t["quarters"]) + f'<td class="t">{t["pts"]}</td></tr>' for t in (A, H))
    lst = f'<table class="ls"><thead><tr><th></th>{qh}<th>T</th></tr></thead><tbody>{ls}</tbody></table>' if nq else ""
    sb = (f'<div class="card sb">{side(A, "")}<div class="mid"><div class="fin">Final{"/" + g["ot"] if g["ot"] else ""}</div>'
          f'{lst}</div>{side(H, "h l")}</div>')
    PF = B.get("columns", [])[3:4] == ["pf"]   # older layout: FT made only, plus each player's fouls
    FULL = B.get("columns", [])[2:3] == ["fga"]   # name,fg,fga,ftm,fta,reb,pf,pts: shot attempts, rebounds, fouls
    def team_table(t):
        if FULL:
            def r6(c, p): return (f'<td class="n">{ft(p[1], p[2])}</td><td class="n">{ft(p[3], p[4])}</td><td class="n">{dv(p[5])}</td>'
                                  f'<td class="n">{dv(p[6])}</td><td class="n">{dv(p[7])}</td>')
            rows = "".join(f'<tr><td>{e(p[0])}</td>{r6(0, p)}</tr>' for p in t["players"])
            if t.get("team_reb") is not None: rows += f'<tr><td>Team</td><td></td><td></td><td class="n">{t["team_reb"]}</td><td></td><td></td></tr>'
            if t.get("others"): rows += f'<tr><td>Others</td><td></td><td></td><td></td><td></td><td class="n">{t["others"]}</td></tr>'
            rows += f'<tr class="tot"><td>Totals</td>{r6(0, [None] + t["totals"])}</tr>'
            hd = '<th>Player</th><th class="n">FG</th><th class="n">FT</th><th class="n">REB</th><th class="n">PF</th><th class="n">PTS</th>'
        elif PF:
            rows = "".join(f'<tr><td>{e(p[0])}</td><td class="n">{p[1]}</td><td class="n">{p[2]}</td><td class="n">{p[3]}</td><td class="n">{p[4]}</td></tr>' for p in t["players"])
            rows += '<tr class="tot"><td>Totals</td>' + "".join(f'<td class="n">{v}</td>' for v in t["totals"]) + '</tr>'
            hd = '<th>Player</th><th class="n">FG</th><th class="n">FT</th><th class="n">PF</th><th class="n">PTS</th>'
        else:
            rows = "".join(f'<tr><td>{e(p[0])}</td><td class="n">{dv(p[1])}</td><td class="n">{ft(p[2], p[3])}</td><td class="n">{dv(p[4])}</td></tr>' for p in t["players"])
            fg, fm, fa, pts = t["totals"]
            if t.get("others"): rows += f'<tr><td>Others</td><td class="n"></td><td class="n"></td><td class="n">{t["others"]}</td></tr>'
            rows += f'<tr class="tot"><td>Totals</td><td class="n">{dv(fg)}</td><td class="n">{ft(fm, fa)}</td><td class="n">{dv(pts)}</td></tr>'
            hd = '<th>Player</th><th class="n">FG</th><th class="n">FT</th><th class="n">PTS</th>'
        foot = ""
        if "fouls" in t or t.get("fouled_out"):
            foot = (f'<div class="tf">' + (f'Team fouls: {t["fouls"]}' if "fouls" in t else "") + ("<br>" if "fouls" in t and t.get("fouled_out") else "")
                    + (f'Fouled out: {e(", ".join(t["fouled_out"]))}' if t.get("fouled_out") else "") + '</div>')
        return (f'<div class="card pl"><div class="hd">{logo(t["name"], 20)}{e(t["name"])}</div>'
                f'<table class="pt"><thead><tr>{hd}</tr></thead><tbody>{rows}</tbody></table>{foot}</div>')
    back = f'<a href="/bluestem-classic/history/{y}/">‹ {y}</a>'
    title = f'<div class="bk-nav"><span class="pv">{back}</span><div><p class="hx-k">{y} Bluestem Classic · {e(B["game"])}</p><h1 class="hx-h1">{e(A["name"])} {A["pts"]}, {e(H["name"])} {H["pts"]}</h1></div><span class="nx"></span></div>'
    clips = "".join(f'<a href="/bluestem-classic/{c}" target="_blank" rel="noopener"><img src="/bluestem-classic/{c}" alt="Newspaper clipping" loading="lazy"></a>' for c in B.get("clips", []))
    clips = f'<div class="card clp"><div class="hd">From the paper</div><div class="clp-in">{clips}</div></div>' if clips else ""
    tms = f'<div class="tms">{team_table(A)}{team_table(H)}</div>' if (A["players"] or H["players"]) else ""
    body = f'<div class="bxs">{title}{sb}{tms}{clips}</div>\n'
    d = os.path.join(HERE, g["box"].replace("/bluestem-classic/", "", 1)); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w").write(page(f'{y} {B["game"]} Box Score', g["box"].replace("/bluestem-classic/", "", 1), body, BCSS2))

rows = []
for Y in reversed(years):
    y = Y["year"]; champ, cg = champ_of(Y)
    sc = f'{cg["ws"]}-{cg["ls"]}{" " + cg["ot"] if cg["ot"] else ""}' if cg else ""
    ru = e(cg["l"]) if cg else ""
    mv = " / ".join(e(m["name"]) for m in Y["mvp"])
    rows.append(f'<tr onclick="location.href=\'/bluestem-classic/history/{y}/\'"><td class="y"><a href="/bluestem-classic/history/{y}/">{y}</a></td>'
                f'<td class="ed hide">{ordinal(Y["edition"])}</td><td><span class="tm">{logo(champ, 22)}{e(champ)}</span></td>'
                f'<td class="sc">{sc}</td><td class="ru hide">{ru}</td><td class="hide">{mv}</td></tr>')
body = ('<div class="hx"><h1 class="hx-h1">Bluestem Classic Champions</h1><div class="card">'
        '<table class="ch"><thead><tr><th>Year</th><th class="hide">Annual</th><th>Champion</th><th>Score</th><th class="hide">Runner-Up</th><th class="hide">MVP</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div></div>\n')
open(os.path.join(HERE, "history", "index.html"), "w").write(page("History", "history/", body))
print("history pages:", len(years) + 1)
exec(open(os.path.join(HERE, "alltime.py")).read())
exec(open(os.path.join(HERE, "scoring.py")).read())
