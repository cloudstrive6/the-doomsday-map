"""Director pass for episode 044: the launch order, the first six minutes.
Cold open: a missile reaching the North Korean valley and the flash, under the banner; then back to the order and the silo
door. Real data and history (test flight, sole authority, false warnings), then one simulated order followed from
Washington to Montana to Sangnam-ni, rings, and the day after.
Clocks: cold open uses wall clocks (a spoken flashback). From "minute zero" the clock is T+ since the order and only
ever goes forward: order 04:55 Washington, silo door T+05:00, burst T+31:18 (19:26 in North Korea).
Colours: US blue, North Korea violet, Russia and China amber, red only for the strike, its rings and SIMULATION.
The great circle's short clip of China is drawn by the globe arc and never labelled or claimed. No toll, no people.
The silo, launch control centres and airborne post positions are invented and labelled so.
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
RED, AMBER, ORANGE, WHITE, YELLOW, BLUE, MUTED, VIOLET = (
    "#FF3B3B", "#F2B01E", "#FF7A1A", "#FFFFFF", "#FFD23F", "#6EA8FF", "#8FA0B5", "#B48CFF")
SUN = sc["sun"]
ST = sc["strikes"][0]
FX = ST["effects"]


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


# ------------------------------------------------------------------ places [lon, lat]
GZ = [ST["target_lon"], ST["target_lat"]]
SILO = [ST["launch_lon"], ST["launch_lat"]]
MALMSTROM, WARREN, MINOT = [-111.19, 47.50], [-104.87, 41.13], [-101.36, 48.42]
VANDENBERG, KWAJ = [-120.57, 34.74], [167.73, 8.72]
DC, WHITEHOUSE, CAPITOL, PENTAGON = [-77.03, 38.895], [-77.0365, 38.8977], [-77.0091, 38.8899], [-77.0560, 38.8710]
OFFUTT = [-95.91, 41.12]
PYONGYANG, SEOUL, DMZ = [125.75, 39.02], [126.98, 37.57], [128.45, 38.60]
YUSANG, SINPUNG = [126.26, 39.45], [125.28, 40.32]
VLADI, MOSCOW, BEIJING = [131.9, 43.12], [37.62, 55.75], [116.40, 39.90]
ANDOYA = [16.0, 69.3]
NAGASAKI = [129.87, 32.75]
SANGNAMRI = [128.53789, 40.84826]
LCC, LCC2, AIRPOST = [-109.3, 47.3], [-108.4, 48.0], [-106.5, 46.6]
US, NK, SK, RU, CN, CA, JP = "840", "408", "410", "643", "156", "124", "392"

# basemap village names in Korean script are muted: an off-frame label containing a name hides it
CITY = json.load(open(ROOT / "video" / "public" / "city" / "sangnam-ni.json", encoding="utf-8"))
MUTE = " ".join(p["name"] for p in CITY["places"] if not p["name"].isascii())
OSM = "Map: OpenStreetMap contributors"
FAR = [0.0, 0.0]   # ground zero for city shots with no strike (keeps the crosshair off the map)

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


HUS, HNK, HRU, HCN, HSK, HCA = hi(US, BLUE), hi(NK, VIOLET), hi(RU, AMBER), hi(CN, AMBER), hi(SK, "#C8D2DC"), hi(CA, "#C8D2DC")


TOWNS = [("GREAT FALLS", [-111.30, 47.50]), ("HELENA", [-112.04, 46.59]), ("BILLINGS", [-108.50, 45.78]),
         ("MISSOULA", [-113.99, 46.87]), ("HAVRE", [-109.68, 48.55]), ("LEWISTOWN", [-109.43, 47.06])]
FIELD = [[round(-111.6 + 0.62 * i + 0.21 * ((i * 7 + j * 3) % 4), 3), round(46.55 + 0.46 * j + 0.11 * ((i * 5 + j) % 3), 3)]
         for i in range(7) for j in range(5) if (i * 3 + j * 5) % 7]


NEAR = [("HELENA", [-112.04, 46.59]), ("LEWISTOWN", [-109.43, 47.06]), ("FORT BENTON", [-110.67, 47.82])]


def mt(towns=NEAR):
    """silo field dots (positions simulated) and Montana towns (only towns that stay inside the view)"""
    out = [mk(p, None, None, "#7FA6D9", "base", 6) for p in FIELD]
    out += [mk(at, n, None, MUTED, "dot", 5) for n, at in towns]
    return out


MT_OUTLINE = json.load(open(EP / "montana.json", encoding="utf-8"))
MTZ = [{"points": MT_OUTLINE, "color": BLUE, "fillOpacity": 0.07, "solid": True, "strokeWidth": 3}]
CAPITALS = [("HELSINKI", [24.94, 60.17]), ("MINSK", [27.57, 53.9]), ("KYIV", [30.52, 50.45]), ("WARSAW", [21.01, 52.23]),
            ("STOCKHOLM", [18.07, 59.33])]


def MT(at=None):
    """Montana emphasis for silo-field views: blue US, the state outline and its name"""
    return dict(highlight=[HUS], zones=MTZ), [L(at or [-108.4, 46.2], "MONTANA", None, BLUE)]


def localise(kw, a, b):
    """timed items are written in absolute seconds; shots want shot-local seconds"""
    out = {}
    for key, items in kw.items():
        if isinstance(items, list):
            res = []
            for it in items:
                if isinstance(it, dict):
                    it = dict(it)
                    if key in ("labels", "cities", "sites", "markers") and "t" in it:
                        if it["t"] > b - 1.2:
                            print(f"LATE {key} {it.get('text') or it.get('label')} {it['t']:.1f} in {a:.1f}-{b:.1f}")
                            it["t"] = b - 1.3
                    for k in ("t", "t0", "t1"):
                        if k in it:
                            it[k] = round(it[k] - a, 2)
                            if k == "t" and key in ("labels", "cities", "markers") and it[k] <= 0.02:
                                del it[k]
                res.append(it)
            out[key] = res
        elif isinstance(items, dict) and "t0" in items:
            out[key] = dict(items, t0=round(items["t0"] - a, 2), t1=round(items["t1"] - a, 2))
        elif key == "burst":
            out[key] = dict(items, t=round(items["t"] - a, 2))
        else:
            out[key] = items
    return out


def add(sid, kind, a, b, tag, **kw):
    shots.append(dict(id=sid, type=kind, start=round(a, 3), end=round(b, 3), tag=tag, **kw))


def keys(a, b, cam):
    """cam: [(a, b)] views spread evenly, or [(abs time, ...)]"""
    n = len(cam) - 1
    return [round((b - a) * i / n, 2) for i in range(len(cam))]


def R(sid, a, b, cam, tag="SIMULATION", **kw):
    """region shot, cam = [(center, widthKm)] or [(absT, center, widthKm)]"""
    ts = [round(c[0] - a, 2) for c in cam] if len(cam[0]) == 3 else keys(a, b, cam)
    ks = [{"t": max(0, t), "center": c[-2], "widthKm": c[-1]} for t, c in zip(ts, cam)]
    add(sid, "region", a, b, tag, view={"center": ks[0]["center"], "widthKm": ks[0]["widthKm"]}, camera=ks, **localise(kw, a, b))


def C(sid, a, b, cam, tag="SIMULATION", city="sangnam-ni", gz=GZ, rings=(), flash=None, **kw):
    """city shot (real streets), same camera format as R"""
    ts = [round(c[0] - a, 2) for c in cam] if len(cam[0]) == 3 else keys(a, b, cam)
    ks = [{"t": max(0, t), "center": c[-2], "widthKm": c[-1]} for t, c in zip(ts, cam)]
    kw["labels"] = list(kw.get("labels", []))
    kw = localise(dict(kw, rings=list(rings)), a, b)
    if city == "sangnam-ni":
        kw["labels"].append(L([0.0, 0.0], MUTE))
    sh = {}
    if flash is not None:
        sh["flashT"] = round(flash - a, 2)
    if city == "sangnam-ni":
        kw.setdefault("roadTone", 2.2)
    add(sid, "city", a, b, tag, city=city, gz=gz, view={"center": ks[0]["center"], "widthKm": ks[0]["widthKm"]},
        camera=ks, **kw, **sh)


def DCITY(sid, a, b, cam, tag="SIMULATION", **kw):
    cam = [(*c[:-1], round(max(8.0, c[-1] * 1.8), 1)) for c in cam]   # close views turn streets into white bands
    kw["sites"] = [{"at": x, "color": BLUE} for x in (WHITEHOUSE, CAPITOL, PENTAGON)]
    C(sid, a, b, cam, tag, city="washington", gz=FAR, roadTone=0.55, **kw)


def G(sid, a, b, cam, tag="SIMULATION", sim_sun=None, **kw):
    """globe shot, cam = [(lat, lon, scale)] or [(absT, lat, lon, scale)]"""
    ts = [round(c[0] - a, 2) for c in cam] if len(cam[0]) == 4 else keys(a, b, cam)
    ks = [{"t": max(0, t), "lat": c[-3], "lon": c[-2], "scale": c[-1]} for t, c in zip(ts, cam)]
    if (tag == "SIMULATION") if sim_sun is None else sim_sun:
        kw.setdefault("sun", SUN)
    else:
        kw.setdefault("sun", {"lat": 15, "lon": ks[0]["lon"] - 25})
    add(sid, "globe", a, b, tag, camera=ks, **localise(kw, a, b))


def chapter(sid, a, kicker, title, tag, d=3.0):
    add(sid, "chapter", a, a + d, tag, kicker=kicker, title=title)
    return round(a + d, 3)


def ring(km, label, color, t, angle):
    return {"km": km, "label": label, "color": color, "t": t, "angle": angle}


FB_KM, P5_KM, TH_KM, P1_KM = 0.75, round(FX["psi5_km"], 1), round(FX["thermal3_km"], 1), round(FX["psi1_km"], 1)


def FB(t):
    return ring(FB_KM, "FIREBALL RADIUS", WHITE, t, 320)


def P5(t, label="HOUSES COLLAPSE"):
    return ring(P5_KM, label, RED, t, 55)


def TH(t):
    return ring(TH_KM, "BURNS", ORANGE, t, 125)


def P1(t):
    return ring(P1_KM, "WINDOWS BREAK", YELLOW, t, 240)


# ------------------------------------------------------------------ the simulation clock (seconds since the order)
FL = 4.35
ZERO = W("p25", "zero")
DOOR = W("p31", "minute")
BURST = W("p36", "bursts") + 0.1
IMPACT = 1878                                  # T+31:18 = 19:26 in North Korea
END = round(max(w["end"] for w in WORDS) + 10, 2)
# the launch itself plays in real time ("minute five" to "nobody can bring it back"); only the flight is compressed
ANCH = [(ZERO, 0), (DOOR, 300), (S("p32"), 300 + S("p32") - DOOR), (W("p35", "about"), IMPACT - 18), (BURST, IMPACT), (S("p44"), IMPACT + 80), (END, IMPACT + 1200)]


def sim(t):
    for (t0, v0), (t1, v1) in zip(ANCH, ANCH[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * max(0, t - t0) / (t1 - t0), (v1 - v0) / (t1 - t0)
    return ANCH[-1][1], 0


def TP(a, label="SINCE THE ORDER (SIM)"):
    v, rate = sim(a)
    v = int(round(v))
    s = f"T+{v // 3600:02d}:{v % 3600 // 60:02d}:{v % 60:02d}" if v >= 3600 else f"T+{v // 60:02d}:{v % 60:02d}"
    return {"clock": s, "clockLabel": label, "clockRate": round(rate, 3) if a >= ZERO else 0}


def WALL(clock, place):
    return {"clock": clock, "clockLabel": place, "clockRate": 0}


NKW = "NORTH KOREA (SIM)"
DCW = "WASHINGTON (SIM)"


def route(a, b, t0=DOOR + 0.5, t1=None, **kw):
    t1 = W("p35", "reaches") if t1 is None else t1
    """the simulated missile's great circle, drawn in step with the clock"""
    return dict({"from": SILO, "to": GZ, "t0": t0, "t1": t1, "color": RED, "loft": 0.1, "width": 3}, **kw)


