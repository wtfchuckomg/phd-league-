# Home page body in the CBS look: lead photo + headlines, 2027 field, career points,
# most titles, archive clippings. Runs last in build.py; writes between <!--home--> and <!--/home-->.
import json as _j, re as _r, os as _o, glob as _g, html as _h, collections as _c
_p = _o.path.join(HERE, "index.html"); _s = open(_p).read()
_R = _j.load(open(_o.path.join(HERE, "data", "results.json")))["years"]
_LG = _j.load(open(_o.path.join(HERE, "data", "logos.json")))
def _lg(n): return f"/lady-cat-classic/logos/{_LG.get(n, '')}.png" if _LG.get(n) else ""
_ti = _c.Counter(g["w"] for Y in _R for g in Y["medal"] if g.get("place") == 1 and "w" in g)
_last = next((g for g in _R[-1]["medal"] if g.get("place") == 1), None) if _R else None
_HL = [
 ("https://www.butlercountytimesgazette.com/2026/01/31/sports/championship-day-at-the-33rd-annual-lady-cat-classic/", "Maize South wins fourth straight"),
 ("https://www.butlercountytimesgazette.com/2025/02/01/sports/championship-day-at-the-32nd-annual-lady-cat-classic/", "Maize South notches another Lady Cat title"),
 ("https://www.butlercountytimesgazette.com/2024/01/27/sports/championship-day-scores-and-results-in-31st-annual-lady-cat-classic/", "Maize South goes back-to-back"),
 ("https://www.butlercountytimesgazette.com/2023/01/28/sports/championship-day-at-the-lady-cat-classic-results-and-recaps/", "Fourth in 5 years for Maize South"),
]
_QL = [("/lady-cat-classic/2027-bracket/", "2027 Field"), ("/lady-cat-classic/scoring/all-time/", "All-Time Scoring"),
       ("/lady-cat-classic/scoring/25-points/", "25-Point Games"), ("/lady-cat-classic/all-time/team-records/", "Team Records"),
       ("/lady-cat-classic/all-time/champions/", "Champions"), ("/lady-cat-classic/all-time/appearances/", "Appearances"),
       ("/lady-cat-classic/all-time/win-loss/", "Win-Loss"), ("/lady-cat-classic/all-time/overtime/", "Overtime"),
       ("/lady-cat-classic/all-time/win-streaks/", "Win Streaks")]
def _ord(t):
    w, l = t[2], t[3]
    return (-(w / (w + l) if w + l else 0), -w, t[0])
_chips = "".join(f'<a href="{u}">{t}</a>' for u, t in _QL)
_hl = "".join(f'<a href="{u}" target="_blank" rel="noopener">{t}</a>' for u, t in _HL)
_field = "".join(f'<a class="hm-tm" href="/lady-cat-classic/2027-bracket/"><span class="b"><img src="/lady-cat-classic/logos/{sl}.png" alt="" width="64" height="64"></span><b>{_h.escape(n)}</b><i>{w}-{l}</i></a>'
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
for _y in sorted({int(_o.path.basename(x)[:4]) for x in _g.glob(_o.path.join(HERE, 'clips', '*.jpg'))})[:6]:
    _f = sorted(_g.glob(_o.path.join(HERE, "clips", f"{_y}-*.jpg")))
    if _f: _clips.append(f'<a class="hm-arc" href="/lady-cat-classic/history/{_y}/"><img src="/lady-cat-classic/clips/{_o.path.basename(_f[0])}" alt="{_y} newspaper clipping" loading="lazy"><b>{_y}</b></a>')
_rcl = []
for _Y in sorted(_R, key=lambda y: -y["year"])[:8]:
    _g1 = next((g for g in _Y["medal"] if g.get("place") == 1), None)
    _w = _g1["w"] if _g1 else {2006: "Rose Hill"}.get(_Y["year"])
    if _w: _rcl.append(f'<a href="/lady-cat-classic/history/{_Y["year"]}/">{_Y["year"]} · {_h.escape(_w)}</a>')
_rc = f'<aside class="hm-side"><h2>Recent Champions</h2><div class="hm-hl">{"".join(_rcl)}</div></aside>'
_LEAD_IMG = "2026-maize-south.jpg"   # Maize South with the 33rd annual Lady Cat Classic trophy (Chuck)
_lead = (f'<a class="hm-lead" href="/lady-cat-classic/history/{_R[-1]["year"]}/">' + (f'<img src="/lady-cat-classic/img/{_LEAD_IMG}" alt="" width="1600" height="900">' if _LEAD_IMG else '<div class="hm-ph"></div>')
         + f'<p class="k">{_R[-1]["year"]} Champions</p><h1>{_h.escape(_last["w"])}</h1></a>') if _last else '<div class="hm-lead"><div class="hm-ph"></div><h1>Lady Cat Classic</h1></div>'
_body = f'''<!--home-->
<nav class="hm-chips" aria-label="Quick links">{_chips}</nav>
<div class="hm-top">
{_lead}
{f'<aside class="hm-side"><h2>Top Headlines</h2><div class="hm-hl">{_hl}</div></aside>' if _hl else _rc}
</div>
<section class="hm-sec"><div class="hm-hd"><h2>The 2027 field</h2><a href="/lady-cat-classic/2027-bracket/">Standings</a></div><div class="hm-row">{_field}</div></section>
<section class="hm-sec hm-two">
<div><div class="hm-hd"><h2>Career points</h2><a href="/lady-cat-classic/scoring/all-time/">Full list</a></div><table class="hm-t"><thead><tr><th>#</th><th>Player</th><th>School</th><th class="r">PTS</th></tr></thead><tbody>{_cp}</tbody></table></div>
<div><div class="hm-hd"><h2>Most titles</h2><a href="/lady-cat-classic/all-time/champions/">Champions</a></div><table class="hm-t"><thead><tr><th>School</th><th class="r">Titles</th></tr></thead><tbody>{_tt}</tbody></table></div>
</section>
<section class="hm-sec"><div class="hm-hd"><h2>Found in the archives</h2><a href="/lady-cat-classic/history/">All years</a></div><div class="hm-row">{"".join(_clips)}</div></section>
<!--/home-->'''
_body = _r.sub(r'<section class="hm-sec"><div class="hm-hd">(?:(?!</section>).)*?<div class="hm-row"></div></section>\n?', "", _body, flags=_r.S)
if not _cp: _body = _r.sub(r'<div><div class="hm-hd"><h2>Career points</h2>.*?</table></div>\n', "", _body, flags=_r.S)
if not _cp and not _tt: _body = _r.sub(r'<section class="hm-sec hm-two">.*?</section>\n?', "", _body, flags=_r.S)
_a = _s.index("<!--home-->"); _z = _s.find("<!--/home-->", _a)
_z = _z + len("<!--/home-->") if _z >= 0 else _a + len("<!--home-->")
_n = _s[:_a] + _body + _s[_z:]
if _n != _s: open(_p, "w").write(_n)
