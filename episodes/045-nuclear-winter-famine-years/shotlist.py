"""Director pass for episode 045: one India and Pakistan exchange, then the famine years the studies describe.
Cold open: the flash on Lahore under the banner, then four minutes earlier. Real data and history (2025 fighting,
food, Tambora, 1983, Kuwait), the simulated 53 minutes, one warhead on Lahore ring by ring, the years after.
Clocks: two static wall clocks in the cold open; in chapter 04 a T+ clock that restarts at each spoken minute and
ticks in real seconds (never faster than the narration); static "minute 24" on the Lahore rings.
Colours: India amber, Pakistan teal, US and other states blue or grey; red for strikes, SIMULATION, and the calorie-loss
map the narration calls red (legend says so). Every food figure carries its study on screen. No toll of our own.
"""
import json
import math
from pathlib import Path

EP = Path(__file__).parent
timing = json.load(open(EP / "narration" / "timing.json", encoding="utf-8"))
sc = json.load(open(EP / "scenario.computed.json", encoding="utf-8"))
WORDS = json.load(open(EP / "narration" / "words.json", encoding="utf-8"))
U = {u["id"]: u for u in timing["units"]}
RED, AMBER, ORANGE, WHITE, YELLOW, BLUE, MUTED, TEAL = (
    "#FF3B3B", "#F2B01E", "#FF7A1A", "#FFFFFF", "#FFD23F", "#6EA8FF", "#8FA0B5", "#2FD3C3")
GREY, SMOKE, LOSS = "#C8D2DC", "#AAB6C4", "#E0463C"
SUN = sc["sun"]
ST = {s["id"]: s for s in sc["strikes"]}
HERO = ST["hero-lahore"]
FX = HERO["effects"]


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


def circle(c, km, n=90):
    """geodesic circle, clockwise (d3 reads that as the inside)"""
    d = km / 6371.0
    la, lo = math.radians(c[1]), math.radians(c[0])
    out = []
    for i in range(n + 1):
        b = 2 * math.pi * i / n
        p = math.asin(math.sin(la) * math.cos(d) + math.cos(la) * math.sin(d) * math.cos(b))
        q = lo + math.atan2(math.sin(b) * math.sin(d) * math.cos(la), math.cos(d) - math.sin(la) * math.sin(p))
        out.append([round((math.degrees(q) + 540) % 360 - 180, 3), round(math.degrees(p), 3)])
    return out


# ------------------------------------------------------------------ places [lon, lat]
GZ = [HERO["target_lon"], HERO["target_lat"]]
AMRITSAR, LUDHIANA, DELHI = [74.872, 31.634], [75.857, 30.901], [77.209, 28.614]
JAIPUR, AHMEDABAD, SURAT, MUMBAI = [75.787, 26.912], [72.571, 23.023], [72.831, 21.17], [72.878, 19.076]
PUNE, INDORE, LUCKNOW = [73.857, 18.52], [75.858, 22.72], [80.946, 26.847]
FAISALABAD, MULTAN, RAWALPINDI = [73.079, 31.418], [71.524, 30.158], [73.044, 33.598]
ISLAMABAD, GUJRANWALA = [73.048, 33.684], [74.188, 32.162]
KARACHI, HYDERABAD, QUETTA, PESHAWAR = [67.01, 24.861], [68.358, 25.396], [66.975, 30.18], [71.525, 34.015]
PK_PUNJAB, PK_SINDH, IN_RAJ, IN_CENTRAL = [72.7, 32.0], [68.4, 26.2], [73.3, 28.0], [77.4, 23.3]
PAHALGAM = [75.32, 34.01]
TAMBORA, ALBANY, BOSTON = [118.0, -8.25], [-73.76, 42.65], [-71.06, 42.36]
KUWAIT = [47.7, 29.1]
IOWA, LONDON, PARIS = [-93.6, 42.0], [-0.13, 51.5], [2.35, 48.86]
LOSALAMOS, DC = [-106.3, 35.88], [-77.03, 38.9]
JAKARTA, BASRA, BAHRAIN, KASUR, SHEIKHUPURA = [106.8, -6.2], [47.78, 30.5], [50.55, 26.2], [74.45, 31.12], [73.98, 31.71]
BERLIN, ROME, WARSAW, MOSCOW, BEIJING, TOKYO = [13.4, 52.5], [12.5, 41.9], [21.0, 52.23], [37.6, 55.75], [116.4, 39.9], [139.7, 35.7]
CHICAGO, NEWYORK, ALBUQUERQUE, MANCHESTER, EDINBURGH = [-87.63, 41.88], [-74.0, 40.71], [-106.65, 35.08], [-2.24, 53.48], [-3.19, 55.95]
IN, PK, US, GB, CN, RU, IDN, KW = "356", "586", "840", "826", "156", "643", "360", "414"


def hi(iso, color):
    return {"iso": iso, "color": color}


HIN, HPK = hi(IN, AMBER), hi(PK, TEAL)
LEG = [{"text": "INDIA", "color": AMBER}, {"text": "PAKISTAN", "color": TEAL}]
XIA = "Xia et al., Nature Food 2022 (model estimate)"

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


def line(a, b, t0, t1, color=RED, width=3, dashed=False):
    return {"from": a, "to": b, "t0": t0, "t1": t1, "color": color, "width": width, "dashed": dashed}


def arc(a, b, t0, t1, color=RED, loft=0.06, width=3):
    return {"from": a, "to": b, "t0": t0, "t1": t1, "color": color, "loft": loft, "width": width}


def fl(at, t, radius=44):
    return {"at": at, "t": t, "radius": radius, "hold": 2.4}


def localise(kw, a, b):
    """timed items are written in absolute seconds; shots want shot-local seconds"""
    out = {}
    for key, items in kw.items():
        if isinstance(items, list):
            res = []
            for it in items:
                if isinstance(it, dict):
                    it = dict(it)
                    if key in ("labels", "cities", "sites", "markers") and "t" in it and it["t"] > b - 1.2:
                        print(f"LATE {key} {it.get('text') or it.get('label')} {it['t']:.1f} in {a:.1f}-{b:.1f}")
                        it["t"] = b - 1.3
                    for k in ("t", "t0", "t1"):
                        if k in it:
                            it[k] = round(it[k] - a, 2)
                            if k == "t" and key in ("labels", "cities", "markers", "zones") and it[k] <= 0.02:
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


def _keys(a, b, cam, n):
    ts = [round(c[0] - a, 2) for c in cam] if len(cam[0]) == n else [round((b - a) * i / (len(cam) - 1), 2) for i in range(len(cam))]
    return [max(0, t) for t in ts]


def R(sid, a, b, cam, tag="SIMULATION", **kw):
    """region shot, cam = [(center, widthKm)] or [(absT, center, widthKm)]"""
    ks = [{"t": t, "center": c[-2], "widthKm": c[-1]} for t, c in zip(_keys(a, b, cam, 3), cam)]
    add(sid, "region", a, b, tag, view={"center": ks[0]["center"], "widthKm": ks[0]["widthKm"]}, camera=ks, **localise(kw, a, b))


def C(sid, a, b, cam, tag="SIMULATION", rings=(), flash=None, **kw):
    """Lahore city shot (real streets), same camera format as R"""
    ks = [{"t": t, "center": c[-2], "widthKm": c[-1]} for t, c in zip(_keys(a, b, cam, 3), cam)]
    kw = localise(dict(kw, rings=list(rings)), a, b)
    if flash is not None:
        kw["flashT"] = round(flash - a, 2)
    kw.setdefault("roadTone", 0.8)
    add(sid, "city", a, b, tag, city="lahore", gz=GZ, view={"center": ks[0]["center"], "widthKm": ks[0]["widthKm"]}, camera=ks, **kw)


def G(sid, a, b, cam, tag="SIMULATION", sun=None, **kw):
    """globe shot, cam = [(lat, lon, scale)] or [(absT, lat, lon, scale)]"""
    ks = [{"t": t, "lat": c[-3], "lon": c[-2], "scale": c[-1]} for t, c in zip(_keys(a, b, cam, 4), cam)]
    kw["sun"] = sun or {"lat": 18, "lon": ks[0]["lon"] - 45}
    add(sid, "globe", a, b, tag, camera=ks, **localise(kw, a, b))


def chapter(sid, a, kicker, title, tag, d=2.8):
    add(sid, "chapter", a, a + d, tag, kicker=kicker, title=title)
    return round(a + d, 3)


def puff(c, length=420, width=190, n=40):
    """a small smoke plume drifting east from a city"""
    out = []
    for i in range(n + 1):
        b = 2 * math.pi * i / n
        x = length / 2 * (1 - math.cos(b))
        y = -width / 2 * math.sin(b) * (0.25 + 0.75 * x / length)
        out.append(off(c, x - 15, y + 0.25 * x))
    return out


def still_smoke(places):
    """smoke already standing over each city (vertical overrides: times there are shot-local, none means from frame 0)"""
    return dict(zones=[{"points": puff(c), "color": SMOKE, "fillOpacity": 0.5, "solid": True} for c, _ in places],
                cities=[mk(c, n, None, ORANGE, "dot", 8) for c, n in places])


def keys(*k):
    """vertical override camera: (shot-local t, center, widthKm)"""
    return {"view": {"center": k[0][1], "widthKm": k[0][2]}, "camera": [{"t": t, "center": c, "widthKm": w} for t, c, w in k]}


def ring(km, label, color, t, angle):
    return {"km": km, "label": label, "color": color, "t": t, "angle": angle}


def T(minute):
    return {"clock": f"T+{minute:02d}:00", "clockLabel": "SINCE FIRST LAUNCH (SIM)", "clockRate": 1}


def WALL(clock, label="LAHORE TIME (SIM)"):
    return {"clock": clock, "clockLabel": label, "clockRate": 0}


END = round(max(w["end"] for w in WORDS) + 10, 2)

# ================================================================== cold open
FLASH = W("p01", "bursts") + 0.05
R("open-approach", 0.0, FLASH - 0.05, [([74.4, 31.3], 560), ([74.35, 31.5], 260)], **WALL("18:24"), highlight=[HIN, HPK],
  cities=[mk(GZ, "LAHORE", None, TEAL, "target", 10), mk(AMRITSAR, "AMRITSAR", 1.4, AMBER, "dot", 8)],
  lines=[line(off(GZ, 30, -120), GZ, -0.3, FLASH - 0.1, RED, 5)],
  labels=[L(off(GZ, 62, -30), "INDIA", None, AMBER), L(off(GZ, -62, -30), "PAKISTAN", None, TEAL)])
