"""Director pass for episode 046: the whole US arsenal that can leave, one order, one direction.
Cold open: a missile reaching the real silo near Yasny and the flash (under the banner), then back to the order.
Real data and history, then one simulated order followed leg by leg, the hero warhead ring by ring, and the day after.
Clocks are minutes since the order (engine minute 0 is the first launch, 5 minutes after the order). The scenario's t0 date
is used for lighting only and never appears. Colours: US blue, Russia amber, China violet, red only for strikes, rings and SIMULATION.
Aim points are roughly placed: they are labelled as bases and fields, never as city strikes. No Moscow aim point, no toll.
"""
import json
import math
from pathlib import Path

EP = Path(__file__).parent
ROOT = EP.parent.parent
timing = json.load(open(EP / "narration" / "timing.json", encoding="utf-8"))
sc = json.load(open(EP / "scenario.computed.json", encoding="utf-8"))
WORDS = json.load(open(EP / "narration" / "words.json", encoding="utf-8"))
U = {u["id"]: u for u in timing["units"]}
RED, AMBER, ORANGE, WHITE, YELLOW, BLUE, PALE, MUTED = (
    "#FF3B3B", "#F2B01E", "#FF7A1A", "#FFFFFF", "#FFD23F", "#6EA8FF", "#A9C8FF", "#8FA0B5")
CHINA = "#C9A0FF"
SUN = sc["sun"]
STR = {s["id"]: s for s in sc["strikes"]}
FX = STR["hero-silo1a"]["effects"]
END = round(max(w["end"] for w in WORDS) + 10, 2)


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


def T(sid):
    return [STR[sid]["target_lon"], STR[sid]["target_lat"]]


# ------------------------------------------------------------------ places [lon, lat]
GZ = T("hero-silo1a")
YASNY, ORENBURG = [59.873, 51.037], [55.10, 51.77]
WARREN, MINOT, MALM = [-104.87, 41.13], [-101.36, 48.42], [-111.19, 47.50]
BANGOR, KINGSBAY = [-122.71, 47.72], [-81.53, 30.78]
WHITEMAN, BARKSDALE = [-93.55, 38.73], [-93.66, 32.50]
DC, WHITEHOUSE, PENTAGON = [-77.03, 38.895], [-77.0365, 38.8977], [-77.0560, 38.8710]
SUBN, SUBP = [0.0, 68.0], [175.0, 45.0]
MOSCOW, ANDOYA = [37.62, 55.75], [16.0, 69.3]
GAD, SEV, VIL, PLE = T("sub-gadzhiyevo"), T("sub-severomorsk"), T("sub-vilyuchinsk"), T("sub-plesetsk")
KOZ, TAT, UZH, DOM = T("koz-field"), T("tat-field"), T("uzh-field"), T("dom-field")
ENG, UKR = T("sub-engels"), T("sub-ukrainka")
TEY, YOS, NT, NSK, BAR, IRK = (T(k) for k in ("tey-gar", "yos-gar", "nt-gar", "nsk-gar", "bar-gar", "irk-gar"))
US, RU, KZ, NO, CN, CA = "840", "643", "398", "578", "156", "124"

CITY = json.load(open(ROOT / "video" / "public" / "city" / "yasny-silo.json", encoding="utf-8"))
MUTE = " ".join(p["name"] for p in CITY["places"] if not p["name"].isascii() or p["name"] in ("Komarovsky", "Üşqatty"))
OSM = "Map: OpenStreetMap contributors"
VILLAGES = [p["at"] for p in CITY["places"] if p["name"] in ("Mozharovka", "Ashchebutak", "Luzhki", "Arkhangelskoe", "Elenovka", "Kumak")]
NB = "Bulletin Nuclear Notebook 2026"

shots = []


def L(at, text, t=None, color=WHITE, until=None):
    d = {"at": at, "text": text, "color": color}
    if t is not None:
        d["t"] = t
    if until is not None:
        d["until"] = until
    return d


def mk(at, label=None, t=None, color=WHITE, kind="dot", size=7):
    d = {"at": at, "kind": kind, "color": color, "size": size}
    if label:
        d["label"] = label
    if t is not None:
        d["t"] = t
    return d


def hi(iso, color):
    return {"iso": iso, "color": color}


HUS, HRU, HKZ, HNO = hi(US, BLUE), hi(RU, AMBER), hi(KZ, "#C8D2DC"), hi(NO, "#C8D2DC")


def st(*names):
    """faint state names so the plains are never a blank field"""
    at = {"MONTANA": [-109.6, 45.8], "NORTH DAKOTA": [-100.3, 46.7], "SOUTH DAKOTA": [-100.3, 44.3], "WYOMING": [-107.5, 43.3],
          "NEBRASKA": [-99.8, 41.5], "COLORADO": [-105.5, 39.0], "IDAHO": [-114.6, 44.2], "MINNESOTA": [-94.5, 46.0],
          "KANSAS": [-98.4, 38.5], "TEXAS": [-99.3, 31.5], "OKLAHOMA": [-97.5, 35.5], "MISSOURI": [-92.5, 38.3], "LOUISIANA": [-92.4, 31.2]}
    return [L(at[n], n, None, MUTED) for n in names]


def north(t0, bases=(MALM, MINOT, WARREN), km=900):
    """dashed launch lines heading north out of the silo bases"""
    return [line(x, off(x, 0, km), t0 + 0.4 * i, t0 + 0.4 * i + 2.5, BLUE, 3, True) for i, x in enumerate(bases)]


def arc(a, b, t0, t1, color=BLUE, loft=0.14, width=3):
    return {"from": a, "to": b, "t0": t0, "t1": t1, "color": color, "loft": loft, "width": width}


def line(a, b, t0=None, t1=None, color=BLUE, width=4, dashed=False):
    d = {"from": a, "to": b, "color": color, "width": width, "dashed": dashed}
    if t0 is not None:
        d["t0"], d["t1"] = t0, t1
    return d


def fl(at, t, radius=14):
    return {"at": at, "t": t, "radius": radius}


def localise(kw, a, b):
    """timed items are written in absolute seconds; shots want shot-local seconds"""
    out = {}
    for key, items in kw.items():
        if isinstance(items, list):
            res = []
            for it in items:
                if isinstance(it, dict):
                    it = dict(it)
                    if key in ("labels", "cities", "markers") and "t" in it and it["t"] > b - 1.2:
                        print(f"LATE {key} {it.get('text') or it.get('label')} {it['t']:.1f} in {a:.1f}-{b:.1f}")
                        it["t"] = b - 1.3
                    for k in ("t", "t0", "t1"):
                        if k in it:
                            it[k] = round(it[k] - a, 2)
                            if k == "t" and key in ("labels", "cities", "markers") and it[k] <= 0.02:
                                del it[k]
                res.append(it)
            out[key] = res
        elif key == "burst":
            out[key] = dict(items, t=round(items["t"] - a, 2))
        else:
            out[key] = items
    return out


def add(sid, kind, a, b, tag, **kw):
    shots.append(dict(id=sid, type=kind, start=round(a, 3), end=round(b, 3), tag=tag, **kw))


def _keys(a, b, cam, n):
    if len(cam[0]) == n:
        return [round(c[0] - a, 2) for c in cam]
    return [round((b - a) * i / (len(cam) - 1), 2) for i in range(len(cam))]


def R(sid, a, b, cam, tag="SIMULATION", **kw):
    """region shot, cam = [(center, widthKm)] or [(absT, center, widthKm)]"""
    ks = [{"t": max(0, t), "center": c[-2], "widthKm": c[-1]} for t, c in zip(_keys(a, b, cam, 3), cam)]
    add(sid, "region", a, b, tag, view={"center": ks[0]["center"], "widthKm": ks[0]["widthKm"]}, camera=ks, **localise(kw, a, b))


def CT(sid, a, b, cam, tag="SIMULATION", city="yasny-silo", gz=GZ, rings=(), flash=None, **kw):
    ks = [{"t": max(0, t), "center": c[-2], "widthKm": c[-1]} for t, c in zip(_keys(a, b, cam, 3), cam)]
    kw["labels"] = list(kw.get("labels", []))
    kw = localise(dict(kw, rings=list(rings)), a, b)
    if city == "yasny-silo":
        kw["labels"].append(L([0.0, 0.0], MUTE))
        kw.setdefault("roadTone", 3.0)
        kw["sites"] = list(kw.get("sites", [])) + [{"at": x, "color": MUTED} for x in VILLAGES]
    if flash is not None:
        kw["flashT"] = round(flash - a, 2)
    add(sid, "city", a, b, tag, city=city, gz=gz, view={"center": ks[0]["center"], "widthKm": ks[0]["widthKm"]},
        camera=ks, **kw)


def G(sid, a, b, cam, tag="SIMULATION", **kw):
    """globe shot, cam = [(lat, lon, scale)] or [(absT, lat, lon, scale)]"""
    ks = [{"t": max(0, t), "lat": c[-3], "lon": c[-2], "scale": c[-1]} for t, c in zip(_keys(a, b, cam, 4), cam)]
    kw.setdefault("sun", SUN if tag == "SIMULATION" else {"lat": 15, "lon": ks[0]["lon"] - 25})
    add(sid, "globe", a, b, tag, camera=ks, **localise(kw, a, b))


def chapter(sid, pid, kicker, title, tag, d=3.0):
    a = round(S(pid) - 0.7, 3)
    add(sid, "chapter", a, a + d, tag, kicker=kicker, title=title)
    return round(a + d, 3)


def ch(pid):
    return round(S(pid) - 0.7, 3)


def ring(km, label, color, t, angle):
    return {"km": km, "label": label, "color": color, "t": t, "angle": angle}


FB_KM, P20_KM, P5_KM = round(FX["fireball_km"], 2), round(FX["psi20_km"], 2), round(FX["psi5_km"], 1)
TH_KM, P1_KM = round(FX["thermal3_km"], 1), round(FX["psi1_km"], 1)


def FB(t):
    return ring(FB_KM, "FIREBALL RADIUS", WHITE, t, 310)


def P5(t):
    return ring(P5_KM, "HOUSES COLLAPSE", RED, t, 55)


def TH(t):
    return ring(TH_KM, "3RD-DEGREE BURNS", ORANGE, t, 130)


def P1(t):
    return ring(P1_KM, "WINDOWS BREAK", YELLOW, t, 240)


# ------------------------------------------------------------------ clock: seconds since the order
def fmt(v):
    v = int(round(v))
    return f"T+{v // 3600:02d}:{v % 3600 // 60:02d}:{v % 60:02d}" if v >= 3600 else f"T+{v // 60:02d}:{v % 60:02d}"


def CK(v, rate=1):
    return {"clock": fmt(v), "clockLabel": "SINCE THE ORDER (SIM)", "clockRate": rate}


# ================================================================== cold open: the flash first, then back
FL = 5.2
G("open-approach", 0.0, FL, [(58, 40, 900), (54, 55, 1700)], **CK(34 * 60 - FL), highlight=[HRU, HKZ],
  arcs=[arc(WARREN, GZ, -24.0, FL - 0.05, RED, 0.12, 4)],
  markers=[mk(GZ, "SILO NEAR YASNY", None, RED, "target", 9), mk(MOSCOW, "MOSCOW", 1.4, MUTED), mk([68, 47], "KAZAKHSTAN", 2.6, MUTED)])
CT("open-flash", FL, ch("p02"), [(FL, GZ, 14.0), (FL + 2.1, off(GZ, 10, 2), 56.0), (ch("p02"), off(GZ, 11, 2), 62.0)], flash=FL + 0.05,
   **CK(34 * 60), rings=[FB(FL + 0.25), P5(FL + 1.3), TH(W("p01", "happened"))], source=OSM,
   labels=[L(off(GZ, 0, -2.2), "REAL SILO NEAR YASNY", FL + 0.8, WHITE), L(YASNY, "TOWN OF YASNY", W("p01", "simulation"), AMBER),
           L(off(GZ, -6.5, 3.5), "HYPOTHETICAL STRIKE", W("p01", "and"), YELLOW)])
