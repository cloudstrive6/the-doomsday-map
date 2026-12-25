"""Director pass for episode 043: the Hiroshima bomb on today's Hiroshima.
Cold open: the flash on today's city under the banner. Then 1945 (places and clock times, no spectacle), the modern city
and its warning system, one simulated air burst, the first hour, the rings, a size comparison (rings only) and the day after.
No launch, route or attacker is ever drawn (the scenario's weapon class is a placeholder). No 20 psi ring. Engine figures
and the 2007 city study never share a graphic; study distances are never drawn as rings.
Colours: places white, Japan teal, the US survey blue, warnings amber, red only for the strike and its collapse ring.
City shots use today's OpenStreetMap streets, also for 1945 events (the footer says so).
"""
import json
import math
from pathlib import Path

EP = Path(__file__).parent
timing = json.load(open(EP / "narration" / "timing.json", encoding="utf-8"))
sc = json.load(open(EP / "scenario.computed.json", encoding="utf-8"))
WORDS = json.load(open(EP / "narration" / "words.json", encoding="utf-8"))
U = {u["id"]: u for u in timing["units"]}
RED, AMBER, ORANGE, WHITE, YELLOW, BLUE, MUTED, TEAL, VIOLET = (
    "#FF3B3B", "#F2B01E", "#FF7A1A", "#FFFFFF", "#FFD23F", "#6EA8FF", "#8FA0B5", "#3DD6C6", "#B48CFF")
SUN = sc["sun"]
ST, BIG = sc["strikes"][0], sc["strikes"][1]
FX, FX300 = ST["effects"], BIG["effects"]


def S(pid):
    return U[pid]["start"]


def W(pid, word, nth=1):
    word = word.strip(".,;:?!\"'").lower()
    hits = [w for w in WORDS if w["unit"] == pid and w["word"].strip(".,;:?!\"'").lower() == word]
    if len(hits) >= nth:
        return round(hits[nth - 1]["start"] - 0.15, 3)
    raise SystemExit(f"W: no word {word!r} #{nth} in {pid}")


def off(c, dx, dy):
    """c moved dx km east, dy km north"""
    return [round(c[0] + dx / (111.32 * math.cos(math.radians(c[1]))), 5), round(c[1] + dy / 111.0, 5)]


# ------------------------------------------------------------------ places [lon, lat] (OpenStreetMap)
GZ = [ST["target_lon"], ST["target_lat"]]
DOME = [132.45352, 34.39547]
REST = [132.45311, 34.39382]
SHAREO = [132.45511, 34.39609]
CITYHOSP = [132.45881, 34.39756]
CITYHALL = [132.45524, 34.38535]
CASTLE = [132.45954, 34.40215]
REDCROSS = [132.45404, 34.38077]
STATION = [132.47558, 34.39783]
NISHI = [132.42784, 34.39799]
UNIV = [132.47912, 34.37980]
PREF = [132.46673, 34.36696]
MIYAJIMA = [132.31901, 34.29653]
TOKYO, SAPPORO, ERIMO, HONOLULU = [139.69, 35.68], [141.35, 43.06], [143.25, 41.93], [-157.86, 21.31]
JP, US = "392", "840"

shots = []


def add(**k):
    shots.append(k)


def L(at, text, t=None, color=WHITE, until=None):
    d = {"at": at, "text": text, "color": color}
    if t is not None:
        d["t"] = t
    if until is not None:
        d["until"] = until
    return d


def dot(at, t=None, color=WHITE):
    d = {"at": at, "color": color}
    if t is not None:
        d["t"] = t
    return d


def mk(at, label=None, t=None, color=WHITE, kind="dot", size=8):
    d = {"at": at, "kind": kind, "color": color, "size": size}
    if label:
        d["label"] = label
    if t is not None:
        d["t"] = t
    return d


def localise(kw, a, b):
    """timed items are written in absolute seconds; shots want shot-local seconds"""
    out = {}
    for key, items in kw.items():
        if key in ("labels", "cities", "sites"):
            res = []
            for it in items:
                it = dict(it)
                if "t" in it:
                    if it["t"] > b - 1.2:
                        print(f"LATE {key} {it.get('text') or it.get('label')} {it['t']:.1f} in {a:.1f}-{b:.1f}")
                        it["t"] = max(a, b - 1.4)
                    it["t"] = round(max(0.0, it["t"] - a), 2)
                    if it["t"] <= 0.02:
                        del it["t"]
                res.append(it)
            out[key] = res
        else:
            out[key] = items
    return out


def keys_for(a, b, cam):
    """cam: [(center, widthKm)] spread evenly, or [(abs time, center, widthKm)]"""
    if len(cam[0]) == 3:
        return [{"t": round(max(0, t - a), 2), "center": c, "widthKm": w} for t, c, w in cam]
    n = len(cam) - 1
    return [{"t": round((b - a) * i / n, 2), "center": c, "widthKm": w} for i, (c, w) in enumerate(cam)]


def R(sid, a, b, cam, tag="SIMULATION", **kw):
    ks = keys_for(a, b, cam)
    add(id=sid, type="region", start=round(a, 3), end=round(b, 3), tag=tag,
        view={"center": ks[0]["center"], "widthKm": ks[0]["widthKm"]}, camera=ks, **localise(kw, a, b))


# basemap place names near ground zero are muted by an off-frame label that contains them
MUTE = "Hiroshima Naka Ward Nishi Ward Minami Ward Higashi Ward"
OSM = "Today's streets: OpenStreetMap"


def tight(w):
    """close views are widened: under 2.4 km roads become white bands and the 1 km scale bar crosses the source footer"""
    return w if w >= 3.4 else round(2.0 * (max(w, 0.36) / 0.36) ** 0.24, 3)


def C(sid, a, b, cam, tag="SIMULATION", rings=(), flash=None, **kw):
    ks = [dict(k, widthKm=tight(k["widthKm"])) for k in keys_for(a, b, cam)]
    rs = [dict(r, t=round(max(-2.0, r["t"] - a), 2)) for r in rings]
    kw["labels"] = list(kw.get("labels", [])) + [L([0.0, 0.0], MUTE)]
    if tag == "REAL HISTORY":
        kw.setdefault("source", OSM)
    if any(r["label"] == "FIREBALL" for r in rs):  # a 0.18 km geoCircle does not render in CityMap: trace it
        km = FX["fireball_km"]
        kw["outlines"] = list(kw.get("outlines", [])) + [{"color": WHITE, "points": [
            off(GZ, km * math.cos(i * math.pi / 24), km * math.sin(i * math.pi / 24)) for i in range(48)]}]
    sh = dict(id=sid, type="city", start=round(a, 3), end=round(b, 3), tag=tag, city="hiroshima", gz=GZ,
              view={"center": ks[0]["center"], "widthKm": ks[0]["widthKm"]}, camera=ks, rings=rs, **localise(kw, a, b))
    if flash is not None:
        sh["flashT"] = round(flash - a, 2)
    add(**sh)


def CARD(sid, kind, a, b, tag, **kw):
    assert b - a <= 6.6, (sid, b - a)
    add(id=sid, type=kind, start=round(a, 3), end=round(b, 3), tag=tag, **kw)


def chapter(sid, a, kicker, title, tag, d=2.8):
    CARD(sid, "chapter", a, a + d, tag, kicker=kicker, title=title)
    return round(a + d, 3)


def CK(clock, rate=1):
    return {"clock": clock, "clockLabel": "HIROSHIMA (SIM)", "clockRate": rate}


def CK45(clock="08:15"):
    return {"clock": clock, "clockLabel": "HIROSHIMA 1945", "clockRate": 0}


RING = {"fb": (FX["fireball_km"], "FIREBALL", WHITE, 300), "p5": (FX["psi5_km"], "HOMES COLLAPSE", RED, 62),
        "b": (FX["thermal3_km"], "BURNS", ORANGE, 118), "p1": (FX["psi1_km"], "WINDOWS BREAK", YELLOW, 245)}


def ring(key, t, angle=None, label=None):
    km, lab, col, ang = RING[key]
    return {"km": round(km, 2) if km < 1 else round(km, 1), "label": label or lab, "color": col,
            "t": t, "angle": ang if angle is None else angle}


def ALL(a):
    return [ring(k, a - 3) for k in ("fb", "p5", "b", "p1")]


END = round(max(w["end"] for w in WORDS) + 10, 2)

# ================================================================== cold open: payoff first
FL = W("p01", "bursts")
C("open-lead", 0.0, FL, [(off(GZ, 0, 0), 9.0), (GZ, 3.2)], **CK("08:14:56", 0),
  labels=[L(off(GZ, -1.1, 0.5), "HIROSHIMA, TODAY", None, TEAL), L(off(GZ, -1.1, -0.45), "8:15 IN THE MORNING", W("p01", "in") + 0.3, YELLOW)],
  sites=[dot(GZ, 1.8, RED)])
b = S("p02")
C("open-flash", FL, b, [(FL, GZ, 4.0), (FL + 2.2, GZ, 7.0), (FL + 4.0, GZ, 18.0), (b, GZ, 19.0)], flash=FL + 0.08, **CK("T+00:00"),
  rings=[ring("fb", FL + 0.3), ring("p5", FL + 1.5), ring("p1", FL + 4.0, 250)],
  labels=[L(off(GZ, -4.6, -2.2), "IT HAS NOT HAPPENED", W("p01", "not"), WHITE)])