a, b = FLASH - 0.05, S("p02")
C("open-flash", a, b, [(a, GZ, 3.2), (a + 2.6, GZ, 5.0), (b, off(GZ, 0.5, 0), 6.8)], flash=a + 0.1, **WALL("18:24"),
  rings=[ring(FX["fireball_km"], "FIREBALL", WHITE, a + 0.6, 320), ring(FX["psi5_km"], "HOMES COLLAPSE", RED, a + 2.6, 50)],
  labels=[L(off(GZ, 0, -1.0), "CENTRAL LAHORE", a + 1.4, TEAL), L(off(GZ, 0, 1.15), "FIRST OF 18 (SIMULATED)", a + 4.4, YELLOW)])
a, b = b, S("p03")
R("open-earlier", a, b, [([73.8, 30.4], 1150), ([73.8, 29.8], 1030), ([73.8, 29.8], 930)], **WALL("18:20"), highlight=[HIN, HPK], legend=LEG,
  cities=[mk(GZ, "LAHORE", None, TEAL, "target", 9), mk(IN_RAJ, "LAUNCH SITE (SIM)", W("p02", "missile"), RED, "base", 9)],
  lines=[line(IN_RAJ, GZ, W("p02", "lifting"), b + 0.4, RED, 4)],
  labels=[L([72.1, 31.0], "PUNJAB, PAKISTAN", W("p02", "punjab") - 0.6, TEAL), L([75.8, 29.3], "INDIA", W("p02", "across"), AMBER)])
a, b = b, W("p03", "does")
G("open-city", a, b, [(28, 74, 1500), (26, 76, 1050)], highlight=[HIN, HPK], caption="One city in South Asia",
  markers=[mk(GZ, "LAHORE", None, RED, "target", 9), mk(DELHI, "DELHI", a + 1.6, AMBER)], flashes=[fl(GZ, a + 0.3, 60)])
a, b = b, W("p03", "does", 2)
G("open-iowa", a, b, [(44, -88, 1150), (42, -93.6, 1700)], highlight=[hi(US, BLUE)], caption="Does a farmer in Iowa feel it?",
  markers=[mk(IOWA, "IOWA", None, WHITE, "target", 9), mk(CHICAGO, "CHICAGO", W("p03", "farmer"), MUTED)])
a, b = b, W("p03", "and")
R("open-europe", a, b, [([4.0, 50.0], 2800), ([2.0, 50.5], 1900)], highlight=[hi(GB, BLUE)], caption="Does a shop in Europe?",
  cities=[mk(LONDON, "LONDON", None, WHITE, "dot", 8), mk(PARIS, "PARIS", a + 0.4, WHITE, "dot", 8)])
a, b = b, W("p04", "india") - 1.5
G("open-harvests", a, S("p04") - 0.6, [(30, 20, 520), (34, -10, 640)], highlight=[HIN, HPK, hi(US, BLUE), hi(GB, BLUE)],
  arcs=[arc(GZ, IOWA, a + 0.1, a + 1.7, SMOKE, 0.12, 3)], caption="And how many harvests come in short?",
  markers=[mk(GZ, "LAHORE", None, RED, "target", 8), mk(IOWA, "IOWA", W("p03", "harvests") - 0.1, WHITE)])
# ================================================================== chapter 01: fifty kilometres
a = chapter("c1-card", S("p04") - 0.6, "CHAPTER 01", "Fifty kilometres", "REAL DATA", 2.4)
b = W("p04", "two")
R("c1-may7", a, b, [([72.5, 30.8], 2100), ([73.6, 31.4], 1300)], "REAL DATA", highlight=[HIN, HPK], legend=LEG, source="Al Jazeera, May 2025",
  cities=[mk(GZ, "LAHORE", None, TEAL, "dot", 7)],
  lines=[line(off(GZ, 170, -120), off(GZ, -90, -70), W("p04", "struck"), W("p04", "struck") + 1.2, AMBER, 4, True)],
  caption="7 May 2025: India strikes targets inside Pakistan")
a, b = b, S("p05")
R("c1-pahalgam", a, b, [([74.6, 33.3], 950), (PAHALGAM, 560)], "REAL DATA", highlight=[HIN, HPK], legend=LEG, source="Al Jazeera, May 2025",
  caption="22 April 2025: 26 civilians killed at Pahalgam",
  cities=[mk(PAHALGAM, "PAHALGAM", None, WHITE, "target", 9), mk([74.797, 34.083], "SRINAGAR", a + 1.2, MUTED), mk([75.15, 33.73], "ANANTNAG", W("p04", "killed"), MUTED)])
a, b = b, W("p05", "on")
R("c1-fourdays", a, b, [([72.0, 30.0], 1500), ([73.0, 30.6], 2300)], "REAL DATA", highlight=[HIN, HPK], legend=LEG, source="Al Jazeera, May 2025",
  lines=[line([75.8, 31.0], [73.4, 31.3], W("p05", "missiles"), W("p05", "missiles") + 0.9, AMBER, 4),
         line([72.6, 32.2], [75.0, 32.4], W("p05", "drones"), W("p05", "drones") + 0.9, TEAL, 4),
         line([74.6, 28.6], [71.6, 29.6], W("p05", "aircraft"), W("p05", "aircraft") + 0.9, AMBER, 4)],
  caption="Four days of fighting: missiles, drones and aircraft")
a, b = b, S("p06")
G("c1-ceasefire", a, b, [(31, 73, 2000), (29, 74, 1500)], "REAL DATA", highlight=[HIN, HPK], source="Al Jazeera, May 2025",
  caption="10 May 2025: the two sides agree a ceasefire",
  markers=[mk(GZ, "LAHORE", None, TEAL), mk(DELHI, "DELHI", a + 0.3, AMBER), mk(ISLAMABAD, "ISLAMABAD", W("p05", "ceasefire") - 0.6, TEAL)])
a, b = b, W("p06", "from", 2)
R("c1-amritsar", a, b, [(a, [74.5, 31.5], 420), (W("p06", "fifty"), [74.6, 31.6], 200), (b, [74.6, 31.6], 170)], "REAL DATA", highlight=[HIN, HPK], source="distancefyi; our map",
  cities=[mk(GZ, "LAHORE", None, TEAL, "target", 9), mk(AMRITSAR, "AMRITSAR", W("p06", "indian"), AMBER, "target", 9)],
  lines=[line(GZ, AMRITSAR, W("p06", "about"), W("p06", "about") + 1.3, WHITE, 4)],
  labels=[L([74.61, 31.46], "ABOUT 50 KM", W("p06", "fifty"), YELLOW)])
a, b = b, W("p06", "these")
R("c1-delhi", a, b, [([74.8, 31.0], 600), ([75.8, 30.1], 1050)], "REAL DATA", highlight=[HIN, HPK], legend=LEG, source="Our great-circle measurement",
  cities=[mk(GZ, "LAHORE", None, TEAL, "target", 9), mk(DELHI, "DELHI", a + 0.6, AMBER, "target", 9)],
  lines=[line(GZ, DELHI, a + 0.2, a + 2.4, WHITE, 4)],
  labels=[L([76.6, 30.4], "ABOUT 430 KM", W("p06", "four"), YELLOW)])
a, b = b, S("p07")
G("c1-minutes", a, b, [(30, 75, 2300), (31, 74, 3000)], "REAL DATA", highlight=[HIN, HPK], source="Our map",
  arcs=[arc(GZ, DELHI, a + 0.2, a + 3.4, GREY, 0.05), arc(DELHI, ISLAMABAD, a + 1.2, a + 4.4, GREY, 0.09)],
  markers=[mk(GZ, "LAHORE", None, TEAL), mk(DELHI, "DELHI", None, AMBER), mk(ISLAMABAD, "ISLAMABAD", a + 0.8, TEAL),
           mk(AMRITSAR, "AMRITSAR", W("p06", "within") - 0.6, AMBER)], caption="Close enough to strike each other within minutes")
a, b = b, W("p07", "pakistan")
R("c1-nfu", a, b, [([77.0, 25.0], 3600), ([78.5, 23.5], 2700)], "REAL DATA", highlight=[HIN], source="Bulletin Nuclear Notebook 2026",
  countryLabels=[{"iso": IN, "text": "INDIA", "color": AMBER}], caption="No first use, except against chemical or biological attack",
  cities=[mk(DELHI, "DELHI", W("p07", "not"), AMBER), mk(MUMBAI, "MUMBAI", W("p07", "exception"), AMBER)])
a, b = b, S("p08")
R("c1-nfu-pk", a, b, [([69.5, 30.0], 1500), ([69.3, 29.7], 2100)], "REAL DATA", highlight=[HPK], source="Bulletin Nuclear Notebook 2025",
  countryLabels=[{"iso": PK, "text": "PAKISTAN", "color": TEAL}], caption="Pakistan has made no such promise",
  cities=[mk(ISLAMABAD, "ISLAMABAD", a + 0.5, TEAL), mk(KARACHI, "KARACHI", a + 1.6, TEAL)])
a, b = b, W("p08", "and")
G("c1-india-n", a, b, [(8, 80, 1250), (16, 79, 1700)], "REAL DATA", highlight=[HIN], source="Bulletin / Arms Control Association, 2026",
  markers=[mk([79, 22], "UP TO ~190 WARHEADS", W("p08", "india"), AMBER, "ring", 4), mk(DELHI, "DELHI", a + 0.6, AMBER)], caption="Estimates for January 2026")
a, b = b, S("p09")
R("c1-pk-n", a, b, [([75.0, 26.5], 4200), ([74.0, 27.5], 3300)], "REAL DATA", highlight=[HIN, HPK], legend=LEG, source="Bulletin / Arms Control Association, 2026",
  labels=[L([68.5, 29.0], "PAKISTAN: ~170", W("p08", "pakistan"), TEAL), L([79.0, 23.0], "INDIA: UP TO ~190", None, AMBER)])
a, b = b, W("p09", "at", 2)
G("c1-secondmap", a, b, [(20, 75, 520), (30, 20, 620)], "REAL DATA", highlight=[HIN, HPK], source="FAO",
  caption="A second map, food: the 2026 cereal harvest",
  markers=[mk(GZ, "LAHORE", None, TEAL), mk(DELHI, "DELHI", a + 0.3, AMBER), mk(MOSCOW, "MOSCOW", W("p09", "food") - 0.3, MUTED),
           mk(PARIS, "PARIS", W("p09", "cereal") - 0.4, MUTED)])
a, b = b, W("p09", "with")
add("c1-harvest", "number", a, b, "REAL DATA", value="~3 bn", countTo=3, prefix="~", suffix=" bn t", label="World cereal harvest, 2026 forecast",
    sub="Tonnes", color=YELLOW, source="FAO Cereal Supply and Demand Brief, Dec 2026")