a, b = ch("p02"), W("p02", "orders") + 0.1
G("open-earlier", a, b, [(48, -100, 800), (44, -92, 1250)], **CK(0, 0), highlight=[HUS],
  markers=[mk(DC, "AN ORDER", W("p02", "in"), YELLOW, "target", 9), mk(WARREN, None, W("p02", "in"), BLUE, "base", 6),
           mk(MINOT, None, W("p02", "in") + 0.2, BLUE, "base", 6), mk(MALM, None, W("p02", "in") + 0.4, BLUE, "base", 6),
           mk(BANGOR, None, W("p02", "in") + 0.6, PALE, "sub", 6)])
a, b = b, W("p02", "submarines")
R("open-doors", a, b, [([-106.0, 44.8], 2500), ([-106.0, 44.8], 2200)], lines=north(W("p02", "open")), highlight=[HUS], **CK(300),
  cities=[mk(MALM, "SILO DOORS OPEN", W("p02", "doors"), BLUE, "base", 10), mk(MINOT, "NORTH DAKOTA", W("p02", "go"), BLUE, "base", 10),
          mk(WARREN, "WYOMING", W("p02", "everything"), BLUE, "base", 10)],
  rings=[{"at": x, "km": 120, "color": BLUE, "t": W("p02", "open") + 0.2 * i} for i, x in enumerate((MALM, MINOT, WARREN))])
a, b = b, S("p03")
G("open-subs", a, b, [(50, -40, 700), (58, -5, 950)], **CK(900, 0), highlight=[HUS],
  arcs=[arc(SUBN, GAD, W("p02", "fire"), W("p02", "fire") + 3.5, PALE, 0.1)],
  markers=[mk(SUBN, "SUBMARINES FIRE", None, PALE, "sub", 9), mk([-40, 45], "THE OCEAN", W("p02", "from"), WHITE, "ring", 2)])
a, b = b, W("p03", "some")
G("open-order-of-arrival", a, b, [(62, 0, 750), (65, 20, 950)], **CK(900, 60), highlight=[HRU, HUS],
  arcs=[arc(SUBN, GAD, a - 1.0, W("p03", "first"), PALE, 0.1), arc(MALM, TEY, a - 6.0, b + 4.0, BLUE, 0.16)],
  flashes=[fl(GAD, W("p03", "land"), 16), fl(SEV, W("p03", "first") + 0.1, 16)],
  markers=[mk(SUBN, "SUBMARINE WARHEADS", W("p03", "submarines"), PALE, "sub", 8), mk(TEY, "SILO MISSILES, IN FLIGHT", W("p03", "later"), BLUE, "ring", 4),
           mk(GAD, "THEY LAND FIRST", W("p03", "warheads"), YELLOW, "target", 8)])
a, b = b, W("p03", "when")
G("open-nextday", a, b, [(62, -100, 700), (74, -60, 850)], **CK(20.5 * 3600, 0), highlight=[HUS, HRU],
  arcs=[arc(MINOT, [-20, 79], a, a + 3.0, PALE, 0.04, 3)],
  markers=[mk(MINOT, "BOMBERS", None, PALE, "base", 9), mk([-60, 77], "NOT UNTIL THE NEXT DAY", W("p03", "next"), YELLOW, "ring", 3)])
a, b = b, ch("p04")
R("open-left", a, b, [([62.0, 62.0], 7200), ([68.0, 60.0], 5600)], highlight=[HRU],
  cities=[mk(x, None, a + 0.25 * i, AMBER, "dot", 7) for i, x in enumerate((TEY, UZH, IRK, TAT))],
  labels=[L([60, 66], "AFTER THE LAST WARHEAD", None, WHITE), L([75, 58], "WHAT IS LEFT TO FIRE BACK?", W("p03", "what"), YELLOW)])

# ================================================================== chapter 01: what can actually leave
a = chapter("c1-card", "p04", "CHAPTER 01", "What can actually leave", "REAL DATA")
b = W("p04", "analysts")
R("c1-target", a, b, [([60.0, 52.0], 3000), (W("p04", "kazakhstan"), [59.5, 50.5], 1700), (b, [59.5, 50.8], 1300)], "REAL DATA",
  highlight=[HRU, HKZ], source="russianforces.org; OpenStreetMap",
  cities=[mk(GZ, "THE SILO", W("p04", "silo"), RED, "target", 9), mk(YASNY, "NEAR YASNY", W("p04", "yasny"), AMBER, "dot", 5),
          mk(ORENBURG, "ORENBURG", a + 0.3, MUTED)],
  labels=[L([55.0, 52.8], "RUSSIA", W("p04", "southern"), AMBER), L([62.5, 48.3], "KAZAKHSTAN", W("p04", "kazakhstan"), WHITE)])
a, b = b, S("p05")
CT("c1-steppe", a, b, [(off(GZ, 11, 2), 66.0), (off(GZ, 11, 2), 50.0)], "REAL DATA", roadTone=4.5, rings=[ring(10, "FROM THE SILO", MUTED, a + 0.3, 300)], source="russianforces.org, 2025-11-28; OpenStreetMap",
   labels=[L(off(GZ, 0, -1.2), "LAUNCH SILO, OPEN STEPPE", a + 0.1, WHITE), L(off(GZ, 0, 2.2), "LINKED TO TEST LAUNCHES", W("p04", "link"), YELLOW), L(YASNY, "TOWN OF YASNY", a + 0.2, AMBER)],
   sites=[{"at": GZ, "color": AMBER}, {"at": YASNY, "color": AMBER}])
a, b = b, W("p05", "it", 3)
CT("c1-unknown", a, b, [(GZ, 26.0), (off(GZ, 3, 0), 38.0)], "REAL DATA", source=OSM,
   rings=[ring(2, "FROM THE SILO", MUTED, a + 0.3, 300), ring(5, "FROM THE SILO", MUTED, W("p05", "nobody"), 60), ring(10, "FROM THE SILO", MUTED, W("p05", "today"), 120)],
   labels=[L(off(GZ, 0, -0.9), "A REAL SILO", W("p05", "real"), WHITE), L(off(GZ, 0, 1.1), "MISSILE TODAY? NOT KNOWN", W("p05", "whether"), YELLOW)],
   sites=[{"at": GZ, "color": AMBER}])
a, b = b, S("p06")
CT("c1-choice", a, b, [(off(GZ, 11, 2), 62.0), (off(GZ, 11, 2), 48.0)], "SIMULATION", source=OSM, roadTone=4.5, sites=[{"at": YASNY, "color": AMBER}],
   rings=[FB(a + 0.4), ring(10, "FROM THE SILO", MUTED, W("p05", "choosing"), 300)],
   labels=[L(off(GZ, 0, -3.5), "THE OPENING FLASH", a + 0.2, YELLOW), L(off(GZ, 0, 4.5), "OUR CHOICE OF TARGET", W("p05", "choosing"), WHITE), L(YASNY, "YASNY", a + 0.3, AMBER)])
a, b = b, W("p06", "in", 2)
R("c1-open", a, b, [([-121.0, 37.0], 3200), ([-121.0, 35.0], 2000)], "REAL DATA", highlight=[HUS], source="Stars and Stripes; The Defense Post, 2026-12-23",
  ships=[{"path": [[-124.5, 33.5], [-122.0, 32.6]], "t0": 0, "t1": 6, "kind": "us", "color": BLUE, "label": "SUBMARINE", "size": 14}],
  labels=[L([-118.5, 37.5], "CALIFORNIA", None, WHITE), L([-126.0, 36.5], "TESTED IN THE OPEN", W("p06", "tested"), YELLOW)])
a, b = b, W("p06", "that", 2)
R("c1-test", a, W("p06", "trident"), [([-121.0, 33.0], 2600), ([-121.5, 33.0], 1900)], "REAL DATA",
  highlight=[HUS], source="Stars and Stripes; The Defense Post, 2026-12-23",
  ships=[{"path": [[-122.6, 32.9], [-122.0, 32.6]], "t0": 0, "t1": 5, "kind": "us", "color": BLUE, "label": "SUBMARINE", "size": 14}],
  labels=[L([-121.5, 36.0], "DECEMBER 2026", a + 0.2, YELLOW), L([-119.0, 30.8], "US NAVY STATEMENT", W("p06", "navy"), WHITE)])
a2 = W("p06", "trident")
R("c1-trident", a2, b, [([-122.0, 33.0], 1500), ([-122.0, 33.0], 1050)], "REAL DATA", highlight=[HUS], source="Stars and Stripes; The Defense Post, 2026-12-23",
  cities=[mk([-122.0, 32.6], "UNARMED TRIDENT II", W("p06", "trident") + 0.2, BLUE, "sub", 11)],
  rings=[{"at": [-122.0, 32.6], "km": 110, "color": BLUE, "t": W("p06", "submarine")}],
  labels=[L([-120.0, 30.8], "OFF CALIFORNIA", W("p06", "off"), WHITE)])
a, b = b, W("p06", "these")
add("c1-201", "number", a, a + 3.8, "REAL DATA", value="201", countTo=201, label="successful Trident II test flights", color=BLUE,
    sub="Since 1989", source="Stars and Stripes; The Defense Post, 2026-12-23")
G("c1-routine", a + 3.8, ch("p07") + 0.7, [(34, -128, 900), (30, -118, 1200)], "REAL DATA", highlight=[HUS],
  source="Stars and Stripes, 2026-12-23",
  markers=[mk([-122.0, 32.6], "ROUTINE CHECKS", W("p06", "routine"), WHITE, "ring", 4), mk([-112, 26], "NOT A CRISIS RESPONSE", W("p06", "not"), YELLOW, "ring", 2)])

a, b = S("p07"), W("p07", "independent")
R("c1-holds", a, b, [([-98.0, 40.0], 6600), ([-98.0, 40.0], 5600)], "REAL DATA", highlight=[HUS], source=f"{NB}; SIPRI Yearbook 2026",
  cities=[mk(x, None, a + 0.3 * i, BLUE, "base", 8) for i, x in enumerate((BANGOR, KINGSBAY, MALM, MINOT, WARREN, WHITEMAN, BARKSDALE))],
  labels=[L([-98, 44.0], "US MILITARY STOCKPILE", a + 0.3, WHITE), L([-98, 36.0], "ABOUT 3,700 WARHEADS", W("p07", "three"), YELLOW)])
a, b = b, W("p07", "the", 2)
R("c1-deployed", a, b, [([-101.0, 42.0], 3600), ([-103.0, 44.0], 2900)], "REAL DATA", highlight=[HUS], source=f"{NB}; SIPRI Yearbook 2026",
  cities=[mk(MALM, "MALMSTROM", None, BLUE, "base", 10), mk(MINOT, "MINOT", None, BLUE, "base", 10), mk(WARREN, "F.E. WARREN", None, BLUE, "base", 10)],
  labels=st("SOUTH DAKOTA", "IDAHO", "NEBRASKA") + [L([-100, 45.0], "INDEPENDENT ESTIMATE", a + 0.2, WHITE), L([-100, 38.5], "ABOUT 1,770 DEPLOYED", W("p07", "one"), YELLOW)])
a, b = b, S("p08")
add("c1-bars", "bars", a, b, "REAL DATA", title="US stockpile", sub="About, early 2026", source=f"{NB}; SIPRI Yearbook 2026",
    bars=[{"label": "Deployed", "value": 1770, "display": "ABOUT 1,770", "color": BLUE},
          {"label": "In storage", "value": 1930, "display": "THE REST", "color": MUTED}])