a, b = b, W("p02", "offices")
C("open-before", a, b, [(off(GZ, 0.5, 0), 3.6), (off(GZ, 0.1, 0), 2.0)], **CK("T-03:00"),
  labels=[L(off(GZ, -0.7, 0.3), "THREE MINUTES EARLIER", a + 0.1, YELLOW), L(off(GZ, -0.55, -0.3), "STREETCARS RUNNING", W("p02", "streetcars"), WHITE)])
a, b = b, S("p03")
C("open-offices", a, b, [(off(GZ, 0.2, -0.1), 1.6), (off(GZ, 0.4, 0.1), 2.6)], **CK("T-02:57"),
  labels=[L(off(GZ, -0.5, 0.25), "OFFICES OPENING", a + 0.1, WHITE), L(off(GZ, -0.4, -0.35), "NOBODY HAS BEEN WARNED", W("p02", "nobody"), AMBER)])
a, b = b, S("p04")
C("open-size", a, b, [(off(GZ, 0, 0), 5.0), (GZ, 2.2), (off(GZ, 0.3, 0), 3.4)], **CK("T-02:53"), sites=[dot(GZ, None, RED)],
  labels=[L(off(GZ, -0.9, 0.45), "THE SAME SIZE AS 1945", W("p03", "same"), YELLOW), L(off(GZ, -0.7, -0.4), "ABOUT 15 KILOTONS", W("p03", "one"), WHITE),
          L(off(GZ, 0.1, 0.1), "FELL HERE: AUGUST 1945", W("p03", "fell"), WHITE)])
a, b = b, W("p04", "and")
C("open-reach", a, b, [(off(GZ, 0, 0), 5.0), (GZ, 12.0)], **CK("T-02:45"), rings=[ring("fb", a + 0.4)],
  labels=[L(off(GZ, -3.6, 1.8), "HOW FAR WOULD IT REACH?", a + 0.3, YELLOW), L(off(GZ, -3.0, -1.8), "THE REBUILT CITY", W("p04", "city"), TEAL)])
a, b = b, S("p05") - 0.6
C("open-warn", a, b, [(off(GZ, 1.5, 0), 9.0), (off(GZ, 0.2, 0), 3.0)], **CK("T-02:41"), sites=[dot(SHAREO, W("p04", "warning"), TEAL)],
  labels=[L(SHAREO, "SHAREO", W("p04", "warning"), TEAL), L(off(GZ, -1.0, 0.5), "A FEW MINUTES OF WARNING", a + 0.2, AMBER), L(off(GZ, -0.9, -0.55), "WHAT COULD IT CHANGE?", W("p04", "change") - 0.4, WHITE)])

# ================================================================== chapter 01: the first morning
a = chapter("c1-card", S("p05") - 0.9, "CHAPTER 01", "The first morning", "REAL HISTORY", 2.4)
s_prev = shots[-2]
s_prev["end"] = round(S("p05") - 0.9, 3)
b = W("p05", "alert")
R("c1-japan", a, b, [([135.5, 35.2], 2600), ([133.0, 34.5], 700)], "REAL HISTORY", highlight=[{"iso": JP, "color": TEAL}],
  cities=[mk(GZ, "HIROSHIMA", a + 0.2, WHITE, "target", 9)],
  labels=[L([134.0, 36.3], "6 AUGUST 1945", a + 0.8, YELLOW)])
a, b = b, W("p05", "many")
C("c1-alert", a, b, [(off(GZ, 0, 0), 14.0), (GZ, 7.0)], "REAL HISTORY", 
  labels=[L(off(GZ, -3.0, 1.2), "AIR RAID ALERT", a + 0.1, AMBER), L(off(GZ, -2.2, -1.1), "CALLED OFF", W("p05", "called"), WHITE)])
a, b = b, S("p06")
C("c1-outdoors", a, b, [(off(GZ, 0.4, 0), 3.2), (GZ, 2.0), (off(GZ, -0.2, 0), 1.7)], "REAL HISTORY", 
  labels=[L(off(GZ, -0.6, 0.3), "MANY PEOPLE OUTDOORS", a + 0.1, WHITE), L(off(GZ, -0.5, -0.15), "SCHOOLCHILDREN", W("p05", "schoolchildren"), YELLOW),
          L(off(GZ, -0.45, -0.34), "CLEARING FIREBREAKS", W("p05", "clearing"), WHITE)])
a, b = b, W("p06", "exploded")
C("c1-first", a, b, [(off(GZ, 0, 0), 6.0), (GZ, 2.6)], "REAL HISTORY", **CK45("08:15"), sites=[dot(GZ, None, RED)],
  labels=[L(off(GZ, -1.1, 0.5), "THE FIRST NUCLEAR WEAPON", W("p06", "first"), WHITE), L(off(GZ, -0.9, -0.5), "USED IN WAR", W("p06", "nuclear"), WHITE)])
a, b = b, W("p06", "its")
C("c1-flash", a, b, [(a, GZ, 3.0), (b, GZ, 7.0)], "REAL HISTORY", flash=a + 0.08, **CK45("08:15"),
  labels=[L(off(GZ, -2.2, 0.9), "ABOUT 600 M UP", W("p06", "six"), YELLOW), L(off(GZ, -1.8, -1.0), "ABOVE THE CITY CENTRE", W("p06", "above"), WHITE)])
a, b = b, S("p07")
CARD("c1-yield", "number", a, b, "REAL HISTORY", value="~15 KT", label="Yield of the 1945 bomb", color=YELLOW,
     source="US Department of Energy; City of Hiroshima")
a, b = b, S("p08")
C("c1-same", a, b, [(off(GZ, 0, 0), 4.0), (GZ, 2.0)], "REAL HISTORY", **CK45("08:15"), sites=[dot(GZ, None, RED)],
  labels=[L(off(GZ, -0.8, 0.35), "TIME: 8:15", W("p07", "time"), YELLOW), L(off(GZ, -0.7, -0.15), "PLACE: THE SAME POINT", W("p07", "place"), WHITE),
          L(off(GZ, -0.55, -0.38), "SIZE: ~15 KILOTONS", W("p07", "size"), WHITE)])
a, b = b, W("p08", "its")
C("c1-rest", a, b, [(a, GZ, 1.8), (W("p08", "stood"), off(GZ, -0.1, -0.05), 0.8), (b, off(GZ, -0.1, -0.05), 0.65)], "REAL HISTORY",
  sites=[dot(GZ, None, RED), dot(REST, W("p08", "stood"), YELLOW)],
  labels=[L(off(GZ, -0.02, 0.05), "170 M FROM BELOW THE BURST", a + 0.6, WHITE), L(REST, "TODAY'S REST HOUSE", W("p08", "rest"), YELLOW)])
a, b = b, S("p09")
C("c1-basement", a, b, [(REST, 0.6), (REST, 0.36)], "REAL HISTORY", sites=[dot(REST, None, YELLOW)],
  source="City of Hiroshima; " + OSM,
  labels=[L(off(REST, -0.14, 0.06), "ROOF CRUSHED", W("p08", "roof"), WHITE), L(off(REST, 0.02, 0.01), "INSIDE BURNED", W("p08", "inside"), ORANGE),
          L(off(REST, -0.1, -0.06), "BASEMENT: NOT BURNED", W("p08", "except"), TEAL)])
a, b = b, W("p09", "only")
C("c1-37", a, b, [(off(REST, 0, 0), 0.5), (REST, 0.8)], "REAL HISTORY", sites=[dot(REST, None, YELLOW)],
  labels=[L(off(REST, -0.24, 0.1), "37 PEOPLE WORKING HERE", a + 0.3, WHITE), L(off(REST, -0.2, -0.1), "8 GOT OUT", W("p09", "eight"), YELLOW)])
a, b = b, S("p10")
C("c1-one", a, b, [(off(REST, 0, 0), 0.9), (off(REST, 0.03, 0), 0.4)], "REAL HISTORY", sites=[dot(REST, None, YELLOW)],
  source="City of Hiroshima; " + OSM,
  labels=[L(off(REST, -0.17, 0.06), "1 REPORTED TO SURVIVE", a + 0.2, WHITE), L(off(REST, -0.14, -0.06), "HE WAS IN THE BASEMENT", W("p09", "gone"), TEAL)])
a, b = b, W("p10", "eleven") - 0.4
C("c1-fires", a, b, [(off(GZ, 0, 0), 3.0), (GZ, 8.0)], "REAL HISTORY", sites=[dot(GZ, None, ORANGE)],
  labels=[L(off(GZ, -2.6, 1.2), "FIRES MERGED", a + 0.3, ORANGE), L(off(GZ, -2.2, -1.2), "A FIRESTORM", W("p10", "firestorm"), WHITE)])
a, b = b, W("p10", "across")
CARD("c1-km2", "number", a, b, "REAL HISTORY", value="~11 KM\u00b2", label="Burned out by the firestorm", color=ORANGE,
     source="US Strategic Bombing Survey, 1946")