a, b = b, S("p10")
add("c1-stocks", "number", a, b, "REAL DATA", value="~1/3", label="of a year's use, held in stocks", color=YELLOW,
    sub="Record stocks, about 980 million tonnes", source="FAO, Dec 2026")
a, b = b, W("p10", "only")
R("c1-home", a, b, [([-93.0, 41.0], 3600), ([-93.6, 42.0], 2400)], "REAL DATA", highlight=[hi(US, BLUE)], source="FAO, Dec 2026",
  cities=[mk(IOWA, "IOWA", None, WHITE, "target", 9)],
  caption="Much of that food stays close to home")
a, b = b, S("p11")
add("c1-onesix", "number", a, b, "REAL DATA", value="1 in 6", label="tonnes of cereal crosses a border", color=YELLOW,
    sub="About 504 million tonnes of trade, 2026/27", source="FAO, Dec 2026; fraction is our arithmetic")
a, b = b, W("p11", "so", 2)
add("c1-hunger", "number", a, b, "REAL DATA", value="~645 M", countTo=645, prefix="~", suffix=" M", label="people faced hunger, 2025", sub="Even with big harvests",
    color=ORANGE, source="FAO / UNICEF, July 2026")
a, b = b, S("p12") - 0.4
G("c1-reach", a, b, [(25, 60, 560), (30, -20, 600)], "REAL DATA", highlight=[HIN, HPK], source="Our map",
  arcs=[arc(GZ, IOWA, a + 0.4, a + 3.4, SMOKE, 0.15), arc(GZ, PARIS, a + 0.6, a + 2.6, SMOKE, 0.1)],
  caption="Can smoke from one region reach a harvest on another continent?",
  markers=[mk(GZ, "SOUTH ASIA", None, RED, "target"), mk(PARIS, "EUROPE", W("p11", "harvest") + 0.2, WHITE), mk(IOWA, "IOWA", W("p11", "another") - 0.6, WHITE)])
# ================================================================== chapter 02: when the sky changes
a = chapter("c2-card", b, "CHAPTER 02", "When the sky changes", "REAL HISTORY", 2.6)
b = W("p12", "next") - 0.25
G("c2-tambora", a, b, [(-4, 112, 1100), (-8, 118, 2200)], "REAL HISTORY", highlight=[hi(IDN, GREY)], source="Scientific American; Wikipedia",
  caption="April 1815: the largest eruption in recorded history",
  markers=[mk(TAMBORA, "TAMBORA", None, ORANGE, "target", 10), mk(JAKARTA, "JAVA", W("p12", "largest"), MUTED)],
  flashes=[{"at": TAMBORA, "t": W("p12", "erupted"), "radius": 70, "hold": 3.0, "color": ORANGE}])
a, b = b, W("p12", "one")
G("c2-nosummer", a, b, [(10, 90, 640), (35, 10, 560)], "REAL HISTORY", source="Scientific American", caption="1816: the year without a summer",
  markers=[mk(TAMBORA, "TAMBORA", None, ORANGE, "target"), mk(LONDON, "LONDON", a + 1.6, WHITE), mk(PARIS, "PARIS", W("p12", "without"), WHITE)])
a, b = b, S("p13")
R("c2-albany", a, b, [([-75.0, 43.0], 1500), (ALBANY, 700)], "REAL HISTORY", highlight=[hi(US, BLUE)], source="One account, via Wikipedia",
  cities=[mk(ALBANY, "ALBANY, NEW YORK", None, WHITE, "target", 9)],
  labels=[L(off(ALBANY, 0, -70), "SNOW IN JUNE 1816", W("p12", "snow"), YELLOW)])
a, b = b, W("p13", "and")
R("c2-newengland", a, b, [([-71.8, 43.3], 900), ([-71.5, 43.0], 1200)], "REAL HISTORY", source="Robock et al. 2007",
  cities=[mk(BOSTON, "BOSTON", None, MUTED), mk(ALBANY, "ALBANY", a + 0.5, MUTED)],
  labels=[L([-71.8, 44.4], "NEW ENGLAND", None, WHITE), L([-71.8, 43.5], "CROPS FAIL", W("p13", "failed"), YELLOW)])
a, b = b, W("p13", "by")
R("c2-riots", a, b, [([4.0, 48.5], 2600), ([3.0, 48.0], 1800)], "REAL HISTORY", source="Scientific American", caption="Food riots in Europe",
  cities=[mk(PARIS, "PARIS", W("p13", "riots"), MUTED), mk(LONDON, "LONDON", a + 0.3, MUTED)])
a, b = b, W("p13", "that", 1)
add("c2-degree", "number", a, b, "REAL HISTORY", value="< 1\u00b0C", label="world cooling, one estimate", sub="The year without a summer", color=BLUE,
    source="Wikipedia, Year Without a Summer")
a, b = b, W("p13", "still")
G("c2-haze", a, b, [(5, 100, 760), (0, 125, 900)], "REAL HISTORY", source="USGS; Robock et al. 2007", caption="Volcanic haze, mostly sulphate, not soot",
  markers=[mk(TAMBORA, "TAMBORA", None, ORANGE, "ring", 8), mk(JAKARTA, "JAVA", W("p13", "haze"), MUTED)])
a, b = b, S("p14")
G("c2-ocean", a, b, [(35, -35, 800), (42, -50, 1000)], "REAL HISTORY", source="Scientific American",
  arcs=[arc([-45, 62], ALBANY, a + 0.2, a + 2.2, SMOKE, 0.08), arc([-45, 62], PARIS, a + 0.5, a + 2.5, SMOKE, 0.08)],
  markers=[mk(ALBANY, "ALBANY", a + 1.2, WHITE), mk(PARIS, "EUROPE", W("p13", "ocean"), WHITE)], caption="A small change overhead can reach tables an ocean away")
a, b = b, W("p14", "warned")
add("c2-1983", "stamp", a, b, "REAL HISTORY", text="1983", line="Carl Sagan and four fellow scientists", color=YELLOW, source="Smithsonian; HISTORY",
    short=dict(type="region", **keys((0, [1.5, 50.2], 1500), (3.85, [1.5, 50.2], 1900)), **still_smoke(((LONDON, "LONDON"), (PARIS, "PARIS"))),
               caption="1983: the warning about smoke from burning cities"))
a, b = b, W("p14", "other")
R("c2-burning", a, b, [([10.0, 45.0], 5000), ([10.0, 46.0], 4200)], "REAL HISTORY", source="Turco et al., Science, 1983",
  zones=[{"points": puff(c), "color": SMOKE, "fillOpacity": 0.5, "solid": True, "t": W("p14", "smoke") - 1.0 + 0.45 * i} for i, c in enumerate((LONDON, PARIS, BERLIN, ROME, WARSAW))],
  cities=[mk(c, n, None, ORANGE, "dot", 8) for c, n in ((LONDON, "LONDON"), (PARIS, "PARIS"), (BERLIN, "BERLIN"), (ROME, "ROME"), (WARSAW, "WARSAW"))],
  caption="The 1983 warning: could smoke from burning cities bring a nuclear winter?",
  short=dict(**keys((0, [9.0, 47.5], 3000), (4.55, [10.0, 47.0], 2500)), **still_smoke(((LONDON, "LONDON"), (PARIS, "PARIS"), (BERLIN, "BERLIN"), (ROME, "ROME")))))
a, b = b, S("p15")
G("c2-dispute", a, b, [(40, -60, 620), (30, 40, 700)], "REAL HISTORY", source="Smithsonian; HISTORY", caption="Disputed then, and still argued for a war like this",
  markers=[mk(DC, "WASHINGTON", W("p14", "disputed"), WHITE), mk(GZ, "LAHORE", W("p14", "reaches"), RED, "target", 8)],
  short=dict(camera=[{"t": 0, "lat": 30, "lon": 52, "scale": 800}, {"t": 6.42, "lat": 26, "lon": 75, "scale": 1150}], highlight=[HIN, HPK],
             markers=[mk([69.3, 29.5], "PAKISTAN", None, TEAL), mk([79.0, 22.5], "INDIA", None, AMBER)],
             caption="Disputed then, and now argued for India and Pakistan"))
a, b = b, W("p15", "sagan")
R("c2-kuwait", a, b, [([47.0, 29.0], 2400), (KUWAIT, 800)], "REAL HISTORY", highlight=[hi(KW, GREY)], source="Wikipedia; OSTI",
  cities=[mk(KUWAIT, "KUWAIT, 1991", None, ORANGE, "target", 9)] + [mk(off(KUWAIT, dx, dy), None, W("p15", "more") + 0.1 * i, ORANGE, "dot", 5) for i, (dx, dy) in enumerate(((-30, 15), (20, -20), (-10, -40), (35, 25), (0, 45), (-45, -15)))],
  labels=[L(off(KUWAIT, 0, -110), "600+ OIL WELLS ON FIRE", W("p15", "more") + 0.4, YELLOW)])
a, b = b, W("p15", "it", 1)
G("c2-warned", a, b, [(28, 50, 1100), (26, 70, 800)], "REAL HISTORY", source="OSTI; Wikipedia",
  arcs=[arc(KUWAIT, [85, 25], a + 0.6, a + 3.4, SMOKE, 0.12)],
  markers=[mk(KUWAIT, "KUWAIT", None, ORANGE, "target"), mk(DELHI, "DELHI", W("p15", "far"), WHITE)], caption="The warning: smoke might cool places far beyond the Gulf")
a, b = b, S("p16")
R("c2-low", a, b, [([48.5, 28.5], 700), ([49.5, 28.0], 1500)], "REAL HISTORY", highlight=[hi(KW, GREY)], source="Wikipedia; OSTI",
  plume={"at": KUWAIT, "bearing": 135, "lengthKm": 420, "widthKm": 130, "t0": a + 0.3, "t1": a + 3.0, "color": SMOKE},
  cities=[mk(KUWAIT, "KUWAIT", None, ORANGE, "target", 9), mk(BASRA, "BASRA", W("p15", "low"), MUTED), mk(BAHRAIN, "BAHRAIN", W("p15", "regional") - 0.6, MUTED)],
  caption="It did not: the smoke stayed low, the effects regional")
a, b = b, W("p16", "and")
add("c2-height", "stamp", a, b, "REAL HISTORY", text="HOW HIGH?", line="Everything turns on how high the smoke goes", color=YELLOW)
a, b = b, W("p16", "what")
R("c2-fast", a, b, [([73.6, 30.0], 1700), ([74.5, 29.6], 1300)], "SIMULATION", highlight=[HIN, HPK], legend=LEG, source="Scenario engine estimate",
  lines=[line(PK_PUNJAB, AMRITSAR, a + 0.5, a + 3.5, TEAL, 4), line(IN_RAJ, GZ, a + 2.0, a + 5.5, AMBER, 4)],
  labels=[L(off(GZ, -95, -12), "LAHORE", color=TEAL), L(off(PK_PUNJAB, -60, 35), "LAUNCH SITE (SIM)", W("p16", "three"), TEAL)],
  cities=[mk(GZ, None, None, TEAL), mk(AMRITSAR, "AMRITSAR", None, AMBER), mk(PK_PUNJAB, None, W("p16", "three"), TEAL, "base")],
  caption="Our model: a missile is in the air for only 3 to 7 minutes")