a, b = b, W("p08", "submarines")
R("c1-silos", a, b, [([-106.0, 44.6], 4200), (W("p08", "four"), [-106.0, 44.6], 3000), (b, [-105.5, 44.6], 2700)], lines=north(W("p08", "silos")), tag="REAL DATA", highlight=[HUS],
  source=f"{NB}; CRS RL33640",
  cities=[mk(MALM, "MALMSTROM", W("p08", "deployed") + 2.0, BLUE, "base", 10), mk(MINOT, "MINOT", W("p08", "four"), BLUE, "base", 10),
          mk(WARREN, "F.E. WARREN", W("p08", "hundred"), BLUE, "base", 10)],
  labels=st("WYOMING", "NORTH DAKOTA") + [L([-106, 49.7], "DEPLOYED IS NOT READY", W("p08", "ready"), WHITE), L([-106, 44.5], "400 MINUTEMAN III", W("p08", "minuteman"), YELLOW),
          L([-109, 40.4], "ONE WARHEAD EACH", W("p08", "one"), WHITE)])
a, b = b, S("p09")
R("c1-subs", a, b, [([-101.0, 41.0], 5800), ([-101.0, 41.0], 5200)], "REAL DATA", highlight=[HUS], source=f"{NB}; DoD Nuclear Matters Handbook",
  cities=[mk(BANGOR, "BANGOR: 8 BOATS", a + 0.3, BLUE, "sub", 11), mk(KINGSBAY, "KINGS BAY: 6 BOATS", W("p08", "carry"), BLUE, "sub", 11)],
  labels=[L([-101, 44.0], "SUBMARINES: LARGEST SHARE", W("p08", "largest"), YELLOW), L([-101, 35.0], "SOME ARE ALWAYS IN PORT", W("p08", "some"), WHITE)])
a, b = b, W("p09", "our")
R("c1-bombers", a, b, [([-97.0, 40.5], 4600), ([-97.0, 40.5], 4300)], "REAL DATA", highlight=[HUS], source=f"{NB}; CRS RL33640",
  cities=[mk(MINOT, "MINOT", a + 0.3, BLUE, "base", 10), mk(WHITEMAN, "WHITEMAN", W("p09", "storage"), BLUE, "base", 10),
          mk(BARKSDALE, "BARKSDALE", W("p09", "bases"), BLUE, "base", 10)],
  labels=st("KANSAS", "TEXAS", "NEBRASKA") + [L([-106, 36.0], "WEAPONS IN STORAGE", W("p09", "sit"), YELLOW), L([-106, 34.2], "NOT ON THE AIRCRAFT", W("p09", "not"), WHITE)])
a, b = b, ch("p10") + 0.7
add("c1-estimate", "number", a, a + 5.0, "REAL DATA", value="600 to 850", label="warheads could leave in the first minutes", color=YELLOW,
    sub="Our estimate, not an official figure", source=f"Our calculation from {NB}")
R("c1-estimate-map", a + 5.0, b, [([-100.0, 45.0], 4600), ([-106.0, 46.0], 3400)], "REAL DATA", highlight=[HUS], source=f"Our calculation from {NB}",
  cities=[mk(MALM, "MALMSTROM", None, BLUE, "base", 9), mk(MINOT, "MINOT", None, BLUE, "base", 9), mk(WARREN, "F.E. WARREN", None, BLUE, "base", 9),
          mk(BANGOR, "BANGOR", None, PALE, "sub", 9)],
  labels=[L([-100, 40.5], "OUR ESTIMATE", None, WHITE)])
a, b = b, W("p10", "expired")
G("c1-treaty", a, b, [(70, -40, 520), (74, -10, 640)], "REAL DATA", highlight=[HUS, HRU], source="Arms Control Association; CRS IF12672",
  markers=[mk([-100, 50], "NO TREATY LIMIT", W("p10", "limits"), YELLOW, "ring", 3), mk(DC, "NEW START", W("p10", "start"), WHITE, "target"),
           mk([0, 80], "LAST LIMIT: EXPIRED", W("p10", "last"), WHITE, "ring", 4)])
a, b = b, W("p10", "so")
add("c1-expired", "stamp", a, b, "REAL DATA", text="5 FEBRUARY 2026", line="New START expired", color=YELLOW,
    source="Arms Control Association; CRS IF12672")
a, b = b, ch("p11")
R("c1-howfast", a, b, [([-99.0, 40.0], 5800), ([-100.0, 41.0], 5000)], "REAL DATA", highlight=[HUS], source=NB,
  cities=[mk(MALM, "A SILO BASE", None, BLUE, "base", 10), mk(MINOT, None, None, BLUE, "base", 9), mk(WARREN, None, None, BLUE, "base", 9),
          mk(BANGOR, None, None, PALE, "sub", 9), mk(KINGSBAY, None, None, PALE, "sub", 9), mk(WHITEMAN, None, None, BLUE, "base", 9), mk(BARKSDALE, None, None, BLUE, "base", 9)],
  labels=[L([-107, 44.0], "HOW FAST COULD IT MOVE?", a + 0.2, YELLOW)])

# ================================================================== chapter 02: minutes, and hours
a = chapter("c2-card", "p11", "CHAPTER 02", "Minutes, and hours", "REAL HISTORY")
b = W("p11", "a", 1)
G("c2-1960", a, b, [(55, -30, 560), (62, 20, 700)], "REAL HISTORY", highlight=[HUS, HRU, hi(CN, CHINA)], source="National Security Archive, 2004",
  markers=[mk(DC, "1960: THE PLAN", W("p11", "written"), YELLOW, "target"), mk([60, 58], "EVERYTHING AT ONCE", W("p11", "once") - 0.8, WHITE, "ring", 3), mk([103, 35], "CHINA", a + 0.4, CHINA, "ring", 2)])
a, b = b, W("p11", "against") + 0.2
add("c2-3200", "number", a, b, "REAL HISTORY", value="3,200", countTo=3200, label="weapons against about a thousand targets", color=YELLOW,
    sub="SIOP-62, a full first strike, never carried out", source="National Security Archive; Wikipedia, SIOP")
a, b = b, W("p11", "american") - 0.15
R("c2-thousand", a, b, [([70.0, 55.0], 8500), ([80.0, 52.0], 7000)], "REAL HISTORY", highlight=[HRU, hi(CN, CHINA)], source="National Security Archive",
  labels=[L([80, 62.0], "ABOUT A THOUSAND TARGETS", a + 0.1, YELLOW), L([103, 36.0], "CHINA", a + 0.3, CHINA)])
a, b = b, W("p11", "today's")
add("c2-peak", "bars", a, b, "REAL HISTORY", title="US stockpile", sub="Peak against today", source="FAS; Bulletin",
    bars=[{"label": "1967 peak", "value": 31255, "display": "ABOUT 31,000", "color": BLUE},
          {"label": "Today", "value": 3700, "display": "ABOUT 3,700", "color": PALE}])
a, b = b, S("p12")
R("c2-smaller", a, b, [([-99.0, 41.0], 5400), ([-99.0, 41.0], 4600)], "REAL HISTORY", highlight=[HUS], source=NB,
  cities=[mk(x, None, a + 0.2 * i, BLUE, "base", 8) for i, x in enumerate((MALM, MINOT, WARREN, BANGOR, KINGSBAY))],
  labels=[L([-99, 37.0], "A FAR SMALLER FORCE", W("p11", "smaller"), YELLOW)])
a, b = b, W("p12", "in", 2)
R("c2-1991", a, b, [(a, [-98.0, 41.0], 5000), (W("p12", "bombers"), [-97.0, 40.5], 4500), (b, [-97.0, 40.5], 4300)], "REAL HISTORY",
  highlight=[HUS], source="Air & Space Forces; Arms Control Association",
  cities=[mk(MINOT, "MINOT", W("p12", "bush"), BLUE, "base", 10), mk(WHITEMAN, "WHITEMAN", None, BLUE, "base", 10),
          mk(BARKSDALE, "BARKSDALE", W("p12", "took"), BLUE, "base", 10)],
  labels=st("KANSAS", "TEXAS", "MONTANA") + [L([-106, 36.0], "SEPTEMBER 1991", a + 0.2, YELLOW), L([-106, 34.0], "BOMBERS OFF ALERT", W("p12", "off"), WHITE)])
a, b = b, W("p12", "the", 4)
G("c2-1962", a, b, [(55, -95, 620), (68, -60, 760)], "REAL HISTORY", highlight=[HUS], source="National Security Archive",
  markers=[mk([-100, 55], "1962: CUBAN CRISIS", a + 0.2, YELLOW, "ring", 3), mk([-93, 40], "BOMBERS FLEW LOADED", W("p12", "flown"), BLUE, "base", 9),
           mk([-60, 70], "AROUND THE CLOCK", W("p12", "around"), WHITE, "ring", 3)])
a, b = b, S("p13")
R("c2-last", a, b, [(a, [-98.0, 40.0], 6000), (W("p12", "that", 2), [-98.0, 41.0], 5000), (b, [-99.0, 41.0], 5200)], "REAL HISTORY",
  highlight=[HUS], source="Air & Space Forces",
  cities=[mk(MINOT, None, None, BLUE, "base", 10), mk(BARKSDALE, None, None, BLUE, "base", 10), mk(WHITEMAN, None, None, BLUE, "base", 10)],
  labels=st("MONTANA", "NORTH DAKOTA", "NEBRASKA") + [L([-98, 37.0], "STILL OFF ALERT TODAY", W("p12", "stayed"), WHITE), L([-101, 45.0], "IN OUR SCENARIO", W("p12", "scenario"), YELLOW),
          L([-101, 42.5], "AIRCRAFT ARE LAST", W("p12", "aircraft"), WHITE)])
a, b = b, W("p13", "and")
R("c2-rocket", a, b, [(a, [20.0, 68.0], 3600), (W("p13", "norwegian"), [20.0, 71.0], 2200), (b, [28.0, 70.0], 3000)], "REAL HISTORY",
  highlight=[HRU, HNO], source="Bulletin, 2026-04; Atomic Heritage Foundation",
  cities=[mk(ANDOYA, "ANDOYA, NORWAY", W("p13", "norwegian") - 0.4, WHITE, "base", 9)],
  lines=[line(ANDOYA, [25.0, 77.5], W("p13", "rocket"), W("p13", "rocket") + 3.0, WHITE, 4, True)],
  labels=[L([22, 67.6], "JANUARY 1995", a + 0.2, YELLOW), L([38, 68], "RUSSIAN RADAR", W("p13", "radar"), AMBER),
          L([8, 73], "SCIENCE ROCKET", W("p13", "science"), WHITE), L([30, 74], "POSSIBLE MISSILE?", W("p13", "possible"), YELLOW)])
a, b = b, S("p14")
R("c2-yeltsin", a, b, [(a, [36.0, 56.0], 2600), (W("p13", "no"), [37.6, 56.0], 1700), (b, [40.0, 57.0], 2200)], "REAL HISTORY", highlight=[HRU],
  source="Bulletin, 2026-04",
  cities=[mk(MOSCOW, "MOSCOW", None, AMBER, "target", 9)],
  labels=[L(off(MOSCOW, 0, 190), "BRIEFCASE OPENED", W("p13", "opened"), YELLOW), L(off(MOSCOW, 0, -140), "NO LAUNCH", W("p13", "launch"), WHITE),
          L([48.0, 55.0], "A REAL SALVO: HARDER", W("p13", "salvo"), WHITE)])