# ================================================================== cold open: the flash, then back
G("open-approach", 0.0, FL, [(45, 140, 1500), (41, 129, 2700)], **WALL("19:26", NKW), highlight=[HNK],
  arcs=[route(0, FL, t0=-30.0, t1=FL, loft=0.06)],
  markers=[mk(GZ, "MISSILE BASE (SIM TARGET)", None, RED, "target", 8), mk(PYONGYANG, "PYONGYANG", 0.9, VIOLET),
           mk(SEOUL, "SEOUL", 1.6, WHITE), mk(VLADI, "VLADIVOSTOK", 2.6, AMBER)])
C("open-flash", FL, S("p02"), [(FL, GZ, 9.0), (FL + 1.6, GZ, 12.0), (S("p02"), off(GZ, 0.4, 0), 17.0)], flash=FL + 0.05,
  **WALL("19:26", NKW), rings=[FB(FL + 0.3), P5(FL + 1.8)],
  labels=[L(off(GZ, -3.6, 1.6), "SANGNAM-NI VALLEY", FL + 0.9, VIOLET), L(off(GZ, 1.6, -2.4), "HYPOTHETICAL TARGET", W("p01", "this") + 0.6, YELLOW)])
a, b = S("p02"), W("p02", "just")
G("open-earlier", a, b, [(52, 170, 850), (62, -112, 620)], **WALL("04:55", DCW), highlight=[HUS, HNK],
  markers=[mk(GZ, "TARGET", None, RED, "target"), mk(DC, "WASHINGTON", a + 2.2, BLUE)])
a, b = b, S("p03")
DCITY("open-order", a, b, [(a, DC, 12.0), (W("p02", "president"), WHITEHOUSE, 5.0), (b, WHITEHOUSE, 4.0)], **WALL("04:55", DCW),
  labels=[L(off(DC, -1.6, 1.2), "WASHINGTON, BEFORE DAWN", a + 0.2, BLUE), L(WHITEHOUSE, "THE PRESIDENT", W("p02", "president"), BLUE),
          L(off(WHITEHOUSE, -0.4, -0.5), "GIVES AN ORDER", W("p02", "order") - 0.3, YELLOW)])
a, b = b, W("p03", "past")
R("open-silo", a, b, [([-109.5, 47.3], 1900), (SILO, 950)], **WALL("05:00", DCW),
  cities=mt() + [mk(SILO, "A SILO (POSITION INVENTED)", W("p03", "silo"), RED, "target", 9), mk(MALMSTROM, "MALMSTROM", a + 0.4, BLUE, "base")],
  highlight=[HUS], zones=MTZ, countryLabels=[{"iso": CA, "text": "CANADA", "color": MUTED}], labels=[L([-109.5, 46.2], "MONTANA", a + 0.2, WHITE)])
a, b = b, S("p04")
G("open-norecall", a, b, [(52, -112, 1600), (60, -135, 950)], **WALL("05:00", DCW), highlight=[HUS],
  arcs=[route(a, b, t0=a - 0.2, t1=a + 24)], markers=[mk(SILO, "SILO", None, BLUE, "base"), mk([-135, 62], "NO RECALL", a + 0.9, YELLOW, "ring", 3)])
a, b = b, S("p05") - 0.9
DCITY("open-who", a, b, [(CAPITOL, 5.0), (PENTAGON, 8.0)], **WALL("04:55", DCW),
  labels=[L(PENTAGON, "WHO COULD STOP IT?", None, YELLOW)])

# ================================================================== chapter 01: one person's order
a = chapter("c1-card", b, "CHAPTER 01", "One person's order", "REAL DATA", 2.4)
b = W("p05", "routine")
R("c1-vandenberg", a, b, [([-119.0, 37.0], 2600), ([-119.5, 35.5], 1100)], "REAL DATA", highlight=[HUS], source="Air & Space Forces; US Air Force",
  cities=[mk(VANDENBERG, "VANDENBERG", W("p05", "unarmed") - 1.6, BLUE, "base", 9)],
  labels=[L([-122.0, 36.8], "17 NOVEMBER 2026", a + 0.3, YELLOW), L([-118.2, 36.6], "CALIFORNIA", W("p05", "california") - 0.3, WHITE), L([-119.5, 33.9], "UNARMED MINUTEMAN III", W("p05", "unarmed") + 0.5, WHITE)])
a, b = b, S("p06")
G("c1-test", a, b, [(34, -125, 1700), (30, -150, 900)], "REAL DATA", source="Air & Space Forces", highlight=[HUS],
  arcs=[{"from": VANDENBERG, "to": KWAJ, "t0": a + 0.3, "t1": S("p06") + 7.5, "color": BLUE, "loft": 0.12, "width": 3}],
  markers=[mk(VANDENBERG, "CALIFORNIA", None, BLUE, "base"), mk([-133, 41], "A ROUTINE TEST", a + 0.2, WHITE, "ring", 2),
           mk([-140, 24], "SCHEDULED YEARS AGO", W("p05", "scheduled"), YELLOW, "ring", 2), mk([-158, 33], "TO CHECK IT STILL WORKS", W("p05", "check"), WHITE, "ring", 2)])
a, b = b, W("p06", "in")
G("c1-kwaj", a, b, [(30, -150, 900), (24, -168, 760)], "REAL DATA", source="Air & Space Forces", highlight=[HUS],
  arcs=[{"from": VANDENBERG, "to": KWAJ, "t0": a - 4.0, "t1": a + 3.0, "color": BLUE, "loft": 0.12, "width": 3}],
  markers=[mk(VANDENBERG, "CALIFORNIA", None, BLUE, "base"), mk(KWAJ, "KWAJALEIN", W("p06", "end"), BLUE, "target", 8)])
a, b = b, S("p07")
R("c1-kwaj2", a, b, [([170.0, 10.0], 3000), (KWAJ, 1700)], "REAL DATA", source="Air & Space Forces",
  highlight=[hi("584", "#C8D2DC")], caption="About 4,200 miles from California",
  cities=[mk(KWAJ, "KWAJALEIN", None, BLUE, "target", 10), mk([171.38, 7.09], "MAJURO", a + 0.8, WHITE),
          mk([165.38, 11.6], "BIKINI", a + 1.6, WHITE), mk([162.33, 11.5], "ENEWETAK", a + 2.4, WHITE)],
  lines=[{"from": VANDENBERG, "to": KWAJ, "t0": a + 0.2, "t1": a + 3.0, "color": BLUE, "width": 4}],
  labels=[L([168.5, 5.5], "MARSHALL ISLANDS", a + 0.4, WHITE), L([172.5, 10.5], "PACIFIC OCEAN", W("p06", "pacific"), MUTED)])
a, b = b, W("p07", "difference")
R("c1-same", a, b, [([-108, 43], 5200), ([-111, 41], 3900)], "REAL DATA", highlight=[HUS], source="Bulletin Nuclear Notebook 2026; scenario",
  cities=[mk(VANDENBERG, "TEST: UNARMED", a + 0.8, BLUE, "base", 8)],
  labels=[L([-100, 36.5], "SAME MISSILE TYPE", W("p07", "same") - 0.4, YELLOW)])
a, b = b, S("p08")
G("c1-same2", a, b, [(40, -112, 1500), (42, -110, 1900)], "REAL DATA", source="Bulletin Nuclear Notebook 2026; scenario", highlight=[HUS],
  caption="Who told it to fly?",
  markers=[mk(VANDENBERG, "TEST: UNARMED", None, BLUE, "base"), mk(SILO, "OUR STORY: ONE WARHEAD", a + 0.8, RED, "target", 8)])
a, b = b, W("p08", "he")
DCITY("c1-sole", a, b, [(DC, 9.0), (WHITEHOUSE, 4.0)], "REAL DATA", source="CRS IF10521; Arms Control Today",
  labels=[L(WHITEHOUSE, "THE PRESIDENT", None, BLUE), L(off(WHITEHOUSE, -0.9, 0.7), "SOLE AUTHORITY", W("p08", "sole"), YELLOW),
          L(off(WHITEHOUSE, -0.9, -0.7), "TO ORDER NUCLEAR USE", W("p08", "order"), WHITE)])
