# Scoring pages (exec'd at the end of history.py after alltime.py; uses BOXES, logo, e, page, ACSS, tm).
# Every player line in data/box/*.json with known points counts. A player = name + school.
from collections import defaultdict
# A last name with no first name that turns up years apart is more than one player (Chuck, 2026-12-23):
# split it into runs of years and show the years, e.g. "Cahoone (1977)", "Cahoone (1979-81)".
def _bare(n): return " " not in n.strip() or re.match(r"^[A-Z][a-z]?\. ", n) is not None
_YRS = defaultdict(set)
for B, g, Y in BOXES:
    for t in B["teams"]:
        for p in t["players"]:
            if _bare(p[0]): _YRS[(p[0], t["name"])].add(B["year"])
LABEL = {}
for (n, sc), ys in _YRS.items():
    ys = sorted(ys); runs = [[ys[0]]]
    for y in ys[1:]:
        if y - runs[-1][-1] > 1 or y - runs[-1][0] > 3: runs.append([y])
        else: runs[-1].append(y)
    if len(runs) > 1:
        for r in runs:
            lab = f"{n} ({r[0]})" if r[0] == r[-1] else f"{n} ({r[0]}-{str(r[-1])[2:]})"
            for y in r: LABEL[(y, n, sc)] = lab
def label(y, n, sc): return LABEL.get((y, n, sc), n)
LINES = []   # (pts, year, name, school, opponent, box url)
for B, g, Y in BOXES:
    ts = B["teams"]
    for i, t in enumerate(ts):
        opp = ts[1 - i]["name"]
        for p in t["players"]:
            if p[-1] is not None: LINES.append((p[-1], B["year"], label(B["year"], p[0], t["name"]), t["name"], opp, g["box"]))
CAR = defaultdict(lambda: [0, 0])   # (name, school) -> [games, points]
# A player is taken to have played every game his team played that year (Chuck, 2026-12-23):
# missing from a box = played and didn't score, unless data/missed.json says he missed games.
TG = defaultdict(int)
for Y in years:
    for gm in [x for r in Y["rounds"] for x in r["games"]] + Y["medal"]:
        if not gm.get("cancelled"): TG[(Y["year"], gm["w"])] += 1; TG[(Y["year"], gm["l"])] += 1
SEEN = set()
for B, g, Y in BOXES:
    for t in B["teams"]:
        for p in t["players"]:
            L = label(B["year"], p[0], t["name"]); SEEN.add((B["year"], L, t["name"], p[0])); CAR[(L, t["name"])][1] += p[-1] or 0
MISSED = json.load(open(os.path.join(HERE, "data", "missed.json"))) if os.path.exists(os.path.join(HERE, "data", "missed.json")) else []
MISS = defaultdict(int)
for m in MISSED: MISS[(m["year"], m["name"], m["school"])] += m["games"]
for y, L, s, n in SEEN:
    CAR[(L, s)][0] += max(TG[(y, s)] - MISS[(y, n, s)], 1)

SCJS = ("<script>(function(){var t=document.querySelector('.ch'),hs=t.querySelectorAll('th.so'),b=t.tBodies[0];"
        "hs.forEach(function(h){h.addEventListener('click',function(){var c=+h.dataset.c,d=h.classList.contains('on')&&h.dataset.d!=='asc'?'asc':'desc';"
        "hs.forEach(function(x){x.classList.remove('on');delete x.dataset.d});h.classList.add('on');h.dataset.d=d;"
        "var r=[].slice.call(b.rows);r.sort(function(a,z){var va=+a.cells[c].dataset.v,vz=+z.cells[c].dataset.v;if(va!==vz)return d==='desc'?vz-va:va-vz;"
        "return (z.cells[4].dataset.v-a.cells[4].dataset.v)||a.dataset.n.localeCompare(z.dataset.n)});"
        "var v=r.map(function(x){return x.cells[c].dataset.v});r.forEach(function(x,i){var k=v.indexOf(v[i]),t=v.lastIndexOf(v[i])>k;x.cells[0].textContent=(t?'T':'')+(k+1);x.style.display=(c===3?+v[i]>=12:k<50)?'':'none';b.appendChild(x)})})})})()</script>\n")
SCSS = """<style>
.ch td.pn{font-weight:600}
.ch tr.mk td{border-bottom:3px solid var(--red,#c8102e)}
.at .card{overflow-x:auto}
@media(max-width:720px){.ch td,.ch th{font-size:12px;padding-left:5px;padding-right:5px}.ch th{font-size:10px}.ch td.rk{width:18px}.ch .tm .tx{display:none}.ch .tm img{width:22px;height:22px}}
</style>"""

def tm2(t): return f'<span class="tm" title="{e(t)}">{logo(t, 22)}<span class="tx">{e(t)}</span></span>'

def sc_page(slug, title, head, rows, js=""):
    body = (f'<div class="at"><h1 class="hx-h1">{e(title)}</h1><div class="card"><table class="ch"><thead><tr>{head}</tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div></div>\n{js}')
    p = page(title, f"scoring/{slug}/", body, ACSS + SCSS)
    p = p.replace('<li class="has-drop"><button class="on"', '<li class="has-drop"><button', 1)
    p = p.replace('<li class="has-drop" id="m-sc"><button', '<li class="has-drop" id="m-sc"><button class="on"', 1)
    d = os.path.join(HERE, "scoring", slug); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w").write(p)