a, b = b, W("p14", "submarines")
add("c2-timeline", "timeline", a, b, "REAL HISTORY", title="How fast", sub="Minutes after an order", total=30, unit="MIN", cursorTo=15,
    segments=[{"from": 0, "to": 3, "label": "Silos: minutes", "color": BLUE},
              {"from": 3, "to": 15, "label": "Submarines: about 15", "color": PALE}],
    source="CRS IF10521; DoD Nuclear Matters Handbook")
a, b = b, W("p14", "an", 2)
R("c2-fifteen", a, b, [([-101.0, 42.0], 7000), ([-101.0, 42.0], 5600)], "REAL HISTORY", highlight=[HUS], source="CRS IF10521; DoD Nuclear Matters Handbook",
  cities=[mk(BANGOR, "BANGOR", None, PALE, "sub", 9), mk(KINGSBAY, "KINGS BAY", None, PALE, "sub", 9)],
  labels=[L([-101, 45.0], "SUBMARINES: ABOUT 15 MIN", a + 0.1, PALE)])
a, b = b, W("p14", "now")
G("c2-flight", a, b, [(62, -110, 620), (80, -40, 720)], "REAL HISTORY", highlight=[HUS, HRU], source="DoD Nuclear Matters Handbook; CRS IF10521",
  arcs=[arc(MALM, TEY, a + 0.2, b + 2.0, BLUE, 0.16)],
  markers=[mk(MALM, "ABOUT HALF AN HOUR", W("p14", "half"), YELLOW, "base"), mk([-20, 82], "NO CALLING IT BACK", W("p14", "cannot"), WHITE, "ring", 3),
           mk(MINOT, "A BOMBER CAN", W("p14", "way"), PALE, "base")])
a, b = b, ch("p15")
R("c2-suppose", a, b, [([-100.0, 40.0], 5800), ([-100.0, 40.0], 5200)], "SIMULATION", highlight=[HUS],
  cities=[mk(x, None, None, BLUE, "base", 9) for x in (MALM, MINOT, WARREN, BANGOR, BARKSDALE)],
  labels=[L([-103, 41.0], "ONE ORDER SENDS ALL OF IT", a + 0.3, YELLOW)])

# ================================================================== chapter 03: the order
a = chapter("c3-card", "p15", "CHAPTER 03", "The order", "SIMULATION")
b = W("p15", "in", 2)
CT("c3-president", a, b, [(DC, 12.0), (WHITEHOUSE, 6.0)], city="washington", gz=[0.0, 0.0], roadTone=0.55, source=OSM,
   sites=[{"at": WHITEHOUSE, "color": BLUE}],
   labels=[L(WHITEHOUSE, "A PRESIDENT: ONE ORDER", a + 0.1, BLUE), L(off(WHITEHOUSE, 0, -1.2), "NO DATE, NO CAUSE", W("p15", "date"), YELLOW)])
a, b = b, S("p16")
CT("c3-sole", a, b, [([-77.046, 38.886], 9.5), ([-77.043, 38.887], 11.0)], "REAL DATA", city="washington", gz=[0.0, 0.0], roadTone=0.55,
   source="CRS IF10521; Arms Control Today", sites=[{"at": WHITEHOUSE, "color": BLUE}, {"at": PENTAGON, "color": BLUE}],
   labels=[L(WHITEHOUSE, "ONLY THE PRESIDENT", W("p15", "only"), YELLOW), L(PENTAGON, "THE PENTAGON", None, WHITE),
           L(off(DC, 0, -2.2), "CAN ORDER NUCLEAR USE", W("p15", "order", 2), WHITE)])
a, b = b, W("p16", "it", 1)
add("c3-options", "radar", a, b, "REAL DATA", title="Real war plans", tracks=0,
    lines=[{"k": "Real plans", "v": "SETS OF OPTIONS"}, {"k": "Our scenario", "v": "ONE ORDER, EVERYTHING"}], big="A DEVICE", bigColor=YELLOW,
    source=f"{NB}; Wikipedia, SIOP")
a, b = b, W("p16", "the", 2)
R("c3-means", a, b, [([-99.0, 41.0], 5800), ([-100.0, 41.0], 5000)], highlight=[HUS],
  cities=[mk(x, None, a + 0.25 * i, BLUE, "base", 9) for i, x in enumerate((MALM, MINOT, WARREN, BANGOR, BARKSDALE, WHITEMAN))],
  labels=[L([-101, 46.5], "EVERYTHING THAT CAN LEAVE", W("p16", "everything"), YELLOW), L([-101, 36.0], "NOT EVERY WARHEAD", W("p16", "not"), WHITE)])
a, b = b, S("p17")
R("c3-officers", a, b, [([-106.3, 47.6], 1800), ([-106.0, 48.0], 1500)], highlight=[HUS],
  cities=[mk(MALM, "MALMSTROM", None, BLUE, "base", 10), mk(MINOT, "MINOT", W("p16", "receive"), BLUE, "base", 10)],
  labels=st("MONTANA", "NORTH DAKOTA") + [L([-106.0, 45.7], "THE CREWS CARRY IT OUT", W("p16", "carry"), YELLOW), L([-104.0, 49.8], "INSIDE THE ROOM: NOT SHOWN", W("p16", "argument"), WHITE)])
a, b = b, W("p17", "four")
add("c3-960", "number", a, b, "SIMULATION", value="960", countTo=960, label="warheads, one order", color=BLUE, sub="Our scenario, not a real war plan")
a, b = b, W("p17", "three")
R("c3-silos", a, b, [([-106.0, 44.8], 2700), ([-106.0, 44.8], 2300)], lines=north(a + 0.3), highlight=[HUS],
  cities=[mk(x, None, None, BLUE, "base", 10) for x in (MALM, MINOT, WARREN)],
  rings=[{"at": x, "km": 150, "color": BLUE, "t": a + 0.2 + 0.3 * i} for i, x in enumerate((MALM, MINOT, WARREN))],
  labels=st("NORTH DAKOTA", "NEBRASKA", "IDAHO") + [L([-106, 44.0], "400 ON SILO MISSILES", a + 0.2, YELLOW)])
a, b = b, W("p17", "two")
G("c3-subsleg", a, b, [(55, -40, 560), (48, -10, 700)], highlight=[HUS],
  zones=None,
  markers=[mk(SUBN, "360 ON SUBMARINES", a + 0.2, PALE, "sub", 11), mk([-30, 58], "ABOUT 4 BOATS", W("p17", "four", 2), WHITE, "ring", 2),
           mk([-45, 42], "ON HARD ALERT", W("p17", "about") + 0.3, YELLOW, "ring", 2)])
del shots[-1]["zones"]
a, b = b, W("p17", "the", 2)
R("c3-bombers", a, b, [([-97.0, 40.5], 4600), ([-97.0, 40.5], 4300)], highlight=[HUS],
  cities=[mk(MINOT, "MINOT", None, BLUE, "base", 10), mk(BARKSDALE, "BARKSDALE", None, BLUE, "base", 10)],
  labels=st("KANSAS", "TEXAS") + [L([-104, 38.0], "200 LATER, ON BOMBERS", a + 0.3, YELLOW)])
a, b = b, S("p18")
add("c3-legs", "bars", a, b, "SIMULATION", title="960 warheads", sub="Three legs, our scenario",
    bars=[{"label": "Silo missiles", "value": 400, "display": "400", "color": BLUE},
          {"label": "Submarine missiles", "value": 360, "display": "360", "color": PALE},
          {"label": "Bombers, later", "value": 200, "display": "200", "color": MUTED}], source="Missiles alone: 760, inside our 600 to 850 estimate")
a, b = b, S("p19")
R("c3-stay", a, b, [(a, [-97.0, 42.0], 6000), (W("p18", "bombs") - 0.4, [-30.0, 52.0], 9500), (W("p18", "boats") - 0.2, [-101.0, 41.0], 6200), (b, [-101.0, 41.0], 5500)],
  highlight=[HUS],
  cities=[mk(BANGOR, "IN PORT: NEVER FIRES", W("p18", "port"), BLUE, "sub", 11), mk(KINGSBAY, "BOATS IN PORT", W("p18", "boats"), BLUE, "sub", 11)],
  labels=[L([-97, 40.0], "STORED WARHEADS STAY", a + 0.2, WHITE), L([10.0, 50.0], "BOMBS IN EUROPE STAY", W("p18", "europe") - 0.5, YELLOW, round(W("p18", "europe") + 0.8 - a, 2))])
# ---- aim points
RUS = [HRU]
a, b = b, W("p19", "silo")
R("c3-aim", a, b, [(a, [65.0, 60.0], 8200), (W("p19", "missile", 1), [55.0, 57.0], 5600), (b, [62.0, 61.0], 7600)], highlight=RUS,
  cities=[mk(KOZ, None, W("p19", "missile", 1), RED, "target", 7), mk(TAT, None, W("p19", "missile", 1) + 0.2, RED, "target", 7),
          mk(DOM, None, W("p19", "missile", 1) + 0.4, RED, "target", 7), mk(UZH, "MISSILE FIELDS", W("p19", "fields"), RED, "target", 7),
          mk(TEY, None, W("p19", "mobile"), ORANGE, "dot", 7), mk(YOS, None, W("p19", "mobile") + 0.2, ORANGE, "dot", 7),
          mk(NSK, "MOBILE MISSILE BASES", W("p19", "bases"), ORANGE, "dot", 7), mk(BAR, None, W("p19", "bases") + 0.2, ORANGE, "dot", 7),
          mk(IRK, None, W("p19", "bases") + 0.4, ORANGE, "dot", 7), mk(NT, None, W("p19", "bases") + 0.6, ORANGE, "dot", 7),
          mk(GAD, "SUBMARINE HARBOURS", W("p19", "harbours", 1), PALE, "sub", 7), mk(VIL, None, W("p19", "harbours", 1) + 0.3, PALE, "sub", 7),
          mk(ENG, "BOMBER BASES", W("p19", "bomber"), YELLOW, "base", 7), mk(UKR, None, W("p19", "bomber") - 0.3, YELLOW, "base", 7)],
  labels=[L([90.0, 63.0], "RUSSIAN MILITARY SITES", W("p19", "russian"), AMBER)])
a, b = b, W("p19", "harbours", 2)
R("c3-first", a, b, [(a, [62.0, 55.0], 6000), (W("p19", "not"), [63.0, 55.0], 6400), (b, [62.0, 54.0], 6000)], highlight=RUS,
  cities=[mk(KOZ, "KOZELSK FIELD", None, RED, "target", 9), mk(TAT, "TATISHCHEVO FIELD", None, RED, "target", 9),
          mk(DOM, "YASNY FIELD", a + 0.6, RED, "target", 9), mk(UZH, "UZHUR FIELD", W("p19", "priority"), RED, "target", 9)],
  labels=[L([55, 60.0], "SILO FIELDS FIRST", a + 0.2, YELLOW), L([55, 47.5], "THEY DO NOT MOVE", W("p19", "not"), WHITE),
          L([60, 45.0], "THEIR MISSILES LEAVE FAST", W("p19", "leave"), WHITE)])
a, b = b, S("p20")
R("c3-exposed", a, b, [([42.0, 61.0], 5400), ([42.0, 61.0], 5000)], highlight=RUS,
  cities=[mk(GAD, "HARBOUR: GADZHIYEVO", None, PALE, "sub", 9), mk(ENG, "AIRFIELD: ENGELS", W("p19", "airfields"), YELLOW, "base", 9)],
  rings=[{"at": GAD, "km": 160, "color": PALE, "t": W("p19", "boats")}, {"at": ENG, "km": 160, "color": YELLOW, "t": W("p19", "aircraft")}],
  labels=[L([52, 68.0], "BOATS IN PORT: EXPOSED", W("p19", "port"), WHITE), L([52, 56.5], "AIRCRAFT ON GROUND: EXPOSED", W("p19", "ground"), WHITE)])