a, b = b, S("p09")
DCITY("c1-congress", a, b, [(a, CAPITOL, 4.0), (a + 3.4, CAPITOL, 6.0), (b, off(CAPITOL, -1.5, 0), 9.0)], "REAL DATA", source="CRS IF10521; Arms Control Today",
  labels=[L(CAPITOL, "CONGRESS", a + 0.2, BLUE), L(PENTAGON, "MILITARY LEADERS", W("p08", "military"), BLUE),
          L(off(CAPITOL, -0.9, -0.7), "NEITHER CAN OVERRULE", W("p08", "neither"), YELLOW)])
a, b = b, W("p09", "and")
DCITY("c1-noveto", a, b, [(PENTAGON, 6.0), (PENTAGON, 3.6)], "REAL DATA", source="CRS IF10521; Arms Control Today",
  labels=[L(PENTAGON, "THE PENTAGON", None, BLUE), L(off(PENTAGON, -0.8, 0.6), "DEFENCE SECRETARY: NO VETO", W("p09", "veto") - 0.8, YELLOW),
          L(off(PENTAGON, -0.8, -0.6), "JOINT CHIEFS: NO VETO", W("p09", "chairman"), WHITE)])
a, b = b, S("p10")
G("c1-firstuse", a, b, [(38, -100, 1100), (40, -90, 1400)], "REAL DATA", source="CRS IF10521", highlight=[HUS],
  caption="The US has never promised not to use these weapons first",
  markers=[mk(DC, "WASHINGTON", None, BLUE, "target"), mk([-99, 39], "NO FIRST-USE PLEDGE", W("p09", "promised") - 0.2, YELLOW, "ring", 3)])
a, b = b, W("p10", "in")
R("c1-limit", a, b, [(a, [-101, 42.5], 4200), (W("p10", "refuse"), [-103, 43.5], 3000), (b, [-101, 42.5], 3300)], "REAL DATA", highlight=[HUS],
  source="CRS IF10521; Kehler testimony 2017",
  cities=[mk(MALMSTROM, "MALMSTROM", None, BLUE, "base", 9), mk(MINOT, "MINOT", None, BLUE, "base", 9), mk(WARREN, "F.E. WARREN", None, BLUE, "base", 9),
          mk(OFFUTT, "STRATEGIC COMMAND", W("p10", "service") + 0.6, WHITE, "target", 8)],
  labels=[L([-101, 40.6], "ONE LIMIT", W("p10", "limit"), YELLOW), L([-101, 39.0], "ORDERS CAN BE QUESTIONED", W("p10", "question"), WHITE),
          L([-101, 37.4], "AN ILLEGAL ONE REFUSED", W("p10", "refuse"), WHITE)])
a, b = b, S("p11")
C("c1-stratcom", a, b, [(a, OFFUTT, 30.0), (a + 3.6, OFFUTT, 14.0), (b, off(OFFUTT, 0.5, 0.5), 8.0)], "REAL HISTORY", city="omaha", gz=FAR,
  source="UPI, 2017; VOA",
  labels=[L(OFFUTT, "STRATEGIC COMMAND", a + 0.2, BLUE), L(off(OFFUTT, -2.4, 1.3), "2017: ITS COMMANDER", W("p10", "seventeen"), YELLOW),
          L(off(OFFUTT, -2.4, -0.7), "IF ILLEGAL, I WOULD SAY SO", W("p10", "illegal"), WHITE),
          L(off(OFFUTT, 0.3, -0.8), "AND OFFER LEGAL OPTIONS", W("p10", "options") - 0.6, WHITE)])
a, b = b, W("p11", "bills")
G("c1-badlegal", a, b, [(38, -96, 1500), (39, -88, 1900)], "REAL DATA", highlight=[HUS], source="CRS IF10521; Arms Control Today",
  caption="A legal order cannot be refused because it is bad",
  markers=[mk(DC, "THE ORDER", None, BLUE, "target"), mk([-108, 47], "BAD BUT LEGAL?", a + 0.9, YELLOW, "ring", 3),
           mk(MINOT, None, a + 2.2, BLUE, "base"), mk(WARREN, None, a + 2.4, BLUE, "base"), mk(MALMSTROM, None, a + 2.6, BLUE, "base")])
a, b = b, W("p11", "none")
DCITY("c1-bills", a, b, [(off(CAPITOL, 0.4, 0), 4.0), (CAPITOL, 6.0)], "REAL DATA", source="Arms Control Today; CRS IF10521",
  labels=[L(CAPITOL, "CONGRESS", None, BLUE), L(off(CAPITOL, -0.9, 0.7), "BILLS: REQUIRE CONGRESS", W("p11", "require"), WHITE),
          L(off(CAPITOL, -0.9, -0.7), "INTRODUCED AGAIN AND AGAIN", W("p11", "introduced"), YELLOW)])
a, b = b, S("p12")
add("c1-nolaw", "number", a, b, "REAL DATA", value="0", label="of these bills has become law", color=YELLOW,
    sub="Introduced again and again", source="Arms Control Today; CRS IF10521")
a, b = b, W("p12", "how")
R("c1-wings", a, b, [(a, [-104, 44.5], 3400), (W("p12", "spread"), [-106.5, 44.8], 2500)], "REAL DATA", highlight=[HUS],
  source="Bulletin Nuclear Notebook 2026; Air & Space Forces",
  labels=[L([-106.5, 45.6], "400 MISSILES ON ALERT", W("p12", "four"), YELLOW), L([-110.5, 42.5], "ONE WARHEAD EACH", W("p12", "warhead"), WHITE)],
  cities=[mk(x, None, None, BLUE, "base", 9) for x in (WARREN, MINOT, MALMSTROM)] + [mk(WARREN, "F.E. WARREN, WYOMING", W("p12", "wyoming"), BLUE, "base", 9), mk(MINOT, "MINOT, NORTH DAKOTA", W("p12", "north"), BLUE, "base", 9),
          mk(MALMSTROM, "MALMSTROM, MONTANA", W("p12", "montana"), BLUE, "base", 9)])
a, b = b, S("p13") - 0.9
R("c1-howfast", a, b, [([-107.5, 46.6], 2000), (SILO, 800)], "REAL DATA", highlight=[HUS], zones=MTZ,
  source="Bulletin Nuclear Notebook 2026",
  cities=mt() + [mk(SILO, None, None, RED, "target", 10)],
  labels=[L(off(SILO, 0, 85), "HOW FAST CAN ONE BE GONE?", a + 0.1, YELLOW)])

# ================================================================== chapter 02: about five minutes
a = chapter("c2-card", b, "CHAPTER 02", "About five minutes", "REAL HISTORY", 2.6)
b = W("p13", "a")
mtk, mtl = MT([-108.6, 46.6])
R("c2-five", a, b, [([-110.0, 47.4], 850), ([-110.0, 47.4], 650)], "REAL DATA", source="UCS; FactCheck (outside estimates)",
  cities=mt() + [mk(MALMSTROM, "MALMSTROM", None, BLUE, "base", 9)], **mtk,
  labels=[L([-110.2, 48.3], "ORDER TO LAUNCH: ~5 MIN", W("p13", "five"), YELLOW), L([-110.2, 46.8], "NO OFFICIAL TIMELINE", W("p13", "official"), WHITE)] + mtl)
a, b = b, W("p13", "once")
add("c2-bars", "bars", a, b, "REAL DATA", title="Order to launch", sub="Outside estimates, not official", source="UCS; Arms Control Today",
    bars=[{"label": "Silo missiles", "value": 5, "display": "ABOUT 5 MIN", "color": BLUE},
          {"label": "Submarine missiles", "value": 15, "display": "ABOUT 15 MIN", "color": "#A9C8FF"}])
a, b = b, S("p14")
G("c2-norecall", a, b, [(50, -115, 1300), (62, -140, 800)], "REAL DATA", source="UCS; Blair testimony 2019",
  highlight=[HUS], markers=[mk(SILO, "IN FLIGHT", None, BLUE, "base"), mk([-140, 60], "NO CALLING BACK", W("p13", "back") - 0.6, YELLOW, "ring", 3),
                          mk([-120, 36], "NO SELF-DESTRUCT", W("p13", "destroy"), WHITE, "ring", 3)])
a, b = b, W("p14", "in")
add("c2-doubt", "stamp", a, b, "REAL HISTORY", text="LITTLE TIME", line="Speed leaves little room for doubt", color=YELLOW)
a, b = b, S("p15")
G("c2-1983", a, b, [(62, -20, 620), (64, 15, 760)], "REAL HISTORY", source="Arms Control Today, 2019",
  highlight=[HUS, HRU],
  arcs=[{"from": o, "to": [37.0, 55.0], "t0": W("p14", "reported") + i * 0.18, "t1": W("p14", "reported") + 2.5 + i * 0.18, "color": "#DCE3EA", "loft": 0.16, "width": 2}
        for i, o in enumerate(([-111, 47.5], [-104.9, 41.1], [-101.4, 48.4], [-96, 43], [-106, 45]))],
  markers=[mk([10, 74], "SEPTEMBER 1983", a + 0.2, YELLOW, "ring", 2), mk([37.0, 55.0], "SOVIET WARNING CENTRE", W("p14", "soviet"), AMBER, "target"),
           mk([-30, 60], "5 MISSILES: REPORTED", W("p14", "five"), WHITE, "ring", 2)])
a, b = b, W("p15", "sunlight")
WC = [36.9, 55.1]   # the warning centre near Moscow
R("c2-petrov", a, b, [([36.6, 55.0], 2100), ([36.8, 55.0], 1500)], "REAL HISTORY", highlight=[HRU], source="Arms Control Today, 2019",
  cities=[mk(WC, "WARNING CENTRE", None, AMBER, "target", 9), mk(MOSCOW, "MOSCOW", a + 0.6, AMBER), mk([27.57, 53.9], "MINSK", None, MUTED, "dot", 6)],
  labels=[L(off(WC, 0, -75), "DUTY OFFICER PETROV", W("p15", "petrov") - 0.8, WHITE), L(off(WC, 0, -150), "JUDGED IT FALSE", W("p15", "false"), YELLOW),
          L([44.0, 55.6], "RUSSIA", None, AMBER)])
a, b = b, W("p15", "in")
add("c2-radar", "radar", a, b, "REAL HISTORY", title="Soviet warning system, 1983", tracks=0,
    lines=[{"k": "Reported", "v": "5 US MISSILES"}, {"k": "Cause", "v": "SUNLIGHT ON HIGH CLOUDS"}], big="FALSE ALARM", bigColor=YELLOW,
    source="Arms Control Today, 2019")
