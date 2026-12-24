#!/usr/bin/env python3
"""Bracket view of one year's 8-team tournament, laid out like the tournament's own printed bracket:
quarterfinals in the middle, winners go right (semis -> 1st), losers go left (consolation -> 5th), 3rd and 7th at the bottom corners.
Usage: python3 bracket.py 2026 OUT.html   (preview; not part of build.py yet)"""
import os, sys, json, html
HERE = os.path.dirname(os.path.abspath(__file__))

# From the printed 2026 bracket (Chuck, 2026-12-22). Top team = home.
SHEET = {2017: {"qf": [("Wichita Trinity", "El Dorado", "Jan. 19"), ("Kapaun Mt. Carmel", "Campus", "Jan. 19"), ("Wichita Collegiate", "Great Bend", "Jan. 19"), ("Gardner Edgerton", "Circle", "Jan. 19")], "co": ["Jan. 20", "Jan. 20"], "sf": ["Jan. 20", "Jan. 20"], 7: "Jan. 21", 1: "Jan. 21", 3: "Jan. 21", 5: "Jan. 21"}, 2018: {"qf": [("Wichita Trinity", "Great Bend", "Jan. 18"), ("Circle", "El Dorado", "Jan. 18"), ("Kapaun Mt. Carmel", "Newton", "Jan. 18"), ("Campus", "Wichita Collegiate", "Jan. 18")], "co": ["Jan. 19", "Jan. 19"], "sf": ["Jan. 19", "Jan. 19"], 7: "Jan. 20", 1: "Jan. 20", 3: "Jan. 20", 5: "Jan. 20"}, 2016: {"qf": [("Kapaun Mt. Carmel", "Great Bend", "Jan. 21"), ("Campus", "Wichita Collegiate", "Jan. 21"), ("El Dorado", "Circle", "Jan. 21"), ("Wichita Trinity", "Newton", "Jan. 21")], "co": ["Jan. 22", "Jan. 22"], "sf": ["Jan. 22", "Jan. 22"], 7: "Jan. 23", 1: "Jan. 23", 3: "Jan. 23", 5: "Jan. 23"}, 2015: {"qf": [("Wichita Collegiate", "Campus", "Jan. 22"), ("Circle", "Great Bend", "Jan. 22"), ("Gardner Edgerton", "Kapaun Mt. Carmel", "Jan. 22"), ("Wichita Trinity", "El Dorado", "Jan. 22")], "co": ["Jan. 23", "Jan. 23"], "sf": ["Jan. 23", "Jan. 23"], 7: "Jan. 24", 1: "Jan. 24", 3: "Jan. 24", 5: "Jan. 24"}, 2014: {"qf": [("Wichita Collegiate", "Newton", "Jan. 23"), ("El Dorado", "Campus", "Jan. 23"), ("Kapaun Mt. Carmel", "Wichita Trinity", "Jan. 23"), ("Circle", "Great Bend", "Jan. 23")], "co": ["Jan. 24", "Jan. 24"], "sf": ["Jan. 24", "Jan. 24"], 7: "Jan. 25", 1: "Jan. 25", 3: "Jan. 25", 5: "Jan. 25"}, 2013: {"qf": [("Kapaun Mt. Carmel", "Circle", "Jan. 17"), ("Wichita Collegiate", "Great Bend", "Jan. 17"), ("Gardner Edgerton", "Wichita Trinity", "Jan. 17"), ("El Dorado", "Campus", "Jan. 17")], "co": ["Jan. 18", "Jan. 18"], "sf": ["Jan. 18", "Jan. 18"], 7: "Jan. 19", 1: "Jan. 19", 3: "Jan. 19", 5: "Jan. 19"}, 2012: {"qf": [("Kapaun Mt. Carmel", "Great Bend", "Jan. 19"), ("Circle", "Wichita Trinity", "Jan. 19"), ("Wichita Collegiate", "Newton", "Jan. 19"), ("El Dorado", "Campus", "Jan. 19")], "co": ["Jan. 20", "Jan. 20"], "sf": ["Jan. 20", "Jan. 20"], 7: "Jan. 21", 1: "Jan. 21", 3: "Jan. 21", 5: "Jan. 21"}, 2011: {"qf": [("Kapaun Mt. Carmel", "Circle", "Jan. 20"), ("Wichita Trinity", "El Dorado", "Jan. 20"), ("Wichita Collegiate", "Campus", "Jan. 20"), ("Gardner Edgerton", "Great Bend", "Jan. 20")], "co": ["Jan. 21", "Jan. 21"], "sf": ["Jan. 21", "Jan. 21"], 7: "Jan. 22", 1: "Jan. 22", 3: "Jan. 22", 5: "Jan. 22"}, 2010: {"qf": [("Wichita Collegiate", "Newton", "Jan. 21"), ("Kapaun Mt. Carmel", "Circle", "Jan. 21"), ("Great Bend", "Campus", "Jan. 21"), ("El Dorado", "Wichita Trinity", "Jan. 21")], "co": ["Jan. 22", "Jan. 22"], "sf": ["Jan. 22", "Jan. 22"], 7: "Jan. 23", 1: "Jan. 23", 3: "Jan. 23", 5: "Jan. 23"}, 2009: {"qf": [("Wichita Collegiate", "Campus", "Jan. 22"), ("Wichita North", "Gardner Edgerton", "Jan. 22"), ("Wichita Trinity", "El Dorado", "Jan. 22"), ("Great Bend", "Kapaun Mt. Carmel", "Jan. 22")], "co": ["Jan. 23", "Jan. 23"], "sf": ["Jan. 23", "Jan. 23"], 7: "Jan. 24", 1: "Jan. 24", 3: "Jan. 24", 5: "Jan. 24"}, 2008: {"qf": [("Kapaun Mt. Carmel", "Chapman", "Jan. 17"), ("Wichita Collegiate", "Campus", "Jan. 17"), ("Wichita Trinity", "El Dorado", "Jan. 17"), ("Newton", "Great Bend", "Jan. 17")], "co": ["Jan. 18", "Jan. 18"], "sf": ["Jan. 18", "Jan. 18"], 7: "Jan. 19", 1: "Jan. 19", 3: "Jan. 19", 5: "Jan. 19"}, 2007: {"qf": [("Great Bend", "El Dorado", "Jan. 18"), ("Kapaun Mt. Carmel", "Ulysses", "Jan. 18"), ("Wichita Trinity", "Campus", "Jan. 18"), ("Chapman", "Circle", "Jan. 18")], "co": ["Jan. 19", "Jan. 19"], "sf": ["Jan. 19", "Jan. 19"], 7: "Jan. 20", 1: "Jan. 20", 3: "Jan. 20", 5: "Jan. 20"}, 2006: {"qf": [("Kapaun Mt. Carmel", "El Dorado", "Jan. 19"), ("Chapman", "Wellington", "Jan. 19"), ("Great Bend", "Wichita Trinity", "Jan. 19"), ("Circle", "Campus", "Jan. 19")], "co": ["Jan. 20", "Jan. 20"], "sf": ["Jan. 20", "Jan. 20"], 7: "Jan. 21", 1: "Jan. 21", 3: "Jan. 21", 5: "Jan. 21"}, 2005: {"qf": [("Circle", "El Dorado", "Jan. 20"), ("Kapaun Mt. Carmel", "Campus", "Jan. 20"), ("Great Bend", "Bluestem", "Jan. 20"), ("Chapman", "Wellington", "Jan. 20")], "co": ["Jan. 21", "Jan. 21"], "sf": ["Jan. 21", "Jan. 21"], 7: "Jan. 22", 1: "Jan. 22", 3: "Jan. 22", 5: "Jan. 22"}, 2004: {"qf": [("El Dorado", "Circle", "Jan. 22"), ("Campus", "Wellington", "Jan. 22"), ("Kapaun Mt. Carmel", "Chapman", "Jan. 22"), ("Great Bend", "Bluestem", "Jan. 22")], "co": ["Jan. 23", "Jan. 23"], "sf": ["Jan. 23", "Jan. 23"], 7: "Jan. 24", 1: "Jan. 24", 3: "Jan. 24", 5: "Jan. 24"}, 2003: {"qf": [("Great Bend", "Wellington", "Jan. 23"), ("Chapman", "Circle", "Jan. 23"), ("Campus", "Bluestem", "Jan. 23"), ("Kapaun Mt. Carmel", "El Dorado", "Jan. 23")], "co": ["Jan. 24", "Jan. 24"], "sf": ["Jan. 24", "Jan. 24"], 7: "Jan. 25", 1: "Jan. 25", 3: "Jan. 25", 5: "Jan. 25"}, 2002: {"qf": [("El Dorado", "Bluestem", "Jan. 17"), ("Circle", "Wellington", "Jan. 17"), ("Great Bend", "Winfield", "Jan. 17"), ("Chapman", "Kapaun Mt. Carmel", "Jan. 17")], "co": ["Jan. 18", "Jan. 18"], "sf": ["Jan. 18", "Jan. 18"], 7: "Jan. 19", 1: "Jan. 19", 3: "Jan. 19", 5: "Jan. 19"}, 2001: {"qf": [("Kapaun Mt. Carmel", "Great Bend", "Jan. 18"), ("Winfield", "Circle", "Jan. 18"), ("Chapman", "Wellington", "Jan. 18"), ("El Dorado", "Bluestem", "Jan. 18")], "co": ["Jan. 19", "Jan. 19"], "sf": ["Jan. 19", "Jan. 19"], 7: "Jan. 20", 1: "Jan. 20", 3: "Jan. 20", 5: "Jan. 20"}, 2000: {"qf": [("Kapaun Mt. Carmel", "Circle", "Jan. 20"), ("El Dorado", "Bluestem", "Jan. 20"), ("Great Bend", "Winfield", "Jan. 20"), ("Chapman", "Wellington", "Jan. 20")], "co": ["Jan. 21", "Jan. 21"], "sf": ["Jan. 21", "Jan. 21"], 7: "Jan. 22", 1: "Jan. 22", 3: "Jan. 22", 5: "Jan. 22"},   # newspapers.com
         1999: {"qf": [("Kapaun Mt. Carmel", "Circle", "Jan. 21"), ("Great Bend", "Winfield", "Jan. 21"), ("Wichita Collegiate", "Bluestem", "Jan. 21"), ("El Dorado", "Chapman", "Jan. 21")], "co": ["Jan. 22", "Jan. 22"], "sf": ["Jan. 22", "Jan. 22"], 7: "Jan. 23", 1: "Jan. 23", 3: "Jan. 23", 5: "Jan. 23"},   # newspapers.com
         1998: {"qf": [("Tulsa (OK) Memorial", "Kapaun JV", "Jan. 22"), ("El Dorado", "Chapman", "Jan. 22"), ("Kapaun Mt. Carmel", "Wichita Collegiate", "Jan. 22"), ("Circle", "Winfield", "Jan. 22")], "co": ["Jan. 23", "Jan. 23"], "sf": ["Jan. 23", "Jan. 23"], 7: "Jan. 24", 1: "Jan. 24", 3: "Jan. 24", 5: "Jan. 24"},   # newspapers.com
         1997: {"qf": [("Kapaun Mt. Carmel", "El Dorado", "Jan. 23"), ("Circle", "Chapman", "Jan. 23"), ("Wichita Collegiate", "Maize", "Jan. 23"), ("Winfield", "Wellington", "Jan. 23")], "co": ["Jan. 24", "Jan. 24"], "sf": ["Jan. 24", "Jan. 24"], 7: "Jan. 25", 1: "Jan. 25", 3: "Jan. 25", 5: "Jan. 25"},   # newspapers.com
         1996: {"qf": [("Wichita Collegiate", "El Dorado", "Jan. 18"), ("Chapman", "Winfield", "Jan. 18"), ("Circle", "Maize", "Jan. 18"), ("Kapaun Mt. Carmel", "Wellington", "Jan. 18")], "co": ["Jan. 19", "Jan. 19"], "sf": ["Jan. 19", "Jan. 19"], 7: "Jan. 20", 1: "Jan. 20", 3: "Jan. 20", 5: "Jan. 20"},   # newspapers.com
         1995: {"qf": [("Maize", "Chapman", "Jan. 19"), ("Winfield", "Blue Valley Northwest", "Jan. 19"), ("Kapaun Mt. Carmel", "El Dorado", "Jan. 19"), ("Wichita Collegiate", "Wellington", "Jan. 19")], "co": ["Jan. 20", "Jan. 20"], "sf": ["Jan. 20", "Jan. 20"], 7: "Jan. 21", 1: "Jan. 21", 3: "Jan. 21", 5: "Jan. 21"},   # newspapers.com
         1994: {"qf": [("Maize", "Wichita Collegiate", "Jan. 20"), ("Winfield", "Chapman", "Jan. 20"), ("El Dorado", "Wellington", "Jan. 20"), ("Blue Valley", "Kapaun Mt. Carmel", "Jan. 20")], "co": ["Jan. 21", "Jan. 21"], "sf": ["Jan. 21", "Jan. 21"], 7: "Jan. 22", 1: "Jan. 22", 3: "Jan. 22", 5: "Jan. 22"},   # newspapers.com
         1993: {"qf": [("El Dorado", "Augusta", "Jan. 21"), ("Winfield", "Pittsburg", "Jan. 21"), ("Wellington", "Kapaun Mt. Carmel", "Jan. 21"), ("Maize", "Labette County", "Jan. 21")], "co": ["Jan. 22", "Jan. 22"], "sf": ["Jan. 22", "Jan. 22"], 7: "Jan. 23", 1: "Jan. 23", 3: "Jan. 23", 5: "Jan. 23"},   # newspapers.com
         1992: {"qf": [("Winfield", "Kapaun Mt. Carmel", "Jan. 23"), ("Bishop Carroll", "Circle", "Jan. 23"), ("Labette County", "Augusta", "Jan. 23"), ("Wellington", "El Dorado", "Jan. 23")], "co": ["Jan. 24", "Jan. 24"], "sf": ["Jan. 24", "Jan. 24"], 7: "Jan. 25", 1: "Jan. 25", 3: "Jan. 25", 5: "Jan. 25"},   # newspapers.com
         1991: {"qf": [("Bishop Carroll", "Augusta", "Jan. 17"), ("Circle", "Winfield", "Jan. 17"), ("Labette County", "Rose Hill", "Jan. 17"), ("El Dorado", "Wellington", "Jan. 17")], "co": ["Jan. 18", "Jan. 18"], "sf": ["Jan. 18", "Jan. 18"], 7: "Jan. 19", 1: "Jan. 19", 3: "Jan. 19", 5: "Jan. 19"},   # newspapers.com
         1990: {"qf": [("Bishop Carroll", "Labette County", "Jan. 18"), ("Winfield", "Augusta", "Jan. 18"), ("El Dorado", "Rose Hill", "Jan. 18"), ("Wellington", "Circle", "Jan. 18")], "co": ["Jan. 19", "Jan. 19"], "sf": ["Jan. 19", "Jan. 19"], 7: "Jan. 20", 1: "Jan. 20", 3: "Jan. 20", 5: "Jan. 20"},   # newspapers.com
         1989: {"qf": [("Ottawa", "Circle", "Jan. 19"), ("Bishop Carroll", "Labette County", "Jan. 19"), ("Rose Hill", "Winfield", "Jan. 19"), ("Augusta", "El Dorado", "Jan. 19")], "co": ["Jan. 20", "Jan. 20"], "sf": ["Jan. 20", "Jan. 20"], 7: "Jan. 21", 1: "Jan. 21", 3: "Jan. 21", 5: "Jan. 21"},   # newspapers.com
         1988: {"qf": [("El Dorado", "Labette County", "Jan. 21"), ("Bishop Carroll", "Augusta", "Jan. 21"), ("Circle", "Chase County", "Jan. 21"), ("Rose Hill", "Winfield", "Jan. 21")], "co": ["Jan. 22", "Jan. 22"], "sf": ["Jan. 22", "Jan. 22"], 7: "Jan. 23", 1: "Jan. 23", 3: "Jan. 23", 5: "Jan. 23"},   # newspapers.com
         1987: {"qf": [("Bishop Carroll", "Rose Hill", "Jan. 22"), ("Augusta", "Winfield", "Jan. 22"), ("Chase County", "Hesston", "Jan. 22"), ("Circle", "El Dorado", "Jan. 22")], "co": ["Jan. 23", "Jan. 23"], "sf": ["Jan. 23", "Jan. 23"], 7: "Jan. 24", 1: "Jan. 24", 3: "Jan. 24", 5: "Jan. 24"},   # newspapers.com
         1986: {"qf": [("Bishop Carroll", "Augusta", "Jan. 23"), ("Hesston", "El Dorado", "Jan. 23"), ("Winfield", "Circle", "Jan. 23"), ("Rose Hill", "Chase County", "Jan. 23")], "co": ["Jan. 24", "Jan. 24"], "sf": ["Jan. 24", "Jan. 24"], 7: "Jan. 25", 1: "Jan. 25", 3: "Jan. 25", 5: "Jan. 25"},   # newspapers.com
         1985: {"qf": [("Bishop Carroll", "El Dorado", "Jan. 17"), ("Winfield", "Rose Hill", "Jan. 17"), ("Wichita Northwest", "Chase County", "Jan. 17"), ("Circle", "Augusta", "Jan. 17")], "co": ["Jan. 18", "Jan. 18"], "sf": ["Jan. 18", "Jan. 18"], 7: "Jan. 19", 1: "Jan. 19", 3: "Jan. 19", 5: "Jan. 19"},   # newspapers.com
         1984: {"qf": [("Kapaun Mt. Carmel", "El Dorado", "Jan. 26"), ("Winfield", "Augusta", "Jan. 26"), ("Wichita Northwest", "Rose Hill", "Jan. 26"), ("Bishop Carroll", "Chase County", "Jan. 26")], "co": ["Jan. 27", "Jan. 27"], "sf": ["Jan. 27", "Jan. 27"], 7: "Jan. 28", 1: "Jan. 28", 3: "Jan. 28", 5: "Jan. 28"},   # newspapers.com
         1983: {"qf": [("Kapaun Mt. Carmel", "Augusta", "Jan. 20"), ("Chase County", "Winfield", "Jan. 20"), ("Wichita Northwest", "Rose Hill", "Jan. 20"), ("El Dorado", "Bishop Carroll", "Jan. 20")], "co": ["Jan. 21", "Jan. 21"], "sf": ["Jan. 21", "Jan. 21"], 7: "Jan. 22", 1: "Jan. 22", 3: "Jan. 22", 5: "Jan. 22"},   # newspapers.com
         1981: {"qf": [("Sedan", "Goddard", "Jan. 22"), ("Rose Hill", "El Dorado", "Jan. 22"), ("Winfield", "Chase County", "Jan. 22"), ("Nickerson", "Augusta", "Jan. 22")], "co": ["Jan. 23", "Jan. 23"], "sf": ["Jan. 23", "Jan. 23"], 7: "Jan. 24", 1: "Jan. 24", 3: "Jan. 24", 5: "Jan. 24"},   # newspapers.com
         1980: {"qf": [("Sedan", "West Elk", "Jan. 21"), ("Campus", "Chase County", "Jan. 21"), ("Nickerson", "Beloit", "Jan. 22"), ("El Dorado", "Augusta", "Jan. 22")], "co": ["Jan. 24", "Jan. 24"], "sf": ["Jan. 25", "Jan. 25"], 7: "Jan. 26", 1: "Jan. 26", 3: "Jan. 26", 5: "Jan. 26"},   # newspapers.com
         1979: {"qf": [("Sedan", "Chase County", "Jan. 22"), ("Columbus", "Mulvane", "Jan. 22"), ("El Dorado", "Neodesha", "Jan. 24"), ("Remington", "Augusta", "Jan. 24")], "co": ["Jan. 26", "Jan. 26"], "sf": ["Jan. 26", "Jan. 26"], 7: "Jan. 27", 1: "Jan. 27", 3: "Jan. 27", 5: "Jan. 27"},   # newspapers.com
         1977: {"qf": [("El Dorado", "Mulvane", "Jan. 24"), ("Remington", "Humboldt", "Jan. 24"), ("Iola", "Chase County", "Jan. 25"), ("Augusta", "Herington", "Jan. 25")], "co": ["Jan. 27", "Jan. 27"], "sf": ["Jan. 28", "Jan. 28"], 7: "Jan. 28", 1: "Jan. 29", 3: "Jan. 29", 5: "Jan. 29"},   # newspapers.com 2026-12-23
         1976: {"qf": [("Augusta", "Remington", "Jan. 26"), ("El Dorado", "Nickerson", "Jan. 26"), ("Iola", "Mulvane", "Jan. 27"), ("Chase County", "Humboldt", "Jan. 27")], "co": ["Jan. 29", "Jan. 29"], "sf": ["Jan. 30", "Jan. 30"], 7: "Jan. 30", 1: "Jan. 31", 3: "Jan. 31", 5: "Jan. 31"},   # Chuck 2026-12-22
         1975: {"qf": [("El Dorado", "Humboldt", "Jan. 27"), ("Nickerson", "Remington", "Jan. 27"), ("Augusta", "Iola", "Jan. 28"), ("Chase County", "Derby", "Jan. 28")], "co": ["Jan. 30", "Jan. 30"], "sf": ["Jan. 31", "Jan. 31"], 7: "Jan. 31", 1: "Feb. 1", 3: "Feb. 1", 5: "Feb. 1"},   # Chuck 2026-12-22: Mon Jan. 27, Tue Jan. 28, Fri semis
         1974: {"qf": [("Wichita West", "Augusta", "Jan. 22"), ("Derby", "Sedan", "Jan. 22"), ("Valley Center", "Nickerson", "Jan. 21"), ("El Dorado", "Chase County", "Jan. 21")], "co": ["Jan. 24", "Jan. 24"], "sf": ["Jan. 25", "Jan. 25"], 7: "Jan. 25", 1: "Jan. 26", 3: "Jan. 26", 5: "Jan. 26"},   # Chuck 2026-12-22: Mon Jan. 21 / Tue Jan. 22
         1973: {"qf": [("Chase County", "Augusta", "Jan. 22"), ("El Dorado", "Nickerson", "Jan. 22"), ("Wichita South", "Valley Center", "Jan. 23"), ("Sedan", "Derby", "Jan. 23")], "co": ["Jan. 25", "Jan. 25"], "sf": ["Jan. 26", "Jan. 26"], 7: "Jan. 26", 1: "Jan. 29", 3: "Jan. 29", 5: "Jan. 29"},   # Chuck 2026-12-22: Mon Jan. 22 / Tue Jan. 23; story: consolations Thursday, semis Friday
         1972: {"qf": [("Augusta", "Derby", "Jan. 17"), ("Chase County", "Wichita South", "Jan. 17"), ("El Dorado", "Nickerson", "Jan. 18"), ("Sedan", "Pratt", "Jan. 18")], "co": ["Jan. 20", "Jan. 20"], "sf": ["Jan. 21", "Jan. 21"], 7: "Jan. 21", 1: "Jan. 22", 3: "Jan. 22", 5: "Jan. 22"},   # Chuck 2026-12-22: Mon Jan. 17 / Tue Jan. 18; story: consolations Thursday, semis Friday
         1971: {"qf": [("Chase County", "Augusta", "Jan. 18"), ("Derby", "Wichita South", "Jan. 18"), ("El Dorado", "Nickerson", "Jan. 19"), ("Wellington", "Sedan", "Jan. 19")], "co": ["Jan. 20", "Jan. 20"], "sf": ["Jan. 22", "Jan. 22"], 7: "Jan. 22", 1: "Jan. 23", 3: "Jan. 23", 5: "Jan. 23"},   # Chuck 2026-12-22: Mon Jan. 18 / Tue Jan. 19; story: consolations Wednesday, semis Friday
         1970: {"qf": [("Augusta", "Wellington", "Jan. 23"), ("Wichita South", "Chanute", "Jan. 23"), ("El Dorado", "Chase County", "Jan. 23"), ("Derby", "Eureka", "Jan. 23")],
               "sf": ["Jan. 24", "Jan. 24"], "co": ["Jan. 24", "Jan. 24"], 1: "Jan. 25", 3: "Jan. 25", 5: "Jan. 25", 7: "Jan. 25"},   # Chuck, 2026-12-22
         1969: {"qf": [("Augusta", "Eureka", "Jan. 23"), ("Wichita South", "Derby", "Jan. 23"), ("Newton", "Chase County", "Jan. 23"), ("Chanute", "El Dorado", "Jan. 23")], "sf": ["Jan. 24", "Jan. 24"], "co": ["Jan. 24", "Jan. 24"], 1: "Jan. 25", 3: "Jan. 25", 5: "Jan. 25", 7: "Jan. 25"},   # Chuck, 2026-12-22
         2026: {   # weather moved games: dates only, no times (Chuck, 2026-12-22); 7th place was cancelled
    "dates": "Jan. 22 - Feb. 16",
    "seeds": {"Wichita Collegiate": 1, "Kapaun Mt. Carmel": 2, "Emporia": 3, "Manhattan CHIEF": 4,
              "Wichita Trinity": 5, "Arkansas City": 6, "El Dorado": 7, "Goddard": 8},
    "qf": [("Wichita Collegiate", "Goddard", "Jan. 22"), ("Manhattan CHIEF", "Wichita Trinity", "Jan. 22"),
           ("Emporia", "Arkansas City", "Jan. 22"), ("Kapaun Mt. Carmel", "El Dorado", "Jan. 22")],
    "sf": ["Jan. 23", "Jan. 23"], "co": ["Jan. 23", "Jan. 23"],
    1: "Feb. 16", 3: "Jan. 31", 5: "Feb. 16", 7: ""}}