a, b = b, W("p20", "the", 1)
R("c3-moscow", a, b, [(a, [40.0, 56.0], 2400), (W("p20", "several"), [46.0, 55.0], 3200), (b, [50.0, 56.0], 4600)], highlight=RUS,
  cities=[mk(MOSCOW, "MOSCOW", None, WHITE, "ring", 9), mk(TEY, None, W("p20", "markers"), ORANGE), mk(YOS, None, W("p20", "markers") + 0.2, ORANGE),
          mk(ENG, None, W("p20", "beside"), YELLOW, "base"), mk(SEV, None, W("p20", "cities"), PALE, "sub"), mk(NSK, None, W("p20", "only"), ORANGE)],
  labels=[L(off(MOSCOW, 0, -200), "NOT AN AIM POINT", W("p20", "not"), YELLOW), L([55, 62.0], "MARKERS PLACED ROUGHLY", W("p20", "place"), WHITE)])
a, b = b, S("p21")
R("c3-choice", a, b, [([62.0, 58.0], 6400), ([60.0, 57.0], 5200)], highlight=RUS,
  cities=[mk(x, n, None, RED, "target", 7) for x, n in ((KOZ, "KOZELSK"), (TAT, "TATISHCHEVO"), (DOM, None), (UZH, "UZHUR"))]
         + [mk(x, n, None, ORANGE) for x, n in ((TEY, "TEYKOVO"), (YOS, None), (NT, None), (NSK, "NOVOSIBIRSK"), (BAR, None), (IRK, None))],
  labels=[L([70, 66.0], "WARHEADS PER SITE: OUR CHOICE", a + 0.2, YELLOW), L([75, 50.0], "NOT A REAL WAR PLAN", W("p20", "real"), WHITE)])
a, b = b, ch("p22")
G("c3-threelegs", a, b, [(70, -40, 520), (74, -30, 640)], highlight=[HUS, HRU],
  arcs=[arc(MALM, TEY, W("p21", "three"), b + 5, BLUE, 0.16), arc(SUBN, GAD, W("p21", "leaving"), b + 2, PALE, 0.1),
        arc(MINOT, [-20, 80], W("p21", "three", 2), b + 9, MUTED, 0.03)],
  markers=[mk(SUBN, "WHICH GETS THERE FIRST?", W("p21", "which"), YELLOW, "sub", 9)])

REWIND = {"clock": fmt(34 * 60), "clockLabel": "REWIND: THE FIRST FLASH (SIM)", "clockRate": 0}
# ================================================================== chapter 04: minute by minute
a = chapter("c4-card", "p22", "CHAPTER 04", "Minute by minute", "SIMULATION")
b = W("p22", "four")
R("c4-silos", a, b, [([-106.0, 44.8], 2700), ([-106.0, 44.8], 2300)], lines=north(W("p22", "open")), highlight=[HUS], **CK(300),
  cities=[mk(WARREN, "WYOMING", W("p22", "wyoming"), BLUE, "base", 11), mk(MALM, "MONTANA", W("p22", "montana"), BLUE, "base", 11),
          mk(MINOT, "NORTH DAKOTA", W("p22", "north"), BLUE, "base", 11)],
  rings=[{"at": x, "km": 140, "color": BLUE, "t": t} for x, t in ((WARREN, W("p22", "open")), (MALM, W("p22", "bases")), (MINOT, W("p22", "north")))],
  labels=st("SOUTH DAKOTA", "IDAHO", "NEBRASKA") + [L([-106, 43.5], "SILOS OPEN", W("p22", "silos"), YELLOW)])
a, b = b, S("p23")
G("c4-north", a, b, [(58, -105, 640), (78, -90, 700)], **CK(330, 12), highlight=[HUS, HRU],
  arcs=[arc(WARREN, DOM, a, a + 16, BLUE, 0.16), arc(MALM, KOZ, a + 0.3, a + 16, BLUE, 0.16), arc(MINOT, UZH, a + 0.6, a + 16, BLUE, 0.16),
        arc(WARREN, TAT, a + 0.9, a + 16, BLUE, 0.16), arc(MALM, TEY, a + 1.2, a + 16, BLUE, 0.16), arc(MINOT, IRK, a + 1.5, a + 16, BLUE, 0.16)],
  markers=[mk([-104, 62], "400 MISSILES", a + 0.2, YELLOW, "ring", 2), mk([-100, 76], "OVER THE TOP OF THE WORLD", W("p22", "top"), WHITE, "ring", 2),
           mk(WARREN, "ONE WARHEAD EACH", W("p22", "single"), BLUE, "base"), mk([-100, 70], "NO RECALL", W("p22", "recalled"), WHITE, "ring", 2)])
a, b = b, W("p23", "from")
G("c4-subs", a, b, [(a, 62, -20, 620), (W("p23", "north"), 62, -150, 560), (b, 66, 120, 560)], **CK(900, 4), highlight=[HRU, HUS],
  arcs=[arc(SUBN, GAD, W("p23", "fire"), W("p23", "fire") + 9, PALE, 0.1), arc(SUBN, TAT, W("p23", "fire") + 0.3, W("p23", "fire") + 11, PALE, 0.12),
        arc(SUBP, VIL, W("p23", "north") - 0.4, W("p23", "north") + 7, PALE, 0.1)],
  markers=[mk(SUBN, "NORWEGIAN SEA", W("p23", "norwegian"), PALE, "sub", 10), mk(SUBP, "NORTH PACIFIC", W("p23", "north"), PALE, "sub", 10),
           mk([160, 38], "PATROL AREAS INVENTED", W("p23", "invented"), YELLOW, "ring", 2)])
a, b = b, S("p24")
R("c4-shorter", a, b, [([18.0, 70.0], 3000), ([20.0, 70.0], 2500)], highlight=[HRU, HNO], **CK(960, 4),
  lines=[line(SUBN, GAD, a, a + 3.0, PALE, 4)],
  cities=[mk(SUBN, "PATROL AREA (SIM)", None, PALE, "sub", 10), mk(GAD, "FAR SHORTER TRIP", W("p23", "trip"), YELLOW, "target", 8)])
a, b = b, W("p24", "they")
G("c4-22", a, b, [(72, -10, 700), (72, 25, 1100)], **CK(1310, 3), highlight=[HRU],
  arcs=[arc(SUBN, GAD, a - 6, a + 4.0, PALE, 0.1), arc(SUBN, SEV, a - 5.6, a + 4.2, PALE, 0.1)],
  markers=[mk(SUBN, "ABOUT MINUTE 22", a + 0.4, YELLOW, "sub", 9), mk(GAD, "FIRST WARHEADS", W("p24", "first"), RED, "target", 8)])
a, b = b, W("p24", "moments")
R("c4-kola", a, b, [(a, [33.4, 69.2], 700), (W("p24", "gadzhiyevo"), [33.4, 69.2], 480), (b, [33.4, 69.0], 620)], highlight=[HRU, HNO], **CK(1350),
  burst={"at": GAD, "t": a + 0.1, "km": 12, "fade": 6},
  cities=[mk(GAD, "GADZHIYEVO", W("p24", "gadzhiyevo"), PALE, "target", 9), mk(SEV, "SEVEROMORSK", W("p24", "severomorsk"), PALE, "target", 9)],
  rings=[{"at": SEV, "km": 25, "color": RED, "t": W("p24", "severomorsk"), "dashed": False}],
  labels=[L([33.4, 69.75], "AIR BURSTS", W("p24", "air"), YELLOW), L([33.4, 68.45], "ARCTIC COAST", W("p24", "arctic"), WHITE)])
a, b = b, S("p25")
R("c4-vil", a, b, [([158.4, 53.5], 1800), ([158.4, 53.2], 900)], highlight=RUS, **CK(1370),
  burst={"at": VIL, "t": W("p24", "vilyuchinsk"), "km": 14, "fade": 5},
  cities=[mk(VIL, "VILYUCHINSK", W("p24", "vilyuchinsk"), PALE, "target", 9)],
  labels=[L([158.4, 54.4], "PACIFIC COAST", W("p24", "pacific"), WHITE), L([158.4, 52.1], "SUBMARINE BASE", a + 0.2, YELLOW)])
a, b = b, W("p25", "then", 2)
R("c4-plesetsk", a, b, [([39.0, 63.0], 4400), ([39.0, 63.0], 3400)], highlight=RUS, **CK(1440),
  burst={"at": PLE, "t": W("p25", "plesetsk"), "km": 55, "fade": 4},
  cities=[mk(PLE, "PLESETSK", W("p25", "plesetsk"), ORANGE, "target", 9), mk(GAD, "HARBOUR, HIT", None, MUTED, "sub", 8),
          mk(TEY, "TEYKOVO BASE", None, MUTED, "dot", 7), mk(KOZ, None, None, MUTED, "target", 6)],
  labels=[L(off(PLE, 0, -180), "NORTHERN MISSILE BASE", W("p25", "northern"), WHITE)])
a, b = b, W("p25", "and", 2)
G("c4-fields", a, b, [(a, 55, 40, 1100), (b, 54, 42, 1500)], **CK(1520, 5), highlight=RUS,
  flashes=[fl(KOZ, W("p25", "kozelsk"), 18), fl(TAT, W("p25", "tatishchevo"), 18)],
  markers=[mk(KOZ, "KOZELSK", W("p25", "kozelsk"), RED, "target", 8), mk(TAT, "TATISHCHEVO", W("p25", "tatishchevo"), RED, "target", 8),
           mk([44, 62], "GROUND BURSTS", W("p25", "ground"), YELLOW, "ring", 2)])
a, b = b, W("p25", "all")
G("c4-bases", a, b, [(a, 55, 55, 800), (W("p25", "far"), 58, 110, 750), (b, 56, 118, 850)], **CK(1620, 12), highlight=RUS,
  flashes=[fl(ENG, W("p25", "engels"), 18), fl(UKR, W("p25", "ukrainka"), 18)],
  markers=[mk(ENG, "ENGELS BOMBER BASE", W("p25", "engels"), YELLOW, "base", 8), mk(UKR, "UKRAINKA BOMBER BASE", W("p25", "ukrainka"), YELLOW, "base", 8)])
a, b = b, S("p26")
G("c4-crossing", a, b, [(72, -110, 620), (84, -40, 700)], **CK(1680, 8), highlight=[HUS, HRU],
  arcs=[arc(WARREN, DOM, a - 8, b + 6, BLUE, 0.16), arc(MALM, KOZ, a - 8, b + 6, BLUE, 0.16), arc(MINOT, UZH, a - 8, b + 6, BLUE, 0.16),
        arc(WARREN, TAT, a - 8, b + 7, BLUE, 0.16), arc(MALM, TEY, a - 8, b + 5, BLUE, 0.16)],
  markers=[mk([-105, 68], "SILO MISSILES STILL FLYING", a + 0.6, BLUE, "ring", 2), mk(WARREN, "LAUNCHED 10 MIN EARLIER", W("p25", "ten"), WHITE, "base"),
           mk([-60, 85], "CROSSING THE ARCTIC", W("p25", "crossing"), YELLOW, "ring", 2)])