order = sorted([k for k in CAR if CAR[k][1] > 0], key=lambda k: (-CAR[k][1], k[0].split()[-1], k[0]))
# every scoring player is on the page; only the top 50 (plus ties at 50th) of the sorted column show (Chuck, 2026-12-22)
sc_page("all-time", "All-Time Scoring",
        '<th></th><th>Player</th><th>School</th><th class="n">GP</th><th class="n so on" data-c="4">PTS</th><th class="n so" data-c="5">PPG</th>',
        [f'<tr data-n="{e(n)}"{"" if int(i.lstrip("T")) <= 50 else " style=display:none"}><td class="rk">{i}</td><td class="pn">{e(n)}</td><td>{tm2(s)}</td><td class="n" data-v="{CAR[(n, s)][0]}">{CAR[(n, s)][0]}</td>'
         f'<td class="n" data-v="{CAR[(n, s)][1]}"><b>{CAR[(n, s)][1]}</b></td><td class="n" data-v="{CAR[(n, s)][1] / CAR[(n, s)][0]:.4f}">{CAR[(n, s)][1] / CAR[(n, s)][0]:.1f}</td></tr>'
         for i, (n, s) in zip(tied([CAR[k][1] for k in order]), order)], SCJS)

def games_page(slug, title, lines, mark=None):
    lines = sorted(lines, key=lambda x: (-x[0], x[1], x[2].split()[-1], x[2]))
    sc_page(slug, title, '<th></th><th>Player</th><th>School</th><th class="n">PTS</th><th>Opponent</th><th class="n">Year</th>',
            [f'<tr{" class=mk" if k + 1 == mark else ""}><td class="rk">{i}</td><td class="pn">{e(n)}</td><td>{tm2(s)}</td><td class="n"><b>{pts}</b></td><td>{tm2(o)}</td>'
             f'<td class="n yl"><a href="{u}">{y}</a></td></tr>' for k, (i, (pts, y, n, s, o, u)) in enumerate(zip(tied([x[0] for x in lines]), lines))])
games_page("single-game", "Single-Game Scoring", [x for x in LINES if x[0] >= 15], mark=1000)   # public list: 15+ only for now (Chuck, 2026-12-22); all lines still tracked
games_page("25-points", "25-Point Games", [x for x in LINES if x[0] >= 25])
games_page("20-points", "20-Point Games", [x for x in LINES if x[0] >= 20])
# 20 Points by Year: one card per year, every 20+ game that year (Chuck, 2026-12-23)
BYY = defaultdict(list)
for x in LINES:
    if x[0] >= 20: BYY[x[1]].append(x)
YCSS = """<style>
.yg{display:grid;grid-template-columns:repeat(auto-fill,minmax(400px,1fr));gap:14px;align-items:start}
.yg .card{padding:0;overflow-x:auto}
.yt{width:100%;border-collapse:collapse;font-size:13px}
.yt th{background:var(--red,#c8102e);color:#fff;text-align:left;font-weight:700;padding:6px 8px;font-size:12px;white-space:nowrap}
.yt th.n,.yt td.n{text-align:right}
.yt td{padding:5px 8px;border-top:1px solid #e5e5e5;white-space:nowrap}
.yt td.pn{font-weight:600}
.yt td a{color:inherit}
@media(max-width:640px){.yg{grid-template-columns:1fr}.yt{font-size:12px}.yt td,.yt th{padding:5px 5px}.yt td:last-child{white-space:normal}}
</style>"""
def ycard(y):
    L = sorted(BYY.get(y, []), key=lambda x: (-x[0], x[2].split()[-1], x[2]))
    rows = "".join(f'<tr><td class="pn">{e(n)}</td><td>{e(s)}</td><td class="n"><b>{p}</b></td><td><a href="{u}">{e(o)}</a></td></tr>' for p, _, n, s, o, u in L)
    if not rows: rows = '<tr><td colspan="4">&nbsp;</td></tr>'
    return f'<div class="card"><table class="yt"><thead><tr><th>{y}</th><th>School</th><th class="n">PT</th><th>Opp.</th></tr></thead><tbody>{rows}</tbody></table></div>'
YRS = sorted({Y["year"] for Y in years})   # every tournament year gets a card, box scores or not (Chuck, 2026-12-23)
body = f'<div class="at"><h1 class="hx-h1">20 Points by Year</h1><div class="yg">{"".join(ycard(y) for y in YRS)}</div></div>\n'
p = page("20 Points by Year", "scoring/20-by-year/", body, ACSS + SCSS + YCSS)
p = p.replace('<li class="has-drop"><button class="on"', '<li class="has-drop"><button', 1)
p = p.replace('<li class="has-drop" id="m-sc"><button', '<li class="has-drop" id="m-sc"><button class="on"', 1)
d = os.path.join(HERE, "scoring", "20-by-year"); os.makedirs(d, exist_ok=True)
open(os.path.join(d, "index.html"), "w").write(p)
print("scoring:", len(LINES), "player games,", sum(x[0] > 0 for x in LINES), "shown,", len(CAR), "players,", sum(x[0] >= 20 for x in LINES), "20+,", sum(x[0] >= 25 for x in LINES), "25+")
# Private copies (not on the site): every player game and every player's totals, kept next to the box data.
import csv
PRIV = os.path.join(HERE, "..", "..", "lady-cat-data", "private"); os.makedirs(PRIV, exist_ok=True)
with open(os.path.join(PRIV, "all-player-games.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["year", "player", "school", "pts", "opponent", "box"])
    for pts, y, n, s, o, u in sorted(LINES, key=lambda x: (-x[0], x[1], x[2])): w.writerow([y, n, s, pts, o, u])
with open(os.path.join(PRIV, "all-player-totals.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["player", "school", "gp", "pts", "ppg"])
    for (n, s), (gp, pts) in sorted(CAR.items(), key=lambda kv: (-kv[1][1], kv[0][0])): w.writerow([n, s, gp, pts, f"{pts / gp:.1f}"])
