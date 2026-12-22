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
.ch tbody tr{cursor:default}.ch tbody tr:hover td{background:none}
@media(max-width:720px){.at{padding:0 8px}.ch td.yl{font-size:12px}.ch td.n,.ch th.n{width:40px}}
</style>"""
def at_page(slug, title, head, rows):
    body = (f'<div class="at"><h1 class="hx-h1">{e(title)}</h1><div class="card"><table class="ch"><thead><tr>{head}</tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div></div>\n')
    p = page(title, f"all-time/{slug}/", body, ACSS)
    p = p.replace('<li class="has-drop"><button class="on"', '<li class="has-drop"><button', 1)
    p = p.replace('<li class="has-drop" id="m-at"><button', '<li class="has-drop" id="m-at"><button class="on"', 1)
    d = os.path.join(HERE, "all-time", slug); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w").write(p)

order = sorted(TITLES, key=lambda t: (-len(TITLES[t]), -max(TITLES[t]), t))
at_page("champions", "All-Time Champions", '<th></th><th>Team</th><th class="n">Titles</th><th>Years</th>',
        [f'<tr><td class="rk">{i}</td><td>{tm(t)}</td><td class="n"><b>{len(TITLES[t])}</b></td><td class="yl">{", ".join(ylink(y) for y in sorted(TITLES[t], reverse=True))}</td></tr>'
         for i, t in enumerate(order, 1)])
order = sorted(APPS, key=lambda t: (-len(APPS[t]), t))
at_page("appearances", "All-Time Appearances", '<th></th><th>Team</th><th class="n">Apps</th><th>Years</th>',
        [f'<tr><td class="rk">{i}</td><td>{tm(t)}</td><td class="n"><b>{len(APPS[t])}</b></td><td class="yl">{ranges(APPS[t])}</td></tr>'
         for i, t in enumerate(order, 1)])
def pct(w, l): return "—" if not w + l else ("1.000" if w and not l else f"{w / (w + l):.3f}"[1:])
order = sorted(APPS, key=lambda t: (-WL[t][0], -(WL[t][0] / max(1, sum(WL[t]))), t))
at_page("win-loss", "All-Time Win-Loss", '<th></th><th>Team</th><th class="n">W</th><th class="n">L</th><th class="n">PCT</th><th class="n hide">Apps</th><th class="n hide">Titles</th>',
        [f'<tr><td class="rk">{i}</td><td>{tm(t)}</td><td class="n"><b>{WL[t][0]}</b></td><td class="n">{WL[t][1]}</td><td class="n">{pct(*WL[t])}</td>'
         f'<td class="n hide">{len(APPS[t])}</td><td class="n hide">{len(TITLES.get(t, []))}</td></tr>' for i, t in enumerate(order, 1)])
print("all-time:", len(TITLES), "champions,", len(APPS), "teams,", sum(w for w, l in WL.values()), "games counted")