a, b = b, W("p26", "in", 2)
G("c4-mobile", a, b, [(a, 75, 30, 600), (W("p26", "air"), 62, 60, 800), (b, 60, 80, 900)], **CK(1790, 4), highlight=RUS,
  arcs=[arc(MALM, TEY, a - 9, W("p26", "bursts") - 0.1, BLUE, 0.14), arc(MALM, YOS, a - 9, W("p26", "bursts"), BLUE, 0.14),
        arc(MINOT, NSK, a - 9, W("p26", "teykovo"), BLUE, 0.14), arc(MINOT, IRK, a - 9, W("p26", "irkutsk"), BLUE, 0.14)],
  flashes=[fl(TEY, W("p26", "bursts"), 16), fl(YOS, W("p26", "bursts") + 0.4, 16), fl(NT, W("p26", "they", 2), 16),
           fl(NSK, W("p26", "bases"), 16), fl(BAR, W("p26", "mobile"), 16), fl(IRK, W("p26", "irkutsk"), 16)],
  markers=[mk(TEY, "TEYKOVO", W("p26", "teykovo"), ORANGE, "dot", 7), mk(IRK, "IRKUTSK", W("p26", "irkutsk"), ORANGE, "dot", 7),
           mk([70, 70], "MOBILE MISSILE BASES", W("p26", "bases"), YELLOW, "ring", 2)])
a, b = b, W("p26", "those")
G("c4-fieldsagain", a, b, [(58, 70, 900), (55, 55, 1100)], **CK(1860, 4), highlight=RUS,
  flashes=[fl(UZH, W("p26", "uzhur"), 20), fl(TAT, W("p26", "tatishchevo"), 20), fl(KOZ, W("p26", "kozelsk"), 20)],
  markers=[mk(UZH, "UZHUR", W("p26", "uzhur"), RED, "target", 8), mk(TAT, "TATISHCHEVO", W("p26", "tatishchevo"), RED, "target", 8),
           mk(KOZ, "KOZELSK", W("p26", "kozelsk"), RED, "target", 8)])
a, b = b, S("p27")
R("c4-ground", a, b, [([45.6, 52.5], 4000), ([45.6, 52.5], 3100)], highlight=[HRU, HKZ], **CK(1900),
  burst={"at": TAT, "t": W("p26", "ground", 2), "km": 60, "fade": 5},
  cities=[mk(TAT, "TATISHCHEVO FIELD", None, RED, "target", 9), mk(KOZ, "KOZELSK FIELD", None, RED, "target", 8),
          mk(TEY, "TEYKOVO BASE", None, ORANGE, "dot", 7), mk(YOS, "YOSHKAR-OLA BASE", None, ORANGE, "dot", 7)],
  labels=[L(off(TAT, 0, 170), "FOR HARDENED SILOS", W("p26", "hardened"), WHITE), L(off(TAT, 0, -300), "HEAVY FALLOUT", W("p26", "heavy"), YELLOW)])
a, b = b, W("p27", "this")
cut = W("p27", "nine")
G("c4-longest", a, cut, [(a, 65, -95, 620), (cut, 68, -80, 660)], **CK(2016, 2), highlight=[HUS, HRU, HKZ],
  arcs=[arc(WARREN, GZ, a + 0.2, b + 0.1, RED, 0.16, 4)],
  markers=[mk(WARREN, "WYOMING FIELD", W("p27", "wyoming"), BLUE, "base", 8), mk([-100, 72], "THE LONGEST ROUTE", a + 0.3, WHITE, "ring", 2)])
G("c4-longest-east", cut, b, [(cut, 80, 0, 660), (b, 62, 50, 800)], **CK(2016 + round((cut - a) * 2), 2), highlight=[HUS, HRU, HKZ],
  arcs=[arc(WARREN, GZ, a + 0.2, b + 0.1, RED, 0.16, 4)],
  markers=[mk(GZ, "FIELD NEAR YASNY", W("p27", "field", 2), RED, "target", 8), mk([30, 84], "ABOUT 9,700 KM", cut + 0.1, YELLOW, "ring", 2)])
a, b = b, W("p27", "in", 2)
CT("c4-flash", a, b, [(a, GZ, 22.0), (a + 2.0, GZ, 30.0), (b, off(GZ, 6, 0), 38.0)], flash=a + 0.08, rings=[FB(a + 0.3), P5(a + 1.0)],
   **CK(2046), source=OSM, labels=[L(off(GZ, 0, -6.0), "THE FLASH FROM THE OPENING", a + 0.5, YELLOW)])
a, b = b, S("p28")
R("c4-uzhur", a, b, [([92.0, 55.0], 4400), ([92.0, 55.0], 3400)], highlight=[HRU, HKZ], **CK(2070),
  burst={"at": UZH, "t": W("p27", "uzhur"), "km": 60, "fade": 6},
  cities=[mk(UZH, "UZHUR FIELD", None, RED, "target", 9), mk(NSK, "NOVOSIBIRSK BASE", None, ORANGE, "dot", 7),
          mk(IRK, "IRKUTSK BASE", None, ORANGE, "dot", 7), mk(BAR, None, None, ORANGE, "dot", 7)],
  labels=[L(off(UZH, 0, 330), "LAST SUBMARINE WARHEADS", W("p27", "last"), PALE), L(off(UZH, 0, -420), "DEEP IN SIBERIA", W("p27", "deep"), WHITE)])
# ---- bombers
a, b = b, W("p28", "then", 1)
R("c4-wait", a, b, [([-97.0, 40.5], 4600), ([-97.0, 40.5], 4200)], highlight=[HUS], **CK(2100, 2),
  cities=[mk(MINOT, "MINOT", None, BLUE, "base", 10), mk(BARKSDALE, "BARKSDALE", None, BLUE, "base", 10)],
  labels=st("KANSAS", "MONTANA") + [L([-98, 46.0], "BOMBERS HAVE NOT LEFT", a + 0.3, WHITE), L([-98, 40.0], "LOADING: HOURS OR DAYS", W("p28", "loading"), YELLOW),
          L([-98, 37.0], "OUR CHOICE: 12 HOURS", W("p28", "twelve"), WHITE)])
a, b = b, W("p28", "until")
G("c4-takeoff", a, b, [(52, -95, 700), (70, -60, 800)], **CK(12 * 3600 + 300, 600), highlight=[HUS],
  arcs=[arc(MINOT, [-30, 79], W("p28", "b"), b + 8, PALE, 0.03, 4), arc(BARKSDALE, [-10, 74], W("p28", "b") + 0.3, b + 8, PALE, 0.03, 4)],
  markers=[mk(MINOT, "NORTH DAKOTA", W("p28", "dakota"), BLUE, "base", 8), mk(BARKSDALE, "LOUISIANA", W("p28", "louisiana"), BLUE, "base", 8),
           mk([-50, 70], "HOURS TOWARD RUSSIA", W("p28", "fly"), YELLOW, "ring", 2)])
a, b = b, S("p29")
R("c4-recall", a, b, [(a, [-20.0, 76.0], 6000), (W("p28", "outside"), [5.0, 72.0], 4600), (b, [-5.0, 74.0], 5400)], highlight=[HRU], **CK(16 * 3600, 900),
  lines=[line([-70.0, 66.0], [-10.0, 79.0], a, a + 2.5, PALE, 4, True)],
  cities=[mk([-10.0, 79.0], "RELEASE OUTSIDE RUSSIA", W("p28", "release"), YELLOW, "ring", 9)],
  labels=[L([-30.0, 70.0], "CRUISE MISSILES", W("p28", "cruise"), WHITE), L([60.0, 72.0], "RUSSIAN AIRSPACE", W("p28", "russian"), AMBER),
          L([-20.0, 73.0], "CAN STILL BE CALLED BACK", W("p28", "still"), WHITE)])
a, b = b, W("p29", "the", 1)
R("c4-nobody", a, b, [([-5.0, 75.0], 4800), ([25.0, 70.0], 4000)], highlight=[HRU], **CK(19 * 3600, 900),
  lines=[line([-10.0, 79.0], [35.0, 69.0], a, b + 0.5, PALE, 4, True)],
  labels=[L([5.0, 76.0], "NOBODY CALLS THEM BACK", a + 0.3, YELLOW)])
a, b = b, W("p29", "but")
G("c4-nextday", a, b, [(a, 66, 50, 800), (b, 60, 70, 900)], **CK(20 * 3600 + 2400, 900), highlight=RUS,
  arcs=[arc([0, 80], TEY, a - 0.2, W("p29", "teykovo"), PALE, 0.03), arc([60, 82], NSK, a - 0.2, W("p29", "novosibirsk"), PALE, 0.03),
        arc([20, 80], DOM, a + 0.4, W("p29", "field"), PALE, 0.03)],
  flashes=[fl(TEY, W("p29", "teykovo"), 18), fl(NSK, W("p29", "novosibirsk"), 18), fl(DOM, W("p29", "field"), 18)],
  markers=[mk([80, 70], "THE NEXT DAY", a + 0.4, YELLOW, "ring", 2), mk(TEY, "TEYKOVO", W("p29", "teykovo"), ORANGE),
           mk(NSK, "NOVOSIBIRSK BASE", W("p29", "novosibirsk"), ORANGE), mk(DOM, "YASNY FIELD", W("p29", "field"), RED, "target", 8)])
a, b = b, ch("p30")
CT("c4-return", a, b, [(off(GZ, 11, 2), 62.0), (off(GZ, 11, 2), 46.0)], rings=[FB(W("p29", "first")), ring(10, "FROM THE SILO", MUTED, a + 0.3, 300)],
   source=OSM, roadTone=4.5, sites=[{"at": YASNY, "color": AMBER}], **REWIND,
   labels=[L(off(GZ, 0, -4.5), "BACK TO THE FIRST FLASH", W("p29", "return"), WHITE), L(off(GZ, 0, 5.0), "WHAT DOES ONE DO?", W("p29", "what"), YELLOW),
           L(YASNY, "TOWN OF YASNY", a + 0.2, AMBER)])

# ================================================================== chapter 05: one warhead, ring by ring
a = chapter("c5-card", "p30", "CHAPTER 05", "One warhead, ring by ring", "SIMULATION")
BURST = W("p30", "bursts")
b = BURST
CT("c5-warhead", a, b, [(off(GZ, 6, 1), 60.0), (off(GZ, 5, 1), 40.0)], **REWIND, source=OSM, roadTone=4.5,
   rings=[ring(1, "FROM THE SILO", MUTED, a, 110), ring(2, "FROM THE SILO", MUTED, a + 0.3, 300), ring(10, "FROM THE SILO", MUTED, a + 1.2, 240)],
   labels=[L(off(GZ, 0, -3.5), "ONE 300 KT WARHEAD", W("p30", "three"), YELLOW), L(YASNY, "TOWN OF YASNY", a + 0.2, AMBER)],
   sites=[{"at": GZ, "color": AMBER}, {"at": YASNY, "color": AMBER}])
a, b = b, W("p30", "we")
CT("c5-burst", a, b, [(a, GZ, 6.0), (a + 2.5, GZ, 6.6), (b, GZ, 8.5)], flash=a + 0.08, rings=[FB(a + 0.4)], **CK(2040), source=OSM,
   labels=[L(off(GZ, 0, -1.5), "GROUND BURST", a + 0.9, YELLOW), L(off(GZ, 0, 1.5), "ABOUT 1.5 KM ACROSS", W("p30", "kilometres"), WHITE)])
a, b = b, S("p31")
CT("c5-dug", a, b, [(GZ, 5.0), (GZ, 3.4)], **CK(2052), source=OSM, rings=[FB(a)],
   labels=[L(off(GZ, 0, -0.45), "THE TARGET IS UNDERGROUND", W("p30", "dug"), YELLOW)])
a, b = b, W("p31", "a", 2)
CT("c5-20psi", a, b, [(GZ, 3.6), (GZ, 4.6)], **CK(2056), source=OSM,
   rings=[ring(P20_KM, "CONCRETE DESTROYED", RED, W("p31", "seven"), 55)],
   labels=[L(off(GZ, 0, -0.5), "REINFORCED CONCRETE", W("p31", "reinforced"), WHITE)])
