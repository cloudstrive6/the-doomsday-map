"""Director pass for episode 047: one 800 kt air burst over central Moscow, street by street.
Cold open: the flash on the Kremlin under the banner, then the run-up. Then the A-135 shield (real data), the history of
close calls, the trigger, the minutes, the rings and the day after. It ends on the simulation, not on history.

Colours: places white, Russia and its interceptors amber, the US blue, metro cyan, ring roads pale grey, red only for
the strike and the collapse ring. Ring roads and metro lines are OpenStreetMap geometry (geo.json). No position of any
water or power site is drawn (none is sourced). The wind is a short arrow: no plume, so no length can be read.

Run from the studio root:  python -m studio shotlist 047
"""
import json
import math
import re
from pathlib import Path

EP = Path(__file__).parent
timing = json.load(open(EP / "narration" / "timing.json", encoding="utf-8"))
sc = json.load(open(EP / "scenario.computed.json", encoding="utf-8"))
WORDS = json.load(open(EP / "narration" / "words.json", encoding="utf-8"))
GEO = json.load(open(EP / "geo.json", encoding="utf-8"))
U = {u["id"]: u for u in timing["units"]}
RED, AMBER, ORANGE, WHITE, YELLOW, BLUE, MUTED, TEAL, CYAN, ROAD = (
    "#FF3B3B", "#F2B01E", "#FF7A1A", "#FFFFFF", "#FFD23F", "#6EA8FF", "#AAB6C4", "#3DD6C6", "#4FC3F7", "#D7DEE8")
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
GZ = [ST["target_lon"], ST["target_lat"]]                      # the Kremlin
SUB = [ST["launch_lon"], ST["launch_lat"]]
RADAR = [37.770, 56.173]                                        # Don-2N (research A9)
SITES = [("SOFRINO", [37.79, 56.18]), ("KOROLEV", [37.89, 55.88]), ("LYTKARINO", [37.77, 55.58]),
         ("VNUKOVO", [37.39, 55.63]), ("SKHODNYA", [37.31, 55.90])]        # research A8
AIRPORTS = [("SHEREMETYEVO", [37.415, 55.973]), ("VNUKOVO AIRPORT", [37.261, 55.596]),
            ("DOMODEDOVO", [37.906, 55.409]), ("ZHUKOVSKY", [38.150, 55.553])]
WHITEHOUSE = [37.5732, 55.7550]
NDMC = [37.5865, 55.7260]
KOMSOMOL = [37.6550, 55.7757]
SKLIF = [37.6355, 55.7735]
BOTKIN = [37.5555, 55.7815]
THIRD_W = [37.534, 55.7433]                                     # west side of the Third Ring Road (geo.json)
ANDOYA = [16.13, 69.3]
MOSCOW = [37.62, 55.75]
RUSSIA, USA, NORWAY = "643", "840", "578"
HL_RU = {"iso": RUSSIA, "color": AMBER, "fill": "rgba(242,176,30,0.08)"}
HL_US = {"iso": USA, "color": BLUE, "fill": "rgba(110,168,255,0.10)"}


def band(pts, color):
    """a traced line: a polygon that goes out and back along the same points (stroke only, no area)"""
    p = [list(q) for q in pts]
    return {"points": p + p[::-1][1:-1], "color": color}


def roads(*names, color=ROAD):
    return [band(c, color) for n in names for c in GEO["rings"][n]]


def metro(color=CYAN, only=None, skip=()):
    return [band(c, color) for m in GEO["metro"] if (only is None or m["ref"] in only) and m["ref"] not in skip for c in m["lines"]]


ALLROADS = ("garden", "third", "mkad")


def halo(at, km=1.3, color=AMBER):
    """a small disc round a site so it reads at phone size (a marker, not a footprint)"""
    return {"color": color, "points": [off(at, km * math.cos(i * math.pi / 12), km * math.sin(i * math.pi / 12)) for i in range(24)]}


def HALOS():
    return [halo(p) for _, p in SITES]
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
        if key in ("labels", "cities", "sites", "markers", "flashes"):
            res = []
            for it in items:
                it = dict(it)
                if "t" in it:
                    if it["t"] > b - 1.3:
                        print(f"LATE {key} {it.get('text') or it.get('label')} {it['t']:.1f} in {a:.1f}-{b:.1f}")
                        it["t"] = b - 1.5
                    it["t"] = round(max(0.0, it["t"] - a), 2)
                    if it["t"] <= 0.02:
                        del it["t"]
                if "until" in it:
                    it["until"] = round(it["until"] - a, 2)
                res.append(it)
            out[key] = res
        elif key == "arcs":
            out[key] = [dict(it, t0=round(it["t0"] - a, 2), t1=round(it["t1"] - a, 2)) for it in items]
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


OSM = "Map: OpenStreetMap contributors"


def cover(ks):
    """the engine paints a city base around `view` sized by width only, so a north or south pan runs off it (blank band):
    make `view` the box round every camera key, its width counting the height at 16:9"""
    kx = 111.32 * math.cos(math.radians(GZ[1]))
    xs = [(k["center"][0] * kx - k["widthKm"] / 2, k["center"][0] * kx + k["widthKm"] / 2) for k in ks]
    ys = [(k["center"][1] * 111.2 - k["widthKm"] * 9 / 32, k["center"][1] * 111.2 + k["widthKm"] * 9 / 32) for k in ks]
    x0, x1 = min(v[0] for v in xs), max(v[1] for v in xs)
    y0, y1 = min(v[0] for v in ys), max(v[1] for v in ys)
    return {"center": [round((x0 + x1) / 2 / kx, 5), round((y0 + y1) / 2 / 111.2, 5)],
            "widthKm": round(max(x1 - x0, (y1 - y0) * 16 / 9), 1)}


def C(sid, a, b, cam, tag="SIMULATION", rings=(), flash=None, city="moscow", **kw):
    ks = keys_for(a, b, cam)
    rs = [dict(r, t=round(max(-30.0, r["t"] - a), 2)) for r in rings]
    add(id=sid, type="city", start=round(a, 3), end=round(b, 3), tag=tag, city=city, gz=GZ,
        view=cover(ks), camera=ks, rings=rs, **localise(kw, a, b))
    if flash is not None:
        shots[-1]["flashT"] = round(flash - a, 2) if flash >= 0 else flash


def split_at(t, new_id):
    """cut the last shot in two at absolute time t: same items, camera re-based, so the cut lands on a new framing"""
    old = shots.pop()
    a, b, d = old["start"], old["end"], round(t - old["start"], 3)
    first, second = dict(old, end=round(t, 3)), dict(old, id=new_id, start=round(t, 3))
    for key in ("labels", "sites", "rings"):
        if key not in old:
            continue
        first[key] = [i for i in old[key] if i.get("t", 0) < d]
        res = []
        for i in old[key]:
            i = dict(i)
            if "t" in i:
                i["t"] = round(i["t"] - d, 2)
                if i["t"] <= 0 and key != "rings":
                    del i["t"]
            res.append(i)
        second[key] = res
    ks = old["camera"]
    before = [k for k in ks if k["t"] < d - 0.3]
    after = [dict(k, t=round(k["t"] - d, 2)) for k in ks if k["t"] > d + 0.3]
    here = min(ks, key=lambda k: abs(k["t"] - d))
    first["camera"] = before + [dict(here, t=d)]
    w = here["widthKm"]
    second["camera"] = [{"t": 0, "center": here["center"], "widthKm": round(w * 0.72, 1)}] + (
        after or [{"t": round(b - t, 2), "center": here["center"], "widthKm": round(w * 1.05, 1)}])
    if old["type"] == "city":
        first["view"], second["view"] = cover(first["camera"]), cover(second["camera"])
    else:
        second["view"] = {"center": here["center"], "widthKm": second["camera"][0]["widthKm"]}
    if "flashT" in second:
        second["flashT"] = -30
    shots.extend([first, second])


def WIDE(*a, **kw):
    """the 130 km street map: interceptor sites, radar, airports"""
    C(*a, city="moscow-wide", **kw)


def G(sid, a, b, keys, tag="SIMULATION", **kw):
    """keys: [(abs t, lat, lon, scale)]"""
    add(id=sid, type="globe", start=round(a, 3), end=round(b, 3), tag=tag, sun=SUN,
        camera=[{"t": round(t - a, 2), "lat": la, "lon": lo, "scale": s} for t, la, lo, s in keys], **localise(kw, a, b))