a, b = b, S("p11")
C("c1-buildings", a, b, [(a, GZ, 4.0), (W("p10", "seven"), off(GZ, 0, -0.2), 9.0), (b, off(GZ, 0.5, -0.2), 7.0)], "REAL HISTORY",
  labels=[L(off(GZ, -2.8, 1.2), "ACROSS THE CITY", a + 0.2, WHITE), L(off(GZ, -3.0, -0.6), "7 TO 9 IN 10 BUILDINGS", W("p10", "seven"), YELLOW),
          L(off(GZ, -2.4, -1.5), "WRECKED OR BURNED", W("p10", "wrecked"), ORANGE)])
a, b = b, W("p11", "the", 2)
CARD("c1-dead", "number", a, b, "REAL HISTORY", value="~100,000+", label="Had died by the end of 1945", color=WHITE,
     source="City of Hiroshima; US Department of Energy")
a, b = b, S("p12")
CARD("c1-city", "number", a, b, "REAL HISTORY", value="~140,000", label="The city's own figure, end of 1945", color=WHITE,
     source="City of Hiroshima")
a, b = b, W("p12", "of")
C("c1-medicine", a, b, [(off(GZ, 0, -0.5), 6.0), (REDCROSS, 3.0)], "REAL HISTORY",
  sites=[dot(REDCROSS, a + 1.0, WHITE)],
  labels=[L(off(REDCROSS, -0.9, 0.5), "MEDICINE WAS HIT TOO", a + 0.2, YELLOW), L(REDCROSS, "RED CROSS HOSPITAL", a + 1.2, WHITE)])
a, b = b, W("p12", "only") - 0.2
CARD("c1-doctors", "number", a, b, "REAL HISTORY", value="9 IN 10", label="Doctors were casualties", color=AMBER,
     sub="Of more than 200 doctors", source="US Strategic Bombing Survey; Hiroshima Peace Museum")
a, b = b, S("p13")
CARD("c1-hospitals", "number", a, b, "REAL HISTORY", value="3 OF 45", label="Civilian hospitals usable", color=TEAL,
     source="US Strategic Bombing Survey; Hiroshima Peace Museum")
a, b = b, W("p13", "all")
C("c1-survey", a, b, [(off(GZ, 0, 0), 2.4), (GZ, 4.4)], "REAL HISTORY", sites=[dot(GZ, None, RED)],
  source="US Strategic Bombing Survey; " + OSM,
  labels=[L(off(GZ, -1.4, 0.6), "A UNITED STATES SURVEY", W("p13", "united"), BLUE), L(off(GZ, -1.3, -0.3), "ABOUT 50 STILL STANDING", W("p13", "fifty"), YELLOW),
          L(off(GZ, -1.1, -0.75), "ALL REINFORCED CONCRETE", W("p13", "all") - 1.6, WHITE)])
a, b = b, W("p13", "so")
CARD("c1-gutted", "number", a, b, "REAL HISTORY", value="ALL BUT ~12", label="Of about 50 standing were gutted by fire", color=ORANGE,
     source="US Strategic Bombing Survey, 1946")
a, b = b, S("p14") - 0.5
C("c1-so", a, b, [(off(GZ, 0, 0), 2.0), (GZ, 6.0)], "REAL DATA", source=OSM,
  labels=[L(off(GZ, -1.6, 0.6), "SO WHAT HAS CHANGED?", a + 0.2, YELLOW)])

# ================================================================== chapter 02: less than ten minutes
a = chapter("c2-card", b, "CHAPTER 02", "Less than ten minutes", "REAL DATA")
b = W("p14", "its")
C("c2-today", a, b, [(off(GZ, 0, 0), 14.0), (GZ, 28.0)], "REAL DATA", source="City of Hiroshima, estimate for 2026; OpenStreetMap",
  labels=[L(off(GZ, -9, 4), "HIROSHIMA TODAY", a + 0.2, TEAL), L(off(GZ, -8, -4), "ABOUT 1.17 MILLION PEOPLE", W("p14", "one"), YELLOW)])
a, b = b, S("p15")
C("c2-concrete", a, b, [(a, GZ, 5.0), (W("p14", "far"), off(GZ, 0.2, 0), 1.9), (b, off(GZ, 0.4, 0.1), 1.4)], "REAL DATA", source="City of Hiroshima; OpenStreetMap",
  labels=[L(off(GZ, -0.55, 0.3), "STEEL AND CONCRETE", W("p14", "steel"), WHITE), L(off(GZ, -0.5, -0.1), "LESS LIKELY TO COLLAPSE", W("p14", "far"), TEAL),
          L(off(GZ, -0.4, -0.35), "1945: WOODEN HOUSES", W("p14", "wooden"), MUTED)])
a, b = b, W("p15", "the")
R("c2-jalert", a, b, [([138.0, 37.0], 3200), ([135.0, 35.0], 1500)], "REAL DATA", highlight=[{"iso": JP, "color": TEAL}],
  source="Japan Cabinet Secretariat",
  cities=[mk(GZ, "HIROSHIMA", None, WHITE, "target", 9)],
  labels=[L([139.0, 39.5], "J-ALERT", W("p15", "j-alert"), YELLOW), L([135.5, 36.3], "BY SATELLITE", W("p15", "satellite-linked"), WHITE),
          L([133.0, 32.8], "SIRENS AND PHONE ALERTS", W("p15", "sirens"), WHITE)])
a, b = b, S("p16")
CARD("c2-ten", "number", a, b, "REAL DATA", value="< 10 MIN", label="A ballistic missile can arrive", color=AMBER,
     source="Japan Cabinet Secretariat")
a, b = b, W("p16", "as")
R("c2-2017", a, b, [([139.0, 39.0], 2400), ([141.0, 41.0], 1400)], "REAL HISTORY", highlight=[{"iso": JP, "color": TEAL}],
  source="nippon.com; Japan Times",
  cities=[mk(SAPPORO, "HOKKAIDO", W("p16", "those"), WHITE)],
  labels=[L([137.0, 41.8], "AUGUST 2017", a + 0.2, YELLOW), L([139.8, 39.0], "SIRENS WOKE THE NORTH", W("p16", "woke"), AMBER)])
a, b = b, S("p17")
R("c2-pacific", a, b, [(a, [141.0, 41.0], 1400), (W("p16", "pacific"), [145.5, 40.8], 2000), (b, [143.0, 41.3], 1500)], "REAL HISTORY",
  highlight=[{"iso": JP, "color": TEAL}], source="nippon.com; Japan Times",
  cities=[mk(SAPPORO, "HOKKAIDO", None, WHITE)],
  labels=[L([143.6, 43.9], "A MISSILE CROSSED OVER", a + 0.1, WHITE), L([148.5, 39.6], "FELL IN THE PACIFIC", W("p16", "fell"), WHITE),
          L([141.0, 38.8], "THE WARNING REACHED PEOPLE", W("p16", "system"), TEAL)])
a, b = b, W("p17", "and")
R("c2-hawaii", a, b, [([-157.5, 21.0], 2600), ([-157.6, 20.9], 900)], "REAL HISTORY", highlight=[{"iso": US, "color": BLUE}],
  source="CSIS Missile Threat; NPR", cities=[mk(HONOLULU, "HONOLULU", None, WHITE, "target", 9)],
  labels=[L(off(HONOLULU, 0, 170), "JANUARY 2018", a + 0.2, YELLOW), L(off(HONOLULU, 0, -120), "A FALSE MISSILE ALERT", W("p17", "false"), AMBER)])
a, b = b, S("p18")
CARD("c2-38", "number", a, b, "REAL HISTORY", value="38 MIN", label="Before Hawaii withdrew it", color=AMBER,
     source="CSIS Missile Threat; NPR")
a, b = b, W("p18", "partly")
R("c2-goal", a, b, [([137.0, 36.5], 2800), ([135.0, 35.0], 1800)], "REAL DATA", highlight=[{"iso": JP, "color": TEAL}],
  source="Tuoi Tre; QAB, 31 March 2026",
  cities=[mk(GZ, "HIROSHIMA", None, WHITE, "target", 9), mk(TOKYO, "TOKYO", None, MUTED)],
  labels=[L([139.5, 39.5], "MARCH 2026", a + 0.3, YELLOW), L([133.0, 37.0], "A SHELTER GOAL", W("p18", "goal"), WHITE),
          L([135.0, 32.6], "SPACE FOR EVERYONE", W("p18", "whole"), WHITE), L([140.0, 32.8], "BY FISCAL 2030", W("p18", "fiscal"), TEAL)])
a, b = b, S("p19")
C("c2-under", a, b, [(off(GZ, 0, 0.1), 2.4), (SHAREO, 0.9)], "REAL DATA", source="City of Hiroshima; OpenStreetMap",
  sites=[dot(SHAREO, None, TEAL)],
  labels=[L(SHAREO, "SHAREO", None, TEAL), L(off(SHAREO, -0.25, 0.12), "UNDERGROUND CAR PARKS", a + 0.1, WHITE), L(off(SHAREO, -0.2, -0.1), "SHOPPING STREETS", W("p18", "shopping"), TEAL)])
