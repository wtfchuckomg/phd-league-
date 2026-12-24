# Home page body in the CBS look: lead photo + headlines, 2027 field, career points,
# most titles, archive clippings. Runs last in build.py; writes between <!--home--> and <!--/home-->.
import json as _j, re as _r, os as _o, glob as _g, html as _h, collections as _c
_p = _o.path.join(HERE, "index.html"); _s = open(_p).read()
_R = _j.load(open(_o.path.join(HERE, "data", "results.json")))["years"]
_LG = _j.load(open(_o.path.join(HERE, "data", "logos.json")))
def _lg(n): return f"/bluestem-classic/logos/{_LG.get(n, '')}.png" if _LG.get(n) else ""
_ti = _c.Counter(g["w"] for Y in _R for g in Y["medal"] if g.get("place") == 1 and "w" in g)
_last = [g for g in _R[-1]["medal"] if g.get("place") == 1][0]
_HL = [
 ("https://kshsaacovered.com/news/2026/2/20/mens-basketball-healing-kapaun-answers-collegiates-challenge-to-stay-unbeaten-south-central-kansas-boys-basketball-standouts.aspx", "Kapaun beats Collegiate, wins 2026 crown"),
 ("https://www.butlercountytimesgazette.com/2025/01/25/sports/2025-bluestem-classic-championship-day-as-kapaun-wins/", "Kapaun wins 2025 title"),
 ("https://www.butlercountytimesgazette.com/2024/01/20/sports/championship-day-scores-and-results-in-56th-annual-bluestem-classic/", "Kapaun wins third straight Bluestem Classic"),
 ("https://www.butlercountytimesgazette.com/2023/01/21/sports/championship-day-recap-of-the-boys-basketball-tournament-bluestem-classic/", "Kapaun goes back-to-back"),
 ("https://www.butlercountytimesgazette.com/2022/01/22/sports/kapaun-mt-carmel-wins-bluestem-classic-el-dorado-takes-fifth-place-in-lopsided-win-over-goddard/", "Kapaun wins, El Dorado places 5th"),
]
_QL = [("/bluestem-classic/2027-bracket/", "2027 Field"), ("/bluestem-classic/scoring/all-time/", "All-Time Scoring"),
       ("/bluestem-classic/scoring/25-points/", "25-Point Games"), ("/bluestem-classic/all-time/team-records/", "Team Records"),
       ("/bluestem-classic/all-time/champions/", "Champions"), ("/bluestem-classic/all-time/appearances/", "Appearances"),
       ("/bluestem-classic/all-time/win-loss/", "Win-Loss"), ("/bluestem-classic/all-time/overtime/", "Overtime"),
       ("/bluestem-classic/all-time/win-streaks/", "Win Streaks")]
def _ord(t):
    w, l = t[2], t[3]
    return (-(w / (w + l) if w + l else 0), -w, t[0])
_chips = "".join(f'<a href="{u}">{t}</a>' for u, t in _QL)
_hl = "".join(f'<a href="{u}" target="_blank" rel="noopener">{t}</a>' for u, t in _HL)
_field = "".join(f'<a class="hm-tm" href="/bluestem-classic/2027-bracket/"><span class="b"><img src="/bluestem-classic/logos/{sl}.png" alt="" width="64" height="64"></span><b>{_h.escape(n)}</b><i>{w}-{l}</i></a>'
                 for n, sl, w, l in sorted(FIELD, key=_ord))
# career points: top 5 rows of the built All-Time page
_at = open(_o.path.join(HERE, "scoring", "all-time", "index.html")).read()
_rows = []
for _tr in _r.findall(r'<tr data-n="[^"]+"[^>]*>(.*?)</tr>', _at):
    _c5 = [_r.sub("<[^>]+>", "", x) for x in _r.findall(r"<td[^>]*>(.*?)</td>", _tr)]
    if len(_c5) >= 5: _rows.append(_c5)
_rows = sorted(_rows, key=lambda c: -int(c[4]))[:5]
_cp = "".join(f'<tr><td class="m">{i}</td><td class="b">{_h.escape(c[1])}</td><td class="m">{_h.escape(c[2])}</td><td class="r b">{c[4]}</td></tr>' for i, c in enumerate(_rows, 1))
_tt = "".join(f'<tr><td class="b">{_h.escape(n)}</td><td class="r b">{k}</td></tr>' for n, k in _ti.most_common(6))
_clips = []
for _y in (1969, 1970, 1971, 1972, 1975, 1976):
    _f = sorted(_g.glob(_o.path.join(HERE, "clips", f"{_y}-*.jpg")))
    if _f: _clips.append(f'<a class="hm-arc" href="/bluestem-classic/history/{_y}/"><img src="/bluestem-classic/clips/{_o.path.basename(_f[0])}" alt="{_y} newspaper clipping" loading="lazy"><b>{_y}</b></a>')
_body = f'''<!--home-->
<nav class="hm-chips" aria-label="Quick links">{_chips}</nav>
<div class="hm-top">
<a class="hm-lead" href="/bluestem-classic/history/{_R[-1]["year"]}/"><img src="/bluestem-classic/img/2024-kapaun.jpg" alt="Kapaun Mt. Carmel with the Bluestem Classic first-place plaque" width="1600" height="900"><p class="k">{_R[-1]["year"]} Champions</p><h1>{_h.escape(_last["w"])}</h1></a>
<aside class="hm-side"><h2>Top Headlines</h2><div class="hm-hl">{_hl}</div></aside>
</div>
<section class="hm-sec"><div class="hm-hd"><h2>The 2027 field</h2><a href="/bluestem-classic/2027-bracket/">Standings</a></div><div class="hm-row">{_field}</div></section>
<section class="hm-sec hm-two">
<div><div class="hm-hd"><h2>Career points</h2><a href="/bluestem-classic/scoring/all-time/">Full list</a></div><table class="hm-t"><thead><tr><th>#</th><th>Player</th><th>School</th><th class="r">PTS</th></tr></thead><tbody>{_cp}</tbody></table></div>
<div><div class="hm-hd"><h2>Most titles</h2><a href="/bluestem-classic/all-time/champions/">Champions</a></div><table class="hm-t"><thead><tr><th>School</th><th class="r">Titles</th></tr></thead><tbody>{_tt}</tbody></table></div>
</section>
<section class="hm-sec"><div class="hm-hd"><h2>Found in the archives</h2><a href="/bluestem-classic/history/">All years</a></div><div class="hm-row">{"".join(_clips)}</div></section>
<!--/home-->'''
_a = _s.index("<!--home-->"); _z = _s.find("<!--/home-->", _a)
_z = _z + len("<!--/home-->") if _z >= 0 else _a + len("<!--home-->")
_n = _s[:_a] + _body + _s[_z:]
if _n != _s: open(_p, "w").write(_n)