def lerp_key(keys, t):
    for (t0, *v0), (t1, *v1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            k = (t - t0) / (t1 - t0)
            return (t, *[x + (y - x) * k for x, y in zip(v0, v1)])
    return (t, *keys[-1][1:])


def GC(sid, a, b, keys, captions, tag="SIMULATION", **kw):
    """a globe move whose phrases are captions, never dots on the map: one caption per piece [(abs time, text)],
    the camera carried straight across the invisible cuts (arcs keep their absolute times)"""
    times = [a] + [t for t, _ in captions[1:]] + [b]
    for i, (_, text) in enumerate(captions):
        x, y = times[i], times[i + 1]
        inner = [k for k in keys if x + 0.3 < k[0] < y - 0.3]
        ks = [lerp_key(keys, x)] + inner + [lerp_key(keys, y)]
        mks = [dict(m) for m in kw.get("markers", []) if m.get("t", a) < y - 1.3]
        rest = {k: v for k, v in kw.items() if k != "markers"}
        G(sid if i == 0 else f"{sid}-{i + 1}", x, y, ks, tag, markers=mks, **({"caption": text} if text else {}), **rest)


def CARD(sid, kind, a, b, tag, **kw):
    add(id=sid, type=kind, start=round(a, 3), end=round(b, 3), tag=tag, **kw)


def chapter(sid, a, kicker, title, tag, d=2.9):
    CARD(sid, "chapter", a, a + d, tag, kicker=kicker, title=title)
    return round(a + d, 3)


def CK(clock, label="MOSCOW · SIMULATED", rate=1):
    return {"clock": clock, "clockLabel": label, "clockRate": rate}


RING = {"fb": (0.88, "FIREBALL", WHITE, 300), "p20": (1.3, "CONCRETE WRECKED", ORANGE, 62),
        "p5": (6.3, "BUILDINGS FALL", RED, 50), "th": (9.8, "SEVERE BURNS", YELLOW, 255), "p1": (17, "GLASS BREAKS", TEAL, 112)}


def ring(key, t, angle=None, label=None):
    km, lab, col, ang = RING[key]
    return {"km": km, "label": label or lab, "color": col, "t": t, "angle": ang if angle is None else angle}


def site_dots(a=None, step=0.0, names=True, color=AMBER):
    sites = [dot(p, None if a is None else a + i * step, color) for i, (_, p) in enumerate(SITES)]
    labs = [L(p, n, None if a is None else a + i * step, color) for i, (n, p) in enumerate(SITES)] if names else []
    return sites, labs


A135_LEGEND = [{"text": "A-135 interceptor site", "color": AMBER}, {"text": "Don-2N radar", "color": WHITE}]
FAS = "Bulletin of the Atomic Scientists; Podvig 2017"
MAPSRC = "Site positions approximate; map: OpenStreetMap"
END = round(max(w["end"] for w in WORDS) + 10, 2)
WC = [37.6, 55.885]                       # centre of the wide view that holds all five sites

# ================================================================== cold open: payoff first
FL = round(W("p01", "flash") - 0.05, 3)
C("o-lead", 0.0, FL, [(off(GZ, -0.5, 0.3), 24.0), (GZ, 9.0)], clock="09:01", clockLabel="MOSCOW · SIMULATED", clockRate=1,
  outlines=roads("garden", "third"), sites=[dot(GZ, 0.9, RED)],
  labels=[L(off(GZ, -2.8, 1.8), "MOSCOW, 9:01 A.M.", None, WHITE), L(off(GZ, 0.4, -0.6), "THE KREMLIN", 0.9, WHITE),
          L(off(GZ, -0.6, -2.6), "GARDEN RING", 2.3, ROAD)])
b = S("p02")
C("o-flash", FL, b, [(FL, GZ, 9.0), (FL + 1.5, GZ, 14.0), (FL + 3.6, GZ, 30.0), (b, off(GZ, 0, 0), 50.0)], flash=FL + 0.07, **CK("T+00:00"),
  rings=[ring("fb", FL + 0.25), ring("p5", FL + 1.4), ring("p1", FL + 3.0)], outlines=roads(*ALLROADS),
  labels=[L(off(GZ, -12, -7), "IT HAS NOT HAPPENED", W("p01", "not") - 0.3, WHITE)])
a, b = b, W("p02", "fires")
G("o-earlier", a, b, [(a, 30, 55, 620), (b, 22, 62, 820)], clock="T-16:00", clockLabel="BEFORE THE FLASH", clockRate=1,
  highlight=[HL_RU], markers=[mk(MOSCOW, "MOSCOW", a + 0.2, WHITE, "target"), mk(SUB, "LAUNCH POINT (ARBITRARY)", W("p02", "submarine"), RED, "sub")])
a, b = b, W("p02", "nobody") - 0.1
G("o-fires", a, b, [(a, 22, 62, 820), (b, 32, 56, 640)], clock="T-16:00", clockLabel="BEFORE THE FLASH", clockRate=1,
  highlight=[HL_RU], markers=[mk(MOSCOW, "MOSCOW", None, WHITE, "target"), mk(SUB, "ONE MISSILE", None, RED, "sub")],
  arcs=[{"from": SUB, "to": GZ, "t0": a + 0.1, "t1": a + 16.0, "color": RED, "loft": 0.18}], caption="One missile, one warhead")
a, b = b, S("p03")
GC("o-nobody", a, b, [(a, 40, 46, 900), (b, 44, 44, 1150)], [(a, "Nobody is named"), (W("p02", "war"), "No war declared")],
   clock="T-15:53", clockLabel="BEFORE THE FLASH", clockRate=1, highlight=[HL_RU],
   markers=[mk(MOSCOW, "MOSCOW", None, WHITE, "target"), mk(SUB, "LAUNCH POINT (ARBITRARY)", None, MUTED, "sub")],
   arcs=[{"from": SUB, "to": GZ, "t0": a - 2.9, "t1": a + 13.0, "color": RED, "loft": 0.18}])
a, b = b, W("p03", "how") - 0.1
sd, _ = site_dots(a=W("p03", "ring"), step=0.45, names=False)
WIDE("o-ring", a, b, [(a, WC, 120.0), (b, WC, 150.0)], **CK("T-15:40"), outlines=roads("mkad") + HALOS(), sites=sd + [dot(GZ, None, WHITE)],
     labels=[L(off(GZ, 0, -2), "MOSCOW", None, WHITE), L([37.89, 55.88], "A RING OF INTERCEPTORS", W("p03", "guards"), AMBER),
             L(off(GZ, -27, -19), "ONE GETS THROUGH", W("p03", "one"), RED)])
a, b = b, S("p04")
GC("o-how", a, b, [(a, 50, 40, 1500), (W("p03", "street"), 54, 38, 2600), (b, 55, 37.6, 3800)],
   [(a, "How far does it reach?"), (W("p03", "street"), "Street by street"), (W("p03", "left") - 0.3, "What is left standing?")],
   clock="T-15:34", clockLabel="BEFORE THE FLASH", clockRate=1, highlight=[HL_RU], markers=[mk(MOSCOW, "MOSCOW", None, WHITE, "target")],
   arcs=[{"from": SUB, "to": GZ, "t0": a - 9.0, "t1": b + 1.0, "color": RED, "loft": 0.18}])
a, b = b, W("p04", "metro") - 0.2
C("o-pavement", a, b, [(off(GZ, -0.4, 0.2), 3.6), (off(GZ, 0.5, 0.4), 2.4)], **CK("T-15:28"), outlines=roads("garden"),
  labels=[L(off(GZ, -0.55, 0.35), "AN ORDINARY MORNING", W("p04", "ordinary"), WHITE), L(GZ, "KREMLIN", None, WHITE)])
a, b = b, W("p04", "the", 4) - 0.1
C("o-metro", a, b, [(off(GZ, 0, 0), 9.0), (off(GZ, 0.4, 0.2), 14.0)], **CK("T-15:25"), outlines=metro(),
  source="Metro lines: OpenStreetMap", labels=[L(off(GZ, -2.5, 1.5), "THE METRO IS CROWDED", W("p04", "crowded") - 0.3, CYAN),
                                               L(off(GZ, 1.5, -1.8), "OFFICES FILLING", W("p04", "filling") - 0.4, WHITE)])
a, b = b, S("p05") - 0.0
GC("o-climb", a, b, [(a, 35, 55, 700), (b, 44, 46, 950)], [(a, "The warhead is still climbing"), (W("p04", "space") - 0.6, "Toward space")],
   clock="T-15:20", clockLabel="BEFORE THE FLASH", clockRate=1, highlight=[HL_RU], markers=[mk(MOSCOW, "MOSCOW", None, WHITE, "target")],
   arcs=[{"from": SUB, "to": GZ, "t0": a - 1.0, "t1": a + 15.0, "color": RED, "loft": 0.18}])

# ================================================================== chapter 01: the shield
a = chapter("c1-card", S("p05"), "CHAPTER 01", "The shield over Moscow", "REAL DATA", 2.7)
b = W("p05", "it")
WIDE("c1-ne", a, b, [(GZ, 66.0), (off(RADAR, -5, -9), 68.0)], "REAL DATA", source=MAPSRC,
     sites=[dot(RADAR, W("p05", "sofrino"), WHITE)], outlines=roads("mkad"),
     labels=[L(GZ, "MOSCOW", None, WHITE), L(RADAR, "NEAR SOFRINO", W("p05", "pyramid"), WHITE)],
     caption="About 48 km north-east of central Moscow", roadTone=1.5)
a, b = b, S("p06")
WIDE("c1-radar", a, b, [(a, off(RADAR, -6, -18), 120.0), (W("p05", "every"), off(RADAR, -3, -17), 100.0), (b, off(RADAR, -3, -17), 110.0)], "REAL DATA",
     outlines=[halo(RADAR, 1.0, WHITE)] + roads("mkad"),
     source="Podvig 2017; Wikipedia; OpenStreetMap", sites=[dot(RADAR, None, WHITE)],
     labels=[L(off(RADAR, -0.5, 1.3), "A RADAR PYRAMID", W("p05", "radar"), WHITE), L(off(RADAR, -14, -5), "FACES EVERY WAY", W("p05", "faces"), WHITE),
             L(off(RADAR, 1, -12), "WATCHING FOR WARHEADS", W("p05", "warheads") - 0.6, AMBER)])
a, b = b, W("p06", "it")
WIDE("c1-watch", a, b, [(off(RADAR, -6, -10), 66.0), (off(GZ, 2, 8), 78.0)], "SIMULATION", sites=[dot(RADAR, None, WHITE), dot(GZ, W("p06", "flash"), RED)],
     outlines=roads("mkad"), labels=[L(RADAR, "DON-2N RADAR", None, WHITE), L(GZ, "KREMLIN: THE FLASH", W("p06", "flash"), RED)])
a, b = b, S("p07")
sd, sl = site_dots(a=a + 0.4, step=0.25, names=False)
WIDE("c1-onecity", a, b, [(off(GZ, 0, 6), 100.0), (WC, 135.0)], "REAL DATA", source=MAPSRC, outlines=roads("mkad") + HALOS(), sites=sd + [dot(RADAR, None, WHITE)],
     labels=[L(GZ, "BUILT TO PROTECT ONE CITY", W("p06", "protect"), WHITE)], legend=A135_LEGEND)
# s1 hook: five sites light up in a ring
a, b = b, W("p07", "so") - 0.1
sd, sl = site_dots(a=a, step=0.3)
WIDE("s1-hook", a, b, [(a, off(WC, 0, 1), 165.0), (b, off(GZ, 0, 10), 148.0)], "REAL DATA", source=MAPSRC, outlines=roads("mkad") + HALOS(), sites=sd,
     labels=sl + [L(off(GZ, 0, 0), "NUCLEAR-ARMED SHIELD", W("p07", "armed"), AMBER)])
S1A = a
a, b = b, S("p08")
sd, sl = site_dots()
WIDE("s1-loop", a, b, [(WC, 172.0), (off(WC, 0, -1), 148.0)], "REAL DATA", source=MAPSRC, outlines=roads("mkad") + HALOS(), sites=sd,
     labels=[L(off(GZ, -3, 3), "HOW MANY MISSILES?", a + 0.3, YELLOW)])
a, b = b, W("p08", "it") - 0.1
sd, _ = site_dots()
WIDE("c1-a135", a, b, [(WC, 162.0), (WC, 132.0)], "REAL DATA", source=FAS, roadTone=1.8, outlines=roads("mkad") + HALOS(), sites=sd + [dot(RADAR, None, WHITE)],
     labels=[L(off(GZ, 0, 0), "A-135: MOSCOW'S SHIELD", W("p08", "a-135"), AMBER)], legend=A135_LEGEND)
a, b = b, W("p08", "at") - 0.1
CARD("c1-68", "number", a, b, "REAL DATA", value="68", countTo=68, label="nuclear interceptors", sub="at five sites around Moscow", color=AMBER, source=FAS)
a, b = b, W("p08", "and") - 0.1
sd, _ = site_dots(a=a + 0.1, step=0.25, names=False)
WIDE("c1-five", a, b, [(WC, 148.0), (WC, 166.0)], "REAL DATA", source=MAPSRC, outlines=roads("mkad") + HALOS(), sites=sd,
     labels=[L(off(GZ, 0, 0), "AT FIVE SITES", a + 0.2, AMBER)])
a, b = b, W("p08", "using") - 0.1
sd, sl = site_dots()
WIDE("c1-10kt", a, b, [([37.44, 55.765], 92.0), ([37.38, 55.765], 68.0)], "REAL DATA", source=FAS, roadTone=1.5, outlines=roads("mkad") + HALOS(), sites=sd,
     labels=[L(SITES[3][1], "VNUKOVO SITE", None, AMBER), L(SITES[4][1], "SKHODNYA SITE", None, AMBER),
             L(off(GZ, -12, 0), "EACH: ABOUT 10 KILOTONS", W("p08", "ten") - 0.3, YELLOW)])
a, b = b, S("p09")
sd, sl = site_dots(names=False)
WIDE("c1-near", a, b, [([37.78, 55.73], 95.0), ([37.76, 55.73], 110.0)], "REAL DATA", source=FAS, roadTone=1.9, outlines=roads("mkad") + HALOS(), sites=sd,
     labels=[L(SITES[1][1], "KOROLEV SITE", None, AMBER), L(SITES[2][1], "LYTKARINO SITE", None, AMBER),
             L(GZ, "MOSCOW", W("p08", "moscow"), WHITE)], caption="Nuclear blasts near Moscow itself")
a, b = b, W("p09", "but") - 0.1
sd, sl = site_dots()
WIDE("s1-rehook", a, b, [(WC, 172.0), (WC, 150.0)], "REAL DATA", source=FAS, outlines=roads("mkad") + HALOS(), sites=sd,
     labels=sl + [L(off(GZ, -68, 2), "NOT FOR A LARGE ATTACK", W("p09", "never"), YELLOW),
                  L(off(GZ, -68, -10), "TODAY: NOT PUBLIC", W("p09", "today") - 0.3, MUTED)])
a, b = b, W("p09", "about")
WIDE("c1-estimate", a, b, [(off(RADAR, -8, -14), 90.0), (off(RADAR, -4, -8), 62.0)], "REAL DATA", source="Podvig 2017 (Soviet estimate)", roadTone=1.6,
     outlines=roads("mkad") + HALOS(), sites=sd, labels=[L(SITES[0][1], "SOFRINO SITE", None, AMBER), L(off(RADAR, -6, -10), "AN OLD SOVIET ESTIMATE", W("p09", "soviet") - 0.4, WHITE),
                                               L(off(RADAR, -6, -17), "EVEN FULLY LOADED", W("p09", "fully") - 0.3, AMBER)])
a, b = b, S("p10")
CARD("c1-1to2", "number", a, b, "REAL DATA", value="1 OR 2", label="intercontinental missiles", sub="about, by one old Soviet estimate",
     color=AMBER, source="Podvig 2017")
a, b = b, W("p10", "we") - 0.1
sd, sl = site_dots(names=False)
WIDE("c1-new", a, b, [(a, off(GZ, 15, 8), 75.0), (W("p10", "entry"), off(GZ, 5, 4), 100.0), (b, WC, 156.0)], "REAL DATA",
     source="Bulletin 2026; Podvig 2017", outlines=roads("mkad") + HALOS(), sites=sd,
     labels=[L(off(GZ, 0, 6), "A NEWER SYSTEM: PLANNED", W("p10", "planned") - 0.3, WHITE),
             L(off(GZ, 0, -8), "IN SERVICE? NOT CONFIRMED", W("p10", "not"), MUTED)])
a, b = b, S("p11")
WIDE("c1-choice", a, b, [(a, WC, 130.0), (W("p10", "story"), off(GZ, 0, 3), 90.0), (b, off(GZ, 0, 1), 55.0)], "SIMULATION",
     outlines=roads("mkad") + HALOS(), sites=sd + [dot(GZ, W("p10", "one", 1), RED)],
     labels=[L(off(GZ, 0, 9), "WE DO NOT CLAIM AN OUTCOME", a + 0.3, WHITE), L(off(GZ, 0, -5), "OUR CHOICE: ONE ARRIVES", W("p10", "story"), RED)])
a, b = b, S("p12")
GC("c1-ask", a, b, [(a, 52, 40, 900), (b, 50, 70, 700)], [(a, "Has a warhead ever been hit in flight?"), (W("p11", "how") - 0.2, "And how close has it come?")],
   "REAL DATA", highlight=[HL_RU], markers=[mk(MOSCOW, "MOSCOW", None, WHITE, "target")])

# ================================================================== chapter 02: history
a = chapter("c2-card", S("p12"), "CHAPTER 02", "How close, how fast", "REAL HISTORY", 2.9)
b = W("p12", "moscow's")
USSR = [{"iso": i, "color": AMBER} for i in ("643", "398", "804", "112", "860", "762", "417", "795", "031", "051", "268", "498", "440", "428", "233")]
GC("c2-1961", a, b, [(a, 48, 70, 760), (b, 52, 55, 900)], [(a, "4 March 1961, at a Soviet test range"),
                                                           (W("p12", "struck"), "An interceptor hits a missile warhead")],
   "REAL HISTORY", highlight=USSR, source="Wikipedia; Podvig 2017", markers=[mk(MOSCOW, "MOSCOW", None, WHITE, "target")])
a, b = b, S("p13")
sd, sl = site_dots(names=False)
WIDE("c2-grew", a, b, [(off(GZ, 0, 2), 70.0), (WC, 156.0)], "REAL HISTORY", source=MAPSRC, outlines=roads("mkad") + HALOS(), sites=sd,
     labels=[L(off(GZ, 0, -5), "THE SHIELD GREW FROM THIS", a + 0.3, AMBER), L(off(GZ, -66, 6), "OUR WARHEAD MUST PASS IT", W("p12", "our") - 0.3, RED)])
split_at(W("p12", "and") - 0.1, "c2-pass")
shots[-1]["labels"] = [i for i in shots[-1]["labels"] if i["text"] != "OUR WARHEAD MUST PASS IT"]
shots[-1].update(caption="Our one warhead must pass this ring", roadTone=1.6)
a, b = b, W("p13", "the")
GC("c2-1972", a, b, [(a, 55, 20, 560), (W("p13", "treaty"), 62, -25, 520), (b, 62, -55, 560)],
   [(a, "1972: a treaty signed in Moscow"), (W("p13", "two"), "Two defence sites each"), (W("p13", "later"), "Later cut to one")],
   "REAL HISTORY", highlight=[HL_RU, HL_US], source="Arms Control Association; UCS", markers=[mk(MOSCOW, "MOSCOW", None, WHITE, "target")])
a, b = b, S("p14")
sd, sl = site_dots(names=False)
WIDE("c2-kept", a, b, [(off(GZ, 0, 4), 110.0), (off(GZ, 0, 2), 65.0)], "REAL HISTORY", source="Arms Control Association; UCS",
     outlines=roads("mkad") + HALOS(), sites=sd, labels=[L(off(GZ, 0, 0), "THE ONE THEY KEPT: MOSCOW", a + 0.2, AMBER)])
a, b = b, W("p14", "the") - 0.1
GC("c2-1983", a, b, [(a, 50, -60, 600), (W("p14", "reported"), 62, -20, 560), (b, 62, 20, 700)],
   [(a, "September 1983"), (W("p14", "reported"), "A salvo of missiles is reported")],
   "REAL HISTORY", highlight=[HL_RU, HL_US], source="Arms Control Association", markers=[mk(MOSCOW, "MOSCOW", None, WHITE, "target")])
a, b = b, W("p14", "a", 4) - 0.1
R("c2-petrov", a, b, [([37.0, 56.4], 2300), ([37.0, 56.4], 1850)], "REAL HISTORY", highlight=[{"iso": RUSSIA, "color": AMBER, "fill": "rgba(242,176,30,0.18)"}], source="Arms Control Association; Wikipedia",
  cities=[mk(MOSCOW, "MOSCOW", None, WHITE, "target"), mk([30.31, 59.94], "ST PETERSBURG", a + 1.0, MUTED), mk([27.56, 53.9], "MINSK", a + 1.6, MUTED),
          mk([44.0, 56.33], "NIZHNY NOVGOROD", a + 2.2, MUTED)],
  labels=[L([37.6, 58.0], "OFFICER ON DUTY: PETROV", W("p14", "stanislav"), WHITE), L([37.6, 53.8], "HE CALLED IT FALSE", W("p14", "false"), TEAL),
          L([37.6, 52.3], "NO MISSILES CAME", W("p14", "missiles", 2) - 0.2, WHITE)])
a, b = b, S("p15")
C("c2-minutes", a, b, [(off(GZ, 0, 0), 22.0), (GZ, 9.0)], "REAL HISTORY", source=OSM, outlines=roads(*ALLROADS),
  labels=[L(GZ, "A REAL TRACK: MINUTES TO JUDGE", a + 0.4, YELLOW)])
a, b = b, W("p15", "the", 1) - 0.1
R("c2-1995", a, b, [(a, [20.0, 68.0], 1800), (W("p15", "norway"), [21.0, 68.0], 2600), (b, [28.0, 63.0], 3600)], "REAL HISTORY",
  highlight=[{"iso": NORWAY, "color": TEAL}, HL_RU], source="Arms Control Association; Wikipedia",
  cities=[mk(ANDOYA, "ANDOYA, NORWAY", W("p15", "norway"), TEAL, "base", 7), mk(MOSCOW, "MOSCOW", W("p15", "russian"), WHITE)],
  labels=[L([20.0, 71.5], "JANUARY 1995", a + 0.2, YELLOW), L([24.0, 65.5], "A SCIENCE ROCKET", W("p15", "science"), WHITE),
          L([36.0, 62.0], "IT LOOKED LIKE A MISSILE", W("p15", "possible"), AMBER)])
a, b = b, W("p15", "our") - 0.1
C("c2-briefcase", a, b, [(off(GZ, 0, 0), 12.0), (GZ, 5.0)], "REAL HISTORY", source=OSM, outlines=roads("garden", "third"),
  labels=[L(off(GZ, 0, 0.5), "NUCLEAR BRIEFCASE ACTIVATED", W("p15", "briefcase") - 0.3, AMBER),
          L(off(GZ, 0, -0.9), "NO LAUNCH FOLLOWED", W("p15", "no"), TEAL)])
a, b = b, S("p16")
G("c2-nodoubt", a, b, [(a, 40, 52, 650), (b, 52, 42, 1200)], "SIMULATION", highlight=[HL_RU],
  markers=[mk(MOSCOW, "THE KREMLIN", None, WHITE, "target")],
  arcs=[{"from": SUB, "to": GZ, "t0": a - 4.0, "t1": b + 1.0, "color": RED, "loft": 0.18}], caption="In our scenario there is no doubt")
a, b = b, W("p16", "so")
GC("c2-fast", a, b, [(a, 30, 55, 700), (b, 38, 50, 560)], [(a, "It falls fast"), (W("p16", "sixteen"), "About sixteen minutes of flight")],
   highlight=[HL_RU], markers=[mk(MOSCOW, "MOSCOW", None, WHITE, "target"), mk(SUB, "SUBMARINE (SIM)", W("p16", "submarine"), RED, "sub")],
   arcs=[{"from": SUB, "to": GZ, "t0": a + 1.5, "t1": b - 0.3, "color": RED, "loft": 0.18}])
a, b = b, S("p17")
GC("c2-board", a, b, [(a, 48, 45, 1000), (b, 55, 38, 2400)], [(a, "What is on board?"), (a + 2.2, "And where is it aimed?")],
   highlight=[HL_RU], markers=[mk(MOSCOW, "MOSCOW", None, WHITE, "target")],
   arcs=[{"from": SUB, "to": GZ, "t0": a - 12.0, "t1": b + 1.0, "color": RED, "loft": 0.18}])

# ================================================================== chapter 03: the trigger
a = chapter("c3-card", S("p17"), "CHAPTER 03", "The trigger", "SIMULATION", 2.9)
b = W("p17", "the", 1)
C("c3-nocrisis", a, b, [(a, off(GZ, 0, 0), 30.0), (b, GZ, 14.0)], outlines=roads(*ALLROADS), sites=[dot(GZ, W("p17", "city"), RED)],
  labels=[L(off(GZ, -3.5, 3), "NO CRISIS", a + 0.2, WHITE), L(off(GZ, -3.5, 1.6), "NO ULTIMATUM", W("p17", "ultimatum") - 0.3, WHITE),
          L(off(GZ, -3.5, 0.2), "NO NAMED ATTACKER", W("p17", "named"), WHITE), L(off(GZ, 1.5, -2), "ONE MISSILE, ONE CITY", W("p17", "city") - 1.2, YELLOW)])
a, b = b, S("p18")
C("c3-question", a, b, [(off(GZ, 1, 0), 6.0), (GZ, 24.0)], sites=[dot(GZ, None, RED)], outlines=roads(*ALLROADS),
  labels=[L(off(GZ, -2, 1), "WHAT DOES IT DO?", a + 0.4, WHITE), L(off(GZ, 2, -2), "WHERE DOES IT STOP?", W("p17", "where"), YELLOW)])
a, b = b, W("p18", "the", 2)
GC("c3-launchpt", a, b, [(a, 20, 66, 1100), (b, 24, 62, 760)], [(a, "An arbitrary spot in open ocean"), (W("p18", "points"), "It points at no one")],
   highlight=[HL_RU], markers=[mk(SUB, "LAUNCH POINT (ARBITRARY)", a + 0.4, RED, "sub")])
a, b = b, S("p19")
GC("c3-range", a, b, [(a, 30, 56, 760), (b, 42, 48, 620)], [(a, "About 4,700 km of flight")],
   highlight=[HL_RU], markers=[mk(MOSCOW, "MOSCOW", None, WHITE, "target"), mk(SUB, None, None, RED, "sub")],
   arcs=[{"from": SUB, "to": GZ, "t0": a + 0.3, "t1": b - 0.8, "color": RED, "loft": 0.18}])
a, b = b, W("p19", "russia") - 0.1
CARD("c3-800", "number", a, b, "SIMULATION", value="800 KT", countTo=800, suffix=" KT", label="one warhead", sub="our simulation choice", color=RED)
a, b = b, W("p19", "the", 2) - 0.1
G("c3-russia", a, b, [(a, 58, 60, 620), (b, 60, 85, 760)], "REAL DATA", highlight=[HL_RU], source="Bulletin 2026; CSIS Missile Threat",
  caption="Russia has warheads of about this size")
a, b = b, W("p19", "it", 2) - 0.1
CARD("c3-sizes", "bars", a, b, "REAL DATA", title="An illustrative size", sub="kilotons, US maximums beside our choice",
     bars=[{"label": "US largest submarine warhead, about", "value": 475, "display": "~475", "color": BLUE},
           {"label": "US largest bomb, up to", "value": 1200, "display": "1,200", "color": BLUE},
           {"label": "Our choice (no US weapon listed at 800)", "value": 800, "display": "800", "color": WHITE}],
     source="Bulletin 2026; Wikipedia (W88, B83)")
a, b = b, W("p19", "though") - 0.1
CARD("c3-hiro", "bars", a, b, "REAL DATA", title="About fifty times Hiroshima", sub="yield in kilotons",
     bars=[{"label": "Hiroshima, 1945", "value": 15, "display": "~15", "color": MUTED}, {"label": "Our warhead", "value": 800, "display": "800", "color": RED}],
     source="Wikipedia; NUKEMAP FAQ")
a, b = b, S("p20")
C("c3-notfifty", a, b, [(off(GZ, 0, 0), 9.0), (GZ, 30.0)], sites=[dot(GZ, None, RED)], outlines=roads(*ALLROADS),
  labels=[L(off(GZ, 0, 1.5), "DAMAGE: NOT 50 TIMES FARTHER", a + 0.5, YELLOW)])
a, b = b, W("p20", "the", 4)
C("c3-aim", a, b, [(a, GZ, 40.0), (W("p20", "centre"), GZ, 16.0), (b, GZ, 11.0)], outlines=roads(*ALLROADS), sites=[dot(GZ, W("p20", "kremlin"), RED)],
  labels=[L(off(GZ, 0, 0), "AIM POINT: THE KREMLIN", W("p20", "kremlin"), RED), L(off(GZ, -3.5, -4), "THE RING ROADS", W("p20", "centre"), ROAD)])
a, b = b, S("p21")
C("c3-air", a, b, [(GZ, 7.0), (GZ, 3.0)], sites=[dot(GZ, None, RED)], outlines=roads("garden"),
  labels=[L(off(GZ, 0, 0.5), "BURSTS IN THE AIR ABOVE", a + 0.2, WHITE)])
a, b = b, W("p21", "what") - 0.1
CARD("c3-split", "split", a, b, "SIMULATION", left={"title": "Burst in the air", "sub": "our choice: little local fallout", "color": TEAL, "kind": "airburst"},
     right={"title": "On the ground", "sub": "heavy local fallout", "color": AMBER, "kind": "groundburst"})
a, b = b, S("p22")
C("c3-heat", a, b, [(GZ, 5.0), (GZ, 24.0)], sites=[dot(GZ, None, RED)], outlines=roads(*ALLROADS),
  rings=[ring("fb", a + 0.2), ring("th", W("p21", "heat"), 250, "HEAT AND PRESSURE")],
  labels=[L(off(GZ, -4, 4), "FAR BEYOND THE FIREBALL", W("p21", "reach") - 0.2, YELLOW)])
a, b = b, W("p22", "what") - 0.1
C("c3-845", a, b, [(off(GZ, -1, 0.5), 12.0), (GZ, 7.0)], clock="08:45", clockLabel="MOSCOW · SIMULATED", clockRate=1, outlines=roads("garden", "third"),
  labels=[L(off(GZ, 0, 1.2), "LAUNCH: ABOUT 8:45 A.M.", a + 0.3, YELLOW), L(off(GZ, 0, -1.2), "16 MINUTES REMAIN", W("p22", "sixteen", 1), WHITE)])
a, b = b, S("p23")
C("c3-city", a, b, [(GZ, 16.0), (GZ, 40.0)], clock="08:45", clockLabel="MOSCOW · SIMULATED", clockRate=1, outlines=roads(*ALLROADS) + metro(),
  labels=[L(off(GZ, 0, 0), "WHAT DOES THE CITY DO?", a + 0.1, WHITE)])

# ================================================================== chapter 04: minute by minute
a = chapter("c4-card", S("p23"), "CHAPTER 04", "Minute by minute", "SIMULATION", 2.6)
b = S("p24")
G("c4-m0", a, b, [(a, 20, 64, 1700), (b, 26, 60, 900)], **CK("T+00:00", "SINCE LAUNCH"), highlight=[HL_RU],
  markers=[mk(SUB, "MINUTE ZERO", None, RED, "sub"), mk(MOSCOW, "MOSCOW", W("p23", "will"), WHITE, "target")],
  arcs=[{"from": SUB, "to": GZ, "t0": a + 0.6, "t1": a + 40.0, "color": RED, "loft": 0.18}], caption="It will not be called back")
a, b = b, W("p24", "so")
C("c4-notwarn", a, b, [(a, GZ, 20.0), (W("p24", "when", 2), off(GZ, -3, 1), 9.0), (b, off(GZ, -2, 1), 6.0)], **CK("T+00:20", "SINCE LAUNCH"),
  outlines=roads(*ALLROADS), labels=[L(off(GZ, -2, 2), "FLIGHT TIME IS NOT WARNING TIME", a + 0.4, YELLOW),
                                    L(off(GZ, -2, 0.3), "DETECTED WHEN? UNKNOWN", W("p24", "detect"), WHITE),
                                    L(off(GZ, -2, -1.2), "STREETS TOLD WHEN? UNKNOWN", W("p24", "street"), WHITE)])
a, b = b, S("p25")
C("c4-nosiren", a, b, [(off(GZ, -1, 0), 3.4), (GZ, 7.0)], **CK("T+00:30", "SINCE LAUNCH"), outlines=roads("garden"),
  labels=[L(off(GZ, -0.3, 0.4), "NO SIRENS IN OUR STORY", a + 0.3, WHITE)])
a, b = b, W("p25", "in")
GC("c4-m5", a, b, [(a, 38, 52, 700), (b, 46, 44, 900)], [(a, "Minute five")], **CK("T+05:00", "SINCE LAUNCH"), highlight=[HL_RU],
   markers=[mk(MOSCOW, "MOSCOW", None, WHITE, "target")], arcs=[{"from": SUB, "to": GZ, "t0": a - 5.0, "t1": a + 11.0, "color": RED, "loft": 0.18}])
a, b = b, S("p26")
C("c4-escalators", a, b, [(off(GZ, -0.5, 0), 6.0), (off(GZ, 0.8, 0.8), 3.4)], **CK("T+05:05", "SINCE LAUNCH"), outlines=metro(),
  source="Metro lines: OpenStreetMap", labels=[L(off(GZ, -0.6, 0.6), "ESCALATORS GOING DOWN", W("p25", "escalators") - 0.3, CYAN),
                                               L(off(GZ, 0.2, -0.4), "PEOPLE ON PAVEMENTS", W("p25", "pavements") - 0.4, WHITE)])
a, b = b, W("p26", "no")
G("c4-m8", a, b, [(a, 46, 42, 900), (b, 50, 40, 1300)], **CK("T+08:00", "SINCE LAUNCH"), highlight=[HL_RU],
  markers=[mk(MOSCOW, "MOSCOW", None, WHITE, "target")], caption="One warhead",
  arcs=[{"from": SUB, "to": GZ, "t0": a - 8.0, "t1": a + 8.0, "color": RED, "loft": 0.18}])
a, b = b, S("p27")
GC("c4-nothing", a, b, [(a, 30, 58, 640), (b, 36, 52, 540)], [(a, "No second wave"), (W("p26", "nothing"), "Nothing else is coming")],
   **CK("T+08:04", "SINCE LAUNCH"), highlight=[HL_RU],
   markers=[mk(MOSCOW, "MOSCOW", None, WHITE, "target"), mk(SUB, "LAUNCH POINT (ARBITRARY)", None, MUTED, "sub")],
   arcs=[{"from": SUB, "to": GZ, "t0": a - 12.2, "t1": a + 4.2, "color": RED, "loft": 0.18}])
a, b = b, W("p27", "who")
C("c4-metro", a, b, [(a, GZ, 14.0), (W("p27", "three"), GZ, 36.0), (b, off(GZ, -3, 0), 22.0)], **CK("T+10:00", "SINCE LAUNCH"), outlines=metro(),
  source="Wikipedia (Moscow Metro); OpenStreetMap",
  labels=[L(off(GZ, -2, 2), "THE METRO", W("p27", "metro"), CYAN), L(off(GZ, -3, -3), "ABOUT 300 STATIONS", W("p27", "three"), WHITE),
          L([37.5146, 55.7366], "SOME OVER 70 M DOWN", W("p27", "seventy") - 0.3, YELLOW)])
a, b = b, S("p28")
C("c4-chance", a, b, [(off(GZ, -3, 0), 16.0), (GZ, 6.0)], **CK("T+10:20", "SINCE LAUNCH"), outlines=metro(), source="Metro lines: OpenStreetMap",
  labels=[L(off(GZ, 0, 0.6), "WHO IS BELOW? CHANCE", a + 0.2, WHITE)])
a, b = b, W("p28", "the", 3)
GC("c4-m15", a, b, [(a, 50, 42, 1100), (b, 55, 38, 2800)], [(a, "Minute fifteen"), (W("p28", "drop"), "About to drop back into the air")],
   **CK("T+15:00", "SINCE LAUNCH"), highlight=[HL_RU], markers=[mk(MOSCOW, "MOSCOW", None, WHITE, "target")],
   arcs=[{"from": SUB, "to": GZ, "t0": a - 15.0, "t1": a + 40.0, "color": RED, "loft": 0.18}])
a, b = b, W("p28", "in", 1)
sd, sl = site_dots(names=False)
WIDE("c4-sites", a, b, [(a, off(GZ, 0, 5), 75.0), (W("p28", "whether"), WC, 165.0), (b, WC, 152.0)], **CK("T+15:10", "SINCE LAUNCH"),
     outlines=roads("mkad") + HALOS(), sites=sd + [dot(RADAR, a + 0.4, WHITE)], legend=A135_LEGEND, source=MAPSRC,
     labels=[L(off(GZ, 0, 0), "WELL OUT FROM THE CENTRE", a + 0.3, WHITE), L(off(GZ, -60, -6), "DO THEY FIRE?", W("p28", "fire"), YELLOW),
             L(off(GZ, 38, -6), "DO THEY HIT? UNSAID", W("p28", "hit"), YELLOW)])
a, b = b, S("p29")
G("c4-through", a, b, [(a, 55, 39, 2600), (b, 55.7, 37.6, 4200)], **CK("T+15:40", "SINCE LAUNCH"), highlight=[HL_RU],
  markers=[mk(MOSCOW, "IN OUR STORY, IT ARRIVES", a + 0.2, RED, "target")],
  arcs=[{"from": SUB, "to": GZ, "t0": a - 16.0, "t1": b + 1.0, "color": RED, "loft": 0.18}])
FL2 = W("p29", "fires")
a, b = b, FL2
C("c4-m16", a, b, [(a, GZ, 34.0), (b, GZ, 9.0)], **CK("T+16:12", "SINCE LAUNCH"), outlines=roads(*ALLROADS), sites=[dot(GZ, None, RED)],
  labels=[L(off(GZ, -3, 3), "MINUTE SIXTEEN", a + 0.2, YELLOW), L(off(GZ, -2.2, -2), "JUST AFTER 9:00", W("p29", "nine"), WHITE)])
a, b = b, S("p30")
C("c4-burst", a, b, [(a, GZ, 9.0), (a + 2.5, GZ, 14.0), (W("p29", "how"), GZ, 30.0), (b, GZ, 40.0)], flash=a + 0.07, **CK("T+00:00", "AFTER THE BURST"),
  rings=[ring("fb", a + 0.25)], outlines=roads(*ALLROADS),
  labels=[L(off(GZ, -5, 5), "OVER THE KREMLIN", a + 1.5, WHITE), L(off(GZ, -8, -6), "HOW FAR AWAY ARE YOU?", W("p29", "how"), YELLOW)])

# ================================================================== chapter 05: ring by ring
a = chapter("c5-card", S("p30"), "CHAPTER 05", "Ring by ring", "SIMULATION", 2.6)
b = S("p31")
C("c5-light", a, b, [(a, GZ, 7.0), (W("p30", "even"), GZ, 4.0), (b, GZ, 9.0)], **CK("T+00:01", "AFTER THE BURST"), rings=[ring("fb", a - 30)], flash=-30,
  outlines=roads("garden"), labels=[L(off(GZ, -1.6, 1.2), "LIGHT ARRIVES FIRST", a + 0.3, YELLOW), L(off(GZ, -1.6, -1.3), "IT CAN BLIND, BRIEFLY", W("p30", "blind"), WHITE)])
# s2 hook: the flash over the Kremlin
a, b = b, S("p32")
C("s2-hook", a, b, [(a, GZ, 8.0), (a + 2.4, GZ, 12.0), (W("p31", "which"), GZ, 26.0), (b, GZ, 40.0)], flash=a + 0.06, **CK("T+00:00", "AFTER THE BURST"),
  rings=[ring("fb", a + 0.2)], outlines=roads(*ALLROADS),
  labels=[L(off(GZ, -2.5, 2), "800 KT OVER THE KREMLIN", a + 1.0, RED), L(off(GZ, 0, -5.6), "WHICH RING ROAD?", W("p31", "which"), YELLOW),
          L(off(GZ, -16, 3), "OUTER RING ROAD", W("p31", "ring") + 0.4, ROAD)])
a, b = b, S("p33")
C("c5-fireball", a, b, [(a, GZ, 8.0), (W("p32", "kremlin"), GZ, 5.4), (b, GZ, 4.6)], **CK("T+00:01", "AFTER THE BURST"),
  rings=[ring("fb", a + 0.3, 300)], flash=-30, outlines=roads("garden"),
  labels=[L(off(GZ, -0.6, 0.5), "ABOUT 880 M RADIUS", W("p32", "eight"), WHITE), L(off(GZ, 0.1, -0.25), "KREMLIN: DIRECTLY BELOW", W("p32", "kremlin"), WHITE)])
a, b = b, S("p34")
C("c5-20psi", a, b, [(a, GZ, 4.6), (W("p33", "garden") - 0.4, GZ, 9.0), (b, GZ, 8.0)], **CK("T+00:02", "AFTER THE BURST"),
  rings=[ring("fb", a - 30, 300), ring("p20", W("p33", "one") - 0.2)], flash=-30, outlines=roads("garden"),
  labels=[L(off(GZ, -1.8, 1.5), "HEAVY CONCRETE WRECKED", W("p33", "concrete"), ORANGE), L(off(GZ, -3.2, -1.5), "GARDEN RING", W("p33", "garden"), ROAD)])
a, b = b, S("p35")
C("c5-5psi", a, b, [(a, GZ, 10.0), (W("p34", "six") + 1.0, GZ, 26.0), (W("p34", "that"), GZ, 24.0), (b, GZ, 19.0)], **CK("T+00:05", "AFTER THE BURST"),
  rings=[ring("fb", a - 30), ring("p20", a - 30), ring("p5", W("p34", "six") - 0.3)], flash=-30, outlines=roads("garden", "third"),
  labels=[L(off(GZ, -6, 4), "MOST BUILDINGS FALL", W("p34", "most"), RED), L(off(GZ, -0.3, -2.6), "GARDEN RING", W("p34", "garden"), ROAD),
          L(THIRD_W, "THIRD RING ROAD", W("p34", "third") - 0.2, ROAD)])
split_at(W("p34", "that"), "c5-third")
# Short 2: its own label list (replaces the whole one), "THIRD RING ROAD" on the ring's west side
shots[-1]["short"] = {"labels": [dict(i, at=THIRD_W) if i["text"] == "THIRD RING ROAD" else dict(i) for i in shots[-1]["labels"]]}
a, b = b, S("p36")
C("c5-inside", a, b, [(a, GZ, 26.0), (W("p35", "inside"), off(GZ, 0, 0.6), 17.0), (b, off(GZ, 0.3, 1.2), 14.0)], **CK("T+00:20", "AFTER THE BURST"),
  rings=[ring("p5", a - 30)], outlines=roads("third"), sites=[dot(WHITEHOUSE, W("p35", "white") - 0.3, WHITE), dot(KOMSOMOL, W("p35", "komsomolskaya") - 0.4, WHITE)],
  source="OpenStreetMap; scenario engine estimate",
  labels=[L(off(GZ, 0, -3.5), "ABOUT 124 SQ KM", W("p35", "square") - 1.0, RED), L(WHITEHOUSE, "GOVERNMENT WHITE HOUSE", W("p35", "white") - 0.3, WHITE),
          L(KOMSOMOL, "THREE RAIL TERMINALS", W("p35", "komsomolskaya") - 0.4, WHITE), L(off(GZ, 3, -1.5), "HEAVY DAMAGE EXPECTED", W("p35", "expect"), YELLOW)])
split_at(W("p35", "we") - 0.1, "c5-expect")
a, b = b, S("p37")
C("c5-command", a, b, [(a, off(GZ, -1.5, -1.5), 10.0), (W("p36", "so"), off(GZ, 0, 0.8), 17.0), (b, off(GZ, -0.5, 1.2), 15.0)], **CK("T+00:25", "AFTER THE BURST"),
  rings=[ring("p5", a - 30)], outlines=roads("third"), source="OpenStreetMap; scenario engine estimate",
  sites=[dot(NDMC, W("p36", "defence"), WHITE), dot(SKLIF, W("p36", "sklifosovsky") - 0.2, WHITE), dot(BOTKIN, W("p36", "botkin") - 0.3, WHITE)],
  labels=[L(NDMC, "DEFENCE COMMAND CENTRE", W("p36", "defence"), WHITE), L(SKLIF, "SKLIFOSOVSKY INSTITUTE", W("p36", "sklifosovsky") - 0.2, YELLOW),
          L(BOTKIN, "BOTKIN HOSPITAL", W("p36", "botkin") - 0.3, YELLOW), L(GZ, "KREMLIN", None, WHITE),
          L(off(GZ, -3.2, -4.2), "A FEW KM SOUTH-WEST", W("p36", "south-west"), MUTED)])
split_at(W("p36", "so"), "c5-beds2")
a, b = b, S("p38")
C("c5-burns", a, b, [(a, GZ, 18.0), (W("p37", "nine") + 1.2, GZ, 38.0), (W("p37", "for"), GZ, 36.0), (b, off(GZ, 2, -1), 22.0)], **CK("T+00:30", "AFTER THE BURST"),
  rings=[ring("p5", a - 30), ring("th", W("p37", "nine") - 0.3)], outlines=roads("third"),
  labels=[L(off(GZ, -5, 5), "HEAT: AT THE SPEED OF LIGHT", a + 0.4, YELLOW), L(off(GZ, -1, -6), "THIRD RING ROAD", W("p37", "third"), ROAD),
          L(off(GZ, 4, 1), "EXPOSED SKIN, CLEAR SIGHT", W("p37", "exposed"), WHITE), L(off(GZ, 3, -4), "A WALL CAN MATTER", W("p37", "wall"), TEAL)])
split_at(W("p37", "for"), "c5-shade")
a, b = b, W("p38", "we")
C("c5-fire", a, b, [(a, off(GZ, 2, 0), 16.0), (W("p38", "study"), off(GZ, -3, 1), 30.0), (b, GZ, 24.0)], **CK("T+00:40", "AFTER THE BURST"),
  rings=[ring("th", a - 30)], outlines=roads("third"),
  source="Eden; National Security Archive EBB 108", labels=[L(off(GZ, 0, 4), "HEAT STARTS FIRES", a + 0.4, ORANGE),
                                                           L(off(GZ, -3, -2), "STUDY: SMALLER WARHEAD", W("p38", "study"), WHITE),
                                                           L(off(GZ, -3, -4.5), "ANOTHER CITY: MASS FIRE", W("p38", "mass"), ORANGE)])
a, b = b, S("p39")
C("c5-nofire", a, b, [(off(GZ, -1, 0), 24.0), (GZ, 13.0)], **CK("T+00:45", "AFTER THE BURST"), rings=[ring("th", a - 30)], outlines=roads("third"),
  labels=[L(off(GZ, 0, 1), "NO FIRE RING DRAWN", a + 0.4, WHITE), L(off(GZ, 0, -1.5), "FUEL AND WEATHER DECIDE", W("p38", "fuel") - 0.3, MUTED)])
a, b = b, S("p40")
C("c5-1psi", a, b, [(a, GZ, 16.0), (W("p39", "seventeen"), GZ, 34.0), (W("p39", "seventeen") + 2.2, GZ, 68.0), (W("p39", "that"), off(GZ, 0, 0), 60.0), (b, off(GZ, -3, 0), 52.0)],
  **CK("T+00:50", "AFTER THE BURST"), rings=[ring("p5", a - 30), ring("th", a - 30), ring("p1", W("p39", "seventeen") - 0.3)],
  outlines=roads("mkad"),
  labels=[L(off(GZ, -4, 3), "THE BLAST WAVE ARRIVES LAST", a + 0.5, YELLOW), L(off(GZ, -6, -8), "FLYING GLASS INJURES", W("p39", "glass") - 0.3, TEAL),
          L(off(GZ, -16, 0), "OUTER RING ROAD", W("p39", "outer"), ROAD), L(off(GZ, 9, -9), "ABOUT 900 SQ KM", W("p39", "nine"), WHITE)])
split_at(W("p39", "that"), "c5-outer")
a, b = b, S("p41")
sd, _ = site_dots(a=W("p40", "five"), step=0.2, names=False)
WIDE("c5-past", a, b, [(a, [37.62, 55.82], 150.0), (W("p40", "five"), [37.62, 55.795], 220.0), (b, [37.62, 55.795], 212.0)], **CK("T+01:00", "AFTER THE BURST"),
     rings=[ring("p1", a - 30, 75)], outlines=roads("mkad") + HALOS(),
     sites=sd + [dot(RADAR, W("p40", "radar"), WHITE)] + [dot(p, W("p40", "airports") + i * 0.15, CYAN) for i, (_, p) in enumerate(AIRPORTS)],
     legend=A135_LEGEND + [{"text": "Main airport", "color": CYAN}], source=MAPSRC,
     labels=[L(off(GZ, 24, 16), "OUTSIDE THIS BLAST'S RINGS", W("p40", "outside"), WHITE), L(off(GZ, -52, 6), "NOT THE SAME AS WORKING", W("p40", "keep") - 0.4, MUTED)])
a, b = b, W("p41", "what")
C("c5-nocount", a, b, [(a, GZ, 46.0), (W("p41", "rings") - 0.2, GZ, 30.0), (b, GZ, 22.0)], **CK("T+01:10", "AFTER THE BURST"),
  rings=[ring("fb", a - 30), ring("p20", a - 30), ring("p5", a - 30), ring("th", a - 30), ring("p1", a - 30)], flash=-30,
  labels=[L(off(GZ, -6, 8), "NO CASUALTY NUMBER", a + 0.4, WHITE), L(off(GZ, -6, -8), "WE WILL NOT INVENT ONE", W("p41", "invent") - 0.3, WHITE),
          L(off(GZ, 3, 3), "WHERE THE HARM FALLS", W("p41", "rings"), YELLOW)])
a, b = b, S("p42")
C("c5-now", a, b, [(off(GZ, 0, 0), 14.0), (GZ, 6.0)], **CK("T+01:18", "AFTER THE BURST"), rings=[ring("p5", a - 30)], outlines=metro(),
  labels=[L(off(GZ, 0, 0.8), "WHAT THE CITY CAN DO NOW", a + 0.2, TEAL)])

# ================================================================== chapter 06: the day after
a = chapter("c6-card", S("p42"), "CHAPTER 06", "The day after", "SIMULATION", 2.6)


def LASTING(a):
    return [ring(k, a - 30) for k in ("p5", "th", "p1")]


b = W("p42", "american")
C("c6-reach", a, b, [(a, GZ, 30.0), (b, GZ, 62.0)], clock="DAY 1", clockLabel="AFTER THE BURST", rings=LASTING(a), outlines=roads("mkad"),
  labels=[L(off(GZ, -7, 6), "DAMAGE TO THE OUTER RING", W("p42", "reached"), WHITE), L(off(GZ, -7, -7), "FIRST HOURS: SHELTER", W("p42", "shelter") - 0.4, TEAL)])
a, b = b, W("p42", "and", 2)
C("c6-advice", a, b, [(a, off(GZ, 1, 0), 9.0), (W("p42", "sturdy"), off(GZ, 0, 0.5), 6.0), (b, off(GZ, -0.5, 0.5), 4.0)],
  clock="DAY 1", clockLabel="AFTER THE BURST", source="FEMA / HHS guidance, 2023 (US advice)", outlines=metro(),
  labels=[L(off(GZ, -0.8, 1.3), "US ADVICE: GET INSIDE", a + 0.3, WHITE), L(off(GZ, -0.8, 0.5), "A BASEMENT", W("p42", "basement") - 0.2, TEAL),
          L(off(GZ, -0.8, -0.3), "THE MIDDLE OF A BUILDING", W("p42", "middle"), TEAL), L(off(GZ, -0.8, -1.1), "SUBWAYS INCLUDED", W("p42", "subways") - 0.3, CYAN)])
a, b = b, W("p42", "unless")
CARD("c6-day", "number", a, b, "REAL DATA", value="1 DAY +", label="Stay sheltered at least this long", color=TEAL,
     sub="US official advice", source="FEMA / HHS guidance, 2023 (US advice)")
a, b = b, S("p43")
C("c6-unless", a, b, [(off(GZ, -0.5, 0.5), 7.0), (GZ, 12.0)], "REAL DATA", clock="DAY 1", clockLabel="AFTER THE BURST",
  source="FEMA / HHS guidance, 2023 (US advice)", outlines=metro(),
  labels=[L(off(GZ, -1.5, 1.2), "UNLESS OFFICIALS SAY OTHERWISE", a + 0.2, WHITE), L(off(GZ, -1.5, -1.2), "OR THE BUILDING IS UNSAFE", W("p42", "building") - 0.3, TEAL)])
# s3 hook: the metro glowing under the damaged centre
a, b = b, S("p44")
C("s3-hook", a, b, [(a, GZ, 10.0), (W("p43", "how"), GZ, 22.0), (b, GZ, 30.0)], clock="DAY 1", clockLabel="AFTER THE BURST",
  rings=[ring("p20", a - 30), ring("p5", a - 30)], outlines=metro(), source="Metro lines: OpenStreetMap; scenario engine",
  labels=[L(off(GZ, -2.5, 2.5), "THE METRO AS A SHELTER", a + 0.5, CYAN), L(off(GZ, -3, -3), "HOW MANY STATIONS?", W("p43", "how"), YELLOW)])
a, b = b, S("p45")
C("c6-1953", a, b, [(a, GZ, 28.0), (W("p44", "deep"), off(GZ, -2, 0.5), 18.0), (b, off(GZ, 1, 0), 12.0)], clock="1953", clockLabel="BUILT WITH WAR IN MIND", clockRate=0,
  outlines=metro(color="#35586B", skip=("3",)) + metro(color=YELLOW, only=("3",)), tag="REAL HISTORY", source="Wikipedia; Onliner; OpenStreetMap",
  labels=[L(off(GZ, -2.5, 2), "PARTS WERE BUILT FOR THIS", a + 0.3, WHITE), L([37.55, 55.745], "ARBATSKO-POKROVSKAYA LINE", W("p44", "deep"), YELLOW),
          L(off(GZ, -1.5, -2.6), "DEEP SECTION, DONE 1953", W("p44", "finished"), WHITE)])
a, b = b, W("p45", "nobody")
C("c6-reachit", a, b, [(a, off(GZ, -1, 0), 4.0), (W("p45", "depth"), off(GZ, 0.5, 0.5), 8.0), (b, GZ, 14.0)], clock="DAY 1", clockLabel="AFTER THE BURST",
  outlines=metro(), rings=[ring("p5", a - 30)],
  labels=[L(off(GZ, -0.9, 0.8), "ONLY IF YOU REACH IT", a + 0.3, YELLOW), L(off(GZ, -1.2, -0.9), "AIR? WATER? POWER?", W("p45", "air"), WHITE)])
a, b = b, S("p46")
C("c6-nobody", a, b, [(off(GZ, 0, 0), 30.0), (GZ, 18.0)], clock="DAY 1", clockLabel="AFTER THE BURST", outlines=metro(), rings=[ring("p5", a - 30)],
  labels=[L(off(GZ, 0, 0.8), "HOW MANY WOULD WORK? UNKNOWN", a + 0.3, WHITE)])
a, b = b, W("p46", "the", 3)
C("c6-hospitals", a, b, [(a, off(GZ, 0, 1.5), 22.0), (W("p46", "two"), off(GZ, -1, 2), 13.0), (b, off(GZ, -1, 2), 16.0)], clock="DAY 1", clockLabel="AFTER THE BURST",
  rings=[ring("p5", a - 30)], outlines=roads("third"), sites=[dot(SKLIF, W("p46", "two"), WHITE), dot(BOTKIN, W("p46", "two") + 0.5, WHITE)],
  source="mos.ru; OpenStreetMap; scenario engine",
  labels=[L(off(GZ, 0, -1), "THE HOSPITAL MAP SHRINKS", a + 0.3, WHITE), L(SKLIF, "SKLIFOSOVSKY", W("p46", "two"), YELLOW),
          L(BOTKIN, "BOTKIN", W("p46", "two") + 0.5, YELLOW), L(off(GZ, 1, 3.5), "INSIDE THE COLLAPSE ZONE", W("p46", "inside"), RED)])
a, b = b, W("p46", "them") + 0.2
CARD("c6-burnbeds", "number", a, b, "REAL DATA", value="100+", label="Beds in the two main adult burn centres", color=AMBER,
     sub="A little over a hundred, by the city's own listings. Not every burn bed in Moscow.", source="Sklifosovsky; Moscow Health Department")
a, b = b, S("p47")
C("c6-icrc", a, b, [(a, GZ, 12.0), (W("p46", "no"), GZ, 24.0), (b, GZ, 38.0)], clock="DAY 1", clockLabel="AFTER THE BURST",
  rings=[ring("p5", a - 30), ring("th", a - 30)], outlines=roads("third", "mkad"), source="ICRC; Humanitarian Initiative, Oslo 2013",
  labels=[L(off(GZ, -4, 3), "HUMANITARIAN BODIES:", a + 0.3, WHITE), L(off(GZ, -4, 0.5), "NO SERVICE COULD COPE", W("p46", "adequately") - 0.3, AMBER),
          L(off(GZ, -4, -3), "WITH A BLAST ON A CITY", W("p46", "nuclear"), AMBER)])
a, b = b, W("p47", "heat")
C("c6-dark", a, b, [(a, GZ, 22.0), (W("p47", "expect"), GZ, 16.0), (b, off(GZ, -1, 0), 12.0)], clock="DAY 1", clockLabel="AFTER THE BURST", roadTone=0.55,
  rings=[ring("p5", a - 30)], outlines=roads("third"),
  labels=[L(off(GZ, 0, 3.5), "WE WOULD EXPECT TO STOP:", a + 0.4, YELLOW), L(off(GZ, -3, 1.5), "POWER", W("p47", "power"), WHITE),
          L(off(GZ, 3, 1.5), "PHONES", W("p47", "phones"), WHITE), L(off(GZ, -3, -1.5), "ROADS", W("p47", "roads"), WHITE),
          L(off(GZ, 3, -1.5), "RAIL", W("p47", "rail"), WHITE)])
a, b = b, S("p48")
C("c6-grid", a, b, [(a, GZ, 30.0), (W("p47", "we", 2), off(GZ, 0, 0), 55.0), (b, GZ, 46.0)], clock="DAY 1", clockLabel="AFTER THE BURST",
  outlines=roads("mkad"), rings=[ring("p5", a - 30)], source="ACRA; mos.ru",
  labels=[L(off(GZ, -6, 5), "HEAT, POWER, TAP WATER", a + 0.4, WHITE), L(off(GZ, 6, -9), "WHICH SURVIVE? NOT SAID", W("p47", "which") - 0.6, MUTED)])
split_at(W("p47", "few") - 0.3, "c6-plants")
shots[-1]["caption"] = "They depend on a few large plants and stations"
a, b = b, S("p49")
C("c6-2005", a, b, [(a, off(GZ, 2, -2), 55.0), (W("p48", "stranded"), off(GZ, 4, -5), 34.0), (b, off(GZ, 2, -3), 28.0)], tag="REAL HISTORY", clock="2005", clockLabel="25 MAY", clockRate=0,
  outlines=metro(), source="Lenta.ru; Wikipedia (2005 blackout)",
  labels=[L(off(GZ, 4, 1), "2005: A SUBSTATION FAULT", a + 0.3, YELLOW), L(off(GZ, 6, -5), "PARTS OF MOSCOW DARK", W("p48", "parts") - 0.3, WHITE),
          L(off(GZ, -6, -5), "METRO PASSENGERS STRANDED", W("p48", "stranded"), CYAN), L(off(GZ, -3, -9), "NO BOMB INVOLVED", W("p48", "bomb") - 0.4, TEAL)])


def arrow(at, km=4.0, bearing=72):
    """the assumed wind: a short stroke-only arrow (three strokes wide), no area and no readable reach"""
    u = (math.sin(math.radians(bearing)), math.cos(math.radians(bearing)))
    n = (u[1], -u[0])

    def q(d, w):
        return off(at, u[0] * d + n[0] * w, u[1] * d + n[1] * w)
    lines = [[q(0, w), q(km, w)] for w in (-0.12, 0.0, 0.12)]
    lines += [[q(km - 1.3 - d, 0.9), q(km - d, 0.0), q(km - 1.3 - d, -0.9)] for d in (0.0, 0.18)]
    return [band(line, "#E8D9B8") for line in lines]


WINDAT = off(GZ, 3.0, 1.6)


a, b = b, W("p49", "the", 2)
C("c6-plume", a, b, [(a, off(GZ, 3, 1), 24.0), (W("p49", "wind"), off(GZ, 5, 2), 34.0), (b, off(GZ, 4, 1.5), 30.0)], clock="DAY 1", clockLabel="AFTER THE BURST",
  outlines=roads("mkad") + arrow(WINDAT), sites=[dot(GZ, None, RED)], caption="Wind direction: our assumption",
  labels=[L(off(GZ, 4.5, 4.2), "WIND WE ASSUMED", W("p49", "wind"), WHITE), L(off(GZ, -6, -1), "LEANS EAST", a + 0.6, WHITE),
          L(off(GZ, 3, -3.5), "LIGHT FALLOUT, IF ANY", W("p49", "light") - 0.3, MUTED)])
a, b = b, S("p50")
C("c6-illus", a, b, [(off(GZ, 4, 1.5), 27.0), (off(GZ, 2, 1), 42.0)], clock="DAY 1", clockLabel="AFTER THE BURST",
  outlines=roads("mkad") + arrow(WINDAT), sites=[dot(GZ, None, RED)], caption="Wind direction: our assumption", source="Wind: our assumption; no plume size or dose",
  labels=[L(off(GZ, -7, 4), "NO SIZE, NO DOSE", W("p49", "no") - 0.2, WHITE), L(off(GZ, 4, -4), "ONLY AN ILLUSTRATION", W("p49", "only"), YELLOW)])
a, b = b, S("p51")
GC("c6-country", a, b, [(a, 57, 55, 900), (b, 60, 80, 560)], [(a, "Help has to come from outside"), (W("p50", "untouched") - 0.4, "The rest of the country is untouched")],
   highlight=[HL_RU], clock="DAY 1", clockLabel="AFTER THE BURST", markers=[mk(MOSCOW, "THE ONE CITY HIT", None, RED, "target")])
a, b = b, W("p51", "the")
C("c6-sofar", a, b, [(GZ, 24.0), (GZ, 12.0)], clock="DAY 2", clockLabel="AFTER THE BURST", sites=[dot(GZ, None, RED)], outlines=roads(*ALLROADS),
  labels=[L(off(GZ, 0, 1), "HOW FAR IT REACHES", a + 0.2, YELLOW)])
a, b = b, W("p51", "it", 2) - 0.1
C("c6-answer", a, b, [(a, GZ, 14.0), (W("p51", "glass"), GZ, 30.0), (W("p51", "beyond"), GZ, 66.0), (b, GZ, 68.0)], clock="DAY 2", clockLabel="AFTER THE BURST",
  rings=[ring("p5", W("p51", "six") - 0.4), ring("p1", W("p51", "seventeen") - 0.4)], outlines=roads("mkad"),
  labels=[L(off(GZ, 0, 0), "CENTRE RUINED", W("p51", "ruined"), RED), L(off(GZ, -18, 13), "STILL STANDING, BY THIS MODEL", W("p51", "model") - 0.3, WHITE)])
a, b = b, S("p52")
C("c6-not", a, b, [(GZ, 66.0), (GZ, 45.0)], clock="DAY 2", clockLabel="AFTER THE BURST", rings=[ring("p5", a - 30), ring("p1", a - 30)],
  outlines=roads("mkad"), labels=[L(off(GZ, 0, 0), "IT HAS NOT HAPPENED", a + 0.1, WHITE)])

CARD("end", "endslate", S("p52"), END, "", title="Full nuclear war", line="Minute by minute, from the first launch to what is left.", drift=True)

# ------------------------------------------------------------------ Short 1: a 9:16 framing of the same shots
# (CITY_ZOOM 0.8 applies on top: 90 km here shows 72 x 128 km, inside the 238 x 134 km tile)
SC = [37.6, 55.94]                        # north of the sites' middle: Sofrino stays clear of the title band
BIG_HALOS = [halo(p, 2.2) for _, p in SITES]


def short1(sid, c0, w0, c1, w1, labels):
    """each shot gets its own framing so the picture visibly changes (final-gate hold, 2026-12-29)"""
    s = next(x for x in shots if x["id"] == sid)
    d = round(s["end"] - s["start"], 2)
    cam = [{"t": 0, "center": c0, "widthKm": w0}, {"t": d, "center": c1, "widthKm": w1}]
    labs = []
    for at, text, t, color in labels:
        lab = L(at, text, None, color)
        if t is not None:
            lab["t"] = round(max(0.0, min(t - s["start"], d - 1.5)), 2)
        labs.append(lab)
    s["short"] = {"view": {"center": c0, "widthKm": w0}, "camera": cam, "roadTone": 1.9, "outlines": roads("mkad") + BIG_HALOS,
                  "sites": [dot(p, None, AMBER) for _, p in SITES] + [dot(RADAR, None, WHITE)], "labels": labs,
                  "legend": None, "source": None, "caption": None}


SITE = dict(SITES)
ALL = [37.6, 55.9]                        # the whole ring
NORTH, WEST, EAST = [37.74, 56.08], [37.42, 55.72], [37.74, 55.69]
HI, LO = [37.6, 55.99], [37.6, 55.74]
short1("s1-hook", SC, 90.0, ALL, 74.0, [(GZ, "MOSCOW", None, WHITE), (HI, "NUCLEAR-ARMED SHIELD", W("p07", "armed"), AMBER)])
short1("s1-loop", ALL, 82.0, NORTH, 40.0, [(SITE["SOFRINO"], "SOFRINO SITE", None, AMBER), (off(NORTH, 0, -7), "HOW MANY MISSILES?", S("p07") + 4.5, YELLOW)])
short1("c1-a135", ALL, 86.0, ALL, 70.0, [(p, n, None, AMBER) for n, p in SITES if n in ("SOFRINO", "KOROLEV", "SKHODNYA")] + [(GZ, "A-135 SHIELD", W("p08", "a-135"), WHITE)])
short1("c1-five", GZ, 46.0, ALL, 90.0, [(GZ, "MOSCOW", None, WHITE), (HI, "AT FIVE SITES", None, AMBER)])
short1("c1-10kt", WEST, 82.0, WEST, 74.0, [(SITE["VNUKOVO"], "VNUKOVO SITE", None, AMBER), (SITE["SKHODNYA"], "SKHODNYA SITE", None, AMBER),
                                          (GZ, "EACH: ABOUT 10 KT", W("p08", "ten") - 0.3, YELLOW)])
short1("c1-near", EAST, 76.0, EAST, 86.0, [(SITE["KOROLEV"], "KOROLEV SITE", None, AMBER), (SITE["LYTKARINO"], "LYTKARINO SITE", None, AMBER),
                                           (GZ, "NEAR MOSCOW ITSELF", W("p08", "explosions"), ORANGE)])
short1("s1-rehook", SC, 90.0, ALL, 76.0, [(HI, "NOT FOR A LARGE ATTACK", W("p09", "never"), YELLOW), (LO, "TODAY: NOT PUBLIC", W("p09", "today") - 0.3, MUTED)])
short1("c1-estimate", NORTH, 56.0, NORTH, 38.0, [(RADAR, "DON-2N RADAR", None, WHITE), (off(NORTH, 0, -5), "OLD SOVIET ESTIMATE", W("p09", "soviet") - 0.4, WHITE),
                                                (off(NORTH, 0, -10), "EVEN FULLY LOADED", W("p09", "fully") - 0.3, AMBER)])
for s in shots:
    if s["type"] == "city" and S("p31") - 0.1 <= s["start"] < S("p35"):
        s.setdefault("short", {})["roadTone"] = 1.5
    if s["type"] == "city" and S("p43") - 0.1 <= s["start"] < S("p46"):
        s.setdefault("short", {})["roadTone"] = 1.6

# ------------------------------------------------------------------ clocks never run backwards
# Each T clock is a waypoint ("by here the story is at least this far"). Between waypoints the clock ticks at the rate
# that reaches the next one, never faster than real time, and each shot starts where the previous one stopped.
def secs(c):
    m = re.fullmatch(r"T([+-])(\d\d):(\d\d)", c)
    return (1 if m[1] == "+" else -1) * (int(m[2]) * 60 + int(m[3])) if m else None


def fmt(v):
    n = int(abs(v))
    return f"T{'+' if v >= 0 else '-'}{n // 60:02d}:{n % 60:02d}"


for label in ("BEFORE THE FLASH", "SINCE LAUNCH", "AFTER THE BURST"):
    grp = [s for s in shots if secs(s.get("clock", "")) is not None
           and (s["clockLabel"] == label or (label == "BEFORE THE FLASH" and secs(s["clock"]) < 0))]
    anchors, top = [], -10 ** 9
    for s in grp:
        if secs(s["clock"]) > top:
            top = secs(s["clock"])
            anchors.append((s["start"], top))
    now = None
    for s in grp:
        nxt = next(((t, v) for t, v in anchors if t > s["start"] + 0.01), None)
        here = max(v for t, v in anchors if t <= s["start"] + 0.01)
        start = here if now is None else max(now, here)
        rate = 1.0 if nxt is None else max(0.0, min(1.0, (nxt[1] - start) / (nxt[0] - s["start"])))
        rate = int(rate * 1000) / 1000
        s["clock"], s["clockRate"] = fmt(start), rate
        d = s["end"] - s["start"]
        now = secs(fmt(start)) + rate * d if start >= 0 else -int(abs(secs(fmt(start))) - rate * d)
# Short 2 counts from its own flash
s2 = [s for s in shots if S("p31") - 0.1 <= s["start"] < S("p35") and secs(s.get("clock", "")) is not None]
for s in s2:
    s.setdefault("short", {})["clock"] = fmt(secs(s["clock"]) - secs(s2[0]["clock"]))

# ------------------------------------------------------------------ audio, banner, episode
# s2 first frame: the Short opens on the fireball, not on a blank white frame, so this flash starts 0.45 s "earlier"
hook2 = next(s for s in shots if s["id"] == "s2-hook")
hook2["flashT"] = -0.45
booms = sorted(round(s["start"] + s["flashT"], 2) for s in shots if s.get("flashT") is not None and s["flashT"] >= 0)
b0 = round(min(FL + 0.07 - 0.3, W("p01", "simulation") - 0.3), 2)
S3 = S("p43")
episode = {"slug": EP.name, "fps": 60, "width": 1920, "height": 1080, "durationSeconds": END,
           "narration": f"episodes/{EP.name}/narration.wav",
           "banner": {"start": b0, "end": round(b0 + 3.5, 2), "line": "BUILT FROM PUBLISHED MODELS"},
           "musicPlan": [
               {"src": "bed_tense.mp3", "from": 0, "to": S("p05") + 1, "loop": [3, 92], "gain_db": -15},
               {"src": "bed.mp3", "from": S("p05") - 1, "to": S("p17") + 1, "loop": [2, 174], "gain_db": -17},
               {"src": "bed_tense.mp3", "from": S("p17") - 1, "to": S3 + 0.3, "loop": [3, 92], "gain_db": -15},
               # s3 first_sound: drop to near silence
               {"src": "bed_tense.mp3", "from": S3 - 0.3, "to": S3 + 3.3, "loop": [3, 92], "gain_db": -36},
               {"src": "bed_tense.mp3", "from": S3 + 2.8, "to": END, "loop": [3, 92], "gain_db": -15},
           ],
           "sfxPlan": [{"src": "impact.mp3", "t": round(s["start"] + 0.15, 2), "gain_db": -10} for s in shots if s["type"] == "chapter"]
                    + [{"src": "radar.mp3", "t": round(S1A, 2), "gain_db": -9}]
                    + [{"src": "boom.mp3", "t": t, "gain_db": -5} for t in booms]
                    + [{"src": "boom.mp3", "t": round(S("p31"), 2), "gain_db": -5}],
           "attribution": "Maps: Natural Earth (public domain); OpenStreetMap contributors (ODbL) via OpenFreeMap, OpenMapTiles and the Overpass API. Imagery: NASA Blue Marble and Black Marble. Narration: AI-generated.",
           "shots": shots}
for s in shots:
    for key in ("markers", "cities"):
        for m in s.get(key, []):
            if m.get("label") is None:
                m.pop("label", None)
(EP / "episode.json").write_text(json.dumps(episode, indent=1, ensure_ascii=False), encoding="utf-8")
prev = 0
for s in shots:
    flag = "" if abs(s["start"] - prev) < 0.01 else f"  <-- gap/overlap {s['start'] - prev:+.2f}"
    dur = s["end"] - s["start"]
    flag += "  <-- SHORT" if dur < 1.5 else ""
    flag += "  <-- LONG" if dur > (8 if s["start"] < 90 else 17) and s["type"] != "endslate" else ""
    print(f"{s['id']:16} {s['type']:9} {s['start']:7.1f} {s['end']:7.1f} {dur:5.1f}{flag}")
    prev = s["end"]
print(len(shots), "shots,", END, "s")