a, b = b, S("p17") - 0.6
add("c2-start", "stamp", a, b, "SIMULATION", text="WHAT STARTS IT?", line="The simulation begins here", color=WHITE)

# ================================================================== chapter 03: the line is crossed
a = chapter("c3-card", b, "CHAPTER 03", "The line is crossed", "SIMULATION", 2.6)
b = W("p17", "there")
R("c3-spreads", a, b, [([73.0, 31.0], 2000), ([73.8, 31.5], 1300)], highlight=[HIN, HPK], legend=LEG,
  lines=[line([75.6, 31.2], [73.9, 31.6], W("p17", "conventional"), W("p17", "conventional") + 1.0, AMBER, 4),
         line([73.0, 30.2], [75.0, 30.7], W("p17", "fight"), W("p17", "fight") + 1.0, TEAL, 4)],
  cities=[mk(GZ, "LAHORE", a + 0.4, TEAL), mk(AMRITSAR, "AMRITSAR", W("p17", "four"), AMBER)], caption="Conventional fighting that does not stop after four days")
a, b = b, S("p18")
G("c3-nodate", a, b, [(31, 74, 1700), (30, 73, 2200)], highlight=[HIN, HPK], caption="No date, and no named incident",
  markers=[mk(GZ, "LAHORE", a + 0.2, TEAL), mk(DELHI, "DELHI", W("p17", "incident") - 0.6, AMBER)])
a, b = b, W("p18", "pakistan's")
R("c3-badly", a, b, [([72.0, 30.0], 2100), ([73.0, 31.0], 1200)], highlight=[HIN, HPK], legend=LEG,
  lines=[line(off(GZ, 180, 60), off(GZ, -30, 20), a + 0.4, a + 1.8, AMBER, 6), line(off(GZ, 170, -190), off(GZ, -40, -120), a + 2.4, a + 3.8, AMBER, 6)],
  cities=[mk(GZ, "LAHORE", None, TEAL, "target"), mk(MULTAN, "MULTAN", W("p18", "badly"), TEAL), mk(FAISALABAD, "FAISALABAD", W("p18", "losses"), TEAL)],
  caption="This time it goes badly for Pakistan")
a, b = b, W("p18", "its", 2)
R("c3-nasr", a, b, [(a, off(GZ, 30, 0), 520), (W("p18", "reach"), off(GZ, 20, 0), 330), (b, off(GZ, 20, 0), 300)], highlight=[HIN, HPK], source="Bulletin Nuclear Notebook 2025",
  rings=[{"at": off(GZ, 20, 0), "km": 65, "label": "~60-70 KM", "color": TEAL, "t": W("p18", "reach"), "dashed": True}],
  cities=[mk(GZ, "LAHORE", None, TEAL), mk(AMRITSAR, "AMRITSAR", a + 1.0, AMBER), mk(KASUR, "KASUR", W("p18", "nasr"), TEAL)],
  caption="The short-range Nasr, built for a battlefield (firing point simulated)")
a, b = b, S("p19")
G("c3-deep", a, b, [(28, 73, 1900), (23, 76, 1350)], highlight=[HIN, HPK], source="Bulletin Nuclear Notebook 2025",
  arcs=[arc(PK_PUNJAB, DELHI, a + 0.1, a + 1.6, TEAL, 0.07), arc(PK_SINDH, MUMBAI, a + 0.6, a + 2.2, TEAL, 0.09)],
  markers=[mk(PK_PUNJAB, "LONGER MISSILES", None, TEAL, "base"), mk(DELHI, "DELHI", a + 1.4, WHITE), mk(MUMBAI, "MUMBAI", a + 2.0, WHITE)])
a, b = b, W("p19", "that")
R("c3-first", a, b, [([73.0, 31.0], 800), ([74.0, 31.2], 1200)], highlight=[HIN, HPK], legend=LEG,
  cities=[mk(PK_PUNJAB, "LAUNCH SITE (SIM)", None, TEAL, "base", 9), mk(AMRITSAR, "AMRITSAR", None, AMBER), mk(GZ, "LAHORE", W("p19", "nuclear"), TEAL)],
  lines=[line(PK_PUNJAB, AMRITSAR, W("p19", "uses"), W("p19", "first") + 1.0, RED, 4)],
  caption="In this story, Pakistan fires first")
a, b = b, W("p19", "india's")
add("c3-choice", "stamp", a, W("p19", "not"), "SIMULATION", text="OUR CHOICE", line="The first use, in this story", color=YELLOW)
G("c3-notforecast", W("p19", "not"), b, [(33, 66, 1500), (30, 70, 1900)], highlight=[HIN, HPK],
  markers=[mk(ISLAMABAD, "ISLAMABAD", None, TEAL), mk(DELHI, "DELHI", W("p19", "not") + 0.1, AMBER)], caption="Our choice for the simulation, not a forecast")
a, b = b, S("p20")
R("c3-answer", a, b, [([76.0, 26.0], 2200), ([73.5, 29.6], 1500)], highlight=[HIN, HPK], legend=LEG, source="Bulletin Nuclear Notebook 2026",
  cities=[mk(IN_RAJ, "LAUNCH SITE (SIM)", a + 0.3, AMBER, "base", 9), mk(GZ, "LAHORE", None, TEAL, "target", 9), mk(DELHI, "DELHI", W("p19", "promise"), AMBER)],
  lines=[line(IN_RAJ, GZ, W("p19", "answers") - 0.3, b + 0.6, AMBER, 4)],
  caption="India's promise covers only going first. Struck, it answers")
a, b = b, W("p20", "one")
G("c3-study", a, b, [(26, 74, 900), (27, 73, 1150)], "REAL DATA", highlight=[HIN, HPK], source="Xia et al., Nature Food, Aug 2022",
  markers=[mk(ISLAMABAD, "ISLAMABAD", a + 0.4, TEAL), mk(DELHI, "DELHI", W("p20", "nature"), AMBER)], caption="The scale comes from a 2022 study in Nature Food")
a, b = b, W("p20", "about")
add("c3-250", "number", a, b, "SIMULATION", value="250", countTo=250, label="warheads of 15 kilotons", sub="One of the study's cases", color=ORANGE, source=XIA)
a, b = b, S("p21")
R("c3-hiroshima", a, b, [([74.0, 27.0], 2600), ([73.6, 27.6], 2100)], highlight=[HIN, HPK], legend=LEG, source=XIA,
  cities=[mk(x, None, W("p20", "aimed") - 1.6 + 0.12 * i, RED, "target", 7) for i, x in enumerate((DELHI, MUMBAI, KARACHI, GZ, AHMEDABAD, FAISALABAD, JAIPUR, MULTAN, PUNE, LUCKNOW))],
  caption="One case: each about Hiroshima size, aimed at cities")
a, b = b, W("p21", "hundred") - 0.2
G("c3-2019", a, b, [(27, 72, 1500), (28, 72, 1900)], "REAL DATA", highlight=[HIN, HPK], source="Toon et al., Science Advances 2019",
  markers=[mk(ISLAMABAD, "ISLAMABAD", None, TEAL), mk(DELHI, "DELHI", a + 0.2, AMBER)], caption="The split follows a 2019 study")
a, b = b, W("p21", "the", 1)
add("c3-split", "bars", a, b, "SIMULATION", title="The study's split", sub="Warheads, after Toon et al. 2019", source="Toon et al., Science Advances 2019",
    bars=[{"label": "Pakistan", "value": 150, "display": "150", "color": TEAL}, {"label": "India", "value": 100, "display": "100", "color": AMBER}])
a, b = b, W("p21", "the", 3)
C("c3-yield", a, b, [(a, GZ, 9.0), (b, GZ, 6.0)], rings=[ring(FX["psi5_km"], "15 KT BLAST", RED, a + 0.3, 50)], source="Toon et al. 2019; Xia et al. 2022",
  caption="15 kilotons is the study's assumption, not a published arsenal figure",
  labels=[L(off(GZ, 0, -0.5), "LAHORE", W("p21", "published"), TEAL)])
a, b = b, S("p22")
R("c3-ours", a, b, [([74.0, 23.5], 3600), ([73.5, 24.0], 2900)], highlight=[HIN, HPK], legend=LEG, caption="The cities, the order and the timing are our choices",
  cities=[mk(DELHI, None, W("p21", "cities") - 0.4, WHITE, "target", 9), mk(KARACHI, None, W("p21", "order"), WHITE, "target", 9),
          mk(MUMBAI, None, W("p21", "timing"), WHITE, "target", 9)])
a, b = b, W("p22", "no")
R("c3-reach", a, b, [([74.0, 20.0], 3400), ([73.0, 21.5], 4200)], highlight=[HIN], source="Bulletin Nuclear Notebook 2026",
  cities=[mk(IN_CENTRAL, "MISSILES (SIM SITE)", W("p22", "missiles"), AMBER, "base", 9), mk([78.0, 27.0], "AIRCRAFT (SIM)", W("p22", "aircraft"), AMBER, "dot", 8),
          mk([66.5, 16.5], "SUBMARINE (SIM)", W("p22", "submarines"), AMBER, "sub", 9)],
  lines=[line([66.5, 16.5], KARACHI, W("p22", "answer"), W("p22", "answer") + 1.4, AMBER, 3, True)],
  countryLabels=[{"iso": IN, "text": "INDIA", "color": AMBER}])
a, b = b, W("p22", "so")
G("c3-outside", a, b, [(72, 172, 560), (70, 185, 620)], highlight=[HIN, HPK], caption="No outside power fires, in our simulation",
  markers=[mk([60, 56], "RUSSIA: NO LAUNCH", a + 0.3, WHITE, "ring", 3), mk([104, 36], "CHINA: NO LAUNCH", a + 1.0, WHITE, "ring", 3),
           mk([-105, 45], "US: NO LAUNCH", a + 1.7, BLUE, "ring", 3)])
a, b = b, S("p23") - 0.6
add("c3-howlong", "stamp", a, b, "SIMULATION", text="HOW LONG?", line="250 warheads, from first launch to last burst", color=WHITE)

