# All-Time pages (exec'd at the end of history.py; uses R, years, CHAMP, champ_of, logo, e, page, top).
# Tallies every game in data/results.json: all rounds + medal games; the cancelled 2026 7th-place game counts for nothing.
from collections import defaultdict
TITLES = defaultdict(list); APPS = defaultdict(set); WL = defaultdict(lambda: [0, 0])
for Y in years:
    y = Y["year"]; ch, _ = champ_of(Y)
    if ch: TITLES[ch].append(y)
    for g in [g for r in Y["rounds"] for g in r["games"]] + Y["medal"]:
        if g.get("cancelled"):
            APPS[g["a"]].add(y); APPS[g["b"]].add(y); continue
        APPS[g["w"]].add(y); APPS[g["l"]].add(y)
        if g["ws"] == g["ls"]: continue
        WL[g["w"]][0] += 1; WL[g["l"]][1] += 1

def tied(vals):   # rank labels with ties shared: 1, T2, T2, 4 ...
    out = []
    for i, v in enumerate(vals):
        r = vals.index(v) + 1
        out.append(f"T{r}" if vals.count(v) > 1 else str(r))
    return out
def ylink(y): return f'<a href="/bluestem-classic/history/{y}/">{y}</a>'
def ranges(ys):
    ys = sorted(ys); out = []; i = 0
    while i < len(ys):
        j = i
        while j + 1 < len(ys) and ys[j + 1] == ys[j] + 1: j += 1
        out.append(ylink(ys[i]) if i == j else f"{ylink(ys[i])}–{ylink(ys[j])}"); i = j + 1
    return ", ".join(out)
def tm(t): return f'<span class="tm">{logo(t, 22)}{e(t)}</span>'

ACSS = """<style>
.at{max-width:1000px;margin:16px auto;padding:0 16px}
.at .hx-h1{margin-bottom:12px}
.ch td.n,.ch th.n{text-align:right;width:56px;font-variant-numeric:tabular-nums}
.ch td.yl{color:var(--muted);line-height:1.5}.ch td.yl a{color:var(--ink);text-decoration:none}.ch td.yl a:hover{text-decoration:underline}
.ch td.rk{color:var(--muted);width:24px}
.ch th.so{cursor:pointer;user-select:none;white-space:nowrap}.ch th.so:hover,.ch th.so.on{color:var(--ink)}.ch th.so.on::after{content:'';display:inline-block;margin-left:4px;border:4px solid transparent;border-top:5px solid currentColor;vertical-align:-1px}.ch th.so.on[data-d=asc]::after{border-top:0;border-bottom:5px solid currentColor;vertical-align:2px}
.ch tbody tr{cursor:default}.ch tbody tr:hover td{background:none}
@media(max-width:720px){.at{padding:0 8px}.ch td.yl{font-size:12px}.ch td.n,.ch th.n{width:40px}}
</style>"""
SORTJS = "<script>(function(){var t=document.querySelector('.ch');if(!t)return;var hs=t.querySelectorAll('th.so'),b=t.tBodies[0];\nhs.forEach(function(h){h.addEventListener('click',function(){var c=+h.dataset.c,d=h.classList.contains('on')&&h.dataset.d!=='asc'?'asc':'desc';\nhs.forEach(function(x){x.classList.remove('on');delete x.dataset.d});h.classList.add('on');h.dataset.d=d;\nvar r=[].slice.call(b.rows);r.sort(function(a,z){var va=+a.cells[c].dataset.v,vz=+z.cells[c].dataset.v;if(va!==vz)return d==='desc'?vz-va:va-vz;\nvar w=z.cells[2].dataset.v-a.cells[2].dataset.v;return w||a.dataset.n.localeCompare(z.dataset.n)});\nvar v=r.map(function(x){return x.cells[c].dataset.v});r.forEach(function(x,i){var k=v.indexOf(v[i]),t=v.lastIndexOf(v[i])>k;x.cells[0].textContent=(t?'T':'')+(k+1);b.appendChild(x)})})})})()</script>\n"
def at_page(slug, title, head, rows):
    body = (f'<div class="at"><h1 class="hx-h1">{e(title)}</h1><div class="card"><table class="ch"><thead><tr>{head}</tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div></div>\n')
    if 'class="n so' in head: body += SORTJS
    p = page(title, f"all-time/{slug}/", body, ACSS)
    p = p.replace('<li class="has-drop"><button class="on"', '<li class="has-drop"><button', 1)
    p = p.replace('<li class="has-drop" id="m-at"><button', '<li class="has-drop" id="m-at"><button class="on"', 1)
    d = os.path.join(HERE, "all-time", slug); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w").write(p)