a, b = b, S("p20") - 0.9
C("c2-where", a, b, [(off(GZ, 0, 0), 2.0), (GZ, 6.5)], "REAL DATA", source=OSM, sites=[dot(SHAREO, None, TEAL), dot(STATION, a + 1.2, TEAL)],
  labels=[L(SHAREO, "SHAREO", None, TEAL), L(STATION, "MAIN STATION", a + 1.2, TEAL), L(off(GZ, -1.8, 0.9), "KNOW WHERE TO GO", W("p19", "know"), YELLOW), L(off(GZ, -1.6, -0.9), "AND IF NO WARNING COMES?", W("p19", "none") - 0.3, AMBER)])

# ================================================================== chapter 03: one weapon
a = chapter("c3-card", b, "CHAPTER 03", "One weapon", "SIMULATION")
b = W("p20", "the", 1)
C("c3-one", a, b, [(a, GZ, 16.0), (W("p20", "explodes"), GZ, 5.0), (b, GZ, 3.4)], **CK("08:14"), sites=[dot(GZ, W("p20", "over"), RED)],
  labels=[L(off(GZ, -1.4, 0.65), "ONE WEAPON, ~15 KILOTONS", W("p20", "fifteen"), YELLOW), L(off(GZ, -1.2, -0.65), "ABOUT 600 M UP", W("p20", "six"), WHITE)])
a, b = b, S("p21")
C("c3-point", a, b, [(GZ, 3.4), (GZ, 1.3)], **CK("08:14:12"), sites=[dot(GZ, None, RED)],
  labels=[L(off(GZ, -0.4, 0.17), "THE SAME POINT AS 1945", a + 0.3, WHITE)])
a, b = b, W("p21", "we")
C("c3-morning", a, b, [(off(GZ, 0.3, 0), 6.0), (off(GZ, -0.2, 0), 9.5)], **CK("08:14:15"),
  labels=[L(off(GZ, -3.0, 1.3), "A CLEAR WORKING MORNING", a + 0.3, WHITE), L(off(GZ, -2.6, -1.3), "NO DATE ON THE CALENDAR", W("p21", "date"), YELLOW)])
a, b = b, W("p21", "because")
C("c3-nobody", a, b, [(off(GZ, -0.4, 0), 9.0), (GZ, 5.0)], **CK("08:14:21"), sites=[dot(GZ, None, RED)],
  labels=[L(off(GZ, -1.8, 0.85), "NO ATTACKER NAMED", W("p21", "attacker"), WHITE), L(off(GZ, -1.8, 0.3), "NO WAR", W("p21", "war"), WHITE),
          L(off(GZ, -1.8, -0.6), "NO WAY OF DELIVERY", W("p21", "way"), WHITE)])
a, b = b, S("p22")
C("c3-question", a, b, [(GZ, 3.0), (off(GZ, 0.2, 0), 6.0)], **CK("08:14:26"), sites=[dot(GZ, None, RED)],
  labels=[L(off(GZ, -1.6, 0.7), "ONE QUESTION", a + 0.2, YELLOW), L(off(GZ, -1.3, -0.7), "WHAT IT DOES TO THIS CITY", W("p21", "does") - 0.4, WHITE)])
a, b = b, S("p23")
C("c3-once", a, b, [(off(GZ, 0, 0), 2.4), (GZ, 1.4)], **CK("08:14:52"), sites=[dot(GZ, None, RED)],
  labels=[L(off(GZ, -0.45, 0.2), "ONE BURST, NO SECOND", a + 0.2, WHITE), L(off(GZ, -0.4, -0.23), "NO ALERT HAS SOUNDED", W("p22", "no", 2), AMBER)])
a, b = b, W("p23", "what")
C("c3-dome", a, b, [(a, GZ, 1.0), (W("p23", "dome"), off(GZ, -0.05, 0.05), 0.6), (b, DOME, 0.42)], **CK("08:14:55"),
  sites=[dot(GZ, None, RED), dot(DOME, W("p23", "from"), YELLOW)],
  labels=[L(off(GZ, -0.05, -0.05), "BELOW THE BURST", a + 0.2, WHITE), L(DOME, "A-BOMB DOME: ~150 M", W("p23", "a-bomb"), YELLOW),
          L(off(DOME, -0.1, -0.035), "PRESERVED AS A MEMORIAL", W("p23", "preserved"), WHITE)])
a, b = b, S("p24") - 0.5
C("c3-hour", a, b, [(DOME, 0.45), (GZ, 3.0)], **CK("08:14:58"), sites=[dot(GZ, None, RED), dot(DOME, None, YELLOW)],
  labels=[L(off(GZ, -0.8, 0.35), "THE FIRST HOUR", a + 0.2, YELLOW)])

# ================================================================== chapter 04: the first hour
a = chapter("c4-card", b, "CHAPTER 04", "The first hour", "SIMULATION", round(W("p24", "flash") - b, 3))
b = a
a, b = b, W("p24", "people")
C("c4-flash", a, b, [(a, GZ, 3.0), (b, GZ, 6.0)], flash=a + 0.08, **CK("T+00:00"), rings=[ring("fb", a + 0.3)],
  labels=[L(off(GZ, -1.9, 0.8), "LIGHT BEFORE SOUND", W("p24", "before"), WHITE)])
a, b = b, S("p25")
C("c4-outdoors", a, b, [(GZ, 2.6), (GZ, 1.5)], **CK("T+00:03"), rings=[ring("fb", a - 3)],
  labels=[L(off(GZ, -0.55, 0.28), "PEOPLE OUTDOORS", a + 0.2, WHITE), L(off(GZ, -0.5, -0.3), "HEAT AND RADIATION FIRST", W("p24", "heat"), ORANGE)])
a, b = b, W("p25", "a")
C("c4-blast", a, b, [(GZ, 3.0), (GZ, 8.0)], **CK("T+00:08"), rings=[ring("fb", a - 3)],
  labels=[L(off(GZ, -2.4, 1.1), "THEN THE BLAST", a + 0.2, YELLOW)])
a, b = b, W("p25", "estimated")
C("c4-study", a, b, [(GZ, 8.0), (off(GZ, 0, 0), 14.0)], "REAL DATA", source="City of Hiroshima study, 2007, 16 kilotons",
  labels=[L(off(GZ, -5.0, 2.2), "CITY OF HIROSHIMA STUDY", W("p25", "study"), WHITE), L(off(GZ, -4.6, -2.0), "PUBLISHED 2007", W("p25", "two"), YELLOW)])
a, b = b, S("p26")
CARD("c4-12s", "number", a, b, "REAL DATA", value="~12 SEC", label="Study estimate: blast takes this long to go 4.5 km", color=YELLOW,
     sub="Estimate: City of Hiroshima study, 2007, 16 kilotons", source="City of Hiroshima study, 2007, 16 kilotons")
a, b = b, W("p26", "lifts")
C("c4-windows", a, b, [(off(GZ, 0.3, 0), 2.2), (off(GZ, 0.5, 0), 1.2)], **CK("T+00:12"),
  labels=[L(off(GZ, -0.2, 0.2), "WINDOWS BURST", a + 0.2, YELLOW), L(off(GZ, -0.15, -0.05), "OFFICES, SHOPS", W("p26", "offices"), WHITE),
          L(off(GZ, -0.1, -0.22), "STREETCARS", W("p26", "streetcars"), WHITE)])
a, b = b, S("p27")
C("c4-roads", a, b, [(off(GZ, -0.2, 0), 1.2), (off(GZ, 0, -0.1), 2.6)], **CK("T+00:18"),
  labels=[L(off(GZ, -0.75, 0.35), "LIFTS STOP", a + 0.2, WHITE), L(off(GZ, -0.7, -0.2), "DEBRIS ON THE ROADS", W("p26", "debris"), WHITE),
          L(off(GZ, -0.55, -0.5), "BURNING CARS", W("p26", "burning"), ORANGE)])
a, b = b, W("p27", "but")
C("c4-towers", a, b, [(off(GZ, 0.4, 0), 2.4), (off(GZ, 0.3, 0), 1.3)], **CK("T+00:30"),
  labels=[L(off(GZ, -0.1, 0.22), "TODAY'S TOWERS", a + 0.2, TEAL), L(off(GZ, -0.05, -0.2), "NOT 1945 WOOD", W("p27", "wooden"), WHITE)])
a, b = b, S("p28")
C("c4-inside", a, b, [(a, off(GZ, 0.3, 0), 1.3), (W("p27", "become"), off(GZ, 0.1, 0.05), 0.8), (b, off(GZ, -0.1, 0), 1.3)], **CK("T+00:35"),
  source="City of Hiroshima study, 2007; OpenStreetMap",
  labels=[L(off(GZ, -0.2, 0.14), "A BUILDING MAY STAND", a + 0.3, WHITE), L(off(GZ, -0.22, 0.0), "GLASS, WALLS, FURNITURE FLY", W("p27", "windows"), YELLOW),
          L(off(GZ, -0.15, -0.16), "FIRE CAN GET IN", W("p27", "fire"), ORANGE)])