# ================================================================== chapter 04: 53 minutes, then the smoke
a = chapter("c4-card", b, "CHAPTER 04", "Fifty-three minutes", "SIMULATION", 2.6)
b = W("p23", "from")
G("c4-zero", a, b, [(30, 73, 1300), (31, 74, 1900)], highlight=[HIN, HPK], **T(0),
  markers=[mk(PK_PUNJAB, "LAUNCH SITES (SIM)", None, RED, "target", 9), mk(GZ, "LAHORE", W("p23", "early"), TEAL)], caption="Minute zero: early evening")
a, b = b, W("p23", "by")
R("c4-thirteen", a, b, [([74.0, 31.4], 700), ([74.3, 31.3], 950)], highlight=[HIN, HPK], legend=LEG, **T(0),
  cities=[mk(PK_PUNJAB, "LAUNCH SITES (SIM)", None, TEAL, "base", 9), mk(AMRITSAR, "AMRITSAR", W("p23", "two"), AMBER, "target", 9),
          mk(LUDHIANA, "LUDHIANA", W("p23", "indian"), AMBER, "target", 9)],
  lines=[line(PK_PUNJAB, AMRITSAR, W("p23", "leave"), W("p23", "by") + 1.4, RED, 4), line(PK_PUNJAB, LUDHIANA, W("p23", "leave") + 0.3, W("p23", "by") + 2.2, RED, 4)],
  caption="13 warheads leave for two Indian cities")
a, b = b, S("p24")
R("c4-minute4", a, b, [([75.2, 31.3], 600), ([75.3, 31.2], 430)], highlight=[HIN, HPK], **T(4),
  burst={"at": AMRITSAR, "t": W("p23", "burst"), "km": 9, "fade": 5},
  cities=[mk(AMRITSAR, "AMRITSAR", None, AMBER, "target", 9), mk(LUDHIANA, "LUDHIANA", None, AMBER, "target", 9), mk(GZ, "LAHORE", a + 0.8, TEAL)],
  rings=[{"at": LUDHIANA, "km": 14, "color": RED, "t": W("p23", "ludhiana")}],
  labels=[L([75.4, 32.1], "BURSTS (SIM)", W("p23", "burst") + 0.4, RED)])
a, b = b, S("p25")
R("c4-delhi", a, b, [([74.8, 30.0], 1800), ([75.4, 29.8], 1500)], highlight=[HIN, HPK], legend=LEG, **T(7),
  burst={"at": DELHI, "t": W("p24", "delhi"), "km": 14, "fade": 5},
  cities=[mk(DELHI, "DELHI", None, AMBER, "target", 9), mk(GZ, "LAHORE", None, TEAL)],
  lines=[line(PK_PUNJAB, DELHI, a - 0.5, W("p24", "delhi"), RED, 4)],
  labels=[L(off(DELHI, 0, -90), "30 WARHEADS (SIM)", W("p24", "thirty"), RED)])
a, b = b, W("p25", "minute", 2)
G("c4-jaipur", a, b, [(26, 73, 2000), (23, 74, 2300)], highlight=[HIN, HPK], **T(9),
  arcs=[arc(PK_SINDH, JAIPUR, a - 1.5, W("p25", "jaipur"), RED), arc(PK_SINDH, AHMEDABAD, a - 1.0, W("p25", "ahmedabad"), RED)],
  markers=[mk(JAIPUR, "JAIPUR · 12", W("p25", "jaipur"), AMBER, "target"), mk(AHMEDABAD, "AHMEDABAD · 20", W("p25", "ahmedabad"), AMBER, "target")],
  flashes=[fl(JAIPUR, W("p25", "jaipur")), fl(AHMEDABAD, W("p25", "ahmedabad"))])
a, b = b, S("p26")
R("c4-mumbai", a, b, [([72.8, 20.2], 800), ([72.9, 19.8], 520)], highlight=[HIN], **T(10),
  burst={"at": MUMBAI, "t": W("p25", "mumbai"), "km": 14, "fade": 5},
  cities=[mk(SURAT, "SURAT · 14", W("p25", "surat"), AMBER, "target", 9), mk(MUMBAI, "MUMBAI · 30", W("p25", "thirty"), AMBER, "target", 9)],
  rings=[{"at": SURAT, "km": 14, "color": RED, "t": W("p25", "surat") + 0.2}])
a, b = b, W("p26", "from")
R("c4-twenty", a, b, [([73.8, 30.0], 1700), ([73.8, 29.9], 1300)], highlight=[HIN, HPK], legend=LEG, **T(20),
  cities=[mk(IN_RAJ, "LAUNCH SITE (SIM)", None, AMBER, "base", 9), mk(GZ, "LAHORE", None, TEAL, "target", 8)],
  lines=[line(IN_RAJ, GZ, W("p26", "answers") - 0.4, b + 0.5, AMBER, 4)], caption="India answers")
a, b = b, S("p27")
G("c4-climb", a, b, [(27, 73, 1500), (28, 72, 2000)], highlight=[HIN, HPK], **T(20),
  arcs=[arc(IN_RAJ, GZ, W("p26", "sites"), b + 2.0, AMBER), arc(IN_RAJ, FAISALABAD, W("p26", "rajasthan"), b + 2.5, AMBER, 0.07),
        arc(IN_CENTRAL, KARACHI, W("p26", "central"), b + 4.0, AMBER, 0.09), arc(IN_CENTRAL, PESHAWAR, W("p26", "one") , b + 4.0, AMBER, 0.12)],
  markers=[mk(IN_RAJ, "RAJASTHAN (SIM)", None, AMBER, "base"), mk(IN_CENTRAL, "CENTRAL INDIA (SIM)", W("p26", "central"), AMBER, "base")],
  caption="One hundred warheads climb toward Pakistan")
a, b = b, W("p27", "this")
C("c4-lahore", a, b, [(a, off(GZ, 0, 0), 16.0), (W("p27", "reaches"), GZ, 9.0), (b, GZ, 7.0)], **T(24), flash=W("p27", "lahore"),
  labels=[L(off(GZ, 0, 1.6), "LAHORE", a + 0.2, TEAL)])
a, b = b, S("p28")
C("c4-lahore2", a, b, [(GZ, 5.0), (GZ, 9.0)], **T(24),
  rings=[ring(FX["fireball_km"], "FIREBALL", WHITE, a - 3, 320), ring(FX["psi5_km"], "HOMES COLLAPSE", RED, a + 0.2, 50)],
  caption="This is the flash from our opening")
a, b = b, S("p29")
R("c4-five", a, b, [(a, [72.8, 31.8], 1300), (W("p28", "rawalpindi"), [72.8, 31.8], 1100), (b, [72.8, 31.8], 1200)], highlight=[HPK], **T(25),
  cities=[mk(x, n, W("p28", n.lower()), RED, "target", 9) for x, n in ((FAISALABAD, "FAISALABAD"), (MULTAN, "MULTAN"), (RAWALPINDI, "RAWALPINDI"), (ISLAMABAD, "ISLAMABAD"), (GUJRANWALA, "GUJRANWALA"))],
  rings=[{"at": x, "km": 18, "color": RED, "t": W("p28", n)} for x, n in ((FAISALABAD, "faisalabad"), (MULTAN, "multan"), (RAWALPINDI, "rawalpindi"), (ISLAMABAD, "islamabad"), (GUJRANWALA, "gujranwala"))],
  caption="Minutes 25 to 28")
a, b = b, W("p29", "minute", 2)
R("c4-karachi", a, b, [([67.8, 25.2], 900), ([67.6, 25.1], 560)], highlight=[HPK], **T(30),
  burst={"at": KARACHI, "t": W("p29", "karachi"), "km": 14, "fade": 5},
  cities=[mk(KARACHI, "KARACHI · 24", None, TEAL, "target", 9), mk(HYDERABAD, "HYDERABAD · 6", W("p29", "hyderabad"), TEAL, "target", 9)],
  rings=[{"at": HYDERABAD, "km": 14, "color": RED, "t": W("p29", "hyderabad") + 0.1}])
a, b = b, S("p30")
G("c4-quetta", a, b, [(31, 70, 2100), (32, 69, 2500)], highlight=[HPK, HIN], **T(32),
  markers=[mk(QUETTA, "QUETTA · 4", W("p29", "quetta") - 0.2, TEAL, "target"), mk(PESHAWAR, "PESHAWAR · 6", W("p29", "peshawar") - 0.2, TEAL, "target")],
  flashes=[fl(QUETTA, W("p29", "quetta")), fl(PESHAWAR, W("p29", "peshawar"))])
a, b = b, W("p30", "by")
G("c4-lastwave", a, b, [(24, 72, 1400), (23, 76, 1600)], highlight=[HIN, HPK], **T(45),
  arcs=[arc(PK_SINDH, PUNE, W("p30", "last"), W("p30", "pune"), RED, 0.1), arc(PK_SINDH, INDORE, W("p30", "wave"), W("p30", "indore"), RED, 0.07),
        arc(PK_SINDH, LUCKNOW, W("p30", "lifts"), W("p30", "lucknow"), RED, 0.12)],
  markers=[mk(PK_SINDH, "PAKISTAN: LAST WAVE", None, TEAL, "base")])
a, b = b, W("p30", "then")
G("c4-fiftythree", a, b, [(22, 76, 1700), (23, 76, 2000)], highlight=[HIN], **T(53),
  markers=[mk(PUNE, "PUNE · 11", W("p30", "pune"), AMBER, "target"), mk(INDORE, "INDORE · 10", W("p30", "indore"), AMBER, "target"),
           mk(LUCKNOW, "LUCKNOW · 10", W("p30", "lucknow") - 0.3, AMBER, "target")],
  flashes=[fl(PUNE, W("p30", "pune")), fl(INDORE, W("p30", "indore")), fl(LUCKNOW, W("p30", "lucknow") - 0.3)])
ALL = [DELHI, MUMBAI, KARACHI, GZ, AHMEDABAD, FAISALABAD, JAIPUR, MULTAN, PUNE, LUCKNOW, INDORE, SURAT, RAWALPINDI, ISLAMABAD, GUJRANWALA,
       HYDERABAD, PESHAWAR, QUETTA, AMRITSAR, LUDHIANA]
a, b = b, S("p31")
R("c4-stops", a, b, [([74.0, 26.3], 3500), ([74.0, 26.3], 4000)], highlight=[HIN, HPK], legend=LEG, **T(53),
  cities=[mk(x, None, None, RED, "target", 6) for x in ALL], caption="Then the firing stops")
a, b = b, W("p31", "about") - 0.3
G("c4-size", a, b, [(26, 74, 1100), (27, 74, 1500)], highlight=[HIN, HPK], source=XIA,
  markers=[mk(x, None, a + 0.1 * i, RED, "target", 5) for i, x in enumerate((DELHI, MUMBAI, KARACHI, GZ, AHMEDABAD, LUCKNOW, PUNE, QUETTA))]
  + [mk(ISLAMABAD, "ISLAMABAD", W("p31", "size") - 0.5, RED)], caption="For a war of this size")