def bracket_ok(Y):
    rd = {r["name"]: r["games"] for r in Y["rounds"]}
    q = rd.get("Quarterfinals") or rd.get("First Round") or []
    return len(q) == 4 and len(rd.get("Semifinals", [])) == 2 and len(rd.get("Consolation", [])) == 2 and {1, 3, 5, 7} <= {g["place"] for g in Y["medal"]}

def bracket(Y, logo, e, ordinal):
    """Returns (css, html) for one year's bracket."""
    year = Y["year"]; S = SHEET.get(year, {})
    rd = {r["name"]: r["games"] for r in Y["rounds"]}
    QF = rd.get("Quarterfinals") or rd.get("First Round"); SF = rd["Semifinals"]; CO = rd.get("Consolation", [])
    M = {g["place"]: g for g in Y["medal"]}
    def teams(g): return {g["a"], g["b"]} if g.get("cancelled") else {g["w"], g["l"]}
    def find(pool, a, b): return next(g for g in pool if teams(g) == {a, b})

    if S.get("qf"):
        qf = [(find(QF, a, b), [a, b], t) for a, b, t in S["qf"]]
    else:   # no sheet: winner on top, pairs that meet in the semis kept together
        qf = []
        for s in SF:
            for g in sorted([g for g in QF if teams(g) & teams(s)], key=lambda g: 0 if s["w"] in teams(g) else 1):
                qf.append((g, [g["w"], g["l"]], ""))
    def sides(i, pick):   # the two teams that come out of qf pair i (0 = top pair) as winners or losers, in bracket order
        return [pick(qf[2*i][0]), pick(qf[2*i+1][0])]
    W = lambda g: g["w"]; L = lambda g: g["l"]
    sf = [(find(SF, *sides(i, W)), sides(i, W), (S.get("sf") or ["", ""])[i]) for i in range(2)]
    co = [(find(CO, *sides(i, L)), sides(i, L), (S.get("co") or ["", ""])[i]) for i in range(2)] if len(CO) == 2 else []
    medal = {p: (M[p], [g for g in ([sf[0][0], sf[1][0]] if p in (1, 3) else [c[0] for c in co])], S.get(p, "")) for p in M}
    def mteams(p):
        g, src, _ = medal[p]; pick = W if p in (1, 5) else L
        return [pick(src[0]), pick(src[1])] if len(src) == 2 else sorted(teams(g))
    seeds = S.get("seeds", {})

    def box(g, order, when):
        rows = ""
        for t in order:
            win = not g.get("cancelled") and g["w"] == t
            pts = "" if g.get("cancelled") else (g["ws"] if g["w"] == t else g["ls"])
            sd = f'<i class="sd">{seeds[t]}</i>' if t in seeds else ""
            rows += f'<div class="r{"" if win else " l"}">{sd}{logo(t, 18)}<span class="t">{e(t)}</span><span class="p">{pts}</span></div>'
        st = "Cancelled" if g.get("cancelled") else "Final" + (f"/{g['ot']}" if g["ot"] else "")
        lk = f'<a class="bxa" href="{g["box"]}">Box Score</a>' if g.get("box") else '<span class="bxa no"></span>'
        return f'<div class="bs"><i class="s">{st}</i><span>{e(when)}</span></div>{rows}{lk}'

    # geometry (px): five columns, quarterfinals in the middle
    BW, BH, GAP = 204, 104, 22
    X = [0, BW + GAP, 2 * (BW + GAP), 3 * (BW + GAP), 4 * (BW + GAP)]
    TOP = 34; QY = [TOP + 8 + i * 136 for i in range(4)]
    cy = lambda y: y + BH / 2
    SFY = [(QY[0] + QY[1]) / 2, (QY[2] + QY[3]) / 2]
    FY = (SFY[0] + SFY[1]) / 2
    LOWY = QY[3] + BH + 64
    WIDTH, HEIGHT = X[4] + BW, LOWY + BH + 8
    els, lines = [], []
    def place(x, y, inner, cls=""): els.append(f'<div class="bx {cls}" style="left:{x}px;top:{y:.0f}px;width:{BW}px">{inner}</div>')
    def label(x, y, txt, align="left"): els.append(f'<div class="lb" style="left:{x}px;top:{y:.0f}px;width:{BW}px;text-align:{align}">{e(txt)}</div>')
    def seg(x1, y1, x2, y2): lines.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>')
    def join(xa, ya, yb, xb, yt):   # two arms from x=xa at ya,yb meet at a spine, then run to xb at yt
        mid = (xa + xb) / 2
        seg(xa, ya, mid, ya); seg(xa, yb, mid, yb); seg(mid, ya, mid, yb); seg(mid, yt, xb, yt)

    label(X[1], 6, "Consolation", "center"); label(X[2], 6, "Quarterfinals", "center"); label(X[3], 6, "Semifinals", "center")
    for i, (g, order, t) in enumerate(qf): place(X[2], QY[i], box(g, order, t))
    for i, (g, order, t) in enumerate(sf):
        place(X[3], SFY[i], box(g, order, t)); join(X[2] + BW, cy(QY[2*i]), cy(QY[2*i+1]), X[3], cy(SFY[i]))
    for i, (g, order, t) in enumerate(co):
        place(X[1], SFY[i], box(g, order, t)); join(X[2], cy(QY[2*i]), cy(QY[2*i+1]), X[1] + BW, cy(SFY[i]))
    def medalbox(p, x, y, inner_x, arms):
        g, _, t = medal[p]; place(x, y, box(g, mteams(p), t), "medal")
        label(x, y - 20, {1: "1st", 3: "3rd", 5: "5th", 7: "7th"}[p] + " Place", "center")
        a, b = arms; join(inner_x, a, b, x if inner_x < x else x + BW, cy(y))
    if 1 in medal: medalbox(1, X[4], FY, X[3] + BW, (cy(SFY[0]), cy(SFY[1])))
    if 5 in medal and co: medalbox(5, X[0], FY, X[1], (cy(SFY[0]), cy(SFY[1])))
    if 3 in medal: medalbox(3, X[4], LOWY, X[3] + BW, (cy(LOWY) - 34, cy(LOWY) + 34))
    if 7 in medal and co: medalbox(7, X[0], LOWY, X[1], (cy(LOWY) - 34, cy(LOWY) + 34))
    if 3 in medal:  # semifinal losers drop to 3rd: open arms like the printed bracket
        pass
    ch = M[1]["w"] if 1 in M else None
    if ch:
        els.append(f'<div class="cb" style="left:{X[4]}px;top:{FY + BH + 14:.0f}px;width:{BW}px">{logo(ch, 34)}<div><div class="lab">{year} Champion</div><div class="nm">{e(ch)}</div></div></div>')

    BCSS = f"""<style>
    .bk{{max-width:1240px;margin:16px auto;padding:0 16px}}
    .bk-top{{display:flex;align-items:center;justify-content:center;gap:22px;margin:4px 0 14px;text-align:center}}
    .bk-top img{{width:54px;height:54px}}
    .bk-k{{font:700 12px var(--sans);color:var(--red);text-transform:uppercase;letter-spacing:.04em;margin:0}}
    .bk-h1{{font:800 24px/1.2 var(--sans);margin:2px 0 0}}
    .bk-d{{font:600 13px var(--sans);color:var(--muted);margin-top:2px}}
    .bk .card{{padding:18px 16px 16px;overflow-x:auto;-webkit-overflow-scrolling:touch}}
    .cv{{position:relative;width:{WIDTH}px;height:{HEIGHT:.0f}px;margin:0 auto}}
    .cv svg{{position:absolute;left:0;top:0;overflow:visible}}
    .cv svg line{{stroke:#C9C9C9;stroke-width:1.5}}
    .lb{{position:absolute;font:800 13px var(--sans);color:var(--muted);text-transform:uppercase;letter-spacing:.04em}}
    .bx{{position:absolute;box-sizing:border-box;height:{BH}px;background:#fff;border:0;border-radius:8px;box-shadow:0 1px 4px rgba(0,0,0,.18);padding:8px 0 4px}}
    .bx.medal{{box-shadow:0 1px 5px rgba(0,0,0,.25)}}
    .bs{{display:flex;justify-content:space-between;font:700 12px var(--sans);color:var(--ink);margin-bottom:3px;padding:0 12px}}
    .bs span{{font-weight:600;color:var(--muted)}}
.bs .s{{font-style:normal}}.bxa{{display:block;text-align:center;color:#1556C9;text-decoration:none;font:600 12px/20px var(--sans);text-transform:uppercase;letter-spacing:.03em;margin-top:2px}}.bxa.no{{height:20px}}.bxa:hover{{text-decoration:underline}}
    .bx .r{{display:flex;align-items:center;gap:6px;height:28px;font:700 14px var(--sans);padding:0 10px;position:relative}}
    .bx .r img,.bx .r .nologo{{width:20px;height:20px;flex:none}}.bx .r:not(.l)::after{{content:'';position:absolute;right:0;top:3px;bottom:3px;width:3px;background:#1556C9}}
    .bx .r .sd{{font:500 13px var(--sans);font-style:normal;color:var(--muted);width:10px;text-align:right;flex:none}}
    .bx .r .t{{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
    .bx .r .p{{font-weight:800;font-size:15px;font-variant-numeric:tabular-nums}}
    .bx .r.l{{font-weight:500;color:#555}}.bx .r.l .p{{font-weight:500}}
    .cb{{position:absolute;box-sizing:border-box;display:flex;align-items:center;gap:10px;padding:10px 12px;border-left:3px solid #1556C9;background:#F4F7FD;border-radius:0 8px 8px 0}}
    .cb img{{width:34px;height:34px;flex:none}}
    .cb .lab{{font:700 11px var(--sans);color:#1556C9;text-transform:uppercase;letter-spacing:.04em}}
    .cb .nm{{font:800 15px/1.15 var(--sans)}}
    @media(max-width:720px){{.bk{{padding:0 8px}}.bk-h1{{font-size:20px}}.bk-top img{{width:40px;height:40px}}.bk-top{{gap:12px}}}}
    </style>"""
    dates = f'<div class="bk-d">{year}' + (f' · {e(S["dates"])}' if S.get("dates") else "") + '</div>'
    tiger = '<img src="/bluestem-classic/logos/el-dorado.png" alt="">'
    body = (f'<div class="bk"><div class="bk-top">{tiger}<div><h1 class="bk-h1">{ordinal(Y["edition"])} Annual Bluestem Classic</h1>{dates}</div>{tiger}</div>'
            f'<div class="card" id="bkc"><div class="cv"><svg width="{WIDTH}" height="{HEIGHT:.0f}">{"".join(lines)}</svg>{"".join(els)}</div></div></div>\n'
            '<script>(function(){var c=document.getElementById("bkc");if(c&&c.scrollWidth>c.clientWidth)c.scrollLeft=(c.scrollWidth-c.clientWidth)/2})()</script>\n')
    return BCSS, body