order = sorted(TITLES, key=lambda t: (-len(TITLES[t]), -max(TITLES[t]), t))
at_page("champions", "All-Time Champions", '<th></th><th>Team</th><th class="n">Titles</th><th>Years</th>',
        [f'<tr><td class="rk">{i}</td><td>{tm(t)}</td><td class="n"><b>{len(TITLES[t])}</b></td><td class="yl">{", ".join(ylink(y) for y in sorted(TITLES[t], reverse=True))}</td></tr>'
         for i, t in zip(tied([len(TITLES[t]) for t in order]), order)])
order = sorted(APPS, key=lambda t: (-len(APPS[t]), t))
at_page("appearances", "All-Time Appearances", '<th></th><th>Team</th><th class="n">Apps</th><th>Years</th>',
        [f'<tr><td class="rk">{i}</td><td>{tm(t)}</td><td class="n"><b>{len(APPS[t])}</b></td><td class="yl">{ranges(APPS[t])}</td></tr>'
         for i, t in zip(tied([len(APPS[t]) for t in order]), order)])
def pct(w, l): return "—" if not w + l else ("1.000" if w and not l else f"{w / (w + l):.3f}"[1:])
order = sorted(APPS, key=lambda t: (-WL[t][0], -(WL[t][0] / max(1, sum(WL[t]))), t))
at_page("win-loss", "All-Time Win-Loss", '<th></th><th>Team</th><th class="n so on" data-c="2">W</th><th class="n so" data-c="3">L</th><th class="n so" data-c="4">PCT</th><th class="n hide">Apps</th><th class="n hide">Titles</th>',
        [f'<tr data-n="{e(t)}"><td class="rk">{i}</td><td>{tm(t)}</td><td class="n" data-v="{WL[t][0]}"><b>{WL[t][0]}</b></td><td class="n" data-v="{WL[t][1]}">{WL[t][1]}</td><td class="n" data-v="{WL[t][0] / max(1, sum(WL[t])):.6f}">{pct(*WL[t])}</td>'
         f'<td class="n hide">{len(APPS[t])}</td><td class="n hide">{len(TITLES.get(t, []))}</td></tr>' for i, t in zip(tied([WL[t][0] for t in order]), order)])
OTG = []; OTWL = defaultdict(lambda: [0, 0])
PL = {1: "Championship", 3: "3rd Place", 5: "5th Place", 7: "7th Place"}
for Y in years:
    for lab, g in [(r["name"], g) for r in Y["rounds"] for g in r["games"]] + [(PL.get(g["place"], f'{g["place"]}th Place'), g) for g in Y["medal"]]:
        if g.get("ot"):
            OTG.append((Y["year"], lab, g)); OTWL[g["w"]][0] += 1; OTWL[g["l"]][1] += 1
games_rows = [f'<tr><td class="y">{ylink(y)}</td><td class="hide">{e(lab)}</td><td>{tm(g["w"])}</td><td class="sc">{g["ws"]}-{g["ls"]} <span class="ot">{g["ot"]}</span></td><td>{tm(g["l"])}</td></tr>'
              for y, lab, g in sorted(OTG, key=lambda x: -x[0])]
ot_order = sorted(OTWL, key=lambda t: (-OTWL[t][0], OTWL[t][1], t))
rec_rows = [f'<tr><td class="rk">{i}</td><td>{tm(t)}</td><td class="n"><b>{OTWL[t][0]}</b></td><td class="n">{OTWL[t][1]}</td><td class="n">{pct(*OTWL[t])}</td></tr>' for i, t in zip(tied([tuple(OTWL[t]) for t in ot_order]), ot_order)]
body = ('<div class="at"><h1 class="hx-h1">Overtime</h1>'
        '<div class="card"><div class="hd">Overtime Games</div><table class="ch"><thead><tr><th>Year</th><th class="hide">Round</th><th>Winner</th><th>Score</th><th>Loser</th></tr></thead>'
        f'<tbody>{"".join(games_rows)}</tbody></table></div>'
        '<div class="card" style="margin-top:14px"><div class="hd">Records in Overtime Games</div><table class="ch"><thead><tr><th></th><th>Team</th><th class="n">W</th><th class="n">L</th><th class="n">PCT</th></tr></thead>'
        f'<tbody>{"".join(rec_rows)}</tbody></table></div></div>\n')