a, b = b, S("p32")
add("c4-52m", "number", a, b, "SIMULATION", value="~52 M", countTo=52, prefix="~", suffix=" M", label="killed directly, the study estimates",
    sub="Xia et al., for a war of this size", color=WHITE, source=XIA)
a, b = b, W("p32", "in")
R("c4-burn", a, b, [([73.8, 31.3], 900), ([74.0, 31.2], 600)], highlight=[HIN, HPK], source="Toon et al.; Robock et al.",
  zones=[{"points": circle(x, 22), "color": ORANGE, "fillOpacity": 0.55, "solid": True, "t": a + 0.15 * i} for i, x in enumerate((GZ, AMRITSAR, FAISALABAD, GUJRANWALA, LUDHIANA))],
  cities=[mk(GZ, "LAHORE", None, TEAL), mk(AMRITSAR, "AMRITSAR", None, AMBER), mk(FAISALABAD, "FAISALABAD", None, TEAL)],
  caption="Then the cities burn")
a, b = b, W("p32", "black")
R("c4-fires", a, b, [([74.3, 31.6], 420), ([74.2, 31.55], 260)], highlight=[HPK], source="Toon et al. 2019; Robock et al. 2007",
  plume={"at": GZ, "bearing": 70, "lengthKm": 70, "widthKm": 40, "t0": a + 0.2, "t1": a + 3.0, "color": SMOKE},
  zones=[{"points": circle(GZ, 7), "color": ORANGE, "fillOpacity": 0.6, "solid": True}],
  cities=[mk(GZ, "LAHORE", None, TEAL, "target", 9), mk(AMRITSAR, "AMRITSAR", W("p32", "heat"), AMBER)],
  caption="In some studies, the largest fires heat their own smoke")
a, b = b, S("p33")
G("c4-climbs", a, b, [(31, 76, 1500), (30, 82, 850)], highlight=[HIN, HPK], source="Toon et al. 2019; Robock et al. 2007",
  arcs=[arc(GZ, [100, 40], a + 0.3, a + 3.4, SMOKE, 0.25, 6), arc(DELHI, [110, 25], a + 0.9, a + 3.8, SMOKE, 0.3, 6)],
  markers=[mk(GZ, "LAHORE", a + 0.2, TEAL), mk(DELHI, "DELHI", W("p32", "weather") - 0.4, AMBER), mk(BEIJING, "BEIJING", W("p32", "rain"), MUTED)],
  caption="Black soot climbs above the weather, where rain cannot wash it out")
a, b = b, W("p33", "with")
R("c4-2007", a, b, [([73.0, 28.0], 3200), ([74.0, 28.5], 2400)], "REAL DATA", highlight=[HIN, HPK], legend=LEG, source="Robock et al., ACP 2007",
  cities=[mk(x, None, a + 1.6 + 0.12 * i, ORANGE, "dot", 6) for i, x in enumerate(ALL[:12])],
  caption="A 2007 study: 100 warheads of 15 kilotons")
a, b = b, W("p33", "it")
add("c4-5tg", "number", a, b, "REAL DATA", value="~5 M t", countTo=5, prefix="~", suffix=" M t", label="of smoke, the 100-warhead case", color=SMOKE, source="Robock et al., ACP 2007")
a, b = b, S("p34")
G("c4-cooler", a, b, [(30, 40, 540), (35, -30, 620)], "REAL DATA", source="Robock et al., ACP 2007", dim=0.25,
  markers=[mk(PARIS, "PARIS", W("p33", "degree") - 0.5, WHITE), mk(LONDON, "LONDON", W("p33", "years"), WHITE),
           mk(DC, "WASHINGTON", W("p33", "decade") - 0.9, WHITE)], caption="Over 1°C cooler for years, with smoke lingering for a decade")
a, b = b, W("p34", "the") - 0.1
G("c4-ourwar", a, b, [(38, 45, 560), (32, 66, 640)], highlight=[HIN, HPK], source="Scenario",
  markers=[mk(GZ, "SOUTH ASIA", a + 0.1, ORANGE, "target")], caption="Our war: 250 warheads")
a, b = b, W("p34", "sunlight")
add("c4-bigger", "bars", a, b, "SIMULATION", title="Our war is bigger", sub="Soot, million tonnes: study assumptions", source="Robock et al. 2007; Xia et al. 2022",
    bars=[{"label": "2007 study, 100 warheads", "value": 5, "display": "5", "color": MUTED}, {"label": "Nature Food case, 250", "value": 16, "display": "16", "color": ORANGE}])
a, b = b, S("p35")
G("c4-winds", a, b, [(a, 28, 75, 900), (W("p34", "winds"), 30, 90, 560), (b, 30, 140, 520)], source="Toon et al. 2019; Xia et al. 2022",
  arcs=[arc(GZ, [150, 40], a + 0.8, a + 3.8, SMOKE, 0.18, 6), arc(GZ, [-160, 30], a + 3.4, b - 0.6, SMOKE, 0.22, 6), arc(GZ, [60, -30], a + 2.0, b - 1.0, SMOKE, 0.2, 6)],
  markers=[mk(GZ, "LAHORE", None, TEAL), mk(BEIJING, "BEIJING", W("p34", "higher") - 0.3, WHITE), mk(TOKYO, "TOKYO", W("p34", "winds"), WHITE)],
  caption="Sun-warmed soot rises higher, and winds spread it")
a, b = b, W("p35", "finds")
G("c4-ozone", a, b, [(45, 60, 620), (60, 20, 780)], source="UCAR 2021; Rutgers",
  markers=[mk(MOSCOW, "MOSCOW", a + 0.3, MUTED), mk(LONDON, "LONDON", W("p35", "five-million-tonne"), MUTED)], caption="The ozone layer would suffer too")
a, b = b, S("p36")
add("c4-ozone-n", "number", a, b, "SIMULATION", value="~25%", label="ozone loss at worst, about 12 years", sub="One model, smaller 5 million tonne war", color=BLUE,
    source="NCAR model (UCAR News, 2021)")
a, b = b, W("p36", "but")
add("c4-disputed", "stamp", a, a + 2.4, "SIMULATION", text="DISPUTED", line="How much smoke really gets that high", color=YELLOW, source="Reisner et al.; National Academies")
G("c4-depends", a + 2.4, b, [(40, 90, 800), (35, 80, 620)], highlight=[HIN, HPK], source="Reisner et al.; National Academies",
  markers=[mk(GZ, "LAHORE", a + 2.5, TEAL), mk(BEIJING, "BEIJING", W("p36", "depends"), WHITE)], caption="Everything that follows depends on it")
a, b = b, S("p37") - 0.5
C("c4-back", a, b, [(a, off(GZ, 0, 0), 30.0), (W("p36", "look"), GZ, 11.0), (b, GZ, 5.0)],
  labels=[L(off(GZ, 0, 1.0), "LAHORE", a + 0.2, TEAL)], caption="Back to Lahore: what one warhead does")

# ================================================================== chapter 05: one warhead, ring by ring
a = chapter("c5-card", b, "CHAPTER 05", "One warhead, ring by ring", "SIMULATION", 2.4)
RC = {"clock": "T+24:00", "clockLabel": "MINUTE 24 (SIM)", "clockRate": 0}
F, P20, P5, TH, P1 = (FX["fireball_km"], FX["psi20_km"], FX["psi5_km"], FX["thermal3_km"], FX["psi1_km"])
b = W("p37", "its")
C("c5-air", a, b, [(a, GZ, 6.0), (b, GZ, 2.6)], **RC, flash=a + 0.1, source="Scenario engine estimate",
  labels=[L(off(GZ, 0, 0.45), "15 KT, AIRBURST", a + 1.4, YELLOW), L(off(GZ, 0, -0.45), "CENTRAL LAHORE", a + 2.4, TEAL)])
a, b = b, S("p38")
C("c5-fireball", a, b, [(a, GZ, 2.6), (W("p37", "hangs"), GZ, 1.6), (b, off(GZ, 0.1, 0), 2.0)], **RC, source="Scenario engine estimate",
  rings=[ring(F, "FIREBALL", WHITE, a + 0.2, 320)],
  labels=[L(off(GZ, 0, -0.27), "ABOUT 360 M ACROSS", W("p37", "three"), YELLOW), L(off(GZ, 0, 0.32), "DOES NOT TOUCH GROUND", W("p37", "not"), WHITE)])
a, b = b, S("p39")
C("c5-psi20", a, b, [(a, GZ, 2.0), (W("p38", "destroyed"), GZ, 2.8), (b, off(GZ, 0.1, -0.05), 2.4)], **RC, source="Scenario engine estimate",
  rings=[ring(F, "FIREBALL", WHITE, a - 3, 320), ring(P20, "HEAVY BLAST", ORANGE, a + 0.4, 50)],
  labels=[L(off(GZ, 0, -0.55), "STRONG BUILDINGS GONE", W("p38", "buildings") - 0.3, WHITE), L(off(GZ, 0, 0.55), "A FEW STREETS", W("p38", "streets") - 0.3, YELLOW)])
a, b = b, W("p39", "anyone")
C("c5-psi5", a, b, [(a, GZ, 3.0), (W("p39", "one"), GZ, 6.4), (W("p39", "that"), GZ, 7.0), (b, off(GZ, 0.4, 0), 6.0)], **RC, source="Scenario engine estimate",
  rings=[ring(P20, "HEAVY BLAST", ORANGE, a - 3, 50), ring(P5, "HOMES COLLAPSE", RED, W("p39", "one") - 0.3, 50)],
  labels=[L(off(GZ, 0, -0.9), "MOST HOMES COLLAPSE", W("p39", "homes"), WHITE), L(off(GZ, 0, 0.9), "~9 SQUARE KM", W("p39", "nine"), YELLOW),
          L(off(GZ, 0, -2.1), "OVER 3 KM WIDE", W("p39", "circle"), WHITE)])
a, b = b, S("p40")
C("c5-caught", a, b, [(off(GZ, -0.5, 0.35), 4.0), (off(GZ, -0.3, 0.2), 3.3)], **RC, source="Scenario engine estimate", rings=[ring(P5, "HOMES COLLAPSE", RED, a - 3, 290)],
  labels=[L(off(GZ, -0.2, -0.3), "WALLS AND ROOFS FALL", W("p39", "walls"), WHITE)])