a, b = b, W("p28", "below")
C("c4-shareo", a, b, [(a, GZ, 1.6), (W("p28", "shareo"), SHAREO, 0.7), (b, SHAREO, 0.55)], **CK("T+01:00"),
  sites=[dot(GZ, None, RED), dot(SHAREO, W("p28", "entrance"), TEAL)],
  labels=[L(SHAREO, "SHAREO ENTRANCE", W("p28", "entrance"), TEAL), L(off(SHAREO, -0.17, -0.07), "UNDERGROUND STREET", W("p28", "underground"), WHITE),
          L(off(SHAREO, 0.03, 0.02), "UNDER 200 M", a + 0.4, WHITE)])
a, b = b, W("p28", "the", 3)
C("c4-below", a, b, [(SHAREO, 0.55), (SHAREO, 0.9)], **CK("T+01:09"), sites=[dot(SHAREO, None, TEAL)],
  labels=[L(off(SHAREO, -0.27, 0.11), "A TEMPORARY SHELTER", a + 0.1, WHITE), L(off(SHAREO, -0.22, -0.12), "BELOW GROUND: NO FLASH", W("p28", "shielded"), TEAL)])
a, b = b, S("p29")
C("c4-warned", a, b, [(off(SHAREO, 0, 0), 1.1), (GZ, 2.4)], **CK("T+01:13"), sites=[dot(SHAREO, None, TEAL)],
  source="City of Hiroshima study, 2007; OpenStreetMap",
  labels=[L(SHAREO, "SHAREO", None, TEAL), L(off(GZ, -0.7, 0.35), "THE STUDY WARNED", a + 0.2, AMBER), L(off(GZ, -0.65, -0.2), "HARD TO ENTER", W("p28", "hard"), WHITE),
          L(off(GZ, -0.55, -0.4), "OPEN TO LONG FIRES", W("p28", "long"), ORANGE)])
a, b = b, W("p29", "the")
C("c4-again", a, b, [(off(GZ, 0, 0), 9.0), (GZ, 4.0)], **CK("08:12"), sites=[dot(GZ, None, RED)],
  labels=[L(off(GZ, -1.5, 0.7), "THE SAME MORNING AGAIN", a + 0.2, YELLOW), L(off(GZ, -1.3, -0.7), "NOW WITH A WARNING", W("p29", "warning") - 0.5, AMBER)])
a, b = b, S("p30")
C("c4-advice", a, b, [(off(GZ, 0.3, 0.1), 2.4), (off(GZ, 0.3, 0), 1.4)], **CK("08:12:04"), source="Japan Cabinet Secretariat; OpenStreetMap",
  labels=[L(off(GZ, -0.2, 0.22), "GET INSIDE: STURDY BUILDING", W("p29", "sturdy") - 0.3, WHITE), L(off(GZ, -0.15, -0.05), "OR GO UNDERGROUND", W("p29", "underground"), TEAL),
          L(off(GZ, -0.1, -0.24), "AWAY FROM WINDOWS", W("p29", "windows") - 0.3, YELLOW)])
a, b = b, W("p30", "hiroshima") - 0.3
C("c4-count", a, b, [(off(GZ, 0, 0), 5.0), (GZ, 8.0)], "REAL DATA", source="Japan civil protection list, Hiroshima Prefecture",
  sites=[dot(SHAREO, None, TEAL)], labels=[L(SHAREO, "SHAREO", None, TEAL), L(off(GZ, -1.8, 0.8), "BY OUR COUNT", a + 0.1, WHITE)])
a, b = b, W("p30", "and")
CARD("c4-few", "number", a, b, "REAL DATA", value="FEW HUNDRED", label="Temporary shelters in Hiroshima, by our count", color=TEAL,
     sub="Our count of the official list", source="Japan civil protection list, Hiroshima Prefecture")
a, b = b, W("p30", "they")
C("c4-dozens", a, b, [(off(GZ, 0, 0), 3.0), (GZ, 6.0)], "REAL DATA", sites=[dot(SHAREO, None, TEAL), dot(STATION, a + 1.0, TEAL)],
  source="Japan civil protection list; City of Hiroshima",
  labels=[L(SHAREO, "SHAREO", None, TEAL), L(STATION, "MAIN STATION", a + 1.0, TEAL), L(off(GZ, -2.0, 0.8), "ONLY ABOUT TWO DOZEN", a + 0.2, YELLOW), L(off(GZ, -1.8, -0.9), "HAVE USABLE UNDERGROUND", W("p30", "underground") - 0.3, TEAL)])
a, b = b, S("p31")
CARD("c4-bunkers", "stamp", b - 4.6, b, "REAL DATA", text="NOT NUCLEAR BUNKERS", line="Brief protection from a missile's blast", color=AMBER,
     source="Japan Cabinet Secretariat")
shots[-1]["start"] = round(a, 3)
a, b = b, W("p31", "a", 2)
C("c4-manual", a, b, [(a, GZ, 3.0), (W("p31", "get"), off(GZ, 0.2, 0), 1.8), (b, off(GZ, 0.3, 0), 1.3)], **CK("08:12:30"),
  source="Japan civil protection manual; OpenStreetMap",
  labels=[L(off(GZ, -0.35, 0.3), "DON'T LOOK AT THE FLASH", W("p31", "look") - 0.3, YELLOW), L(off(GZ, -0.3, 0.0), "GET BEHIND COVER", W("p31", "get"), WHITE),
          L(off(GZ, -0.25, -0.26), "PROTECT HEAD AND SKIN", W("p31", "protect"), WHITE)])
a, b = b, S("p32")
C("c4-room", a, b, [(off(GZ, 0.3, 0), 1.3), (off(GZ, 0, 0), 2.8)], **CK("08:12:40"), source="Japan civil protection manual; OpenStreetMap",
  labels=[L(off(GZ, -0.55, 0.35), "WINDOWLESS ROOM: BETTER", W("p31", "windowless"), TEAL), L(off(GZ, -0.5, -0.3), "THAN ON THE PAVEMENT", W("p31", "one"), WHITE)])
a, b = b, W("p32", "it")
C("c4-judged", a, b, [(off(GZ, 0, 0), 5.0), (GZ, 3.0)], "REAL DATA", source="City of Hiroshima study, 2007",
  labels=[L(off(GZ, -1.0, 0.45), "THE STUDY'S JUDGEMENT", a + 0.1, WHITE), L(off(GZ, -0.9, -0.45), "FAR LESS HARM, 1ST MINUTE", W("p32", "reduce") - 0.3, TEAL)])
a, b = b, S("p33") - 0.5
C("c4-reach", a, b, [(a, GZ, 4.0), (b, GZ, 13.0)], **CK("08:12:55"), sites=[dot(GZ, None, RED)],
  labels=[L(off(GZ, -3.6, 1.7), "NOT MADE SAFE", a + 0.2, AMBER), L(off(GZ, -3.2, -1.2), "THE REACH DOES NOT SHRINK", W("p32", "shrink") - 0.3, WHITE),
          L(off(GZ, -3.0, -2.6), "HOW FAR?", W("p32", "so"), YELLOW)])

# ================================================================== chapter 05: ring by ring
a = chapter("c5-card", b, "CHAPTER 05", "Ring by ring", "SIMULATION", 2.4)
b = S("p34")
C("c5-fireball", a, b, [(a, GZ, 2.6), (W("p33", "across"), GZ, 1.5), (b, GZ, 2.2)], **CK("T+00:01"), rings=[ring("fb", a + 0.3)],
  source="Scenario engine estimate",
  labels=[L(off(GZ, -0.7, -0.33), "ABOUT 360 M ACROSS", W("p33", "three"), YELLOW), L(off(GZ, -0.7, 0.34), "HIGH ABOVE THE STREETS", W("p33", "hangs"), WHITE),
          L(off(GZ, 0.2, -0.45), "NOT TOUCHING GROUND", W("p33", "touch") - 0.3, TEAL)])
a, b = b, W("p34", "stronger")
C("c5-homes", a, b, [(a, GZ, 3.0), (W("p34", "reaches"), GZ, 9.0), (b, GZ, 8.0)], **CK("T+00:04"), source="Scenario engine estimate",
  rings=[ring("fb", a - 3), ring("p5", W("p34", "reaches") - 0.5)],
  labels=[L(off(GZ, -2.6, -1.3), "MOST HOMES WOULD COLLAPSE", W("p34", "most"), RED), L(off(GZ, -2.2, 1.2), "NEARLY 9 SQ KM", W("p34", "nine"), WHITE)])
a, b = b, S("p35")
C("c5-stand", a, b, [(off(GZ, 0, 0), 4.0), (GZ, 2.0)], **CK("T+00:14"), rings=[ring("p5", a - 3)],
  source="Ring: scenario engine; 1945: US Bombing Survey",
  labels=[L(off(GZ, -0.7, 0.3), "STRONGER ONES MAY STAND", a + 0.2, WHITE), L(off(GZ, -0.6, -0.3), "1945: STANDING, NOT SAFE", W("p34", "forty-five") - 0.3, AMBER)])