p_ = page("Overtime", "all-time/overtime/", body, ACSS + "<style>.ch td.sc .ot{color:var(--muted);font-size:11px;font-weight:600}.at .card .hd{margin:0 12px}</style>")
p_ = p_.replace('<li class="has-drop"><button class="on"', '<li class="has-drop"><button', 1).replace('<li class="has-drop" id="m-at"><button', '<li class="has-drop" id="m-at"><button class="on"', 1)
os.makedirs(os.path.join(HERE, "all-time", "overtime"), exist_ok=True); open(os.path.join(HERE, "all-time", "overtime", "index.html"), "w").write(p_)
# Win streaks: every team's tournament games in order (rounds as listed, then medal games), across years; a loss ends a streak,
# cancelled games and years a team sat out do not.
SEQ = defaultdict(list)   # team -> [(year, won)]
for Y in years:
    for g in [g for r in Y["rounds"] for g in r["games"]] + Y["medal"]:
        if g.get("cancelled") or g["ws"] == g["ls"]: continue
        SEQ[g["w"]].append((Y["year"], 1)); SEQ[g["l"]].append((Y["year"], 0))
STREAKS = []; CUR = {}   # (wins, team, first year, last year, active)
for t, gs in SEQ.items():
    run = []
    for y, w in gs + [(None, 0)]:
        if w: run.append(y); continue
        if run: STREAKS.append((len(run), t, run[0], run[-1], y is None))
        run = []
    if gs[-1][1]:
        n = 0
        for y, w in reversed(gs):
            if not w: break
            n += 1; y0 = y
        CUR[t] = (n, y0, gs[-1][0])
STREAKS.sort(key=lambda s: (-s[0], -s[3], s[1]))
cut = STREAKS[9][0] if len(STREAKS) >= 10 else 0
WTOP = [s for s in STREAKS if s[0] >= cut]          # top 10, plus any tied with 10th
def span(a, b): return ylink(a) if a == b else f"{ylink(a)}–{ylink(b)}"
top_rows = [f'<tr><td class="rk">{i}</td><td>{tm(t)}</td><td class="n"><b>{n}</b></td><td class="yl">{span(a, b)}</td></tr>' for i, (n, t, a, b, act) in zip(tied([w[0] for w in WTOP]), WTOP)]
def cur_streak(t):   # the 2027 field's streak going in: (+wins or -losses, first year, last year)
    gs = SEQ.get(t, [])
    if not gs: return (0, None, None)
    k = gs[-1][1]; n = 0
    for y, w in reversed(gs):
        if w != k: break
        n += 1; y0 = y
    return (n if k else -n, y0, gs[-1][0])
CURF = {name: cur_streak(name) for name, *_ in FIELD}
assert all(CURF[t][0] for t in CURF), [t for t in CURF if not CURF[t][0]]
cur_order = sorted(CURF, key=lambda t: (-CURF[t][0], t))
cur_rows = [f'<tr><td class="rk">{i}</td><td>{tm(t)}</td><td class="n"><b>{"W" if CURF[t][0] > 0 else "L"}{abs(CURF[t][0])}</b></td><td class="yl">{span(CURF[t][1], CURF[t][2])}</td></tr>' for i, t in zip(tied([CURF[t][0] for t in cur_order]), cur_order)]
body = ('<div class="at"><h1 class="hx-h1">Win Streaks</h1>'
        '<div class="card"><div class="hd">Longest Win Streaks</div><table class="ch"><thead><tr><th></th><th>Team</th><th class="n">W</th><th>Years</th></tr></thead>'
        f'<tbody>{"".join(top_rows)}</tbody></table></div>'
        '<div class="card" style="margin-top:14px"><div class="hd">Current Streaks</div><table class="ch"><thead><tr><th></th><th>Team</th><th class="n">STRK</th><th>Years</th></tr></thead>'
        f'<tbody>{"".join(cur_rows)}</tbody></table></div></div>\n')