a, b = b, S("p16")
add("c2-crews", "stamp", a, b, "SIMULATION", text="AN ORDER", line="In our scenario the crews get an order, not a warning", color=YELLOW)
a, b = b, S("p17")
R("c2-1995", a, b, [(a, [18, 67], 3400), (W("p16", "rocket"), [20, 71], 2100), (b, [27, 70], 2800)], "REAL HISTORY", highlight=[HRU],
  source="Arms Control Today, 2019; NTI",
  cities=[mk(ANDOYA, "ANDOYA, NORWAY", W("p16", "norway") - 2.0, WHITE, "base", 8)],
  lines=[{"from": ANDOYA, "to": [25.0, 78.0], "t0": W("p16", "rise"), "t1": W("p16", "rise") + 3.0, "color": "#DCE3EA", "width": 4, "dashed": True}],
  labels=[L([22, 68], "JANUARY 1995", a + 0.2, YELLOW), L([37, 69], "RUSSIAN RADAR", W("p16", "radar"), AMBER), L([9, 73], "SCIENCE ROCKET", W("p16", "science"), WHITE)])
a, b = b, W("p17", "keep")
R("c2-yeltsin", a, b, [([36.8, 55.7], 2300), ([37.2, 55.7], 1600)], "REAL HISTORY", highlight=[HRU], source="Arms Control Today, 2019; NTI",
  cities=[mk(MOSCOW, "MOSCOW", None, AMBER, "target", 9), mk([27.57, 53.9], "MINSK", None, MUTED, "dot", 6)],
  labels=[L(off(MOSCOW, 0, 130), "NUCLEAR BRIEFCASE OPENED", W("p17", "activated"), YELLOW), L(off(MOSCOW, 0, -100), "NO LAUNCH", W("p17", "no"), WHITE),
          L([45.0, 55.0], "RUSSIA", None, AMBER)])
a, b = b, S("p18")
G("c2-toward", a, b, [(62, -150, 750), (68, 165, 850)], "SIMULATION", highlight=[HUS, HRU],
  arcs=[route(a, b, t0=a + 0.4, t1=b - 0.3)],
  markers=[mk(SILO, "OUR MISSILE", None, RED, "base"), mk([120, 68], "RUSSIA", W("p17", "russia") - 1.6, AMBER, "ring", 2)])
a, b = b, W("p18", "that")
G("c2-half", a, b, [(58, -170, 620), (55, 165, 800)], "REAL DATA", source="National Park Service; UCS", highlight=[HUS, HNK],
  arcs=[{"from": MALMSTROM, "to": PYONGYANG, "t0": a + 0.3, "t1": b, "color": "#DCE3EA", "loft": 0.12, "width": 2}],
  markers=[mk(MALMSTROM, "US PLAINS", None, BLUE, "base"), mk(PYONGYANG, "NORTH KOREA", W("p18", "north"), VIOLET),
           mk([-170, 66], "ABOUT HALF AN HOUR", W("p18", "half"), YELLOW, "ring", 2)])
a, b = b, W("p18", "so")
G("c2-others", a, b, [(60, 130, 900), (55, 105, 800)], "REAL DATA", source="War on the Rocks; Atlantic Council", highlight=[HRU, HCN],
  markers=[mk(MOSCOW, "MOSCOW", a + 0.3, AMBER, "target"), mk(BEIJING, "BEIJING", a + 1.6, AMBER, "target"),
           mk([135, 66], "WHERE IS IT GOING?", W("p18", "wonder"), YELLOW, "ring", 2)])
a, b = b, S("p19") - 0.7
DCITY("c2-decides", a, b, [(DC, 10.0), (WHITEHOUSE, 4.0)], "SIMULATION",
  labels=[L(WHITEHOUSE, "A PRESIDENT DECIDES", a + 0.3, YELLOW)])

# ================================================================== chapter 03: the order (simulation)
a = chapter("c3-card", b, "CHAPTER 03", "The order", "SIMULATION", 2.6)
b = W("p19", "we", 2)
R("c3-crisis", a, b, [([128, 39.0], 2200), ([127.6, 39.8], 1300)], highlight=[HNK, HSK],
  countryLabels=[{"iso": NK, "text": "NORTH KOREA", "color": VIOLET}],
  labels=[L([128, 42.0], "A CRISIS", W("p19", "crisis"), YELLOW), L([128.3, 37.4], "UNDATED, UNEXPLAINED", W("p19", "undated"), WHITE),
          L([133.0, 40.0], "A LIMITED STRIKE?", W("p19", "president"), WHITE)])
a, b = b, W("p19", "waits")
R("c3-narrow", a, b, [([128.6, 40.6], 1100), (GZ, 550)], highlight=[HNK],
  cities=[mk(GZ, "ONE TARGET", None, RED, "target", 9)],
  labels=[L(off(GZ, 0, 110), "ONE MISSILE", W("p19", "missile"), YELLOW), L(off(GZ, 0, -110), "ONE WARHEAD", W("p19", "warhead"), YELLOW)])
a, b = b, S("p20")
mtk, mtl = MT([-111.2, 46.3])
R("c3-silo", a, b, [(a, [-108, 47.2], 1900), (W("p19", "shortest"), [-105.5, 45.0], 2600), (b, [-110.0, 47.4], 700)],
  cities=mt() + [mk(MINOT, "MINOT", W("p19", "shortest"), BLUE, "base", 9), mk(WARREN, "F.E. WARREN", W("p19", "three"), BLUE, "base", 9),
                 mk(SILO, None, None, RED, "target", 9), mk(SILO, "MALMSTROM SILO (INVENTED)", a + 0.6, RED, "dot", 4)], **mtk,
  labels=[L([-108.6, 46.5], "SHORTEST OF 3 ROUTES", W("p19", "shortest"), YELLOW)] + mtl)
a, b = b, W("p20", "it")
R("c3-target", a, b, [([127.5, 39.5], 1500), (GZ, 420)], highlight=[HNK, HCN, HSK],
  cities=[mk(GZ, "SANGNAM-NI", W("p20", "sangnam-ni"), RED, "target", 9)],
  labels=[L(off(GZ, 0, -25), "MISSILE OPERATING BASE", W("p20", "missile"), WHITE), L(off(GZ, 0, -80), "MOUNTAIN VALLEY", W("p20", "mountain"), WHITE),
          L(off(GZ, -100, 125), "CHINA", None, AMBER)])
a, b = b, S("p21")
R("c3-distances", a, b, [(a, [127.9, 39.5], 1000), (W("p20", "pyongyang"), [127.6, 39.3], 900), (b, [127.6, 39.0], 1050)], highlight=[HNK, HSK],
  cities=[mk(GZ, "SANGNAM-NI", None, RED, "target", 9), mk(PYONGYANG, "PYONGYANG", W("p20", "pyongyang") - 1.4, VIOLET), mk(SEOUL, "SEOUL", W("p20", "seoul") - 1.4, WHITE)],
  lines=[{"from": GZ, "to": DMZ, "t0": W("p20", "about"), "t1": W("p20", "about") + 1.5, "color": "#DCE3EA"},
         {"from": GZ, "to": PYONGYANG, "t0": W("p20", "three"), "t1": W("p20", "three") + 1.5, "color": "#DCE3EA"},
         {"from": GZ, "to": SEOUL, "t0": W("p20", "three", 2), "t1": W("p20", "three", 2) + 1.3, "color": "#DCE3EA"}],
  labels=[L([129.9, 39.0], "BORDER: ~250 KM", W("p20", "border") - 0.8, YELLOW), L([126.9, 40.5], "310 KM", W("p20", "ten"), YELLOW),
          L([128.6, 38.1], "390 KM", W("p20", "ninety"), YELLOW)])
a, b = b, W("p21", "north")
C("c3-study", a, b, [(a, off(GZ, 0, 0.3), 7.0), (W("p21", "held"), off(GZ, 0, 0.3), 4.8), (b, off(GZ, 0.2, 0.25), 4.2)],
  source="CSIS Beyond Parallel, 2019", sites=[{"at": GZ, "color": RED}, {"at": SANGNAMRI, "color": WHITE}],
  labels=[L(GZ, "AIM POINT (SIM)", a + 0.2, RED), L(SANGNAMRI, "SANGNAM-RI VILLAGE", a + 0.2, WHITE),
          L(off(GZ, -1.1, 0.55), "ONE 2019 STUDY:", a + 0.4, YELLOW), L(off(GZ, -1.1, 0.3), "INTERMEDIATE-RANGE MISSILES", W("p21", "intermediate-range"), WHITE),
          L(off(GZ, -1.1, -0.35), "HARDENED SITES", W("p21", "hardened"), WHITE), L(off(GZ, -1.1, -0.6), "POSSIBLY UNDERGROUND", W("p21", "underground"), WHITE)])
a, b = b, S("p22")
R("c3-china", a, b, [(a, GZ, 320.0), (W("p21", "on"), off(GZ, 0, 40), 500), (b, off(GZ, 0, 30), 420)], highlight=[HNK, HCN],
  source="Distance: our map",
  cities=[mk(GZ, "SANGNAM-NI", None, RED, "target", 9)], countryLabels=[{"iso": CN, "text": "CHINA", "color": AMBER}],
  labels=[L(off(GZ, 90, -40), "NOT DECLARED", W("p21", "declared") - 0.7, YELLOW), L(off(GZ, -90, -55), "TODAY: UNCONFIRMED", W("p21", "unconfirmed") - 0.6, WHITE),
          L(off(GZ, 0, 95), "CHINA: ~70 KM", W("p21", "seventy"), AMBER)],
  lines=[{"from": GZ, "to": off(GZ, -25, 68), "t0": W("p21", "china"), "t1": W("p21", "china") + 1.2, "color": AMBER, "dashed": True}])