a, b = b, S("p32")
CT("c5-hard", a, b, [(GZ, 5.0), (GZ, 3.6)], **CK(2065), source=OSM, sites=[{"at": GZ, "color": AMBER}],
   rings=[ring(P20_KM, "CONCRETE DESTROYED", RED, a, 55)],
   labels=[L(off(GZ, 0, -0.5), "A SILO IS FAR TOUGHER", a + 0.3, YELLOW), L(off(GZ, 0, 0.6), "SURVIVES? RINGS CANNOT SAY", W("p31", "cannot"), WHITE)])
a, b = b, W("p32", "and", 2)
CT("c5-5psi", a, b, [(a, GZ, 6.0), (W("p32", "most"), GZ, 15.0), (b, GZ, 17.0)], **CK(2075), source=OSM,
   rings=[ring(P20_KM, "CONCRETE DESTROYED", RED, a, 310), P5(W("p32", "three"))],
   labels=[L(off(GZ, 0, -3.9), "ABOUT 41 SQUARE KM", W("p32", "forty-one"), YELLOW)])
a, b = b, S("p33")
add("c5-one", "number", a, b, "SIMULATION", value="1 of 960", label="warheads in this simulation", color=YELLOW, sub="Each circle is one warhead")
a, b = b, W("p33", "out", 2)
CT("c5-burns", a, b, [(a, GZ, 17.0), (b, GZ, 27.0)], **CK(2090), source=OSM, rings=[P5(a), TH(W("p33", "six"))],
   labels=[L(off(GZ, 0, -4.8), "SOMEONE IN THE OPEN", W("p33", "someone"), WHITE)])
a, b = b, S("p34")
CT("c5-windows", a, b, [(GZ, 28.0), (GZ, 38.0)], **CK(2098), source=OSM, rings=[P5(a), TH(a), P1(max(a + 0.2, W("p33", "windows") - 0.6))])
a, b = b, W("p34", "the", 2)
CT("c5-town", a, b, [(a, off(GZ, 6, 0), 40.0), (W("p34", "twenty-four"), off(GZ, 12, 0), 62.0), (b, off(GZ, 12, 0), 56.0)], **CK(2105), source=OSM,
   rings=[P5(a), TH(a), P1(a)], sites=[{"at": YASNY, "color": AMBER, "t": W("p34", "yasny")}],
   labels=[L(YASNY, "YASNY: ABOUT 24 KM", W("p34", "yasny"), AMBER), L(off(GZ, 0, -12.0), "TOWN OUTSIDE THE RINGS", W("p34", "outside"), WHITE)])
a, b = b, S("p35")
CT("c5-people", a, b, [(GZ, 24.0), (GZ, 14.0)], **CK(2112), source=OSM, rings=[FB(a), P5(a)],
   labels=[L(off(GZ, 0, 2.0), "PEOPLE IN THE FIELD", W("p34", "people"), YELLOW)])
a, b = b, W("p35", "an")
CT("c5-soil", a, b, [(a, GZ, 9.0), (W("p35", "soil"), GZ, 14.0), (b, off(GZ, 3, 0), 20.0)], **CK(2120), source=OSM, rings=[FB(a)],
   labels=[L(off(GZ, 0, -1.5), "SOIL PULLED INTO THE CLOUD", W("p35", "pulls"), WHITE), L(off(GZ, 4.0, 2.0), "HEAVY LOCAL FALLOUT", W("p35", "heavy"), YELLOW)])
a, b = b, W("p35", "where")
add("c5-split", "split", a, b, "SIMULATION",
    left={"title": "Air burst", "sub": "Very little local fallout", "color": BLUE, "kind": "airburst"},
    right={"title": "Ground burst", "sub": "Heavy local fallout", "color": ORANGE, "kind": "groundburst"})
a, b = b, ch("p36")
R("c5-wind", a, b, [([58.6, 51.0], 1000), ([58.8, 51.0], 800)], highlight=[HRU, HKZ],
  cities=[mk(GZ, "THE SILO", None, RED, "target", 9), mk(ORENBURG, "ORENBURG", None, MUTED)],
  labels=[L(off(GZ, 0, -90), "IT DEPENDS ON THE WIND", a + 0.2, YELLOW), L([58.5, 52.3], "RUSSIA", None, AMBER), L([61.5, 49.3], "KAZAKHSTAN", None, WHITE)])

# ================================================================== chapter 06: the day after
a = chapter("c6-card", "p36", "CHAPTER 06", "The day after", "SIMULATION")
b = W("p36", "missile")
R("c6-begins", a, b, [([70.0, 62.0], 8500), ([62.0, 58.0], 6200)], highlight=RUS,
  cities=[mk(x, None, a + 0.15 * i, RED, "target", 7) for i, x in enumerate((KOZ, TAT, DOM, UZH, TEY, YOS, NT, NSK, BAR, IRK, GAD, SEV, VIL, PLE, ENG, UKR))],
  labels=[L([80, 68.0], "WHAT WAS HIT", W("p36", "with"), YELLOW)])
a, b = b, S("p37")
R("c6-marked", a, b, [(a, [58.0, 57.0], 5600), (W("p36", "harbours"), [65.0, 62.0], 8200), (b, [68.0, 61.0], 7400)], highlight=RUS,
  cities=[mk(x, None, None, RED, "target", 7) for x in (KOZ, TAT, DOM)] + [mk(UZH, "MISSILE FIELDS", a + 0.2, RED, "target", 7)]
         + [mk(x, None, W("p36", "mobile"), ORANGE) for x in (TEY, YOS, NT, BAR, IRK)] + [mk(NSK, "MOBILE BASES", W("p36", "mobile"), ORANGE)]
         + [mk(GAD, "HARBOURS", W("p36", "harbours"), PALE, "sub"), mk(VIL, None, W("p36", "harbours"), PALE, "sub"),
            mk(ENG, "AIRFIELDS", W("p36", "airfields"), YELLOW, "base"), mk(UKR, None, W("p36", "airfields"), YELLOW, "base")],
  labels=[L([95, 52.0], "HIT IS NOT DESTROYED", W("p36", "hit", 2), YELLOW)])
a, b = b, W("p37", "russian")
R("c6-empty", a, b, [([45.6, 52.5], 4000), ([45.6, 52.5], 3100)], highlight=[HRU, HKZ],
  cities=[mk(TAT, "TATISHCHEVO FIELD", None, RED, "target", 9), mk(KOZ, "KOZELSK FIELD", None, RED, "target", 8),
          mk(DOM, "YASNY FIELD", None, RED, "target", 8), mk(TEY, None, None, ORANGE, "dot", 7), mk(YOS, None, None, ORANGE, "dot", 7)], rings=[{"at": TAT, "km": 150, "color": WHITE, "t": W("p37", "empty")}],
  labels=[L(off(TAT, 0, -300), "MAY BE EMPTY HOLES", W("p37", "empty"), YELLOW)])
a, b = b, S("p38")
R("c6-doctrine", a, b, [(a, [62.0, 56.0], 6600), (W("p37", "way"), [62.0, 55.0], 6200), (b, [62.0, 55.0], 5900)], highlight=RUS,
  source="Bulletin, Russian nuclear weapons 2026; CRS IF12672",
  cities=[mk(x, n, None, AMBER, "dot", 8) for x, n in ((KOZ, "KOZELSK"), (TAT, "TATISHCHEVO"), (DOM, "YASNY FIELD"), (UZH, "UZHUR"))],
  labels=[L([55, 61.0], "LAUNCH ON WARNING ALLOWED", W("p37", "allows"), AMBER), L([55, 57.5], "IF MISSILES ARE DETECTED", W("p37", "data"), WHITE),
          L([55, 49.0], "SILOS CAN LAUNCH IN MINUTES", W("p37", "leave"), YELLOW)])
a, b = b, S("p39")
OUT = [(TEY, -2.0, 2.0), (YOS, 3.0, 1.6), (NSK, -3.0, 2.2), (IRK, 3.0, 1.8), (BAR, -2.5, -2.0)]
R("c6-wheels", a, b, [(a, [70.0, 57.0], 6800), (W("p38", "drove"), [65.0, 57.0], 5000), (b, [68.0, 57.0], 5800)], highlight=RUS,
  source="russianforces.org, 2026-01 (one estimate)",
  cities=[mk(x, n, None, ORANGE, "dot", 7) for x, n in ((TEY, "TEYKOVO"), (YOS, "YOSHKAR-OLA"), (NT, None), (NSK, "NOVOSIBIRSK"), (BAR, None), (IRK, None))],
  lines=[line(p, [p[0] + 1.7 * dx, p[1] + dy], W("p38", "drove") + 0.2 * i, W("p38", "drove") + 0.2 * i + 2.0, AMBER, 3, True) for i, (p, dx, dy) in enumerate(OUT)],
  labels=[L([60, 66.0], "BASES MAY BE EMPTY", W("p38", "empty"), YELLOW), L([75, 64.0], "MOST LAUNCHERS HAVE WHEELS", W("p38", "wheels"), WHITE),
          L([85, 49.0], "ROUTES ARE ILLUSTRATIVE", W("p38", "somewhere"), MUTED)])
a, b = b, W("p39", "so")
G("c6-sea", a, b, [(a, 74, 20, 750), (W("p39", "sailed"), 72, 90, 650), (b, 68, 130, 700)], highlight=RUS,
  source="Bulletin, Russian nuclear weapons 2026; russianforces.org",
  markers=[mk(GAD, "HARBOUR HIT", a + 0.3, RED, "target", 8), mk([10, 75], "SUBMARINES ALREADY AT SEA", W("p39", "submarines"), AMBER, "sub", 10),
           mk([163, 49], "NOT REACHED", W("p39", "were"), WHITE, "sub", 10)])
a, b = b, S("p40")
R("c6-back", a, b, [(a, [70.0, 63.0], 7600), (W("p39", "how"), [60.0, 60.0], 6000), (b, [66.0, 60.0], 7000)], highlight=RUS,
  labels=[L([75, 62.0], "RUSSIA CAN STILL FIRE BACK", W("p39", "ability"), AMBER), L([75, 55.0], "HOW MUCH? NOT KNOWN", W("p39", "how"), WHITE),
          L([75, 49.5], "RESPONSE NOT SIMULATED", W("p39", "simulate"), YELLOW)],
  cities=[mk(x, n, None, MUTED, "dot", 6) for x, n in ((KOZ, "KOZELSK"), (TAT, "TATISHCHEVO"), (DOM, None), (UZH, "UZHUR"), (TEY, None), (NSK, None), (IRK, None))])
a, b = b, W("p40", "we")
spread = []
for i, x in enumerate((KOZ, TAT, DOM, UZH)):
    t = W("p40", "fallout") + 0.15 * i
    tip = off(x, 620, 0)
    spread += [line(off(x, 70, 0), tip, t, t + 1.2, YELLOW, 6), line(off(x, 470, 90), tip, t + 1.1, t + 1.4, YELLOW, 6),
               line(off(x, 470, -90), tip, t + 1.1, t + 1.4, YELLOW, 6)]
R("c6-fallout", a, b, [([63.0, 55.0], 7600), ([64.0, 55.0], 6400)], highlight=RUS, lines=spread,
  cities=[mk(x, None, a + 0.2 * i, RED, "target", 8) for i, x in enumerate((KOZ, TAT, DOM, UZH))],
  labels=[L([62, 63.0], "FALLOUT SPREADS", W("p40", "fallout"), YELLOW), L([62, 47.0], "DIRECTION ONLY", W("p40", "fallout") + 0.6, WHITE)])