a, b = b, W("p35", "the", 2)
C("c5-inside", a, b, [(a, off(GZ, 0.1, 0), 6.6), (W("p35", "about"), off(GZ, 0.2, 0.0), 5.8), (b, off(GZ, 0.2, 0.0), 5.0)], **CK("T+00:21"),
  rings=[ring("p5", a - 3)], source="OpenStreetMap; scenario engine",
  sites=[dot(CITYHALL, W("p35", "city"), WHITE), dot(CASTLE, W("p35", "castle") - 0.3, WHITE), dot(CITYHOSP, W("p35", "city", 2), WHITE)],
  labels=[L(CITYHALL, "CITY HALL: ~1 KM", W("p35", "city"), WHITE), L(CASTLE, "HIROSHIMA CASTLE: ~1 KM", W("p35", "castle") - 0.3, WHITE),
          L(CITYHOSP, "CITY HOSPITAL: ~600 M", W("p35", "city", 2), YELLOW)])
a, b = b, S("p36")
C("c5-edge", a, b, [(a, off(GZ, 0, -0.5), 5.0), (W("p35", "main") - 0.3, off(GZ, 1.0, -0.9), 6.0), (b, off(GZ, 1.2, -0.7), 6.8)], **CK("T+00:31"),
  rings=[ring("p5", a - 3)], source="OpenStreetMap; scenario engine",
  sites=[dot(REDCROSS, W("p35", "red"), WHITE), dot(STATION, W("p35", "station"), WHITE)],
  labels=[L(REDCROSS, "RED CROSS: NEAR THE EDGE", W("p35", "red"), YELLOW), L(STATION, "MAIN STATION: JUST OUTSIDE", W("p35", "station"), WHITE)])
a, b = b, W("p36", "people")
C("c5-burns", a, b, [(a, GZ, 6.0), (b, GZ, 10.0)], **CK("T+00:38"), source="Scenario engine estimate",
  rings=[ring("p5", a - 3), ring("b", W("p36", "two") - 0.3)],
  labels=[L(off(GZ, -3.4, -1.5), "IN DIRECT SIGHT OF FLASH", W("p36", "direct"), ORANGE), L(off(GZ, -3.0, 1.5), "THIRD DEGREE BURNS", W("p36", "third-degree") - 0.3, WHITE)])
a, b = b, S("p37")
C("c5-shade", a, b, [(off(GZ, 0, 0), 3.0), (GZ, 1.8)], **CK("T+00:47"), rings=[ring("b", a - 3)],
  labels=[L(off(GZ, -0.7, 0.3), "INDOORS OR IN SHADOW", a + 0.1, WHITE), L(off(GZ, -0.5, -0.3), "SHIELDED FROM THE HEAT", W("p36", "shielded") - 0.3, TEAL)])
a, b = b, W("p37", "the", 2)
C("c5-windows", a, b, [(a, GZ, 6.0), (W("p37", "about"), GZ, 22.0), (b, GZ, 20.0)], **CK("T+00:52"), source="Scenario engine estimate",
  rings=[ring("p5", a - 3), ring("b", a - 3), ring("p1", W("p37", "runs") - 0.2, 250)],
  labels=[L(off(GZ, -6.0, 3.2), "THE WIDEST RING", a + 0.3, YELLOW), L(off(GZ, 1.5, -4.8), "FLYING GLASS INJURES", W("p37", "flying"), WHITE)])
a, b = b, W("p37", "so")
C("c5-hospitals", a, b, [(a, off(GZ, 1.0, -1.4), 12.0), (b, off(GZ, 1.6, -1.8), 8.0)], **CK("T+01:02"), source="OpenStreetMap; scenario engine",
  rings=[ring("p1", a - 3, 250), ring("p5", a - 3)],
  sites=[dot(UNIV, W("p37", "university"), WHITE), dot(PREF, W("p37", "prefectural"), WHITE)],
  labels=[L(UNIV, "UNIVERSITY HOSPITAL", W("p37", "university"), WHITE), L(PREF, "PREFECTURAL HOSPITAL", W("p37", "prefectural"), WHITE)])
a, b = b, W("p37", "miyajima")
C("c5-nishi", a, b, [(off(GZ, -0.5, 0), 9.0), (off(GZ, -1.6, 0.2), 6.6)], **CK("T+01:08"), rings=[ring("p1", a - 3, 250), ring("p5", a - 3)],
  sites=[dot(NISHI, a + 0.5, WHITE)], source="OpenStreetMap; scenario engine",
  labels=[L(NISHI, "NISHI-HIROSHIMA STATION", a + 0.5, WHITE), L(off(NISHI, -0.3, -0.4), "ABOUT 2.5 KM OUT", W("p37", "two"), YELLOW)])
a, b = b, S("p38")
C("c5-miyajima", a, b, [(a, off(GZ, -3.0, -2.0), 24.0), (W("p37", "southwest"), off(GZ, -7.0, -5.5), 40.0), (b, off(GZ, -7.0, -5.5), 34.0)],
  **CK("T+01:15"), rings=[ring("p1", a - 3, 70), ring("p5", a - 3, 20)], sites=[dot(MIYAJIMA, a + 0.6, TEAL)],
  labels=[L(MIYAJIMA, "MIYAJIMA SHRINE", a + 0.6, TEAL), L(off(MIYAJIMA, 2.0, 1.2), "OUTSIDE EVERY RING", W("p37", "outside") - 0.3, WHITE)])
a, b = b, W("p38", "the", 2)
C("c5-nested", a, b, [(a, GZ, 25.0), (b, GZ, 20.0)], **CK("T+01:23"), source="Scenario engine estimate",
  rings=[ring("p5", W("p38", "collapse") - 0.3), ring("b", W("p38", "burns") - 0.2), ring("p1", W("p38", "broken") - 0.2, 250)],
  labels=[L(off(GZ, -6.0, 3.0), "ONE INSIDE ANOTHER", W("p38", "inside") - 0.3, YELLOW)])
a, b = b, S("p39")
C("c5-centre", a, b, [(a, GZ, 1.5), (W("p38", "within"), off(GZ, 0, 0.0), 0.7), (b, GZ, 0.9)], **CK("T+01:31"), source="OpenStreetMap; City of Hiroshima",
  sites=[dot(GZ, None, RED), dot(DOME, W("p38", "a-bomb"), YELLOW), dot(REST, W("p38", "rest"), YELLOW), dot(SHAREO, W("p38", "shareo"), TEAL)],
  labels=[L(DOME, "A-BOMB DOME", W("p38", "a-bomb"), YELLOW), L(REST, "REST HOUSE", W("p38", "rest"), YELLOW),
          L(SHAREO, "SHAREO", W("p38", "shareo"), TEAL), L(off(GZ, 0.03, -0.08), "INSIDE EVERY RING", W("p38", "inside") - 0.3, WHITE)])

# 300 kt: size comparison, rings only, no flash, no places
R300 = {"km": round(FX300["psi5_km"], 1), "label": "300 KT: HOMES COLLAPSE", "color": VIOLET, "angle": 40}
R1 = {"km": round(FX["psi1_km"], 1), "label": "SAME EDGE: 15 KT WINDOWS", "color": YELLOW, "angle": 245}
a, b = b, W("p39", "this")
C("c5-larger", a, b, [(a, GZ, 4.0), (W("p39", "some"), GZ, 9.0), (b, GZ, 17.0)], **CK("T+01:45", 0), rings=[ring("fb", a - 3), ring("p5", a - 3)],
  labels=[L(off(GZ, -4.8, 2.7), "ARE TODAY'S NOT LARGER?", a + 0.2, YELLOW), L(off(GZ, -5.0, -2.8), "SOME CARRY ~300 KT", W("p39", "three"), VIOLET)],
  source="Published estimates; yields are classified")
a, b = b, S("p40")
CARD("c5-size", "stamp", a, b, "SIMULATION", text="NOT A SECOND BOMB", line="Size comparison: 300 kt, rings only", color=VIOLET)
a, b = b, W("p40", "distance")
C("c5-compare", a, b, [(a, GZ, 14.0), (W("p40", "reaches"), GZ, 24.0), (b, GZ, 23.0)], caption="SIZE COMPARISON, 300 kt",
  rings=[dict(R1, t=a + 0.5), dict(R300, t=W("p40", "most") - 0.15), ring("p5", a - 3, 118, "15 KT: HOMES")],
  source="Scenario engine estimate",
  labels=[L(off(GZ, -6.5, 3.2), "20 TIMES THE YIELD", a + 0.2, VIOLET)])
a, b = b, S("p41")
CARD("c5-bars", "bars", a, b, "SIMULATION", title="Rings only: 20x the yield, not 20x as far", sub="Ring radius, scenario engine estimate",
     bars=[{"label": "15 kt: most homes collapse", "value": FX["psi5_km"], "display": f"{FX['psi5_km']:.1f} KM", "color": RED},
           {"label": "300 kt: most homes collapse", "value": FX300["psi5_km"], "display": f"{FX300['psi5_km']:.1f} KM", "color": VIOLET},
           {"label": "15 kt: windows break", "value": FX["psi1_km"], "display": f"{FX['psi1_km']:.1f} KM", "color": YELLOW}])