a, b = b, S("p23")
C("c3-yield", a, b, [(a, off(GZ, 0, 0.25), 4.0), (W("p22", "because"), off(GZ, 0, 0.25), 5.5), (b, off(GZ, 0, 0.25), 4.0)],
  sites=[{"at": GZ, "color": RED}, {"at": SANGNAMRI, "color": WHITE}],
  labels=[L(GZ, "AIM POINT (SIM)", a + 0.2, RED), L(SANGNAMRI, "SANGNAM-RI VILLAGE", a + 0.2, WHITE),
          L(off(GZ, -1.4, 0.5), "ABOUT 300 KILOTONS", W("p22", "three") - 0.4, YELLOW), L(off(GZ, -1.4, -0.3), "TARGET MAY BE BURIED", W("p22", "buried") - 0.6, WHITE),
          L(off(GZ, -1.4, -0.6), "GROUND BURST (OUR CHOICE)", W("p22", "ground") - 0.4, ORANGE)])
a, b = b, W("p23", "our")
G("c3-russia", a, b, [(a, 55, -170, 700), (W("p23", "russia"), 62, 150, 1000), (b, 58, 160, 800)], highlight=[HUS, HRU, HNK],
  source="War on the Rocks; Center for Arms Control",
  arcs=[{"from": SILO, "to": GZ, "t0": a + 0.3, "t1": W("p23", "russia") + 0.5, "color": RED, "loft": 0.08, "width": 2}],
  markers=[mk([135, 62], "OVER RUSSIA", W("p23", "russia"), AMBER, "ring", 3), mk([-160, 40], "SUBS COULD AVOID RUSSIA", W("p23", "submarines"), WHITE, "ring", 2)])
a, b = b, S("p24")
mtk, mtl = MT([-108.8, 46.8])
R("c3-accept", a, b, [([-110.0, 47.4], 750), (off(SILO, 30, 0), 600)], cities=mt() + [mk(SILO, "THE SILO", a + 0.6, RED, "target", 9)], **mtk,
  labels=[L(off(SILO, 0, 75), "OUR SIMULATION ACCEPTS THE RISK", a + 0.3, YELLOW), L(off(SILO, 0, -75), "THE CHAIN, TO ONE DOOR", W("p23", "chain"), WHITE)] + mtl)
a, b = b, W("p24", "it", 2)
MID = [-77.046, 38.884]
DCITY("c3-advisers", a, b, [(a, MID, 5.2), (W("p24", "officers"), MID, 4.7), (b, MID, 4.3)], **WALL("04:54", DCW),
  labels=[L(WHITEHOUSE, "SOME ADVISERS OBJECT", W("p24", "advisers"), YELLOW), L(PENTAGON, "ORDER TREATED AS LAWFUL", W("p24", "lawful") - 0.9, WHITE),
          L(off(PENTAGON, -0.5, 0.35), "WE DO NOT JUDGE THAT", W("p24", "judge"), MUTED)])
a, b = b, S("p25") - 0.7
add("c3-clock", "stamp", a, b, "SIMULATION", text="NEARLY 04:55", line="Washington. The clock is about to start", color=YELLOW, **WALL("04:54", DCW))

# ================================================================== chapter 04: minute by minute
a = chapter("c4-card", b, "CHAPTER 04", "Minute by minute", "SIMULATION", 2.6)
b = W("p25", "president")
DCITY("c4-football", a, b, [(a, WHITEHOUSE, 8.0), (W("p25", "satchel"), WHITEHOUSE, 4.0), (b, off(WHITEHOUSE, 0.3, 0), 5.5)], **WALL("04:54", DCW),
  labels=[L(off(WHITEHOUSE, -0.9, 0.7), "A MILITARY AIDE", W("p25", "aide"), WHITE), L(off(WHITEHOUSE, -0.9, -0.1), "THE FOOTBALL", W("p25", "football"), YELLOW),
          L(off(WHITEHOUSE, -0.9, -0.9), "COMMS AND OPTIONS", W("p25", "communications"), WHITE)],
  source="CRS IF10521; Blair testimony")
a, b = b, ZERO
DCITY("c4-zero", a, b, [(a, off(WHITEHOUSE, 0.3, 0), 5.0), (b, WHITEHOUSE, 3.6)], **WALL("04:54", DCW),
  labels=[L(WHITEHOUSE, "THE PRESIDENT CONSULTS", a + 0.2, BLUE), L(off(WHITEHOUSE, -0.8, 0.6), "THEN DECIDES", W("p25", "decides") - 0.4, WHITE)])
a, b = b, W("p26", "he")
G("c4-minute0", a, b, [(42, -92, 1300), (40, -84, 2100)], highlight=[HUS], **TP(a),
  markers=[mk(DC, "MINUTE ZERO", None, RED, "target", 10)])
a, b = b, W("p26", "there")
DCITY("c4-biscuit", a, b, [(WHITEHOUSE, 6.0), (WHITEHOUSE, 3.6)], **TP(a), source="CRS IF10521; Arms Control Today",
  labels=[L(off(WHITEHOUSE, -0.7, 0.5), "PROVES WHO HE IS", a + 0.5, WHITE), L(off(WHITEHOUSE, -0.7, -0.5), "CARD: THE BISCUIT", W("p26", "biscuit") - 1.0, YELLOW)])
a, b = b, W("p26", "there", 2)
add("c4-button", "stamp", a, b, "SIMULATION", text="NO BUTTON", line="An order, checked and passed down a chain", color=YELLOW)
a, b = b, S("p27")
R("c4-chain", a, b, [([-93, 43], 4700), ([-93, 43], 4300)], highlight=[HUS], zones=MTZ,
  lines=[{"from": DC, "to": SILO, "t0": a + 0.2, "t1": b - 1.0, "color": "#A9C8FF", "width": 4}],
  cities=[mk(DC, "WASHINGTON", None, BLUE, "target", 8), mk(SILO, "MONTANA SILO", None, BLUE, "base", 9)],
  labels=[L([-93, 36], "PASSED DOWN A CHAIN", a + 0.6, YELLOW)])
a, b = b, W("p27", "by")
DCITY("c4-warroom", a, b, [(PENTAGON, 7.0), (PENTAGON, 3.8)], **TP(a), source="CRS IF10521; Blair testimony",
  labels=[L(PENTAGON, "PENTAGON WAR ROOM", a + 0.3, BLUE), L(off(PENTAGON, -0.8, -0.6), "ENCRYPTED LAUNCH MESSAGE", W("p27", "encrypted"), YELLOW)])
a, b = b, S("p28")
a2 = W("p27", "former")
add("c4-tweet", "timeline", a, a2, "SIMULATION", title="The launch message", sub="Outside estimates, not official", total=5, unit="MIN",
    segments=[{"from": 0, "to": 2, "label": "Encrypted message", "color": YELLOW}, {"from": 2, "to": 5, "label": "Crews act", "color": BLUE}],
    highlight={"from": 0, "to": 2, "label": "~2 MIN"}, cursorTo=2, source="Blair testimony, 2019 (one account)", **TP(a))
add("c4-tweet2", "stamp", a2, b, "SIMULATION", text="SHORTER THAN A TWEET", line="The message, says one former launch officer", color=YELLOW,
    source="Blair testimony, 2019 (one account)", **TP(a2))
a, b = b, W("p28", "in", 2)
R("c4-lcc", a, b, [(a, [-109, 47.3], 950), (W("p28", "officers"), LCC, 700), (b, off(LCC, -10, 0), 650)], **TP(a), highlight=[HUS], zones=MTZ,
  source="National Park Service; positions invented",
  cities=mt() + [mk(LCC, "LAUNCH CONTROL CENTRE (SIM)", W("p28", "launch") - 0.3, BLUE, "base", 10), mk(MALMSTROM, "MALMSTROM", a + 0.6, BLUE, "base", 7)],
  labels=[L(off(LCC, 0, 90), "UNDER THE PLAINS", a + 0.2, WHITE), L(off(LCC, 0, -85), "TWO OFFICERS", W("p28", "officers"), YELLOW),
          L(off(LCC, 0, -125), "BOTH MUST ACT", W("p28", "both"), WHITE), L([-108.0, 46.6], "MONTANA", None, BLUE)])
a, b = b, S("p29")
a2 = W("p28", "far", 2)
add("c4-keys", "radar", a, a2, "SIMULATION", title="Launch control, Cold War design", tracks=0,
    lines=[{"k": "Officers underground", "v": "TWO"}, {"k": "Key switches", "v": "SET APART"}], big="TWO KEYS", bigColor=YELLOW,
    source="National Park Service (Cold War design)", **TP(a))
add("c4-keys2", "stamp", a2, b, "SIMULATION", text="TOO FAR APART", line="For one person to turn both", color=YELLOW,
    source="National Park Service (Cold War design)", **TP(a2))
a, b = b, W("p29", "by")
R("c4-vote", a, b, [(a, [-108.6, 47.4], 900), (W("p29", "command"), [-108.0, 47.2], 1100), (b, [-108.0, 47.2], 900)], **TP(a),
  source="National Park Service; positions invented", highlight=[HUS], zones=MTZ,
  cities=mt() + [mk(LCC, "CENTRE 1 (SIM)", None, BLUE, "base", 10), mk(LCC2, "CENTRE 2 (SIM)", W("p29", "another") - 0.5, BLUE, "base", 10),
          mk(AIRPOST, "AIRBORNE POST (SIM)", W("p29", "air") - 0.8, BLUE, "sub", 9)],
  lines=[{"from": LCC2, "to": LCC, "t0": W("p29", "another"), "t1": W("p29", "another") + 1.2, "color": "#A9C8FF", "width": 4},
         {"from": AIRPOST, "to": LCC, "t0": W("p29", "command"), "t1": W("p29", "command") + 1.2, "color": "#A9C8FF", "width": 4, "dashed": True}],
  labels=[L([-108.6, 48.75], "TWO KEYS ARE NOT ENOUGH", a + 0.3, WHITE), L([-108.6, 46.0], "A SECOND VOTE", W("p29", "second"), YELLOW)])
a, b = b, S("p30")
a2 = W("p29", "crew")
add("c4-refuse", "radar", a, a2, "SIMULATION", title="One squadron, 50 missiles", tracks=0,
    lines=[{"k": "Launch centres", "v": "FIVE"}, {"k": "Votes needed", "v": "TWO CENTRES"}], big="A SECOND VOTE", bigColor=YELLOW,
    source="Bulletin Nuclear Notebook 2026; National Park Service", **TP(a))
add("c4-refuse2", "stamp", a2, b, "SIMULATION", text="ONE CREW REFUSES", line="By one account, that would not stop the launch", color=YELLOW,
    source="One published account", **TP(a2))
