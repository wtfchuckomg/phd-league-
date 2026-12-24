# Score strip: rebuilt from the latest year's results on every build; each game links to its box score (Chuck, 2026-12-23).
import json as _j, re as _re, os as _os, glob as _g
_src = open(_os.path.join(HERE, "index.html")).read()
AB = {m.group(1): m.group(2) for m in _re.finditer(r'logos/([a-z0-9-]+)\.png" alt="" width="20" height="20"><span class="pb-ab">([^<]+)</span>', _src)}
AB.update({"maize-south": "MZS", "topeka-hayden": "HAY", "mill-valley": "MV", "wichita-east": "EAST", "gardner-edgerton": "GE", "maize": "MAIZ", "bishop-carroll": "BC", "wichita-heights": "HTS", "olathe-northwest": "ONW", "clay-center": "CC", "garden-city": "GC", "parsons": "PAR", "maranatha-christian": "MCA"})
_Y = max(_j.load(open(_os.path.join(HERE, "data", "results.json")))["years"], key=lambda y: y["year"]); _yr = _Y["year"]
_LG = _j.load(open(_os.path.join(HERE, "data", "logos.json")))
def _slug(n): return _re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")
_have = set()
for _f in _g.glob(_os.path.join(HERE, "data", "box", f"{_yr}-*.json")):
    _B = _j.load(open(_f)); _have.add((_B["game"], frozenset(t["name"] for t in _B["teams"])))
_MED = {1: ("Title", "Championship", "championship"), 3: ("3rd", "3rd Place", "3rd-place"), 5: ("5th", "5th Place", "5th-place"), 7: ("7th", "7th Place", "7th-place")}
def _row(t, pts, cls):
    s = _LG.get(t, _slug(t)); ab = AB.get(s, t[:4].upper())
    return f'<div class="pb-row{cls}"><img src="/lady-cat-classic/logos/{s}.png" alt="" width="20" height="20"><span class="pb-ab">{ab}</span><span class="pb-pts">{pts}</span><i class="pb-win"></i></div>'
def _cell(g, label, box):
    if g.get("cancelled"):
        return f'<div class="pb-game"><div class="pb-st"><b>Cancelled</b><span>{label}</span></div>{_row(g["a"], "", "")}{_row(g["b"], "", "")}</div>'
    st = "Final" + (f"/{g['ot']}" if g.get("ot") else "")
    inner = f'<div class="pb-st"><b>{st}</b>{f"<span>{label}</span>" if label else ""}</div>{_row(g["w"], g["ws"], " won")}{_row(g["l"], g["ls"], " lose")}'
    return f'<a class="pb-game" href="{box}">{inner}</a>' if box else f'<div class="pb-game">{inner}</div>'
_parts = ['<div class="pb-div">Medal Round</div>']
for g in sorted(_Y["medal"], key=lambda g: g["place"]):
    lab, gname, sl = _MED[g["place"]]
    box = f"/lady-cat-classic/history/{_yr}/{sl}/" if not g.get("cancelled") and (gname, frozenset((g["w"], g["l"]))) in _have else ""
    _parts.append(_cell(g, lab, box))
_RO = {"Semifinals": 0, "Consolation": 1}
for r in sorted(reversed(_Y["rounds"]), key=lambda r: _RO.get(r["name"], 2)):
    _parts.append(f'<div class="pb-div">{r["name"]}</div>')
    for g in r["games"]:
        box = (f"/lady-cat-classic/history/{_yr}/{_slug(r['name'])}-{_slug(g['w'])}-{_slug(g['l'])}/"
               if (r["name"], frozenset((g["w"], g["l"]))) in _have else "")
        _parts.append(_cell(g, "", box))
_new = "".join(_parts)
_A = '<div class="pb-list" id="pblist">'; _Z = '</div><button type="button" class="pb-arrow l"'
_i = _src.index(_A) + len(_A); _k = _src.index(_Z, _i)
if _src[_i:_k] != _new:
    open(_os.path.join(HERE, "index.html"), "w").write(_src[:_i] + _new + _src[_k:])