p_ = page("Win Streaks", "all-time/win-streaks/", body, ACSS + "<style>.at .card .hd{margin:0 12px}</style>")
p_ = p_.replace('<li class="has-drop"><button class="on"', '<li class="has-drop"><button', 1).replace('<li class="has-drop" id="m-at"><button', '<li class="has-drop" id="m-at"><button class="on"', 1)
os.makedirs(os.path.join(HERE, "all-time", "win-streaks"), exist_ok=True); open(os.path.join(HERE, "all-time", "win-streaks", "index.html"), "w").write(p_)

# Team Records: game totals from every result; halves and quarters from box scores that print them.
PLN = {1: "Championship", 3: "3rd Place", 5: "5th Place", 7: "7th Place"}
GAMES = []   # (year, round label, game)
for Y in years:
    for r in Y["rounds"]:
        for g in r["games"]:
            if not g.get("cancelled"): GAMES.append((Y["year"], r["name"], g))
    for g in Y["medal"]:
        if not g.get("cancelled"): GAMES.append((Y["year"], PLN.get(g["place"], f'{g["place"]}th Place'), g))
def glink(y, g): return f'<a href="{g["box"]}">{y}</a>' if g.get("box") else ylink(y)
TEAMG = [(g["ws"], g["w"], g["l"], y, rd, g) for y, rd, g in GAMES] + [(g["ls"], g["l"], g["w"], y, rd, g) for y, rd, g in GAMES]
QS, HS = [], []
for B, g, Y in BOXES:
    T = B["teams"]
    for i, t in enumerate(T):
        q = t.get("quarters") or []; opp = T[1 - i]["name"]
        for k in range(min(4, len(q))):
            if q[k] is not None: QS.append((q[k], t["name"], opp, B["year"], ["1st", "2nd", "3rd", "4th"][k] + " Qtr", g))
        for k, nm in ((0, "1st Half"), (2, "2nd Half")):
            if len(q) > k + 1 and q[k] is not None and q[k + 1] is not None: HS.append((q[k] + q[k + 1], t["name"], opp, B["year"], nm, g))
def topn(rows, high, n=10):
    rows = sorted(rows, key=lambda r: ((-r[0] if high else r[0]), r[3], r[1]))
    if len(rows) > n: rows = [r for r in rows if (r[0] >= rows[n - 1][0] if high else r[0] <= rows[n - 1][0])]
    return rows
def rec_card(title, rows, what):
    trs = "".join(f'<tr><td class="rk">{i}</td><td>{tm(t)}</td><td class="n"><b>{v}</b></td><td>{tm(o)}</td><td class="yl">{glink(y, g)}</td><td class="yl">{e(w)}</td></tr>'
                  for i, (v, t, o, y, w, g) in zip(tied([r[0] for r in rows]), rows))
    return (f'<div class="card"><div class="hd">{e(title)}</div><table class="ch"><thead><tr><th></th><th>Team</th><th class="n">PTS</th><th>Opponent</th><th>Year</th><th>{what}</th></tr></thead>'
            f'<tbody>{trs}</tbody></table></div>')
COMB = [(g["ws"] + g["ls"], g["w"], g["l"], y, rd, g) for y, rd, g in GAMES]
MARG = [(g["ws"] - g["ls"], g["w"], g["l"], y, rd, g) for y, rd, g in GAMES]
def comb_card(title, rows, col):
    trs = "".join(f'<tr><td class="rk">{i}</td><td>{tm(t)}</td><td class="n"><b>{v}</b></td><td class="n sc">{g["ws"]}-{g["ls"]}</td><td>{tm(o)}</td><td class="yl">{glink(y, g)}</td><td class="yl">{e(w)}</td></tr>'
                  for i, (v, t, o, y, w, g) in zip(tied([r[0] for r in rows]), rows))
    return (f'<div class="card"><div class="hd">{e(title)}</div><table class="ch"><thead><tr><th></th><th>Winner</th><th class="n">{col}</th><th class="n">Score</th><th>Loser</th><th>Year</th><th>Round</th></tr></thead>'
            f'<tbody>{trs}</tbody></table></div>')
sec = lambda t: f'<h2 class="tr-h">{e(t)}</h2>'
TT = {}   # (year, team) -> [pts, games, finish]
for y, rd, g in GAMES:
    for t, p in ((g["w"], g["ws"]), (g["l"], g["ls"])):
        r = TT.setdefault((y, t), [0, 0, None]); r[0] += p; r[1] += 1
    if rd in PLN.values() or rd.endswith("th Place"):
        pl = next(k for k, v in PLN.items() if v == rd) if rd in PLN.values() else int(rd.split("th")[0])
        TT[(y, g["w"])][2] = pl; TT[(y, g["l"])][2] = pl + 1