a, b = b, W("p30", "but")
DCITY("c4-terminate", a, b, [(WHITEHOUSE, 5.0), (WHITEHOUSE, 3.6)], **TP(a), source="Kehler testimony, 2017",
  labels=[L(WHITEHOUSE, "THE PRESIDENT", None, BLUE), L(off(WHITEHOUSE, -0.8, 0.6), "CAN STILL END OPERATIONS", W("p30", "power"), WHITE),
          L(off(WHITEHOUSE, -0.8, -0.6), "BEFORE LAUNCH", W("p30", "operations") - 0.4, YELLOW)])
a, b = b, W("p30", "stop") - 0.4
add("c4-line", "stamp", a, b, "SIMULATION", text="TOO LATE", line="A stop order, by one published account", color=YELLOW,
    source="Arms Control Today, 2018 (one account)", **TP(a))
a, b = b, S("p31")
G("c4-nostop", a, b, [(46, -100, 1300), (46, -103, 1800)], highlight=[HUS], **TP(a), caption="No stop order is sent, in our simulation",
  markers=[mk(SILO, "SILO", None, BLUE, "base"), mk(DC, "WASHINGTON", W("p30", "simulation"), BLUE, "target")])
a, b = b, W("p31", "from")
mtk, mtl = MT([-108.6, 46.9])
R("c4-lid", a, b, [(a, SILO, 850), (W("p31", "lid"), SILO, 650), (b, off(SILO, -60, 45), 1000)], **TP(a),
  cities=mt() + [mk(SILO, None, None, RED, "target", 10), mk(SILO, "SILO LID OPENS", W("p31", "lid"), RED, "dot", 4)], **mtk,
  lines=[{"from": SILO, "to": off(SILO, -130, 120), "t0": W("p31", "minuteman"), "t1": b, "color": RED, "width": 5}],
  labels=[L(off(SILO, 0, -70), "ONE MINUTEMAN III", W("p31", "minuteman"), WHITE), L(off(SILO, 0, 70), "THREE SOLID STAGES", W("p31", "solid-fuel"), YELLOW)] + mtl)
a, b = b, S("p32")
G("c4-norecall", a, b, [(50, -112, 1900), (56, -125, 1100)], highlight=[HUS], **TP(a), arcs=[route(a, b)],
  markers=[mk(SILO, "SILO", None, BLUE, "base"), mk([-100, 55], "HEADING NORTH-WEST", a + 0.3, WHITE, "ring", 2),
           mk([-130, 45], "NOBODY CAN CALL IT BACK", W("p31", "nobody"), YELLOW, "ring", 2)])
a, b = b, W("p32", "the", 1)
G("c4-distance", a, b, [(55, -130, 1000), (65, -160, 700)], highlight=[HUS, HNK], **TP(a), arcs=[route(a, b)],
  markers=[mk(SILO, "SILO", None, BLUE, "base"), mk([-155, 45], "ABOUT 8,600 KM", W("p32", "eight"), YELLOW, "ring", 2),
           mk(GZ, "TARGET", a + 1.0, RED, "target")])
a, b = b, S("p33")
G("c4-canada", a, b, [(a, 62, -120, 1100), (W("p32", "alaska"), 64, -155, 1200), (b, 62, 150, 1100)], highlight=[HCA, HRU], **TP(a), arcs=[route(a, b)],
  markers=[mk([-105, 58], "CANADA", W("p32", "canada"), WHITE, "ring", 2), mk([-152, 65], "ALASKA", W("p32", "alaska"), BLUE, "ring", 2),
           mk([155, 63], "RUSSIA'S FAR EAST", W("p32", "russia's"), AMBER, "ring", 2)])
a, b = b, W("p33", "the", 1)
R("c4-russia-sees", a, b, [([100, 62], 9000), ([115, 62], 6500)], highlight=[HRU], **TP(a), source="Russianforces.org",
  countryLabels=[{"iso": RU, "text": "RUSSIA", "color": AMBER}],
  labels=[L([95, 72], "EARLY-WARNING SATELLITES", W("p33", "satellites") - 0.3, YELLOW), L([105, 53], "LARGE RADARS", W("p33", "radars") - 0.6, WHITE)])
a, b = b, S("p34")
R("c4-china-sees", a, b, [(a, [108, 36], 6000), (W("p33", "detect"), [112, 40], 4200), (b, [115, 41], 5000)], highlight=[HCN], **TP(a),
  source="Pentagon 2025 China report, as quoted; Bulletin",
  countryLabels=[{"iso": CN, "text": "CHINA", "color": AMBER}],
  labels=[L([105, 46], "THE PENTAGON SAYS:", a + 0.3, WHITE), L([105, 37], "CHINA'S SATELLITES", W("p33", "china's"), AMBER),
          L([106, 32], "DETECT WITHIN 90 SECONDS", W("p33", "ninety") - 0.3, YELLOW)])
a, b = b, W("p34", "one")
G("c4-hotlines", a, b, [(a, 60, -30, 600), (W("p34", "moscow"), 62, 10, 700), (b, 55, 45, 650)], highlight=[HUS, HRU, HCN], **TP(a), source="Arms Control Association; CRS",
  arcs=[{"from": DC, "to": MOSCOW, "t0": W("p34", "moscow") - 0.3, "t1": W("p34", "moscow") + 1.5, "color": "#DCE3EA", "loft": 0.1, "width": 2},
        {"from": DC, "to": BEIJING, "t0": W("p34", "beijing") - 0.1, "t1": W("p34", "beijing") + 1.8, "color": "#DCE3EA", "loft": 0.2, "width": 2}],
  markers=[mk(DC, "WASHINGTON", None, BLUE, "target"), mk(MOSCOW, "MOSCOW", W("p34", "moscow"), AMBER, "target"),
           mk(BEIJING, "BEIJING", W("p34", "beijing"), AMBER, "target"), mk([-30, 45], "HOTLINES", W("p34", "hotlines"), YELLOW, "ring", 2)])
a, b = b, S("p35")
G("c4-message", a, b, [(a, 52, 90, 700), (W("p34", "whether"), 52, 115, 800), (b, 52, 130, 900)], highlight=[HRU, HCN], **TP(a), arcs=[route(a, b)],
  markers=[mk([75, 68], "ONE WARHEAD, ONE TARGET", a + 0.2, WHITE, "ring", 2), mk(MOSCOW, "NOT YOU", W("p34", "not"), AMBER, "target"),
           mk([100, 45], "BELIEVED? UNKNOWN", W("p34", "whether"), YELLOW, "ring", 2),
           mk([112, 63], "RUSSIA", None, AMBER, "dot", 3), mk([104, 33], "CHINA", None, AMBER, "dot", 3)])
a, b = b, S("p36") - 0.8
G("c4-arrive", a, b, [(a, 55, 145, 1100), (W("p35", "north"), 45, 132, 1700), (b, 41, 129, 2600)], highlight=[HNK, HRU, HCN], **TP(a), arcs=[route(a, b)],
  markers=[mk(GZ, "THE VALLEY", a + 0.4, RED, "target"), mk([133, 37], "19:26 LOCAL TIME", W("p35", "seven"), YELLOW, "ring", 2),
           mk(PYONGYANG, "PYONGYANG", W("p35", "north"), VIOLET),
           mk([135, 47.5], "RUSSIA", None, AMBER, "dot", 3), mk([121.5, 43.5], "CHINA", None, AMBER, "dot", 3)])

# ================================================================== chapter 05: ring by ring
a = chapter("c5-card", b, "CHAPTER 05", "One warhead, ring by ring", "SIMULATION", round(BURST - 0.1 - b, 3))
b = S("p37")
C("c5-burst", a, b, [(a, GZ, 6.0), (a + 2.2, GZ, 8.0), (b, GZ, 5.0)], flash=a + 0.05, **TP(a),
  rings=[FB(a + 0.4)],
  labels=[L(off(GZ, -1.1, 0.75), "GROUND BURST", a + 1.0, ORANGE), L(off(GZ, -1.1, -0.75), "FIREBALL ~1.5 KM ACROSS", W("p36", "one") - 0.3, YELLOW)],
  source="Scenario engine estimate")
a, b = b, W("p37", "the", 2)
C("c5-concrete", a, b, [(a, GZ, 5.0), (W("p37", "destroy"), GZ, 3.6), (b, off(GZ, 0.2, 0), 4.6)], **TP(a), source="Scenario engine estimate",
  rings=[ring(FB_KM, "CONCRETE RADIUS", RED, a + 0.5, 50)],
  labels=[L(off(GZ, -0.9, -0.65), "HEAVY BLAST", W("p37", "blast"), WHITE), L(off(GZ, -0.9, 0.65), "REINFORCED CONCRETE", W("p37", "reinforced"), WHITE)])
a, b = b, S("p38")
C("c5-fallout", a, b, [(GZ, 5.0), (off(GZ, 0.8, -0.3), 8.0)], **TP(a), rings=[FB(a - 3)], source="Scenario engine estimate",
  labels=[L(off(GZ, -1.6, -1.0), "HEAVY LOCAL FALLOUT", a + 0.8, ORANGE)])
a, b = b, S("p39")
C("c5-houses", a, b, [(a, GZ, 6.0), (W("p38", "reaches"), GZ, 15.0), (W("p38", "inside"), GZ, 14.0), (b, off(GZ, 0.5, 0), 16.0)], **TP(a),
  rings=[FB(a - 3), P5(W("p38", "three") - 0.5)], source="Scenario engine estimate",
  labels=[L(off(GZ, -3.0, 2.0), "MOST ORDINARY HOUSES", W("p38", "houses") - 0.4, WHITE), L(off(GZ, -2.8, -2.0), "ABOUT 41 SQUARE KM", W("p38", "forty-one") - 0.3, YELLOW)])
a, b = b, S("p40")
C("c5-villages", a, b, [(a, GZ, 12.0), (W("p39", "villages"), GZ, 6.0), (b, off(GZ, 0.2, 0.2), 4.0)], **TP(a), rings=[P5(a - 3)],
  sites=[{"at": SANGNAMRI, "color": WHITE, "t": W("p39", "one") - 0.4}],
  labels=[L(off(GZ, -0.9, -0.55), "NOT EMPTY GROUND", a + 0.3, YELLOW), L(SANGNAMRI, "SANGNAM-RI VILLAGE, ~1 KM", W("p39", "one") - 0.4, WHITE),
          L(GZ, "THE AIM POINT", W("p39", "aim") - 0.6, RED)])