a, b = b, W("p41", "it")
C("c5-back", a, b, [(a, GZ, 26.0), (b, GZ, 20.0)], **CK("T+02:00"), rings=ALL(a),
  labels=[L(off(GZ, -4.0, 1.9), "BACK TO 15 KILOTONS", a + 0.2, YELLOW), L(off(GZ, -3.8, -1.9), "EVERY RING THE SAME SIZE", W("p41", "change") - 0.3, WHITE)])
a, b = b, S("p42") - 0.5
C("c5-stands", a, b, [(a, off(GZ, 0.2, 0), 3.4), (W("p41", "how"), off(GZ, 0, 0), 2.0), (b, GZ, 3.0)], **CK("T+02:08"), rings=[ring("p5", a - 3)],
  labels=[L(off(GZ, -0.7, 0.35), "WHAT STANDS INSIDE", a + 0.3, WHITE), L(off(GZ, -0.6, -0.35), "MORE PEOPLE BY DAY?", W("p41", "people"), YELLOW)])

# ================================================================== chapter 06: the day after
a = chapter("c6-card", b, "CHAPTER 06", "The day after", "SIMULATION", 2.6)


def AFTER(a):
    """the three lasting rings (no fireball a day later)"""
    return [ring(k, a - 3) for k in ("p5", "b", "p1")]


def arrow(start_km, end_km, half=0.22):
    """flat arrow pointing northwest, a polygon outline; it shows the chosen wind only, not a plume"""
    u, v = (-0.7071, 0.7071), (0.7071, 0.7071)
    def p(d, s):
        return off(GZ, u[0] * d + v[0] * s, u[1] * d + v[1] * s)
    return [p(start_km, half), p(end_km - 1.0, half), p(end_km - 1.0, 3 * half), p(end_km, 0), p(end_km - 1.0, -3 * half),
            p(end_km - 1.0, -half), p(start_km, -half)]


WIND = [{"points": arrow(1.6, 5.6), "color": "#AAB6C4"}]
b = W("p42", "smoke")
C("c6-reach", a, b, [(a, GZ, 26.0), (b, GZ, 20.0)], **CK("T+00:30:00", 60), rings=AFTER(a),
  labels=[L(off(GZ, -4.2, 2.0), "AS FAR AS THESE RINGS", W("p42", "rings") - 0.3, YELLOW), L(off(GZ, -3.8, -2.2), "THE HARM DOES NOT STOP", W("p42", "stop") - 0.3, WHITE)])
a, b = b, S("p43")
C("c6-wind", a, b, [(GZ, 13.0), (off(GZ, -1.8, 1.6), 19.0)], **CK("T+00:45:00", 60), rings=[ring("p5", a - 3), ring("p1", a - 3, 140)], outlines=WIND,
  labels=[L(off(GZ, -5.0, 4.2), "WIND WE CHOSE: NORTHWEST", a + 0.5, WHITE), L(off(GZ, -7.0, 0.3), "SMOKE, DUST, ASH", a + 0.2, MUTED)])
a, b = b, W("p43", "the", 3)
CARD("c6-air", "split", a, b, "SIMULATION", left={"title": "Burst in the air", "sub": "Little local fallout", "color": TEAL, "kind": "airburst"},
     right={"title": "On the ground", "sub": "Far more fallout", "color": AMBER, "kind": "groundburst"})
a, b = b, W("p43", "in", 2)
C("c6-cover", a, b, [(off(GZ, -1.6, 1.4), 11.0), (off(GZ, -1.6, 1.4), 13.0)], **CK("T+01:00:00", 60), outlines=WIND, sites=[dot(GZ, None, RED)],
  source="Japan civil protection manual; OpenStreetMap",
  labels=[L(off(GZ, 0.1, -0.1), "HIROSHIMA", None, WHITE), L(off(GZ, -0.9, -1.2), "TAKE COVER", W("p43", "take"), YELLOW),
          L(off(GZ, -2.0, 2.6), "STAY OUT OF THE DOWNWIND PATH", W("p43", "stay"), WHITE)])
a, b = b, S("p44")
C("c6-blackrain", a, b, [(off(GZ, -1.5, 1.6), 13.0), (off(GZ, -2.0, 2.2), 18.0)], "REAL HISTORY", source="Japan Times; nippon.com; OpenStreetMap",
  sites=[dot(GZ, None, RED)], outlines=[{"points": arrow(0.8, 6.0, 0.3), "color": "#AAB6C4"}],
  labels=[L(off(GZ, 0.15, -0.2), "HIROSHIMA", None, WHITE), L(off(GZ, -1.7, 2.6), "1945: BLACK RAIN FELL", a + 0.6, WHITE),
          L(off(GZ, -4.3, 4.6), "NORTHWEST OF THE CITY", W("p43", "northwest") - 0.3, TEAL)])
a, b = b, W("p44", "the", 2)
C("c6-line", a, b, [(off(GZ, 0, 0), 4.0), (GZ, 2.0)], **CK("T+01:05:00", 0), sites=[dot(GZ, None, RED)],
  labels=[L(off(GZ, -0.7, 0.3), "HELP STOPS AT A LINE", W("p44", "help"), AMBER)])
a, b = b, W("p44", "least")
CARD("c6-500", "number", a, b, "REAL DATA", value="500 M", label="Study: no rescuers this close for an hour or more", color=AMBER,
     sub="Estimate: City of Hiroshima study, 2007, 16 kilotons", source="City of Hiroshima study, 2007, 16 kilotons")
a, b = b, S("p45")
C("c6-cityhosp", a, b, [(a, off(GZ, 0.1, 0.1), 3.4), (W("p44", "inside"), off(CITYHOSP, -0.2, -0.1), 1.8), (b, off(GZ, 0.2, 0), 5.0)], **CK("T+01:10:00", 60),
  rings=[ring("p5", a - 3)], sites=[dot(CITYHOSP, None, WHITE), dot(GZ, None, RED)],
  labels=[L(CITYHOSP, "CITY HOSPITAL: ~600 M", a + 0.3, YELLOW), L(off(CITYHOSP, -0.35, -0.3), "WHERE HOMES COLLAPSE", W("p44", "inside"), RED)])
a, b = b, W("p45", "the", 3)
C("c6-beds", a, b, [(off(GZ, 0, 0), 4.0), (GZ, 9.0)], **CK("T+03:00:00", 60), rings=[ring("p5", a - 3), ring("p1", a - 3, 250)],
  labels=[L(off(GZ, -3.0, 1.4), "BEDS NEEDED", a + 0.2, WHITE), L(off(GZ, -2.8, -1.5), "BEYOND THE WORST DAMAGE", W("p45", "beyond"), YELLOW)])
a, b = b, W("p45", "found")
C("c6-far", a, b, [(off(GZ, 1.0, -1.0), 10.0), (off(GZ, 1.8, -2.2), 8.0)], **CK("T+06:00:00", 60), rings=[ring("p5", a - 3), ring("p1", a - 3, 250)],
  sites=[dot(UNIV, None, WHITE), dot(PREF, None, WHITE)], source="OpenStreetMap; scenario engine",
  labels=[L(UNIV, "UNIVERSITY HOSPITAL", a + 0.2, WHITE), L(PREF, "PREFECTURAL HOSPITAL", a + 0.8, WHITE),
          L(off(PREF, -3.0, 0), "AMONG BROKEN WINDOWS", W("p45", "broken"), YELLOW)])
a, b = b, S("p46")
CARD("c6-burnbeds", "number", a, b, "REAL DATA", value="FEW HUNDRED", label="Severe burn ICU beds in Japan, one survey", color=AMBER,
     sub="One survey", source="Peer-reviewed survey of burn facilities")
a, b = b, W("p46", "in", 2)
C("c6-fail", a, b, [(GZ, 3.0), (off(GZ, 0.2, 0), 6.0)], **CK("T+12:00:00", 600), rings=[ring("p5", a - 3)],
  labels=[L(off(GZ, -1.7, 0.95), "WE ASSUME THESE FAIL", a + 0.2, YELLOW), L(off(GZ, -1.6, 0.4), "POWER", W("p46", "power"), WHITE),
          L(off(GZ, -1.6, 0.0), "WATER", W("p46", "water"), WHITE), L(off(GZ, -1.6, -0.4), "PHONES", W("p46", "phones"), WHITE),
          L(off(GZ, -1.6, -0.8), "TRAINS", W("p46", "trains"), WHITE)])
a, b = b, W("p46", "but")
C("c6-1945", a, b, [(off(GZ, 0, 0), 9.0), (GZ, 4.0)], "REAL HISTORY", source="US Strategic Bombing Survey; OpenStreetMap",
  labels=[L(off(GZ, -1.6, 0.75), "IN 1945", a + 0.2, YELLOW), L(off(GZ, -1.5, -0.7), "POWER: MOSTLY NEXT DAY", W("p46", "power"), WHITE)])
a, b = b, W("p46", "that")
CARD("c6-phones", "bars", a, b, "REAL HISTORY", title="1945: power next day, phones by 15 August", sub="US Strategic Bombing Survey",
     bars=[{"label": "Power, most surviving areas", "value": 1, "display": "NEXT DAY", "color": TEAL},
           {"label": "Telephones", "value": 9, "display": "15 AUGUST", "color": AMBER}], source="US Strategic Bombing Survey, 1946")