a, b = b, W("p40", "it", 1)
E1 = off(GZ, 100, 0)
R("c6-arrow", a, b, [(a, [60.0, 51.0], 520), (W("p40", "arrow"), [60.3, 51.0], 340), (W("p40", "town"), [60.4, 51.0], 300), (b, [60.9, 51.0], 480)],
  highlight=[HRU, HKZ], source="Wind chosen for the simulation: from the west",
  cities=[mk(GZ, None, None, RED, "target", 9), mk(YASNY, "YASNY", W("p40", "town"), AMBER, "dot", 6)],
  lines=[line(off(GZ, 6, 0), E1, W("p40", "arrow"), W("p40", "arrow") + 2.0, YELLOW, 6),
         line(off(GZ, 82, 11), E1, W("p40", "arrow") + 1.9, W("p40", "arrow") + 2.2, YELLOW, 6),
         line(off(GZ, 82, -11), E1, W("p40", "arrow") + 1.9, W("p40", "arrow") + 2.2, YELLOW, 6)],
  labels=[L(off(GZ, -8, -28), "THE SILO", None, RED), L(off(GZ, 30, 45), "WIND FROM THE WEST (SIM)", W("p40", "west"), WHITE), L(off(GZ, 60, -35), "ARROW POINTS EAST", W("p40", "east"), YELLOW),
          L([61.8, 50.4], "KAZAKHSTAN", W("p40", "kazakh"), WHITE)])
a, b = b, S("p41")
R("c6-direction", a, b, [([60.6, 51.0], 480), ([60.1, 51.0], 360)], highlight=[HRU, HKZ],
  cities=[mk(GZ, None, None, RED, "target", 9), mk(YASNY, "YASNY", None, AMBER, "dot", 6)],
  lines=[line(off(GZ, 6, 0), E1, None, None, YELLOW, 6), line(off(GZ, 82, 11), E1, None, None, YELLOW, 6), line(off(GZ, 82, -11), E1, None, None, YELLOW, 6)],
  labels=[L(off(GZ, 0, -28), "THE SILO", None, RED), L(off(GZ, 60, -40), "DIRECTION ONLY", a + 0.1, YELLOW)])
a, b = b, W("p41", "military")
R("c6-cities", a, b, [(a, [46.0, 60.0], 7500), (W("p41", "severomorsk"), [44.0, 61.0], 7600), (W("p41", "novosibirsk"), [56.0, 61.0], 7600), (b, [58.0, 61.0], 7600)],
  highlight=RUS,
  cities=[mk(ENG, "BASE BESIDE ENGELS", W("p41", "engels"), YELLOW, "base", 9), mk(SEV, "BASE BESIDE SEVEROMORSK", W("p41", "severomorsk"), PALE, "sub", 9),
          mk(NSK, "BASE NEAR NOVOSIBIRSK", W("p41", "novosibirsk"), ORANGE, "dot", 9)]
         + [mk(x, None, None, MUTED, "dot", 7) for x in (ENG, SEV, NSK, TEY, YOS, KOZ, TAT)],
  labels=[L([50, 66.0], "AIM POINTS NEAR TOWNS", a + 0.3, WHITE)])
a, b = b, S("p42")
R("c6-civil", a, b, [([55.0, 58.0], 4200), ([55.0, 57.0], 3400)], highlight=RUS,
  cities=[mk(x, n, None, ORANGE, "dot", 8) for x, n in ((ENG, "ENGELS BASE"), (TEY, "TEYKOVO BASE"), (YOS, "YOSHKAR-OLA BASE"), (NSK, None), (BAR, None))],
  labels=[L([55, 61.0], "MILITARY TARGETS", None, WHITE), L([55, 52.0], "DOES NOT MEAN NO CIVILIANS", a + 0.5, YELLOW)])
a, b = b, W("p42", "one", 1)
add("c6-notoll", "stamp", a, b, "SIMULATION", text="NO DEATH TOLL", line="We give none for this simulation", color=WHITE)
a, b = b, W("p42", "and")
R("c6-nrdc", a, b, [(a, [60.0, 60.0], 7800), (W("p42", "modelled"), [55.0, 57.0], 5600), (b, [50.0, 56.0], 4600)], "REAL DATA", highlight=RUS,
  source="NRDC, The U.S. Nuclear War Plan, 2001",
  cities=[mk(x, None, None, MUTED, "dot", 6) for x in (KOZ, TAT, DOM, UZH, TEY, YOS, NSK, ENG)],
  labels=[L([60, 64.0], "A 2001 NRDC STUDY", W("p42", "study") - 0.6, YELLOW), L([60, 58.0], "LARGER, DIFFERENT ATTACK", W("p42", "larger"), WHITE),
          L([60, 50.0], "ON RUSSIAN NUCLEAR FORCES", W("p42", "russian"), WHITE)])
a, b = b, S("p43")
add("c6-estimate", "number", a, b, "REAL DATA", value="8 to 12 million", label="civilians killed in a larger, different attack", color=WHITE,
    sub="NRDC 2001 estimate, not a toll for this simulation", source="NRDC, 2001")
a, b = b, W("p43", "in", 3)
R("c6-america", a, b, [(a, [-100.0, 41.0], 6000), (W("p43", "submarines"), [-101.0, 40.0], 5000), (b, [-101.0, 41.0], 5600)], highlight=[HUS],
  cities=[mk(BANGOR, "SOME HAVE NOT FIRED", W("p43", "submarines"), BLUE, "sub", 11), mk(KINGSBAY, None, W("p43", "submarines"), BLUE, "sub", 11)],
  labels=[L([-100, 45.0], "BACK IN AMERICA", a + 0.2, WHITE), L([-100, 36.0], "WARHEADS STILL IN STORAGE", W("p43", "storage"), YELLOW)])
a, b = b, W("p43", "cannot")
G("c6-leaders", a, b, [(76, 55, 520), (76, 35, 560)], "REAL HISTORY", highlight=[HUS, HRU, hi(CN, CHINA)], source="PBS NewsHour; Korea Times, 2026-11",
  markers=[mk([114.06, 22.54], "SHENZHEN, NOVEMBER 2026", W("p43", "november"), YELLOW, "target", 8), mk([98, 37], "CHINA", W("p43", "chinese"), CHINA, "target"), mk(MOSCOW, "RUSSIA", W("p43", "russian"), AMBER, "target"),
           mk(DC, "UNITED STATES", W("p43", "american"), BLUE, "target")])
a, b = b, S("p44")
add("c6-never", "stamp", a, b, "REAL HISTORY", text="NEVER FOUGHT", line="A nuclear war cannot be won and must never be fought", color=YELLOW,
    source="PBS NewsHour; Korea Times, 2026-11")
add("end", "endslate", b, END, "", drift=True, title="Where the fallout goes",
    line="One ground burst in eastern Ukraine, and where the wind could carry its fallout.")

# ------------------------------------------------------------------ Shorts only: vertical overrides (the long video ignores `short`)
BY = {s["id"]: s for s in shots}


def split_label(sid, at, to, text=None):
    """vertical cut: a city keeps its marker and its name moves to a separate label below, so plates do not collide"""
    s = BY[sid]
    over = s.setdefault("short", {})
    cities = over.get("cities", s["cities"])
    old = next(c for c in cities if c["at"] == at)
    lab = L(to, text or old["label"], None, old["color"])
    if "t" in old:
        lab["t"] = old["t"]
    over["cities"] = [{k: v for k, v in c.items() if k != "label"} if c["at"] == at else c for c in cities]
    over["labels"] = over.get("labels", s.get("labels", [])) + [lab]


# s2: everything on screen from the first frame; Malmstrom's plate no longer hides Minot
BY["c1-holds"]["short"] = {"cities": [{k: v for k, v in c.items() if k != "t"} for c in BY["c1-holds"]["cities"]],
                           "labels": [{k: v for k, v in x.items() if k != "t"} for x in BY["c1-holds"]["labels"]]}
split_label("c1-deployed", MALM, MALM)
split_label("c1-estimate-map", MALM, MALM)
BY["c1-deployed"]["short"]["labels"] = [dict(x, at=[-100.0, 43.0]) if x["text"] == "INDEPENDENT ESTIMATE" else x for x in BY["c1-deployed"]["short"]["labels"]
                                      if x["text"] != "SOUTH DAKOTA"]
BY["c1-estimate"]["short"] = {"label": "warheads in the first minutes"}
# s1: both launch areas and their routes from the first frame
BY["c4-subs"]["short"] = {"markers": [{k: v for k, v in m.items() if k != "t"} for m in BY["c4-subs"]["markers"][:2]] + BY["c4-subs"]["markers"][2:],
                          "arcs": [dict(x, t0=0.0, t1=4.0 + 0.5 * i) for i, x in enumerate(BY["c4-subs"]["arcs"])]}
# s3: names under their own markers, and the launch line clear of Yasny
split_label("c6-empty", TAT, [45.6, 49.5])
split_label("c6-empty", DOM, [59.6, 48.5])
BY["c6-empty"]["short"]["labels"] = [dict(x, at=[45.6, 46.0]) if x["text"] == "MAY BE EMPTY HOLES" else x for x in BY["c6-empty"]["short"]["labels"]]
BY["c6-doctrine"]["short"] = {"labels": [dict(x, at=[55.0, 45.0]) if x["text"] == "SILOS CAN LAUNCH IN MINUTES" else x for x in BY["c6-doctrine"]["labels"]]}

# ------------------------------------------------------------------ audio, banner, episode
booms = []
for s in shots:
    if s.get("flashT") is not None:
        booms.append(s["start"] + s["flashT"])
    if s.get("burst"):
        booms.append(s["start"] + s["burst"]["t"])
booms = [round(t, 2) for t in sorted(booms)]
FLASH = FL + 0.05
b0 = FL
episode = {"slug": EP.name, "fps": 60, "width": 1920, "height": 1080, "durationSeconds": END,
           "narration": f"episodes/{EP.name}/narration.wav",
           "banner": {"start": b0, "end": round(b0 + 3.5, 2), "line": "BUILT FROM PUBLISHED MODELS"},
           "musicPlan": [
               {"src": "bed_tense.mp3", "from": 0, "to": S("p04") + 1, "loop": [3, 92], "gain_db": -15},
               {"src": "bed.mp3", "from": S("p04") - 1, "to": S("p15") + 1, "loop": [2, 174], "gain_db": -17},
               {"src": "bed_tense.mp3", "from": S("p15") - 1, "to": END, "loop": [3, 92], "gain_db": -15},
           ],
           "sfxPlan": [{"src": "impact.mp3", "t": round(s["start"] + 0.15, 2), "gain_db": -10} for s in shots if s["type"] == "chapter"]
                    + [{"src": "whoosh.mp3", "t": round(max(0, s["start"] - 0.4), 2), "gain_db": -14} for s in shots if s["type"] == "stamp"]
                    + [{"src": "radar.mp3", "t": s["start"], "gain_db": -14} for s in shots if s["type"] == "radar"]
                    + [{"src": "boom.mp3", "t": t, "gain_db": -5} for t in booms],
           "attribution": "Maps: Natural Earth (public domain); OpenStreetMap contributors (ODbL) via OpenFreeMap and OpenMapTiles. Narration: AI-generated.",
           "shots": shots}
(EP / "episode.json").write_text(json.dumps(episode, indent=1, ensure_ascii=False), encoding="utf-8")
prev = 0
for s in shots:
    flag = "" if abs(s["start"] - prev) < 0.01 else f"  <-- gap/overlap {s['start'] - prev:+.2f}"
    dur = s["end"] - s["start"]
    flag += "  <-- SHORT" if dur < 1.5 else ""
    flag += "  <-- LONG" if dur > (8 if s["start"] < 90 else 17) and s["type"] != "endslate" else ""
    print(f"{s['id']:18} {s['type']:9} {s['start']:7.1f} {s['end']:7.1f} {dur:5.1f}{flag}")
    prev = s["end"]
print(len(shots), "shots,", END, "s")