a, b = b, W("p40", "a", 2)
C("c5-burns", a, b, [(a, GZ, 5.0), (W("p40", "one"), GZ, 7.6), (b, off(GZ, -0.3, 0), 6.8)], **RC, source="Scenario engine estimate",
  rings=[ring(P5, "HOMES COLLAPSE", RED, a - 3, 50), ring(TH, "BURNS", ORANGE, W("p40", "out"), 125)],
  labels=[L(off(GZ, 0, 1.2), "THE HEAT", a + 0.3, ORANGE), L(off(GZ, 0, -1.1), "THIRD-DEGREE BURNS", W("p40", "third-degree") - 0.3, WHITE)])
a, b = b, S("p41")
C("c5-shadow", a, b, [(off(GZ, -0.6, -0.4), 3.4), (off(GZ, -1.0, -0.6), 4.6)], **RC, source="Scenario engine estimate", rings=[ring(TH, "EXPOSED SKIN", ORANGE, a - 3, 200)],
  caption="A wall or a shadow can make the difference")
a, b = b, W("p41", "a", 2)
C("c5-windows", a, b, [(a, GZ, 8.0), (W("p41", "four"), GZ, 17.0), (b, off(GZ, 1.0, 0), 19.0)], **RC, source="Scenario engine estimate",
  rings=[ring(P5, "HOMES COLLAPSE", RED, a - 3, 50), ring(TH, "BURNS", ORANGE, a - 3, 125), ring(P1, "WINDOWS BREAK", YELLOW, W("p41", "four") - 0.4, 240)],
  labels=[L(off(GZ, 0, 3.0), "THE WIDEST RING", a + 0.4, YELLOW), L(off(GZ, 0, -2.8), "WINDOWS SHATTER", W("p41", "windows"), WHITE),
          L([74.32, 31.535], "GLASS FLIES", W("p41", "glass"), WHITE)])
a, b = b, S("p42")
C("c5-far", a, b, [(off(GZ, 2.2, -1.2), 9.0), (off(GZ, 3.0, -2.0), 6.0)], **RC, source="Scenario engine estimate", rings=[ring(P1, "WINDOWS BREAK", YELLOW, a - 3, 120)],
  caption="Far from the fireball, and still hurt by glass")
a, b = b, W("p42", "on")
R("c5-nofallout", a, b, [(off(GZ, 10, 0), 190), (off(GZ, 20, -5), 260)], highlight=[HIN, HPK], legend=LEG, source="Scenario engine estimate",
  cities=[mk(GZ, "LAHORE", None, TEAL, "target", 9), mk(AMRITSAR, "AMRITSAR", a + 1.0, AMBER), mk(SHEIKHUPURA, "SHEIKHUPURA", W("p42", "little") - 0.5, TEAL),
          mk(KASUR, "KASUR", W("p42", "heavy"), TEAL), mk([74.93, 31.45], "TARN TARAN", W("p42", "ground"), AMBER)],
  caption="An airburst leaves little local fallout. Heavy fallout needs a ground burst")
a, b = b, S("p43")
R("c5-wind", a, b, [(off(GZ, 20, -10), 210), (off(GZ, 28, -14), 170)], highlight=[HIN, HPK], legend=LEG, source="Wind: our choice",
  plume={"at": GZ, "bearing": 112.5, "lengthKm": 30, "widthKm": 9, "t0": W("p42", "drifts") - 0.3, "t1": W("p42", "toward") + 1.2, "color": SMOKE},
  cities=[mk(GZ, "LAHORE", None, TEAL, "target", 9), mk(AMRITSAR, "AMRITSAR", None, AMBER)],
  caption="A light wind, chosen by us: east-southeast, toward India")
a, b = b, W("p43", "seventeen")
C("c5-oneonly", a, b, [(GZ, 13.0), (GZ, 10.0)], **RC, rings=[ring(F, "FIREBALL", WHITE, a - 3, 320), ring(P5, "HOMES COLLAPSE", RED, a - 3, 50), ring(P1, "ONE WARHEAD", YELLOW, a - 3, 320)],
  source="Scenario engine estimate")
a, b = b, W("p43", "and") - 0.1
C("c5-18", a, b, [(GZ, 14.0), (GZ, 19.0)], **RC, rings=[ring(P5, "HOMES COLLAPSE", RED, a - 3, 50), ring(P1, "ONE WARHEAD", YELLOW, a - 3, 320)], source="Scenario",
  caption="17 more warheads fall on Lahore in our scenario")
a, b = b, W("p43", "we")
R("c5-250", a, b, [([74.0, 26.0], 3500), ([74.0, 26.0], 4000)], highlight=[HIN, HPK], source="Scenario; split after Toon et al. 2019",
  cities=[mk(x, None, a + 0.1 * i, RED, "target", 7) for i, x in enumerate(ALL)],
  caption="232 on other cities: 250 warheads in all")
a, b = b, S("p44")
C("c5-notoll", a, b, [(off(GZ, 0.3, 0.3), 7.0), (GZ, 4.6)], **RC, rings=[ring(P5, "HOMES COLLAPSE", RED, a - 3, 50), ring(TH, "BURNS", ORANGE, a - 3, 125)],
  caption="We give no death toll of our own")
a, b = b, W("p44", "it")
C("c5-engine", a, b, [(off(GZ, -1.0, 0.8), 7.0), (off(GZ, -1.0, 0.8), 9.0)], **RC, rings=[ring(P5, "BLAST", RED, a + 0.3, 50), ring(TH, "HEAT", ORANGE, a + 1.4, 125)],
  caption="Our engine draws blast and heat")
a, b = b, S("p45") - 0.5
R("c5-fires", a, b, [(a, [74.2, 31.55], 420), (W("p44", "smoke"), [74.0, 31.4], 700), (b, [73.6, 31.0], 1100)], highlight=[HIN, HPK],
  source="Smoke: published studies, not our engine",
  zones=[{"points": circle(GZ, 12), "color": ORANGE, "fillOpacity": 0.45, "solid": True, "t": W("p44", "fires")}],
  plume={"at": GZ, "bearing": 112.5, "lengthKm": 220, "widthKm": 90, "t0": W("p44", "smoke"), "t1": b, "color": SMOKE},
  cities=[mk(GZ, "LAHORE", None, TEAL, "target", 9), mk(AMRITSAR, "AMRITSAR", W("p44", "model"), AMBER), mk(FAISALABAD, "FAISALABAD", W("p44", "published"), TEAL)],
  caption="Fires are not modelled: the smoke comes from published studies")

# ================================================================== chapter 06: the years after
a = chapter("c6-card", b, "CHAPTER 06", "The years after", "SIMULATION", round(W("p45", "a") - b, 3))
b = a
a, b = b, S("p46")
R("c6-veil", a, b, [([60, 35], 14000), ([20, 45], 19000)],
  zones=[{"points": circle(GZ, km), "color": SMOKE, "fillOpacity": 0.17, "solid": True, "strokeWidth": 1, "t": a + 0.2 + 1.0 * i} for i, km in enumerate((1800, 4200, 7000, 10000, 13500))],
  cities=[mk(GZ, "SOUTH ASIA", None, RED, "target", 8)], caption="So does Iowa feel it? A grey veil spreads", source="Xia et al. 2022 (model)")
a, b = b, W("p46", "sunlight")
add("c6-16tg", "number", a, b, "SIMULATION", value="16 M t", countTo=16, suffix=" M t", label="of soot: low end of a 2019 range", color=SMOKE,
    sub="16 to 36 million tonnes", source="Toon et al., Science Advances 2019")
a, b = b, W("p46", "the", 2)
G("c6-sun", a, b, [(25, 20, 560), (30, -10, 660)], source="Toon et al. 2019 (model)", dim=0.45,
  markers=[mk(PARIS, "PARIS", W("p46", "falls") - 0.3, WHITE)], caption="Sunlight falls by about a fifth")
a, b = b, W("p46", "recovery")
add("c6-cool", "bars", a, b, "SIMULATION", title="What the model finds", sub="16 million tonnes, low end", source="Toon et al., Science Advances 2019",
    bars=[{"label": "World temperature", "value": 2, "display": "2°C COOLER", "color": BLUE}, {"label": "Rain", "value": 1.5, "display": "ABOUT 15% LESS", "color": TEAL}])
a, b = b, S("p47")
G("c6-decade", a, b, [(20, -30, 640), (25, -45, 520)], source="Toon et al., Science Advances 2019", dim=0.35,
  markers=[mk(LONDON, "LONDON", a + 0.2, WHITE)], caption="Recovery takes more than 10 years")

ROUTES = [([-90, 29], [-9, 38]), ([-123, 46], [139, 35]), ([30, 46], [31, 31]), ([-58, -34], [3, 36]), ([138, -34], [106, -6]), ([100, 13], [3, 6])]


def routes(t0, color, width, dashed):
    return [line(p, q, t0 + 0.25 * i, t0 + 0.25 * i + 1.4, color, width, dashed) for i, (p, q) in enumerate(ROUTES)]


def ports(t0):
    return [mk(q, None, t0 + 0.15 * i + 0.8, color=WHITE, kind="dot", size=6) for i, (_, q) in enumerate(ROUTES)]


a, b = b, W("p47", "but")
R("c6-stored", a, b, [([-95, 40], 6000), ([-97, 41], 4200)], highlight=[hi(US, BLUE)], source="FAO; Xia et al. 2022",
  cities=[mk(IOWA, "IOWA", W("p47", "stored"), WHITE, "target", 10), mk(CHICAGO, "CHICAGO", W("p47", "carries"), MUTED)],
  caption="Year 1: stored grain carries part of the loss")
a, b = b, W("p47", "and")
R("c6-trade", a, b, [([10, 20], 19000), ([20, 20], 17000)], source=XIA,
  lines=routes(a + 0.1, YELLOW, 4, False), cities=ports(a + 0.1), caption="The study assumes exporters stop selling")
a, b = b, S("p48")
R("c6-dark", a, b, [([20, 20], 17000), ([30, 25], 14500)], source=XIA,
  lines=[line(p, q, -2, -1, "#4A5563", 2, True) for p, q in ROUTES], caption="The trade routes go dark")
a, b = b, W("p48", "nature")
add("c6-year2", "stamp", a, b, "SIMULATION", text="YEAR TWO", line="The end of the second year", color=YELLOW, source=XIA,
    short=dict(type="region", **keys((0, [-93.6, 41.5], 3200), (1.49, [-93.6, 42.0], 2700)), highlight=[hi(US, BLUE)],
               cities=[mk(IOWA, "IOWA", None, WHITE, "target", 10)], caption="By the end of year 2, in the model"))
a, b = b, W("p48", "that")
add("c6-926", "number", a, b, "SIMULATION", value="~926 M", countTo=926, prefix="~", suffix=" M", label="people without food, end of year 2",
    sub="Nature Food, 16 million tonne case", color=ORANGE, source=XIA)