a, b = b, S("p41")
C("c5-burns", a, b, [(a, GZ, 16.0), (W("p40", "six"), GZ, 26.0), (W("p40", "terrain"), GZ, 24.0), (b, off(GZ, 1.0, 0), 28.0)], **TP(a),
  rings=[FB(a - 3), P5(a - 3), TH(W("p40", "six") - 0.4)], source="Scenario engine estimate",
  labels=[L(off(GZ, -6.0, 3.6), "EXPOSED SKIN", W("p40", "flash"), ORANGE), L(off(GZ, -6.0, -3.4), "THIRD-DEGREE BURNS", W("p40", "third-degree"), WHITE),
          L(off(GZ, 2.5, -4.6), "HILLS CAN SHIELD", W("p40", "terrain"), WHITE)])
a, b = b, S("p42")
C("c5-windows", a, b, [(a, GZ, 24.0), (W("p41", "ten"), GZ, 42.0), (b, GZ, 40.0)], **TP(a),
  rings=[FB(a - 3), P5(a - 3), TH(a - 3), P1(W("p41", "ten") - 0.8)], source="Scenario engine estimate",
  labels=[L(off(GZ, -9.0, 5.6), "THE WIDEST RING", a + 0.3, YELLOW), L(off(GZ, 6.0, -5.0), "FLYING GLASS INJURES", W("p41", "flying"), WHITE)])
a, b = b, W("p42", "we")
C("c5-terrain", a, b, [(a, GZ, 40.0), (W("p42", "mountain") - 0.3, off(GZ, -2, 1), 30.0), (b, off(GZ, 2, -1), 38.0)], **TP(a),
  rings=[P5(a - 3), TH(a - 3), P1(a - 3)], source="Scenario engine estimate",
  labels=[L(off(GZ, -8.0, 5.0), "CIRCLES ASSUME FLAT GROUND", W("p42", "flat") - 0.6, WHITE), L(off(GZ, -7.0, -5.0), "THIS IS MOUNTAIN COUNTRY", W("p42", "mountain"), YELLOW),
          L(off(GZ, 4.0, 3.0), "REAL SHAPE DIFFERS", W("p42", "shape"), WHITE)])
a, b = b, S("p43")
C("c5-unknown", a, b, [(off(GZ, 0.5, 0), 9.0), (GZ, 4.5)], **TP(a), rings=[FB(a - 3)],
  source="CSIS Beyond Parallel; scenario engine",
  labels=[L(off(GZ, -1.1, 0.7), "THE BASE: UNKNOWN", W("p42", "base") - 0.5, YELLOW), L(off(GZ, -1.1, -0.45), "TUNNELS: UNKNOWN", W("p42", "tunnels"), WHITE),
          L(off(GZ, -1.1, -0.75), "MISSILES: UNKNOWN", W("p42", "missiles"), WHITE)])
a, b = b, S("p44") - 0.5
R("c5-nagasaki", a, b, [(a, [128.8, 36.6], 2300), (W("p43", "nagasaki"), [128.8, 36.3], 2500), (b, [129.0, 36.7], 2300)], **TP(a),
  highlight=[HNK, hi(JP, "#C8D2DC")],
  cities=[mk(GZ, "TODAY'S SIMULATION", None, RED, "target", 9), mk(NAGASAKI, "NAGASAKI, 1945", W("p43", "nagasaki"), WHITE, "target", 8)],
  labels=[L([134.0, 39.5], "FIRST SINCE NAGASAKI", W("p43", "first") - 0.3, YELLOW), L([124.8, 37.0], "NOTHING TAKES IT BACK", W("p43", "nothing"), WHITE)])

# ================================================================== chapter 06: the day after
a = chapter("c6-card", b, "CHAPTER 06", "The day after", "SIMULATION", 2.6)
b = W("p44", "now")
DCITY("c6-before", a, b, [(DC, 8.0), (WHITEHOUSE, 4.0)],
  labels=[L(off(WHITEHOUSE, -0.7, 0.6), "LAST CLEAR CHANCE:", a + 0.2, WHITE), L(off(WHITEHOUSE, -0.7, -0.5), "BEFORE THE ORDER", W("p44", "before") - 0.2, YELLOW)])
a, b = b, S("p45")
PLUME = {"at": GZ, "bearing": 112.5, "lengthKm": 230, "widthKm": 55, "color": "#AAB6C4", "label": "WIND ASSUMED"}
R("c6-plume", a, b, [(a, off(GZ, 40, 0), 500), (W("p44", "toward"), off(GZ, 190, -60), 900), (b, off(GZ, 250, -80), 1400)], highlight=[HNK, hi(JP, "#C8D2DC")], **TP(a),
  plume=dict(PLUME, t0=a + 0.1, t1=W("p44", "east") + 2.0),
  cities=[mk(GZ, "THE VALLEY", None, RED, "target", 9)],
  labels=[L(off(GZ, -60, 90), "A PLUME LEAVES", W("p44", "plume"), WHITE), L(off(GZ, 110, 60), "WINTER WIND FROM THE WNW", W("p44", "winter"), YELLOW),
          L([131.6, 40.5], "EAST SEA", W("p44", "east"), MUTED), L(off(GZ, 130, -190), "HOW FAR? UNKNOWN", W("p44", "far"), WHITE)])
a, b = b, W("p45", "from", 2)


def arrow(bearing, km0, km1, half=6.0):
    r = math.radians(bearing)
    u, v = (math.sin(r), math.cos(r)), (math.cos(r), -math.sin(r))
    def p(d, s):
        return off(GZ, u[0] * d + v[0] * s, u[1] * d + v[1] * s)
    return [p(km0, half), p(km1 - 18, half), p(km1 - 18, 2.6 * half), p(km1, 0), p(km1 - 18, -2.6 * half), p(km1 - 18, -half), p(km0, -half)]


R("c6-south", a, b, [(a, off(GZ, 0, 20), 650), (W("p45", "toward"), off(GZ, 0, 60), 480), (b, off(GZ, 0, 40), 560)], highlight=[HNK, HCN], **TP(a),
  zones=[{"points": arrow(0, 12, 85), "color": "#C8D2DC", "fillOpacity": 0.35, "solid": True, "t": W("p45", "south")}],
  cities=[mk(GZ, "THE VALLEY", None, RED, "target", 9)], countryLabels=[{"iso": CN, "text": "CHINA", "color": AMBER}],
  labels=[L(off(GZ, 130, -30), "A DIFFERENT WIND", a + 0.3, WHITE), L(off(GZ, -120, -10), "OTHER WIND: FROM SOUTH", W("p45", "south"), YELLOW),
          L(off(GZ, 0, 105), "TOWARD CHINA", W("p45", "china") - 0.6, AMBER)])
a, b = b, S("p46")
R("c6-north", a, b, [(a, off(GZ, -20, -80), 800), (W("p45", "south", 2), [128.0, 39.0], 1100), (b, [128.0, 39.2], 950)], highlight=[HNK, HSK], **TP(a),
  zones=[{"points": arrow(184, 12, 150, 9), "color": "#C8D2DC", "fillOpacity": 0.35, "solid": True, "t": a + 0.3}],
  cities=[mk(GZ, "THE VALLEY", None, RED, "target", 9), mk(SEOUL, "SEOUL", a + 0.9, WHITE)],
  labels=[L(off(GZ, 160, -80), "OTHER WIND: FROM NORTH", a + 0.2, YELLOW), L([128.2, 37.6], "SOUTH KOREA: FARTHER", W("p45", "south", 2), WHITE),
          L([131.0, 38.4], "REACH UNKNOWN", W("p45", "whether") - 0.3, WHITE)])
a, b = b, W("p46", "damage")
C("c6-zone", a, b, [(a, GZ, 36.0), (W("p46", "roads"), GZ, 26.0), (b, off(GZ, 1.0, -0.5), 20.0)], **TP(a), rings=[P5(a - 3), P1(a - 3)],
  labels=[L(off(GZ, -5.0, 3.0), "A ZONE CLOSES", W("p46", "zone"), YELLOW), L(off(GZ, -5.0, -3.6), "ROADS UNUSABLE (SIM)", W("p46", "roads"), WHITE),
          L(off(GZ, 1.0, -4.0), "UNDER THE FALLOUT", W("p46", "fallout") - 0.3, ORANGE)])
a, b = b, S("p47")
C("c6-notoll", a, b, [(off(GZ, 0.3, 0.3), 9.0), (off(GZ, 0, 0.4), 4.0)], **TP(a), rings=[P5(a - 3)],
  sites=[{"at": SANGNAMRI, "color": WHITE}],
  labels=[L(SANGNAMRI, "SANGNAM-RI VILLAGE", a + 0.2, WHITE), L(off(GZ, -1.3, -0.25), "NO PART IN THE DECISION", W("p46", "part") - 0.4, YELLOW),
          L(off(GZ, -1.0, -0.5), "WE GIVE NO DEATH TOLL", W("p46", "we"), WHITE)])
a, b = b, W("p47", "the", 2)
R("c6-capitals", a, b, [([81, 50], 10500), ([83, 49], 9700)], highlight=[HRU, HCN], **TP(a),
  cities=[mk(MOSCOW, "MOSCOW", a + 0.2, AMBER, "target", 9), mk(BEIJING, "BEIJING", W("p47", "beijing"), AMBER, "target", 9),
          mk(GZ, "THE VALLEY", a + 1.0, RED, "target", 8)],
  labels=[L([75, 62], "QUESTIONS START", W("p47", "questions"), WHITE), L([75, 36], "ALERTS RAISED (SIM)", W("p47", "alert") - 0.3, YELLOW),
          L([100, 32], "EXPLAIN THIS", W("p47", "explanation") - 0.6, WHITE)])
a, b = b, S("p48")
G("c6-notscheduled", a, b, [(a, 35, -135, 1400), (W("p47", "this"), 45, -115, 1500), (b, 52, 170, 750)], highlight=[HUS, HRU, HCN], **TP(a), source="Air & Space Forces",
  markers=[mk(VANDENBERG, "TEST: SCHEDULED", a + 0.3, BLUE, "base"), mk(SILO, "THIS LAUNCH: UNSCHEDULED", W("p47", "this"), RED, "target"),
           mk([140, 55], "WHAT NEXT? OPEN", W("p47", "choose") - 0.4, YELLOW, "ring", 2)])