TTR = [(round(v[0] / v[1], 1), t, y, v[0], v[1], v[2]) for (y, t), v in TT.items() if v[1] >= 2]
def ordn(n): return {1: "1st", 2: "2nd", 3: "3rd"}.get(n, f"{n}th") if n else ""
def tt_card(title, high):
    rows = sorted(TTR, key=lambda r: ((-r[0] if high else r[0]), r[2], r[1]))
    rows = [r for r in rows if (r[0] >= rows[9][0] if high else r[0] <= rows[9][0])]
    trs = "".join(f'<tr><td class="rk">{i}</td><td>{tm(t)}</td><td class="n"><b>{v:.1f}</b></td><td class="n sc">{p}</td><td class="n sc">{n}</td><td class="yl">{ylink(y)}</td><td class="yl">{ordn(f)}</td></tr>'
                  for i, (v, t, y, p, n, f) in zip(tied([r[0] for r in rows]), rows))
    return (f'<div class="card"><div class="hd">{e(title)}</div><table class="ch"><thead><tr><th></th><th>Team</th><th class="n">PPG</th><th class="n">PTS</th><th class="n">GP</th><th>Year</th><th>Finish</th></tr></thead>'
            f'<tbody>{trs}</tbody></table></div>')
body = ('<div class="at"><h1 class="hx-h1">Team Records</h1>'
        + sec("Game") + rec_card("Most Points", topn(TEAMG, True), "Round") + rec_card("Fewest Points", topn(TEAMG, False), "Round")
        + rec_card("Fewest Points in a Win", topn([(g["ws"], g["w"], g["l"], y, rd, g) for y, rd, g in GAMES if g["ws"] > g["ls"]], False), "Round")
        + comb_card("Most Points, Both Teams", topn(COMB, True), "PTS") + comb_card("Fewest Points, Both Teams", topn(COMB, False), "PTS")
        + comb_card("Largest Margin", topn(MARG, True), "MARGIN")
        + sec("Tournament") + tt_card("Highest Scoring Teams", True) + tt_card("Lowest Scoring Teams", False)
        + sec("Half") + rec_card("Most Points", topn(HS, True), "Half") + rec_card("Fewest Points", topn(HS, False), "Half")
        + sec("Quarter") + rec_card("Most Points", topn(QS, True), "Quarter") + rec_card("Fewest Points", topn(QS, False), "Quarter")
        + '</div>\n')
TRCSS = "<style>.at .card .hd{margin:0 12px}.at .card+.card{margin-top:14px}.tr-h{font-size:18px;font-weight:800;margin:26px 2px 10px}.tr-h:first-of-type{margin-top:6px}.ch td.sc{color:var(--muted);width:64px}@media(max-width:720px){.ch td.yl:last-child,.ch th:last-child{display:none}.ch td.sc,.ch th.n+th.n{display:none}}</style>"
p_ = page("Team Records", "all-time/team-records/", body, ACSS + TRCSS)
p_ = p_.replace('<li class="has-drop"><button class="on"', '<li class="has-drop"><button', 1).replace('<li class="has-drop" id="m-at"><button', '<li class="has-drop" id="m-at"><button class="on"', 1)
os.makedirs(os.path.join(HERE, "all-time", "team-records"), exist_ok=True); open(os.path.join(HERE, "all-time", "team-records", "index.html"), "w").write(p_)
print("team records:", len(TEAMG), "team games,", len(HS), "halves,", len(QS), "quarters; top", topn(TEAMG, True)[0][:4], "low", topn(TEAMG, False)[0][:4], "qtr", topn(QS, True)[0][:5], topn(QS, False)[0][:5])
print("win streaks top:", [(n, t, a, b) for n, t, a, b, _ in WTOP]); print("current:", [(t, CURF[t]) for t in cur_order])
print("overtime games:", len(OTG), [(y, g["w"], g["ws"], g["l"], g["ls"], g["ot"]) for y, _, g in OTG])
print("all-time:", len(TITLES), "champions,", len(APPS), "teams,", sum(w for w, l in WL.values()), "games counted")