a, b = b, S("p47")
C("c6-noforecast", a, b, [(off(GZ, 0, 0), 4.0), (GZ, 7.0)], **CK("T+18:00:00", 600), rings=[ring("p5", a - 3)],
  labels=[L(off(GZ, -2.3, 1.1), "NO FORECAST FOR TODAY", a + 0.1, AMBER)])
a, b = b, W("p47", "the")
C("c6-outside", a, b, [(a, GZ, 12.0), (b, GZ, 34.0)], **CK("T+24:00:00", 600), rings=[ring("p5", a - 3), ring("p1", a - 3, 250)],
  labels=[L(off(GZ, -12, 6), "HELP FROM OUTSIDE", W("p47", "help"), YELLOW)])
a, b = b, S("p48")
C("c6-beyond", a, b, [(off(GZ, 0, 0), 30.0), (GZ, 16.0)], "REAL DATA", source="City of Hiroshima study, 2007, 16 kilotons",
  labels=[L(off(GZ, -5.5, 2.7), "THE STUDY CONCLUDED", a + 0.2, WHITE), L(off(GZ, -5.0, -0.5), "RESPONSE BEYOND", W("p47", "beyond"), AMBER),
          L(off(GZ, -5.0, -2.4), "WHAT AUTHORITIES COULD DO", W("p47", "authorities"), AMBER)])
a, b = b, W("p48", "assumed")
C("c6-notoll", a, b, [(GZ, 6.0), (GZ, 3.5)], **CK("T+25:00:00", 60), sites=[dot(GZ, None, RED)],
  labels=[L(off(GZ, -1.2, 0.55), "NO DEATH TOLL OF OUR OWN", a + 0.2, WHITE)])
a, b = b, W("p48", "it")
CARD("c6-assume", "text", a, b, "REAL DATA", size=72, color=YELLOW, source="City of Hiroshima, 2007",
     lines=["City of Hiroshima study, 2007, 16 kilotons", "It assumed most people were already inside sturdy buildings"])
a, b = b, W("p48", "and", 2)
CARD("c6-dead", "number", a, b, "REAL DATA", value="~66,000", label="Early deaths: City study estimate, 2007", color=WHITE,
     sub="City of Hiroshima study, 2007, 16 kilotons", source="City of Hiroshima study, 2007, 16 kilotons")
a, b = b, S("p49")
CARD("c6-hurt", "number", a, b, "REAL DATA", value="200,000+", label="Injured: City study minimum, 2007", color=WHITE,
     sub="City of Hiroshima study, 2007, 16 kilotons", source="City of Hiroshima study, 2007, 16 kilotons")
a, b = b, W("p49", "the")
C("c6-study", a, b, [(a, off(GZ, -0.5, 0.3), 9.0), (b, GZ, 20.0)], **CK("T+26:00:00", 60), rings=AFTER(a), outlines=WIND,
  labels=[L(off(GZ, 3.6, 3.6), "THE CITY'S CONCLUSION", a + 0.3, WHITE), L(off(GZ, -5.5, -2.8), "NOT PROTECTED", W("p49", "protected"), AMBER)])
a, b = b, S("p50")
C("c6-prevent", a, b, [(off(GZ, 0, 0), 6.0), (GZ, 21.0)], **CK("T+27:00:00", 60), rings=AFTER(a), caption="City of Hiroshima, 2007: the only way is to prevent one",
  source="Rings: scenario engine estimate")

add(id="end", type="endslate", start=S("p50"), end=END, tag="",
    title="THE LAUNCH ORDER", line="A president orders a nuclear launch. Can anyone say no?")

# ------------------------------------------------------------------ vertical Shorts: per-shot overrides
# ("short" keys are read by studio/shorts.py only; the long video ignores them. Times are shot-local seconds.)
def short(sid, **kw):
    next(x for x in shots if x["id"] == sid).setdefault("short", {}).update(kw)


def shot(sid):
    return next(x for x in shots if x["id"] == sid)


def vcity(sid, cam, labels, **kw):
    """a card replaced by a city view in 9:16, so the map stays on screen"""
    x = shot(sid)
    d = round(x["end"] - x["start"], 2)
    short(sid, type="city", city="hiroshima", gz=GZ, view={"center": GZ, "widthKm": cam[0]},
          camera=[{"t": 0, "center": GZ, "widthKm": cam[0]}, {"t": d, "center": GZ, "widthKm": cam[1]}],
          sites=[dot(GZ, None, RED)], labels=labels + [L([0.0, 0.0], MUTE)], **{"rings": [], **kw})


# s1
short("c5-larger", labels=[dict(l, text="ARE BOMBS BIGGER NOW?") if l["text"] == "ARE TODAY'S NOT LARGER?" else l
                           for l in shot("c5-larger")["labels"]])
vcity("c5-size", [5.0, 7.0], [L(off(GZ, -0.9, 0.9), "NOT A SECOND BOMB", None, VIOLET),
                              L(off(GZ, -0.9, -0.9), "300 KT: SIZE ONLY", 0.6, WHITE)],
      rings=[ring("p5", -3)])
short("c5-bars", type="number", value="4.5 KM", label="300 kt: homes collapse. 15 kt: windows break", color=YELLOW,
      sub=None, source="Scenario engine estimate")
short("c5-stands", rings=[dict(r, angle=180) for r in shot("c5-stands")["rings"]])

# s2
short("c4-count", sites=[dot(GZ, None, RED), dot(SHAREO, None, TEAL)], source="Japan civil protection list",
      labels=[L(off(GZ, -1.2, 0.9), "WHERE ARE THE SHELTERS?", None, WHITE), L(GZ, "HIROSHIMA \u00b7 SIM TARGET", None, RED),
              L(SHAREO, "SHAREO UNDERGROUND MALL", None, TEAL), L([0.0, 0.0], MUTE)])
short("c4-few", source="Japan civil protection list", label="Temporary shelters, by our count")
for sid in ("c4-manual", "c4-room"):
    short(sid, source="Civil protection manual; OpenStreetMap")
short("c4-dozens", source="Japan civil protection list")
vcity("c4-bunkers", [3.4, 5.0], [L(off(GZ, -0.6, 0.6), "NOT NUCLEAR BUNKERS", None, AMBER),
                                 L(off(GZ, -0.6, -0.6), "BRIEF BLAST COVER ONLY", 0.5, WHITE)],
      source="Japan Cabinet Secretariat")

# s3
short("c6-line", labels=[L(GZ, "HIROSHIMA \u00b7 SIM TARGET", None, RED)]
      + [l for l in shot("c6-line")["labels"]])
short("c6-500", label="No rescuers this close for 1 hour+", sub="Estimate for a 16 kiloton burst",
      source="City of Hiroshima study, 2007")
short("c6-burnbeds", label="Severe burn ICU beds in Japan")

# ------------------------------------------------------------------ audio, banner, episode
booms = sorted(round(s["start"] + s["flashT"], 2) for s in shots if s.get("flashT") is not None)
b0 = round(min(FL + 0.08 - 0.3, W("p01", "simulation") - 0.3), 2)
episode = {"slug": EP.name, "fps": 60, "width": 1920, "height": 1080, "durationSeconds": END,
           "narration": f"episodes/{EP.name}/narration.wav",
           "banner": {"start": b0, "end": round(b0 + 3.5, 2), "line": "BUILT FROM PUBLISHED MODELS"},
           "musicPlan": [
               {"src": "bed_tense.mp3", "from": 0, "to": S("p05") + 1, "loop": [3, 92], "gain_db": -15},
               {"src": "bed.mp3", "from": S("p05") - 1, "to": S("p20") + 1, "loop": [2, 174], "gain_db": -17},
               {"src": "bed_tense.mp3", "from": S("p20") - 1, "to": END, "loop": [3, 92], "gain_db": -15},
           ],
           "sfxPlan": [{"src": "impact.mp3", "t": round(s["start"] + 0.15, 2), "gain_db": -10} for s in shots if s["type"] == "chapter"]
                    + [{"src": "whoosh.mp3", "t": round(max(0, s["start"] - 0.4), 2), "gain_db": -14} for s in shots if s["type"] == "stamp"]
                    + [{"src": "boom.mp3", "t": t, "gain_db": -5} for t in booms],
           "attribution": "Maps: Natural Earth (public domain); OpenStreetMap contributors (ODbL) via OpenFreeMap and OpenMapTiles. Narration: AI-generated.",
           "shots": shots}
(EP / "episode.json").write_text(json.dumps(episode, indent=1, ensure_ascii=False), encoding="utf-8")
prev = 0
for s in shots:
    flag = "" if abs(s["start"] - prev) < 0.01 else f"  <-- gap/overlap {s['start'] - prev:+.2f}"
    dur = s["end"] - s["start"]
    flag += "  <-- SHORT" if dur < 1.5 else ""
    flag += "  <-- LONG" if dur > (8 if s["start"] < 90 else 12) and s["type"] != "endslate" else ""
    print(f"{s['id']:16} {s['type']:9} {s['start']:7.1f} {s['end']:7.1f} {dur:5.1f}{flag}")
    prev = s["end"]
print(len(shots), "shots,", END, "s")