a, b = b, W("p48", "and")
add("c6-sixty", "number", a, b, "REAL DATA", value="~60", label="North Korea's warheads, one estimate", color=VIOLET,
    sub="SIPRI, 2026", source="SIPRI 2026; Al Jazeera")
a, b = b, S("p49")
R("c6-bases", a, b, [(a, [127.5, 40.2], 1100), (W("p48", "one", 2), [127.0, 40.0], 650), (b, [127.3, 40.3], 850)], "REAL DATA", highlight=[HNK],
  source="CSIS Beyond Parallel",
  cities=[mk(YUSANG, "YUSANG-NI", W("p48", "counts") - 0.5, VIOLET, "base", 8), mk(SINPUNG, "SINPUNG-DONG", W("p48", "fifteen"), VIOLET, "base", 8),
          mk(GZ, "SANGNAM-NI", None, RED, "target", 9)],
  labels=[L([127.6, 41.2], "15 TO 20 UNDECLARED SITES", W("p48", "fifteen"), YELLOW), L([124.9, 41.6], "UNDECLARED BASES", a + 4.4, VIOLET), L([127.4, 39.1], "ONE STRIKE DOES NOT DISARM", W("p48", "one", 2), WHITE)])
a, b = b, S("p50")
R("c6-law", a, b, [(a, [126.5, 39.4], 1300), (W("p49", "automatically"), [127.0, 39.8], 750), (b, [126.5, 39.7], 900)], "REAL DATA", highlight=[HNK],
  source="Arms Control Today, 2022; Reuters",
  cities=[mk(PYONGYANG, "PYONGYANG", None, VIOLET, "target", 9), mk(GZ, "STRUCK BASE (SIM)", a + 0.8, RED, "target", 8)],
  labels=[L([126.2, 40.3], "2022 LAW", W("p49", "twenty"), YELLOW), L([125.9, 38.5], "AUTOMATIC IF COMMAND IN DANGER", W("p49", "automatically") - 0.3, WHITE),
          L([130.0, 39.0], "BUILT? COUNTS? UNKNOWN", W("p49", "whether"), WHITE)])
a, b = b, W("p50", "in", 2)
DCITY("c6-back", a, b, [(DC, 12.0), (WHITEHOUSE, 4.0)], **TP(a), source="CRS IF10521",
  labels=[L(WHITEHOUSE, "SAME AUTHORITY", W("p50", "authority") - 0.3, YELLOW), L(off(WHITEHOUSE, -0.8, -0.7), "AS AT FIVE TO FIVE", W("p50", "five") - 0.4, WHITE)])
a, b = b, S("p51")
R("c6-hands", a, b, [([-93, 43], 4700), ([-93, 43], 4300)], highlight=[HUS], zones=MTZ, **TP(a),
  lines=[{"from": DC, "to": SILO, "t0": a + 0.3, "t1": a + 3.0, "color": "#A9C8FF", "width": 4}],
  cities=[mk(DC, "WASHINGTON", None, BLUE, "target", 8), mk(SILO, "THE SILO", None, BLUE, "base", 9)],
  labels=[L([-94, 49], "MANY HANDS", W("p50", "many"), WHITE), L([-94, 37], "ANY COULD REFUSE AN ILLEGAL ONE", W("p50", "any"), YELLOW),
          L([-94, 35.2], "NONE HAD A VETO", W("p50", "none"), WHITE)])
a, b = b, S("p52")
mtk, mtl = MT([-108.6, 46.9])
R("c6-door", a, b, [(a, SILO, 950), (W("p51", "silo"), SILO, 750), (b, off(SILO, -20, 0), 620)], **TP(a),
  cities=mt() + [mk(SILO, None, None, RED, "target", 10), mk(SILO, "ONE SILO DOOR", W("p51", "one"), RED, "dot", 4)], **mtk,
  labels=[L(off(SILO, 0, -95), "ABOUT FIVE MINUTES", W("p51", "five") - 0.3, YELLOW)] + mtl)
add("end", "endslate", b, END, "", drift=True, title="Nuclear winter", line="One regional nuclear war, then the nuclear winter and the famine years.")

# T+ clocks are exact at both ends of every shot, so they can never step back across a cut
for s in shots:
    if s.get("clock", "").startswith("T+"):
        v0, v1 = sim(s["start"])[0], sim(s["end"])[0]
        s.update(TP(s["start"], s["clockLabel"]))
        s["clockRate"] = round((v1 - v0) / (s["end"] - s["start"]), 3)

# ------------------------------------------------------------------ audio, banner, episode
# ================================================================== vertical Shorts only (16:9 ignores `short`)
BY_ID = {s["id"]: s for s in shots}
def vmap(sid, cam, **kw):
    """9:16 only: a map in place of a radar panel (the panel is laid out for 16:9). Times are shot-local."""
    ks = [{"t": tt, "center": c, "widthKm": w} for tt, c, w in cam]
    kw.setdefault("lines", None)   # the panel's text rows share the key with map lines
    BY_ID[sid]["short"] = dict(type="region", view={"center": cam[0][1], "widthKm": cam[0][2]}, camera=ks, **kw)


def local(sid, t_abs):
    return round(max(0.0, t_abs - BY_ID[sid]["start"]), 2)


FIVE = [LCC, LCC2, [-110.4, 47.9], [-109.9, 46.6], [-108.1, 46.5]]   # invented positions, as in c4-vote
vmap("c4-keys", [(0, [-109.3, 47.3], 620), (3.4, [-109.3, 47.3], 430)], highlight=[HUS], zones=MTZ,
     cities=[mk(LCC, "LAUNCH CENTRE (SIM)", None, YELLOW, "base", 14)],
     labels=[L(off(LCC, 0, 75), "TWO OFFICERS", None, WHITE), L(off(LCC, 0, -75), "TWO KEYS, SET APART", 0.9, YELLOW)])
vmap("c4-refuse", [(0, [-109.2, 47.2], 650), (3.8, [-109.2, 47.2], 500)], highlight=[HUS], zones=MTZ,
     cities=[mk(x, None, round(0.15 * n, 2) or None, BLUE, "base", 13) for n, x in enumerate(FIVE)],
     lines=[{"from": LCC2, "to": LCC, "t0": 0.8, "t1": 1.6, "color": YELLOW, "width": 6}],
     labels=[L([-109.2, 48.55], "5 CENTRES (SIM)", None, WHITE), L([-109.2, 45.85], "2 MUST VOTE", 1.2, YELLOW)])
vmap("c2-radar", [(0, [37.0, 55.3], 1700), (5.3, [37.0, 55.3], 1100)], highlight=[HRU],
     cities=[mk(WC, "WARNING CENTRE", None, AMBER, "target", 12)],
     labels=[L(off(WC, 0, 230), "REPORT: 5 US MISSILES", None, WHITE),
             L(off(WC, 0, -130), "SUNLIGHT ON CLOUDS", local("c2-radar", W("p15", "sunlight", 1) + 1.0), WHITE),
             L(off(WC, 0, -260), "FALSE ALARM", local("c2-radar", W("p15", "had") + 0.1), YELLOW)])
# Lewistown sits on the launch centre square at 9:16 and MONTANA hits TWO OFFICERS
BY_ID["c4-lcc"]["short"] = {
    "cities": [dict(c, t=-2, color=YELLOW, label="LAUNCH CENTRE (SIM)") if c.get("label") == "LAUNCH CONTROL CENTRE (SIM)" else c
               for c in BY_ID["c4-lcc"]["cities"] if c.get("label") != "LEWISTOWN"],
    "labels": [l for l in BY_ID["c4-lcc"]["labels"] if l.get("text") != "MONTANA"]}
BY_ID["c4-vote"]["short"] = {"cities": [c for c in BY_ID["c4-vote"]["cities"] if c.get("label") not in ("LEWISTOWN", "FORT BENTON")]}
# the ring in Siberia reads as a target in Russia
BY_ID["c4-message"]["short"] = {"markers": [m for m in BY_ID["c4-message"]["markers"] if m.get("label") != "ONE WARHEAD, ONE TARGET"]}
# the Pyongyang plate stacks up into China; name the country on the target instead
BY_ID["c4-arrive"]["short"] = {"markers": [dict(m, label="TARGET: NORTH KOREA") if m.get("label") == "THE VALLEY" else m
                                          for m in BY_ID["c4-arrive"]["markers"] if m.get("label") != "PYONGYANG"]}
# the capital dots collide with the labels at 9:16
BY_ID["c2-petrov"]["short"] = {"cities": [c for c in BY_ID["c2-petrov"]["cities"] if c.get("label") != "MINSK"]}

# these two points are off the 9:16 frame, so their plates clamp to the edge in the wrong place
BY_ID["c4-distance"].setdefault("short", {})["markers"] = [{k: v for k, v in m.items() if k != "label"} if m.get("label") == "TARGET" else m
                                                          for m in BY_ID["c4-distance"]["markers"]]
BY_ID["c4-nostop"].setdefault("short", {})["markers"] = [m for m in BY_ID["c4-nostop"]["markers"] if m.get("label") != "WASHINGTON"]

booms = sorted(round(s["start"] + s["flashT"], 2) for s in shots if s.get("flashT") is not None)
b0 = round(min(FL + 0.05 - 0.3, W("p01", "simulation") - 0.3), 2)
episode = {"slug": EP.name, "fps": 60, "width": 1920, "height": 1080, "durationSeconds": END,
           "narration": f"episodes/{EP.name}/narration.wav",
           "banner": {"start": b0, "end": round(b0 + 3.5, 2), "line": "BUILT FROM PUBLISHED MODELS"},
           "musicPlan": [
               {"src": "bed_tense.mp3", "from": 0, "to": S("p05") + 1, "loop": [3, 92], "gain_db": -15},
               {"src": "bed.mp3", "from": S("p05") - 1, "to": S("p19") + 1, "loop": [2, 174], "gain_db": -17},
               {"src": "bed_tense.mp3", "from": S("p19") - 1, "to": END, "loop": [3, 92], "gain_db": -15},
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