a, b = b, S("p49")
G("c6-risk", a, b, [(15, 40, 560), (8, 20, 660)], source=XIA, dim=0.3, caption="A modelled risk of starvation, not a count")
USL = [{"text": "FEWER CALORIES (MODEL)", "color": LOSS}]
a, b = b, W("p49", "if")
R("c6-red", a, b, [([-97, 40], 6800), ([-96, 39], 5200)], highlight=[hi(US, LOSS)], legend=USL, source=XIA,
  countryLabels=[{"iso": US, "text": "UNITED STATES", "color": WHITE}],
  caption="Year 2 in the model")
a, b = b, W("p49", "the", 3) if False else W("p49", "food")
R("c6-feed", a, b, [([-93, 42], 3000), ([-94, 41], 3600)], highlight=[hi(US, LOSS)], legend=USL, source=XIA,
  cities=[mk(IOWA, "IOWA", None, WHITE, "target", 9)], caption="If farm animals are still fed as before")
a, b = b, W("p49", "if", 2)
add("c6-46", "number", a, b, "SIMULATION", value="-46%", label="US food calories per person", sub="Year 2, no trade, animals fed as before", color=LOSS,
    source="Xia et al., Nature Food 2022 (the study estimates)")
a, b = b, S("p50")
add("c6-half", "bars", a, b, "SIMULATION", title="US calories per person, year 2", sub="It depends on the animal feed", source="Xia et al., Nature Food 2022 (the study estimates)",
    bars=[{"label": "Animals fed as before", "value": 54, "display": "46% FEWER", "color": LOSS}, {"label": "Half the feed to people", "value": 100, "display": "ABOUT LEVEL", "color": BLUE}],
    short=dict(type="number", value="ABOUT LEVEL", label="Half the feed to people. Fed as before: 46% fewer", sub=None, color=BLUE))
a, b = b, W("p50", "a")
R("c6-choose", a, b, [([-93.6, 42], 1500), ([-93.6, 42], 2200)], highlight=[hi(US, BLUE)], legend=[{"text": "UNITED STATES", "color": BLUE}], source=XIA,
  cities=[mk(IOWA, "IOWA", None, WHITE, "target", 10), mk(CHICAGO, "CHICAGO", W("p50", "depends"), MUTED)], caption="For Iowa, it depends on what people choose",
  short=dict(cities=[mk(IOWA, "IOWA", None, WHITE, "target", 10)]))
a, b = b, S("p51")
R("c6-britain", a, b, [(a, [0, 52], 3600), (W("p50", "britain"), [-2.5, 53.8], 2100), (b, [-2.5, 53.8], 1850)], highlight=[hi(GB, LOSS)], legend=USL, source="Xia et al. 2022 (the study estimates)",
  cities=[mk(LONDON, "LONDON", a + 0.3, WHITE), mk(MANCHESTER, "MANCHESTER", W("p50", "britain"), WHITE), mk(EDINBURGH, "EDINBURGH", W("p50", "twelve"), WHITE)],
  caption="Britain, year 2: 12 to 30% fewer calories per person")
a, b = b, W("p51", "even")
G("c6-harvests", a, b, [(35, -60, 700), (38, -30, 800)], source=XIA, dim=0.15, caption="How many harvests? Several come in short",
  markers=[mk(IOWA, "IOWA", a + 0.1, WHITE), mk(LONDON, "LONDON", W("p51", "several"), WHITE)])
a, b = b, W("p51", "cuts") - 0.1
G("c6-small", a, b, [(20, 60, 560), (25, 30, 620)], source=XIA, dim=0.2,
  markers=[mk(GZ, "SOUTH ASIA", a + 0.1, YELLOW, "target", 8)], caption="Even a smaller war: 5 million tonnes of soot")
a, b = b, W("p51", "that")
add("c6-seven", "number", a, b, "SIMULATION", value="~7%", label="fewer world crop calories, five years", sub="Even a 5 million tonne war", color=ORANGE, source=XIA)
a, b = b, S("p52")
G("c6-since1961", a, b, [(20, -20, 520), (25, -45, 640)], source=XIA, dim=0.2, caption="Worse than any bad year on record since 1961",
  markers=[mk(PARIS, "PARIS", a + 0.1, WHITE), mk(DC, "WASHINGTON", W("p51", "record") - 0.3, WHITE)])
a, b = b, W("p52", "about")
R("c6-500", a, b, [([74, 28], 3600), ([74, 29.5], 2700)], highlight=[HIN, HPK], legend=LEG, source="Arms Control Association; Xia et al. 2022",
  cities=[mk(DELHI, "DELHI", W("p52", "five"), AMBER), mk(ISLAMABAD, "ISLAMABAD", W("p52", "more"), TEAL), mk(KARACHI, "KARACHI", W("p52", "no"), TEAL)],
  caption="500 large warheads, more than both hold, and no food trade")
a, b = b, S("p53")
add("c6-ladder", "bars", a, b, "SIMULATION", title="Without food, end of year 2", sub="Nature Food cases, no food trade", source=XIA,
    bars=[{"label": "5 million t (100 warheads)", "value": 255, "display": "255 M", "color": MUTED},
          {"label": "16 million t (our war)", "value": 926, "display": "926 M", "color": ORANGE},
          {"label": "47 million t (500, far larger)", "value": 2510, "display": "ABOUT 2.5 BN", "color": RED}])
a, b = b, W("p53", "scientists")
add("c6-doubt", "stamp", a, b, "SIMULATION", text="NOW THE DOUBT", line="The science is not settled", color=YELLOW)
a, b = b, W("p53", "with")
R("c6-lanl", a, b, [([-101, 38], 4200), ([-105, 36.5], 2400)], "REAL DATA", highlight=[hi(US, BLUE)], source="Reisner et al. 2018 (OSTI)",
  cities=[mk(LOSALAMOS, "LOS ALAMOS", None, WHITE, "target", 10), mk(ALBUQUERQUE, "ALBUQUERQUE", W("p53", "most"), MUTED)],
  caption="100 warheads modelled: most smoke stayed low")
a, b = b, W("p53", "others")
G("c6-nowinter", a, b, [(30, 76, 1500), (28, 74, 1900)], "REAL DATA", highlight=[HIN, HPK], source="Reisner et al. 2018",
  markers=[mk(ISLAMABAD, "ISLAMABAD", None, TEAL), mk(DELHI, "DELHI", a + 0.2, AMBER)], caption="Their finding: no nuclear winter effect")
a, b = b, W("p53", "in", 1)
R("c6-others", a, b, [([74, 31.3], 500), ([74, 31.5], 800)], "REAL DATA", highlight=[HPK], source="Tarshish and Romps 2022; Wagman et al. 2020",
  plume={"at": GZ, "bearing": 60, "lengthKm": 140, "widthKm": 80, "t0": a + 0.2, "t1": b, "color": SMOKE},
  cities=[mk(GZ, "LAHORE", None, TEAL, "target", 9), mk(AMRITSAR, "AMRITSAR", W("p53", "heat"), AMBER), mk(GUJRANWALA, "GUJRANWALA", W("p53", "heavier"), TEAL)],
  caption="Others find heat or heavier fuel can lift it")
a, b = b, S("p54")
R("c6-nas", a, b, [(DC, 2400), ([-77.5, 38.8], 1200)], "REAL DATA", highlight=[hi(US, BLUE)], source="National Academies, June 2025",
  cities=[mk(DC, "WASHINGTON", None, WHITE, "target", 9), mk(NEWYORK, "NEW YORK", W("p53", "uncertainty") - 0.6, MUTED)],
  caption="National Academies, 2025: major uncertainty remains")
a, b = b, S("p55")
G("c6-iflow", a, b, [(20, 40, 540), (28, 70, 760)], sun={"lat": 18, "lon": 40},
  markers=[mk(MOSCOW, "MOSCOW", a + 0.2, MUTED), mk(GZ, "LAHORE", W("p54", "milder") - 0.3, TEAL), mk(BEIJING, "BEIJING", W("p54", "may"), MUTED)],
  caption="If the smoke stays low: far milder, or may not come")
a, b = b, W("p55", "in")
G("c6-real", a, b, [(42, -88, 900), (40, -100, 1400)], "REAL DATA", highlight=[hi(US, BLUE)], source="FAO, Dec 2026", sun={"lat": 18, "lon": -95},
  markers=[mk(IOWA, "IOWA", a + 0.3, WHITE, "target", 9), mk(CHICAGO, "CHICAGO", W("p55", "stores") - 0.6, MUTED)], caption="The 2026 harvest is real, and so are the stores")
a, b = b, S("p56")
G("c6-fields", a, b, [(31, 74, 1100), (31, 72, 1900)], highlight=[HIN, HPK], sun={"lat": 18, "lon": 70},
  markers=[mk(GZ, "LAHORE", a + 0.3, TEAL), mk(DELHI, "DELHI", W("p55", "fields") - 0.3, AMBER)], caption="In our world, the war has not happened")
add("end", "endslate", b, END, "", drift=True, title="Kashmir in 72 hours", line="How a crisis could lead India and Pakistan here.")

# shots that share a spoken minute carry the clock on instead of restarting it
_first = {}
for s in shots:
    if s.get("clockRate") == 1:
        base = s["clock"][:4]
        dt = int(round(s["start"] - _first.setdefault(base, s["start"])))
        s["clock"] = f"{base}:{dt:02d}"

# ------------------------------------------------------------------ audio, banner, episode
booms = sorted([round(s["start"] + s["flashT"], 2) for s in shots if s.get("flashT") is not None]
               + [round(s["start"] + s["burst"]["t"], 2) for s in shots if s.get("burst")])
b0 = round(min(FLASH - 0.3, W("p01", "simulation") - 0.3), 2)
episode = {"slug": EP.name, "fps": 60, "width": 1920, "height": 1080, "durationSeconds": END,
           "narration": f"episodes/{EP.name}/narration.wav",
           "banner": {"start": b0, "end": round(b0 + 3.5, 2), "line": "BUILT FROM PUBLISHED MODELS"},
           "musicPlan": [
               {"src": "bed_tense.mp3", "from": 0, "to": S("p04") + 1, "loop": [3, 92], "gain_db": -15},
               {"src": "bed.mp3", "from": S("p04") - 1, "to": S("p17") + 1, "loop": [2, 174], "gain_db": -17},
               {"src": "bed_tense.mp3", "from": S("p17") - 1, "to": END, "loop": [3, 92], "gain_db": -15},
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
    flag += "  <-- LONG" if dur > (8 if s["start"] < 90 else 17) and s["type"] != "endslate" else ""
    print(f"{s['id']:18} {s['type']:9} {s['start']:7.1f} {s['end']:7.1f} {dur:5.1f}{flag}")
    prev = s["end"]
print(len(shots), "shots,", END, "s")
