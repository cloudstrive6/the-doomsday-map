"""Director pass for episode 022: builds episode.json from narration/timing.json, words.json and scenario.computed.json.

Run from the studio root:  python -m studio shotlist 022-tsar-bomba-london-tokyo-new-york
Payoff first: the 50 Mt air burst over central London (flash on "goes", under the banner), then the bomb falling, the 1961 test
(real data), Castle Bravo and the treaty (real history), the three cities, ring by ring on New York, and the day after.
Actors: the weapon is Soviet (amber), US and NATO blue, red only for strikes and SIMULATION, yellow for the W88-class comparison.
All times are absolute seconds.
"""
import json
import math
from pathlib import Path

EP = Path(__file__).parent
timing = json.load(open(EP / "narration" / "timing.json", encoding="utf-8"))
sc = json.load(open(EP / "scenario.computed.json", encoding="utf-8"))
WORDS = json.load(open(EP / "narration" / "words.json", encoding="utf-8")) if (EP / "narration" / "words.json").exists() else []
U = {u["id"]: u for u in timing["units"]}
RED, TEAL, AMBER, ORANGE, WHITE, YELLOW, BLUE = "#FF3B3B", "#3ED6C8", "#F2B01E", "#FF7A1A", "#FFFFFF", "#FFD23F", "#6EA8FF"
SUN = sc["sun"]
TOTAL = timing["total_seconds"]
END = round(max(w["end"] for w in WORDS if not w["word"].startswith("[")) + 10, 2)


def S(pid):
    return U[pid]["start"]


def W(pid, word, nth=1):
    """Start time of the nth spoken occurrence of `word` in paragraph pid (falls back to proportional time)."""
    word = word.strip(".,;:?!\"").lower()
    hits = [w for w in WORDS if w["unit"] == pid and w["word"].strip(".,;:?!\"").lower() == word]
    if len(hits) >= nth:
        return round(hits[nth - 1]["start"] - 0.15, 3)
    u = U[pid]
    words = u["text"].split()
    cand = [i for i, w in enumerate(words) if w.strip(".,;:?!\"").lower() == word]
    if len(cand) < nth:
        raise SystemExit(f"W: no word {word!r} #{nth} in {pid}: {[h['word'] for h in WORDS if h['unit'] == pid][:80]}")
    return round(u["start"] + u["duration"] * cand[nth - 1] / len(words), 3)


KMY = 111.0


def offp(c, dx, dy):
    """c moved dx km east and dy km north"""
    return [round(c[0] + dx / (111.32 * math.cos(math.radians(c[1]))), 5), round(c[1] + dy / KMY, 5)]


def hl(iso, color, a=0.10):
    r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
    return {"iso": iso, "color": color, "fill": f"rgba({r},{g},{b},{a})"}


def cl(iso, text, color):
    return {"iso": iso, "text": text, "color": color}


shots = []


def add(**k):
    shots.append(k)


def tl(a, t):
    return round(max(0.05, t - a), 2)


def fixt(a, b, kw):
    for key in ("labels", "cities", "rings", "zones"):
        for it in kw.get(key, []):
            if "t" in it:
                it["t"] = tl(a, it["t"])
            if key == "labels" and len(it["text"]) > 30:
                print("LONG LABEL", len(it["text"]), it["text"])
    for it in kw.get("lines", []):
        for f in ("t0", "t1"):
            if f in it:
                it[f] = tl(a, it[f])
    for s in kw.get("ships", []):
        if "t" in s:
            s["t"] = tl(a, s["t"])
        s["t0"] = round(max(0, s.get("t0", a) - a), 2)
        s["t1"] = round(max(0.2, s.get("t1", b) - a), 2)
        if "sunkAt" in s:
            s["sunkAt"] = tl(a, s["sunkAt"])
    if "plume" in kw:
        kw["plume"]["t0"] = round(kw["plume"]["t0"] - a, 2)
        kw["plume"]["t1"] = round(kw["plume"]["t1"] - a, 2)
    if "burst" in kw:
        kw["burst"]["t"] = round(kw["burst"]["t"] - a, 2)
    return kw


def keys_of(a, b, keys):
    out = []
    for t, c, w in keys:
        tt = 0 if t == "s" else (round(b - a, 2) if t == "e" else round(t - a, 2))
        out.append({"t": tt, "center": c, "widthKm": w})
    return out


def ZM(a, b, c0, w0, c1, w1, step=4.4):
    """camera keys from (c0, w0) to (c1, w1), a key about every `step` seconds"""
    n = max(1, math.ceil((b - a) / step))
    out = []
    for i in range(n + 1):
        f = i / n
        t = "s" if i == 0 else ("e" if i == n else round(a + (b - a) * f, 2))
        out.append((t, [round(c0[0] + (c1[0] - c0[0]) * f, 4), round(c0[1] + (c1[1] - c0[1]) * f, 4)], round(w0 + (w1 - w0) * f, 1)))
    return out


def ZP(a, b, pts, step=4.6):
    """camera keys along waypoints [(center, widthKm), ...], evenly spaced in time, at least one key every `step` seconds"""
    n = max(len(pts), math.ceil((b - a) / step) + 1)
    out = []
    for i in range(n):
        f = i / (n - 1) * (len(pts) - 1)
        k = min(int(f), len(pts) - 2)
        u = f - k
        (c0, w0), (c1, w1) = pts[k], pts[k + 1]
        t = "s" if i == 0 else ("e" if i == n - 1 else round(a + (b - a) * i / (n - 1), 2))
        out.append((t, [round(c0[0] + (c1[0] - c0[0]) * u, 4), round(c0[1] + (c1[1] - c0[1]) * u, 4)], round(w0 + (w1 - w0) * u, 1)))
    return out


def R(sid, a, b, keys, tag="SIMULATION", **kw):
    ks = keys_of(a, b, keys)
    kw = fixt(a, b, kw)
    add(id=sid, type="region", start=round(a, 3), end=round(b, 3), tag=tag, view={"center": ks[0]["center"], "widthKm": ks[0]["widthKm"]}, camera=ks, **kw)


def G(sid, a, b, keys, tag="SIMULATION", **kw):
    add(id=sid, type="globe", start=round(a, 3), end=round(b, 3), tag=tag, sun=SUN,
        camera=[{"t": round(t - a, 2), "lat": la, "lon": lo, "scale": s} for t, la, lo, s in keys], **kw)


def lb(at, text, t, color=WHITE):
    return {"at": at, "text": text, "color": color, "t": t}


def mk(at, label, t, color=WHITE, kind="dot", size=6):
    d = {"at": at, "kind": kind, "color": color, "size": size}
    if label:
        d["label"] = label
    if t is not None:
        d["t"] = t
    return d


def ln(p0, p1, t0, t1, color=WHITE, label=None, dashed=False, width=3):
    d = {"from": p0, "to": p1, "color": color, "dashed": dashed, "t0": t0, "t1": t1, "width": width}
    if label:
        d["label"] = label
    return d


def ship(path, t0, t1, kind="us", color=BLUE, label=None, size=20, t=None, wake=True):
    d = {"path": path, "t0": t0, "t1": t1, "kind": kind, "color": color, "size": size, "wake": wake}
    if label:
        d["label"] = label
    d["t"] = t if t is not None else t0
    return d


def rg(at, km, t, color=WHITE, label=None, dashed=True):
    d = {"at": at, "km": km, "color": color, "t": t, "dashed": dashed}
    if label:
        d["label"] = label
    return d


def zn(points, t, color=BLUE, label=None, fill=0.12, pulse=False, width=2.4, solid=False):
    d = {"points": points, "color": color, "t": t, "fillOpacity": fill, "strokeWidth": width, "solid": solid}
    if label:
        d["label"] = label
    if pulse:
        d["pulse"] = True
    return d


def lerp(p, q, f):
    f = max(0.0, min(1.0, f))
    return [round(p[0] + (q[0] - p[0]) * f, 5), round(p[1] + (q[1] - p[1]) * f, 5)]


def fly(a, b, p, q, T0, T1, label=None, size=24, color=RED, kind="pla"):
    """a missile on the straight line p->q, launched at T0, arriving at T1; the part of the flight inside [a, b]"""
    fa, fb = (a - T0) / (T1 - T0), (b - T0) / (T1 - T0)
    return ship([lerp(p, q, fa), lerp(p, q, fb)], max(a, T0), min(b, T1), kind, color, label, size, t=max(a, T0) + 0.02)


def cd(a, b, T0, T1, total, label="SINCE LAUNCH"):
    """a ticking flight clock: story seconds of flight at time t go 0 -> total between T0 and T1"""
    def s(t):
        return total * max(0.0, min(1.0, (t - T0) / (T1 - T0)))
    s0, s1 = s(a), s(b)
    v = int(round(s0))
    return {"clock": f"T+{v // 60:02d}:{v % 60:02d}", "clockLabel": label, "clockRate": round(abs(s1 - s0) / (b - a), 2)}


def DAY(n, label="SIMULATED CRISIS"):
    return {"clock": f"DAY {n:02d}", "clockLabel": label}


def chapter(sid, a, dur, kicker, title, tag):
    add(id=sid, type="chapter", start=round(a, 3), end=round(a + dur, 3), tag=tag, kicker=kicker, title=title)
    return round(a + dur, 3)


def stamp(sid, a, b, text, line, color=WHITE, tag="REAL DATA", **kw):
    add(id=sid, type="stamp", start=round(a, 3), end=round(b, 3), tag=tag, text=text, line=line, color=color, **kw)



# ------------------------------------------------------------------ places (lon, lat) and effects (engine only)
ST = {s["id"]: s for s in sc["strikes"]}
FX = ST["new-york-50mt"]["effects"]       # identical for all three cities
FXW = ST["new-york-475kt"]["effects"]     # W88-class comparison
LON, TOK, NYC = [-0.1278, 51.5074], [139.7671, 35.6812], [-73.9855, 40.758]
LON_REL = [ST["london-50mt"]["launch_lon"], ST["london-50mt"]["launch_lat"]]
TOK_REL = [ST["tokyo-50mt"]["launch_lon"], ST["tokyo-50mt"]["launch_lat"]]
NYC_REL = [ST["new-york-50mt"]["launch_lon"], ST["new-york-50mt"]["launch_lat"]]
NZ = [54.5, 73.85]           # Novaya Zemlya test site, approximate
OLENYA = [33.46, 68.15]      # Tu-95 base on the Kola Peninsula (approximate)
BIKINI = [165.5, 11.6]
HIRO = [132.45, 34.39]
LOWMAN = [-74.0113, 40.7075]
HL_US, HL_RU, HL_UK = hl("840", BLUE, 0.10), hl("643", AMBER, 0.08), hl("826", BLUE, 0.10)


def circ(c, km, n=72):
    return [offp(c, km * math.cos(2 * math.pi * i / n), km * math.sin(2 * math.pi * i / n)) for i in range(n)]


def RG(sid, a, b, pts, step=4.6, **kw):
    """region shot, camera waypoints [(center, widthKm), ...] with a key about every `step` s"""
    R(sid, a, b, ZP(a, b, pts, step), **kw)


def CT(sid, a, b, city, gz, pts, rings=(), flash=None, tag="SIMULATION", step=4.6, **kw):
    ks = keys_of(a, b, ZP(a, b, pts, step))
    kw = fixt(a, b, kw)
    rs = [dict(r) for r in rings]
    for r in rs:
        r["t"] = tl(a, r["t"])
        r.setdefault("angle", 225)
    d = dict(id=sid, type="city", start=round(a, 3), end=round(b, 3), tag=tag, city=city, view={"center": ks[0]["center"], "widthKm": ks[0]["widthKm"]}, gz=gz, camera=ks, rings=rs, **kw)
    if flash is not None:
        d["flashT"] = tl(a, flash)
    add(**d)


def fl(c, fx, fy, w, text, t, color=WHITE):
    return lb(offp(c, fx * w, fy * w * 0.56), text, t, color)


def rk(key, t, F=FX):
    d = {"fire": {"km": F["fireball_km"], "label": "FIREBALL", "color": WHITE}, "p20": {"km": F["psi20_km"], "label": "20 PSI", "color": ORANGE},
         "p5": {"km": F["psi5_km"], "label": "5 PSI", "color": RED}, "b": {"km": F["thermal3_km"], "label": "BURNS", "color": AMBER},
         "p1": {"km": F["psi1_km"], "label": "1 PSI", "color": TEAL}}[key]
    d = dict(d)
    d["t"] = t
    return d


def RS(upto, t):
    order = ["fire", "p20", "p5", "b", "p1"]
    return [rk(k, t) for k in order[:order.index(upto) + 1]]


def wr(key, t, label, color=YELLOW, angle=45):
    """W88-class ring (yellow), label given"""
    km = {"fire": FXW["fireball_km"], "p5": FXW["psi5_km"], "b": FXW["thermal3_km"]}[key]
    return {"km": km, "label": label, "color": color, "t": t, "angle": angle}


def G2(sid, a, b, keys, **kw):
    """globe shot, keys (t_abs or 's', lat, lon, scale)"""
    ks = [(0 if t == "s" else round(t - a, 2), la, lo, s) for t, la, lo, s in keys]
    add(id=sid, type="globe", start=round(a, 3), end=round(b, 3), tag=kw.pop("tag", "SIMULATION"), sun=SUN,
        camera=[{"t": t, "lat": la, "lon": lo, "scale": round(s * 1.75)} for t, la, lo, s in ks], **kw)


def num(sid, a, b, value, label, sub=None, color=WHITE, tag="SIMULATION", **kw):
    add(id=sid, type="number", start=round(a, 3), end=round(b, 3), tag=tag, value=value, label=label, sub=sub, color=color, **kw)


NOCLOCK = {"clock": "", "clockLabel": ""}
SRC_T = "Sakharov and Soviet test records; Wikipedia, Tsar Bomba"
SRC_B = "US DOE; NNSA, Castle Bravo"

# ================================================================== Cold open [SIMULATION]
FL = round(W("p01", "goes") + 0.05, 2)             # the flash lands on "goes off"
a, b = 0.0, FL
RG("open-run", a, b, [([1.5, 53.5], 1500), ([-0.1, 51.9], 420)], step=2.6, highlight=[HL_UK], clock="T-01:00", clockLabel="UNTIL THE FLASH", clockRate=round(60 / FL, 1),
   ships=[ship([[3.0, 56.0], LON], 0.0, FL, "ally", AMBER, "TSAR BOMBA-CLASS BOMB", 26)], cities=[mk(LON, "CENTRAL LONDON", 0.3, BLUE, "target", 8)],
   labels=[lb([2.5, 55.2], "NORTH SEA", 0.6, WHITE), lb([-2.5, 53.3], "ENGLAND", 2.2, BLUE)])
a, b = FL, W("p02", "simulation") + 0.3
CT("open-flash", a, b, "london", LON, [(LON, 16.0), (LON, 30.0)], rings=[rk("fire", a + 0.9), rk("p5", a + 2.0)], flash=a + 0.1, clock="T+00:00", clockLabel="THE FLASH", clockRate=1,
   labels=[lb(offp(LON, -9.0, 5.5), "50 MT AIR BURST (SIMULATED)", a + 0.7, WHITE), lb(offp(LON, 4.0, -4.5), "CHARING CROSS", a + 1.5, YELLOW)])
a, b = b, S("p03")
RG("open-notreal", a, b, [([-1.0, 52.5], 700), ([-1.0, 53.5], 1300)], highlight=[HL_UK], clock="T+00:30", clockLabel="THE FLASH", clockRate=1, burst={"at": LON, "t": a - 6.0, "km": 12, "fade": 9},
   cities=[mk(LON, "LONDON", a + 0.3, BLUE, "dot", 8)], labels=[fl([-1.0, 53.0], -0.28, 0.3, 1000, "IT HAS NOT HAPPENED", W("p02", "not"), YELLOW)])
a, b = S("p03"), W("p03", "The")
CT("open-before", a, b, "london", LON, [(LON, 40.0), (LON, 26.0)], clock="T-01:00", clockLabel="ONE MINUTE EARLIER", clockRate=1, caption="One minute earlier.",
   labels=[fl(LON, -0.25, 0.3, 30, "NOTHING HAS CHANGED", W("p03", "nothing"), WHITE), fl(LON, 0.25, -0.3, 30, "WESTMINSTER", a + 2.0, YELLOW)])
a, b = b, W("p03", "bomber")
RG("open-chute", a, b, [(offp(LON, 0, 40), 420), (offp(LON, 0, 10), 200)], highlight=[HL_UK], clock="T-00:20", clockLabel="UNTIL THE FLASH", clockRate=1,
   ships=[ship([offp(LON, 1, 60), offp(LON, 0, 4)], 0.0, b - a, "ally", AMBER, "THE BOMB, ON A PARACHUTE", 24)], cities=[mk(LON, "LONDON", a + 0.3, BLUE, "target", 8)],
   labels=[lb(offp(LON, 60, 35), "ABOUT 4 KM UP", W("p03", "under"), WHITE), lb(offp(LON, -70, -28), "NOTHING BELOW HAS CHANGED", a + 0.5, YELLOW)])
a, b = b, S("p04")
RG("open-bomber", a, b, [(offp(LON, 20, 90), 400), (offp(LON, 60, 120), 640)], clock="T-00:10", clockLabel="UNTIL THE FLASH", clockRate=1,
   ships=[ship([offp(LON, 8, 60), offp(LON, 55, 120)], 0.0, b - a, "ally", AMBER, "THE BOMBER", 26)], labels=[fl(offp(LON, 30, 100), -0.25, 0.3, 500, "ALREADY TURNING AWAY", W("p03", "turning"), YELLOW)])
a, b = S("p04"), W("p04", "But")
CT("open-hiro", a, b, "london", LON, [(LON, 30.0), (LON, 60.0)], rings=[rk("fire", a + 0.5), rk("p5", a + 1.8), rk("p1", a + 3.4)], caption="More than 3,000 times Hiroshima.",
   labels=[fl(LON, -0.28, 0.3, 45, "50 MT = 3,000+ HIROSHIMAS", W("p04", "three"), YELLOW)])
a, b = b, S("p05")
G2("open-three", a, b, [(a, 45, 40, 380), (a + 3.0, 40, 60, 330), (b, 38, 100, 300)], markers=[mk(LON, "LONDON", 0.3, RED, "target", 8), mk(TOK, "TOKYO", 1.4, RED, "target", 8), mk(NYC, "NEW YORK", 2.4, RED, "target", 8)],
   caption="How much of that does a city actually need?")

# ================================================================== Chapter 01 [REAL DATA]
a = chapter("c1-card", S("p05"), 3.7, "CHAPTER 01", "The day it was built", "REAL DATA")
b = W("p05", "climbed") + 0.4
RG("c1-takeoff", a, b, [(offp(OLENYA, 100, 250), 1300), (offp(NZ, -400, -200), 2200)], tag="REAL DATA", source=SRC_T, highlight=[HL_RU], caption="30 October 1961.",
   ships=[ship([OLENYA, NZ], 0.0, b - a + 14, "ally", AMBER, "TU-95 BOMBER", 26)], labels=[lb(offp(OLENYA, 0, -90), "KOLA PENINSULA", a + 0.4, WHITE)])
a, b = b, S("p06")
RG("c1-climb", a, b, [(offp(NZ, -500, -300), 2300), (offp(NZ, -300, -150), 1200)], tag="REAL DATA", source=SRC_T, highlight=[HL_RU],
   ships=[ship([offp(NZ, -820, -450), NZ], 0.0, b - a + 8, "ally", AMBER, "TU-95, 10.5 KM UP", 26)], labels=[lb(offp(NZ, 450, -400), "ARCTIC OCEAN", a + 0.8, WHITE), lb(offp(NZ, -500, 300), "ABOUT 10.5 KM UP", W("p05", "ten"), YELLOW), lb(offp(NZ, -250, -330), "BARENTS SEA", a + 2.0, WHITE)], cities=[mk(NZ, "TEST SITE", a + 1.0, AMBER, "target", 8)])
a, b = S("p06"), W("p06", "odds")
RG("c1-bomb", a, b, [(offp(NZ, -380, -180), 1300), (offp(NZ, -120, -50), 800)], tag="REAL DATA", source=SRC_T, highlight=[HL_RU],
   ships=[ship([offp(NZ, -520, -250), NZ], 0.0, b - a + 4, "ally", AMBER, "TU-95 + THE BOMB", 26)],
   labels=[lb(offp(NZ, -560, -20), "AS LONG AS A SCHOOL BUS", W("p06", "long"), YELLOW), lb(offp(NZ, -330, -300), "BARENTS SEA", a + 1.0, WHITE), lb(offp(NZ, 80, 150), "KARA SEA", a + 2.2, WHITE), lb(offp(NZ, 90, -130), "NOVAYA ZEMLYA", a + 0.5, AMBER)], cities=[mk(NZ, None, a + 0.5, AMBER, "target", 8)])
a, b = b, S("p07")
num("c1-odds", a, b, "50%", "the odds the crew were told of coming home", "as told to the crew", AMBER, "REAL DATA", source=SRC_T)
a, b = S("p07"), W("p07", "burst")
RG("c1-drop", a, b, [(offp(NZ, -60, 20), 420), (NZ, 200)], tag="REAL DATA", source=SRC_T, ships=[ship([offp(NZ, -90, 30), NZ], 0.0, b - a, "ally", AMBER, "FALLING ABOUT A MINUTE", 24)],
   cities=[mk(NZ, "NOVAYA ZEMLYA TEST SITE", a + 0.4, AMBER, "target", 8)], caption="About a minute under a huge parachute.")
a, b = b, W("p08", "cloud")
RG("c1-burst", a, b, [(NZ, 180), (NZ, 260)], tag="REAL DATA", source=SRC_T, burst={"at": NZ, "t": a - 0.0 + 0.1, "km": 4, "fade": 7}, rings=[rg(NZ, 4.0, a + 1.0, WHITE, "FIREBALL: 8 KM WIDE", False)],
   labels=[fl(NZ, -0.28, 0.3, 220, "BURST: ABOUT 4 KM UP", a + 0.8, YELLOW), fl(NZ, 0.3, -0.3, 220, "NOVAYA ZEMLYA", a + 0.3, WHITE)])
a, b = b, W("p08", "flash")
RG("c1-cloud", a, b, [(NZ, 400), (NZ, 1200)], tag="REAL DATA", source=SRC_T, burst={"at": NZ, "t": a - 6.0, "km": 4, "fade": 9}, labels=[fl(NZ, -0.28, 0.3, 700, "CLOUD: ABOUT 65 KM HIGH", a + 0.4, YELLOW), fl(NZ, 0.25, -0.3, 700, "INTO THE STRATOSPHERE", W("p08", "into"), WHITE), fl(NZ, 0.3, 0.3, 700, "KARA SEA", a + 0.1, WHITE), fl(NZ, -0.3, -0.3, 700, "BARENTS SEA", a + 0.2, WHITE)], cities=[mk(NZ, "GROUND ZERO", a + 0.1, AMBER, "target", 8)])
a, b = b, S("p09")
RG("c1-visible", a, b, [(NZ, 1400), (NZ, 3000)], tag="REAL DATA", source=SRC_T, rings=[rg(NZ, 1000, a + 0.4, AMBER, "FLASH SEEN 1,000 KM AWAY", False)], cities=[mk(NZ, None, a, AMBER, "target", 8)])
a, b = S("p09"), W("p09", "Our")
RG("c1-tundra", a, b, [(NZ, 500), (offp(NZ, 0, 20), 800)], tag="REAL DATA", source=SRC_T, cities=[mk(NZ, "EMPTY TUNDRA", a + 0.4, AMBER, "target", 8)], labels=[fl(NZ, -0.28, 0.3, 650, "THE REAL TEST, 1961", a + 1.2, WHITE)])
a, b = b, S("p10")
G2("c1-three", a, b, [(a, 60, 60, 340), (a + 2.5, 52, 10, 320), (b, 45, -10, 300)], markers=[mk(NZ, "1961 TEST", 0.2, AMBER, "target", 8), mk(LON, "LONDON", 1.0, RED, "target", 8), mk(TOK, "TOKYO", 1.8, RED, "target", 8), mk(NYC, "NEW YORK", 2.6, RED, "target", 8)],
   arcs=[{"from": NZ, "to": LON, "t0": 0.8, "t1": 3.0, "color": WHITE}, {"from": NZ, "to": TOK, "t0": 1.4, "t1": 3.6, "color": WHITE}, {"from": NZ, "to": NYC, "t0": 2.0, "t1": 4.2, "color": WHITE}],
   caption="Same size of bomb, three cities.")
a, b = S("p10"), W("p10", "design")
num("c1-50", a, b, "50 MT", "the Soviet figure for the yield", "about 50 megatons of TNT", AMBER, "REAL DATA", source=SRC_T)
a, b = b, W("p10", "lead") - 0.6
add(id="c1-bars", type="bars", start=round(a, 3), end=round(b, 3), tag="REAL DATA", title="TSAR BOMBA: DESIGN AND TEST", sub="Megatons", source=SRC_T,
    bars=[{"label": "DESIGN", "value": 100, "display": "ABOUT 100 MT", "color": WHITE}, {"label": "AS TESTED", "value": 50, "display": "ABOUT 50 MT", "color": AMBER}])
a, b = b, S("p11")
RG("c1-tamper", a, b, [(NZ, 300), (NZ, 600)], tag="REAL DATA", source=SRC_T, burst={"at": NZ, "t": a - 6.0, "km": 4, "fade": 9}, labels=[fl(NZ, -0.28, 0.3, 450, "LEAD TAMPER: LESS FALLOUT", a + 0.3, YELLOW)])
a, b = S("p11"), S("p12")
G2("c1-why", a, b, [(a, 70, 55, 360), (a + 2.5, 66, 50, 460), (b, 60, 48, 560)], tag="REAL DATA", markers=[mk(NZ, "NOVAYA ZEMLYA", 0.3, AMBER, "target", 8)], caption="Why build it, and why has nobody built one since?")

# ================================================================== Chapter 02 [REAL HISTORY]
a = chapter("c2-card", S("p12"), 3.7, "CHAPTER 02", "The bigger-bomb dead end", "REAL HISTORY")
b = W("p12", "Castle") - 0.5
stamp("c2-1954", a, b, "MARCH 1954", "Castle Bravo, Bikini Atoll", BLUE, "REAL HISTORY", source=SRC_B)
a, b = b, W("p12", "two")
RG("c2-bravo", a, b, [(BIKINI, 700), (BIKINI, 300)], tag="REAL HISTORY", source=SRC_B, burst={"at": BIKINI, "t": a + 0.1, "km": 8, "fade": 9}, cities=[mk(BIKINI, "BIKINI ATOLL", a + 0.4, BLUE, "target", 8)],
   labels=[fl(BIKINI, -0.28, 0.3, 500, "CASTLE BRAVO: ABOUT 15 MT", W("p12", "fifteen"), YELLOW)])
a, b = b, S("p13")
num("c2-times", a, b, "2.5 TO 3X", "what its designers predicted", "Castle Bravo's yield", BLUE, "REAL HISTORY", source=SRC_B)
a, b = S("p13"), W("p13", "Japanese")
RG("c2-fallout", a, b, [(BIKINI, 500), (offp(BIKINI, 60, 0), 800)], tag="REAL HISTORY", source=SRC_B, rings=[rg(BIKINI, 76, a + 0.5, AMBER, "7,000 SQ MILES OF FALLOUT", False)],
   cities=[mk(BIKINI, "BIKINI", a + 0.2, BLUE, "dot", 8)])
a, b = b, S("p14")
RG("c2-boat", a, b, [(offp(BIKINI, 70, 0), 700), (offp(BIKINI, 90, 0), 500)], tag="REAL HISTORY", source=SRC_B, rings=[rg(BIKINI, 76, 0.1, AMBER, None, False)],
   ships=[ship([offp(BIKINI, 190, 15), offp(BIKINI, 130, 0)], 0.0, 2.0, "cargo", WHITE, "FISHING BOAT, 80 MILES", 24)], cities=[mk(BIKINI, "BIKINI", a, BLUE, "dot", 8)],
   labels=[fl(offp(BIKINI, 80, 0), -0.28, 0.3, 600, "1 OF 23 CREW DIED", W("p13", "twenty-three"), RED)])
a, b = S("p14"), W("p14", "planner")
RG("c2-surprise", a, b, [(BIKINI, 600), (offp(BIKINI, 300, 100), 900), (BIKINI, 1500)], tag="REAL HISTORY", source=SRC_B, burst={"at": BIKINI, "t": a + 0.3, "km": 8, "fade": 9}, cities=[mk(BIKINI, "BIKINI", a + 0.1, BLUE, "target", 8)],
   rings=[rg(BIKINI, 76, a + 0.8, AMBER, "CASTLE BRAVO: 76 KM", False)],
   labels=[fl(BIKINI, 0.3, 0.3, 700, "A SURPRISE TO ITS BUILDERS", W("p14", "surprises"), YELLOW)])
a, b = b, S("p15")
G2("c2-planner", a, b, [(a, 30, 100, 330), (b, 38, -100, 320)], tag="REAL HISTORY", markers=[mk(BIKINI, "BIKINI", 0.2, BLUE, "dot", 8), mk(LON, None, 0.4, WHITE, "dot", 6), mk(NYC, "A CITY", 0.6, WHITE, "dot", 8)], caption="Not a tool a planner can use on one city.")
a, b = S("p15"), W("p15", "about")
RG("c2-b41", a, b, [([-98.0, 39.0], 5200), ([-98.0, 39.0], 3500)], tag="REAL HISTORY", source="DOE; NNSA; Wikipedia, B41", highlight=[HL_US], countryLabels=[cl("840", "UNITED STATES", BLUE)],
   labels=[lb([-98.0, 33.0], "B41: UP TO 25 MT", a + 1.0, YELLOW)])
a, b = b, W("p15", "soon")
num("c2-500", a, b, "ABOUT 500", "B41 bombs, 1960 to 1962", "up to 25 megatons each", BLUE, "REAL HISTORY", countTo=500, prefix="ABOUT ", source="DOE; NNSA; Wikipedia, B41")
a, b = b, S("p16")
stamp("c2-replaced", a, b, "1960 TO 1962", "Soon replaced by smaller weapons", BLUE, "REAL HISTORY", source="DOE; Wikipedia, B41")
a, b = S("p16"), W("p16", "too")
RG("c2-oneoff", a, b, [(NZ, 500), (NZ, 800)], tag="REAL HISTORY", source=SRC_T, highlight=[HL_RU], cities=[mk(NZ, "TSAR BOMBA TEST SITE", a + 0.3, AMBER, "target", 8)],
   labels=[fl(NZ, -0.28, 0.3, 650, "A ONE-OFF TEST DEVICE", a + 0.5, YELLOW)])
a, b = b, S("p17")
RG("c2-never", a, b, [(NZ, 900), (offp(NZ, -400, -500), 2400)], tag="REAL HISTORY", source=SRC_T, highlight=[HL_RU], labels=[fl(NZ, -0.25, 0.3, 1500, "TOO HEAVY, TOO BIG", W("p16", "heavy"), WHITE), fl(NZ, 0.25, -0.3, 1500, "NEVER DEPLOYED", W("p16", "never"), RED)])
a, b = S("p17"), W("p17", "signed")
stamp("c2-1963", a, b, "AUGUST 1963", "The Partial Test Ban Treaty", WHITE, "REAL HISTORY", source="US State Department, Office of the Historian")
a, b = b, W("p17", "banning")
G2("c2-treaty", a, b, [(a, 50, 0, 270), (b, 50, 40, 300)], tag="REAL HISTORY", highlight=[{"iso": "840", "color": BLUE}, {"iso": "643", "color": AMBER}, {"iso": "826", "color": BLUE}],
   markers=[mk([-77.0, 38.9], "UNITED STATES", 0.2, BLUE, "dot", 8), mk([37.6, 55.75], "SOVIET UNION", 0.8, AMBER, "dot", 8), mk(LON, "BRITAIN", 1.4, BLUE, "dot", 8)])
a, b = b, W("p17", "biggest")
RG("c2-ban", a, b, [([-20.0, 40.0], 9000), ([20.0, 45.0], 12000)], tag="REAL HISTORY", source="US State Department, Office of the Historian", labels=[lb([-30.0, 52.0], "BANNED: IN THE AIR", a + 0.4, WHITE), lb([-10.0, 28.0], "IN SPACE, UNDER WATER", a + 1.8, WHITE)])
a, b = b, S("p18")
RG("c2-last", a, b, [(NZ, 600), (NZ, 1500)], tag="REAL HISTORY", source=SRC_T, burst={"at": NZ, "t": a + 0.1, "km": 6, "fade": 9}, labels=[fl(NZ, -0.28, 0.3, 1000, "AMONG THE LAST OF ITS KIND", a + 1.0, YELLOW)])
a, b = S("p18"), W("p18", "started")
G2("c2-ladder", a, b, [(a, 30, 100, 300), (b, 35, 40, 310)], tag="REAL HISTORY", markers=[mk(NZ, "TSAR BOMBA", 0.2, AMBER, "dot", 8), mk(BIKINI, "CASTLE BRAVO", 0.8, BLUE, "dot", 8)], caption="Bigger and bigger.")
a, b = b, W("p18", "Today's")
add(id="c2-accurate", type="text", start=round(a, 3), end=round(b, 3), tag="REAL HISTORY", lines=["Not bigger", "More and more accurate"])
a, b = b, S("p19")
add(id="c2-bars", type="bars", start=round(a, 3), end=round(b, 3), tag="REAL HISTORY", title="THE LADDER, IN MEGATONS", sub="Largest weapons, tested and fielded", source="DOE; CSIS; Wikipedia; research.md",
    bars=[{"label": "TSAR BOMBA", "value": 50, "display": "50 MT", "color": AMBER}, {"label": "B41 BOMB", "value": 25, "display": "UP TO 25 MT", "color": BLUE}, {"label": "CASTLE BRAVO", "value": 15, "display": "ABOUT 15 MT", "color": BLUE},
          {"label": "W88-CLASS", "value": 1.5, "display": "475 KT", "color": YELLOW}])
a, b = S("p19"), W("p19", "So")
G2("c2-none", a, b, [(a, 20, 0, 260), (b, 20, 120, 280)], tag="REAL HISTORY", caption="No country has a bomb this size.")
a, b = b, W("p19", "hundred")
num("c2-3x", a, b, "3X", "more than Castle Bravo", None, BLUE, "REAL HISTORY", source=SRC_B)
a, b = b, S("p20")
num("c2-105x", a, b, "ABOUT 100X", "a W88-class warhead", "475 kilotons", YELLOW, "REAL HISTORY", source="CSIS; Wikipedia, W88")

# ================================================================== Chapter 03 [SIMULATION]
a = chapter("c3-card", S("p20"), 3.7, "CHAPTER 03", "One bomb, three cities", "SIMULATION")
b = W("p20", "One")
G2("c3-notwar", a, b, [(a, 40, 20, 250), (b, 40, 60, 260)], caption="Not a war. No country is named.", markers=[mk(LON, None, 0.2, RED, "target", 8)])
a, b = b, S("p21")
G2("c3-hyp", a, b, [(a, 45, 40, 330), (a + 3.5, 40, 80, 300), (b, 40, 120, 300)], markers=[mk(LON, "LONDON", 0.3, RED, "target", 8), mk(TOK, "TOKYO", 1.5, RED, "target", 8), mk(NYC, "NEW YORK", 2.7, RED, "target", 8)], caption="One hypothetical weapon: the Tsar Bomba as tested.")
a, b = S("p21"), S("p22")
G2("c3-cases", a, b, [(a, 50, -60, 300), (a + 1.8, 38, 140, 280)], markers=[mk(LON, "CASE 1", 0.2, RED, "target", 8), mk(TOK, "CASE 2", 1.0, RED, "target", 8), mk(NYC, "CASE 3", 1.8, RED, "target", 8)], caption="Three separate cases.")
a, b = S("p22"), W("p22", "Delivery") 
G2("c3-50", a, b, [(a, 50, -20, 300), (a + 2.2, 45, 20, 330), (b, 40, 60, 300)], markers=[mk(NZ, "50 MT: AN AIR BURST, AS IN 1961", 0.3, RED, "target", 8)], caption="50 MT, exploded in the air.")
a, b = b, W("p22", "every")
RG("c3-rel1", a, b, [(offp(LON, 100, 300), 1600), (offp(LON, 20, 200), 700)], clock="", clockLabel="", ships=[ship([LON_REL, LON], 0.0, b - a, "ally", AMBER, "DELIVERY: SIMULATED", 26)], cities=[mk(LON_REL, "RELEASE POINT: AN ASSUMPTION", a + 0.5, RED, "dot", 8), mk(LON, "LONDON", a + 0.9, BLUE, "target", 8)])
a, b = b, S("p23")
G2("c3-rel3", a, b, [(a, 45, 40, 300), (a + 2.5, 40, 100, 270), (b, 40, -20, 240)], markers=[mk(LON_REL, "ASSUMED", 0.2, RED, "dot", 8), mk(TOK_REL, "ASSUMED", 0.6, RED, "dot", 8), mk(NYC_REL, "ASSUMED", 1.0, RED, "dot", 8)], caption="Every release point is marked as an assumption.")
a, b = S("p23"), W("p23", "Tokyo")
CT("c3-gz-lon", a, b, "london", LON, [(LON, 14.0), (LON, 8.0)], labels=[fl(LON, -0.28, 0.3, 11, "LONDON: CHARING CROSS", a + 0.4, YELLOW)])
a, b = b, W("p23", "New")
CT("c3-gz-tok", a, b, "tokyo", TOK, [(TOK, 14.0), (TOK, 8.0)], labels=[fl(TOK, -0.28, 0.3, 11, "TOKYO: TOKYO STATION", a + 0.4, YELLOW)])
a, b = b, S("p24")
CT("c3-gz-nyc", a, b, "new-york", NYC, [(NYC, 14.0), (NYC, 8.0)], labels=[fl(NYC, -0.28, 0.3, 11, "NEW YORK: TIMES SQUARE", a + 0.4, YELLOW)])
a, b = S("p24"), W("p24", "Tokyo")
CT("c3-pop-lon", a, b, "london", LON, [(LON, 40.0), (LON, 60.0)], source="ONS; GLA", labels=[fl(LON, -0.28, 0.3, 50, "GREATER LONDON: ABOUT 9 MILLION", a + 0.5, BLUE)])
a, b = b, W("p24", "New")
CT("c3-pop-tok", a, b, "tokyo", TOK, [(TOK, 40.0), (TOK, 60.0)], source="Tokyo Metropolitan Government", labels=[fl(TOK, -0.28, 0.3, 50, "TOKYO: ABOUT 14 MILLION", a + 0.5, WHITE)])
a, b = b, S("p25")
CT("c3-pop-nyc", a, b, "new-york", NYC, [(NYC, 40.0), (NYC, 60.0)], source="US Census Bureau", labels=[fl(NYC, -0.28, 0.3, 50, "NYC: ABOUT 8.5 MILLION", a + 0.5, BLUE)])
a, b = S("p25"), W("p25", "What")
CT("c3-same1", a, b, "new-york", NYC, [(NYC, 30.0), (NYC, 60.0)], rings=[rk("fire", a + 0.5), rk("p5", a + 2.0)], labels=[fl(NYC, -0.28, 0.3, 45, "THE SAME RINGS", a + 0.8, YELLOW)], caption="The engine ignores buildings and terrain.")
a, b = b, S("p26")
CT("c3-same2", a, b, "london", LON, [(LON, 50.0), (LON, 75.0)], rings=[rk("fire", a - 3), rk("p5", a - 3)], labels=[fl(LON, -0.28, 0.3, 62, "WHAT IS INSIDE THEM CHANGES", a + 0.4, YELLOW)])
a, b = S("p26"), W("p26", "cities")
RG("c3-weapon", a, b, [(NZ, 500), (NZ, 800)], highlight=[HL_RU], cities=[mk(NZ, "THE WEAPON: REAL HISTORY", a + 0.4, AMBER, "target", 8)], tag="REAL HISTORY", source=SRC_T)
a, b = b, S("p27")
G2("c3-ours", a, b, [(a, 45, 40, 300), (b, 40, 100, 280)], markers=[mk(LON, "OURS", 0.2, RED, "target", 8), mk(TOK, "OURS", 0.8, RED, "target", 8), mk(NYC, "OURS", 1.4, RED, "target", 8)], caption="The cities, the targets and the delivery are ours.")
a, b = S("p27"), W("p27", "numbers")
RG("c3-1961", a, b, [(NZ, 500), (NZ, 300)], highlight=[HL_RU], tag="REAL HISTORY", source=SRC_T, cities=[mk(NZ, "TESTED: 30 OCTOBER 1961", a + 0.4, AMBER, "target", 8)])
a, b = b, W("p27", "Everything")
add(id="c3-real", type="text", start=round(a, 3), end=round(b, 3), tag="REAL HISTORY", lines=["The weapon: real history", "Everything else: our choice, marked as one"])
a, b = b, S("p28")
G2("c3-choice", a, b, [(a, 45, -40, 300), (a + 2.0, 40, 70, 290), (b, 38, 150, 290)], markers=[mk(LON_REL, "LONDON RELEASE: ASSUMED", 0.3, YELLOW, "dot", 8), mk(NYC_REL, "NEW YORK RELEASE: ASSUMED", 0.9, YELLOW, "dot", 8), mk(TOK_REL, "TOKYO RELEASE: ASSUMED", 1.6, YELLOW, "dot", 8)])
a, b = S("p28"), S("p29")
CT("c3-first", a, b, "new-york", NYC, [(NYC, 30.0), (NYC, 20.0)], rings=[rk("fire", a + 0.5)], flash=None, caption="So what does the first ring look like?")

# ================================================================== Chapter 04 [SIMULATION]
a = chapter("c4-card", S("p29"), 3.7, "CHAPTER 04", "The three cities, one after another", "SIMULATION")
b = W("p29", "bursts") - 0.1
RG("c4-lon-sea", a, b, [(offp(LON_REL, -150, -180), 1500), (offp(LON, 20, 120), 700)], highlight=[HL_UK], clock="12:00", clockLabel="LONDON TIME", clockRate=0,
   ships=[ship([LON_REL, LON], 0.0, b - a, "ally", AMBER, "RELEASE POINT: NORTH SEA", 26)], cities=[mk(LON, "LONDON", a + 0.3, BLUE, "target", 8)])
a, b = b, S("p31")
CT("c4-lon-flash", a, b, "london", LON, [(LON, 22.0), (LON, 30.0), (LON, 16.0), (LON, 24.0)], rings=[rk("fire", a + 0.8)], flash=a + 0.1, clock="T+00:00", clockLabel="THE FLASH", clockRate=1, step=3.4,
   labels=[fl(LON, -0.28, 0.3, 26, "BURST OVER CHARING CROSS", a + 0.5, YELLOW), fl(LON, -0.28, 0.3, 20, "FIREBALL: 9 KM ACROSS", W("p30", "nine"), WHITE), fl(LON, 0.28, -0.3, 20, "CHARING CROSS AT ITS CENTRE", W("p30", "Charing"), YELLOW)])
a, b = S("p31"), W("p31", "Same")
RG("c4-tok-sea", a, b, [(offp(TOK_REL, -300, 100), 1800), (offp(TOK, 100, 30), 800)], clock="21:00", clockLabel="TOKYO TIME", clockRate=0, ships=[ship([TOK_REL, TOK], 0.0, b - a, "ally", AMBER, "RELEASE POINT: PACIFIC", 26)],
   cities=[mk(TOK, "TOKYO", a + 0.3, WHITE, "target", 8)], labels=[lb(offp(TOK_REL, -100, 120), "PACIFIC OCEAN", a + 0.8, WHITE)])
a, b = b, S("p32")
CT("c4-tok-flash", a, b, "tokyo", TOK, [(TOK, 22.0), (TOK, 30.0), (TOK, 18.0)], rings=[rk("fire", a + 0.9)], flash=a + 0.1, clock="T+00:00", clockLabel="THE FLASH", clockRate=1, labels=[fl(TOK, -0.28, 0.3, 24, "TOKYO STATION: NIGHT", a + 0.5, YELLOW), fl(TOK, 0.28, -0.3, 24, "THE FLASH LIGHTS A DARK CITY", W("p31", "lights"), WHITE)])
a, b = S("p32"), W("p32", "rings")
G2("c4-sun", a, b, [(a, 40, 70, 280), (b, 40, 70, 300)], markers=[mk(LON, "LONDON: NOON", 0.2, WHITE, "dot", 8), mk(TOK, "TOKYO: NIGHT", 1.0, WHITE, "dot", 8)], caption="The engine does not care about the hour.")
a, b = b, W("p32", "Only")
CT("c4-tok-rings", a, b, "tokyo", TOK, [(TOK, 70.0), (TOK, 80.0)], rings=[rk("fire", a - 3), rk("p5", a + 0.6)], labels=[fl(TOK, -0.28, 0.3, 75, "NIGHT: THE SAME RINGS", a + 0.4, YELLOW)])
a, b = b, S("p33")
CT("c4-lon-rings", a, b, "london", LON, [(LON, 70.0), (LON, 80.0)], rings=[rk("fire", a - 3), rk("p5", a - 3)], labels=[fl(LON, -0.28, 0.3, 75, "NOON: THE SAME RINGS", a + 0.4, YELLOW)])
a, b = S("p33"), W("p33", "ground")
RG("c4-nyc-sea", a, b, [(offp(NYC_REL, -700, 0), 2400), (offp(NYC, 250, 0), 900)], clock="09:00", clockLabel="NEW YORK TIME", clockRate=0, ships=[ship([NYC_REL, NYC], 0.0, b - a, "ally", AMBER, "RELEASE POINT: NORTH ATLANTIC", 26)],
   cities=[mk(NYC, "NEW YORK", a + 0.3, BLUE, "target", 8)])
a, b = b, S("p34")
CT("c4-nyc-flash", a, b, "new-york", NYC, [(NYC, 22.0), (NYC, 30.0), (offp(NYC, -3, -6), 24.0)], rings=[rk("fire", a + 0.9)], flash=a + 0.1, clock="T+00:00", clockLabel="THE FLASH", clockRate=1, step=3.4,
   labels=[fl(NYC, -0.28, 0.3, 26, "TIMES SQUARE", a + 0.5, YELLOW), lb(LOWMAN, "LOWER MANHATTAN: LAST TIME", W("p33", "Lower"), TEAL)])
a, b = S("p34"), W("p34", "Engine")
CT("c4-midtown", a, b, "new-york", NYC, [(NYC, 20.0), (NYC, 14.0), (NYC, 22.0)], rings=[rk("fire", a - 3)], labels=[fl(NYC, -0.35, 0.0, 16, "HUDSON", W("p34", "Hudson"), WHITE), fl(NYC, 0.35, 0.0, 16, "EAST RIVER", W("p34", "East"), WHITE), fl(NYC, 0.0, 0.3, 16, "MIDTOWN", a + 0.3, YELLOW)])
a, b = b, S("p35")
CT("c4-samecircle", a, b, "new-york", NYC, [(NYC, 30.0), (NYC, 50.0)], rings=[rk("fire", a - 3), rk("p5", a + 1.2)], labels=[fl(NYC, -0.28, 0.3, 40, "THE SAME CIRCLE IN ALL THREE", a + 0.5, YELLOW)])
a, b = S("p35"), W("p35", "Three")
CT("c4-first", a, b, "new-york", NYC, [(NYC, 20.0), (NYC, 34.0), (NYC, 50.0)], rings=[rk("fire", a - 3)], labels=[fl(NYC, -0.28, 0.3, 30, "WIDER THAN MOST NEIGHBOURHOODS", a + 0.4, YELLOW), fl(NYC, 0.28, -0.3, 30, "ONLY THE FIRST RING", W("p35", "only"), RED)])
a, b = b, W("p35", "Now")
G2("c4-three", a, b, [(a, 45, 20, 300), (b, 40, -40, 280)], markers=[mk(LON, "LONDON", 0.2, RED, "target", 8), mk(TOK, "TOKYO", 0.8, RED, "target", 8), mk(NYC, "NEW YORK", 1.4, RED, "target", 8)], caption="Three cities, three maps, one set of numbers.")
a, b = b, S("p36")
CT("c4-now", a, b, "new-york", NYC, [(NYC, 40.0), (NYC, 70.0)], rings=RS("p5", a + 0.3)[:1] + [rk("p5", a + 1.2)], labels=[fl(NYC, -0.28, 0.3, 55, "NOW: RING BY RING", a + 0.3, YELLOW)])

# ================================================================== Chapter 05 [SIMULATION]
a = chapter("c5-card", S("p36"), 3.7, "CHAPTER 05", "One warhead, ring by ring", "SIMULATION")
b = S("p37")
CT("c5-fire", a, b, "new-york", NYC, [(NYC, 16.0), (NYC, 12.0), (NYC, 20.0)], rings=[rk("fire", a + 0.6)], flash=a + 0.1, labels=[fl(NYC, -0.28, 0.3, 14, "THE FIREBALL, TO SCALE", W("p36", "four"), WHITE), fl(NYC, 0.28, -0.3, 14, "EVERYTHING INSIDE IS GONE", W("p36", "Everything"), RED)])
a, b = S("p37"), S("p38")
CT("c5-20psi", a, b, "new-york", NYC, [(NYC, 20.0), (NYC, 16.0), (NYC, 30.0)], rings=[rk("fire", a - 3), rk("p20", a + 0.7)], labels=[fl(NYC, 0.28, 0.3, 18, "HEAVIEST BLAST DAMAGE", a + 0.8, ORANGE), fl(NYC, -0.28, -0.3, 24, "FEW STRUCTURES SURVIVE", W("p37", "Few"), RED)])
a, b = S("p38"), W("p38", "That")
CT("c5-5psi", a, b, "new-york", NYC, [(NYC, 40.0), (NYC, 66.0)], rings=[rk("fire", a - 3), rk("p20", a - 3), rk("p5", a + 1.2)], labels=[fl(NYC, 0.28, 0.3, 52, "HEAVY DAMAGE, MOST BUILDINGS", a + 1.4, RED)], clock="", clockLabel="")
a, b = b, S("p39")
num("c5-1955", a, b, "1,955 KM²", "inside the 5 PSI ring", "about 1,955 square kilometres", RED, "SIMULATION")
a, b = S("p39"), S("p40")
CT("c5-burn", a, b, "new-york", NYC, [(NYC, 90.0), (NYC, 126.0), (NYC, 150.0)], rings=RS("p5", a - 3) + [rk("b", a + 0.8)], labels=[fl(NYC, 0.0, 0.3, 100, "SEVERE BURNS", a + 1.0, AMBER), fl(NYC, 0.0, -0.34, 140, "HAZE AND BUILDINGS CHANGE THIS", W("p39", "Haze"), YELLOW)])
a, b = S("p40"), S("p41")
CT("c5-1psi", a, b, "new-york", NYC, [(NYC, 110.0), (NYC, 130.0), (NYC, 150.0)], rings=RS("b", a - 3) + [rk("p1", a + 0.8)], labels=[fl(NYC, 0.0, 0.34, 130, "LIGHT DAMAGE", a + 1.2, TEAL), fl(NYC, 0.0, -0.34, 140, "AT THAT RANGE, WINDOWS BREAK", W("p40", "windows"), YELLOW)])
a, b = S("p41"), W("p41", "kilotons")
CT("c5-compare0", a, b, "new-york", NYC, [(NYC, 60.0), (NYC, 36.0)], rings=[rk("p5", a + 0.2)], labels=[fl(NYC, -0.28, 0.3, 48, "NOW A SMALLER WARHEAD", a + 1.0, YELLOW), fl(NYC, 0.28, -0.3, 48, "TIMES SQUARE: SAME GROUND ZERO", a + 0.4, WHITE)])
a, b = b, W("p41", "This")
CT("c5-bars", a, b, "new-york", NYC, [(offp(NYC, 4, 2), 22.0), (offp(NYC, -3, -1), 40.0), (offp(NYC, 0, 6), 70.0)], rings=[rk("p5", a + 0.2), wr("p5", a + 0.9, "W88-CLASS: 475 KT")], labels=[fl(NYC, -0.28, 0.3, 30, "50 MT BOMB: 50,000 KT", a + 1.0, RED), fl(NYC, 0.28, -0.3, 30, "TIMES SQUARE, BOTH", a + 0.4, WHITE)], caption="Same ground zero.", step=2.4)
a, b = b, S("p42")
CT("c5-notsecond", a, b, "new-york", NYC, [(NYC, 16.0), (NYC, 12.0)], rings=[wr("fire", a + 0.4, "W88: FIREBALL", WHITE), wr("p5", a + 1.2, "W88: 5 PSI")], labels=[fl(NYC, -0.28, 0.3, 14, "A SCALE COMPARISON", a + 0.6, YELLOW), fl(NYC, 0.28, -0.3, 14, "NOT A SECOND ATTACK", a + 2.0, WHITE)])
a, b = S("p42"), W("p42", "But")
CT("c5-105", a, b, "new-york", NYC, [(NYC, 30.0), (offp(NYC, 3, 1), 18.0), (offp(NYC, -2, -1), 40.0)], rings=[wr("p5", a + 0.3, "W88: 5 PSI")], labels=[fl(NYC, -0.28, 0.3, 24, "105X LESS ENERGY", a + 0.4, YELLOW), fl(NYC, 0.28, -0.3, 24, "475 KT AGAINST 50 MT", a + 1.6, WHITE)], step=2.4)
a, b = b, W("p42", "its", 2)
CT("c5-5vs5", a, b, "new-york", NYC, [(NYC, 60.0), (NYC, 30.0), (NYC, 56.0)], rings=[rk("p5", a + 0.3), wr("p5", a + 1.2, "W88: 5 PSI")], labels=[fl(NYC, -0.28, 0.3, 45, "THE 50 MT BOMB", a + 0.5, RED)])
a, b = b, S("p43")
CT("c5-burnvs", a, b, "new-york", NYC, [(NYC, 120.0), (NYC, 90.0), (NYC, 130.0)], rings=[rk("b", a + 0.3), wr("b", a + 1.4, "W88: BURNS"), rk("p5", a - 3)], labels=[fl(NYC, 0.0, 0.34, 100, "THE 50 MT BOMB", a + 0.5, AMBER)])
a, b = S("p43"), W("p43", "under")
CT("c5-100x", a, b, "new-york", NYC, [(offp(NYC, 6, 4), 90.0), (offp(NYC, -4, -3), 60.0), (NYC, 110.0)], rings=[rk("p5", a + 0.3), wr("p5", a + 1.0, "W88: 5 PSI")], labels=[fl(NYC, -0.28, 0.3, 80, "100X THE ENERGY", a + 0.4, RED), fl(NYC, 0.28, -0.3, 80, "475 KT TO 50 MT", a + 1.6, WHITE)], step=2.4)
a, b = b, S("p44")
CT("c5-5x", a, b, "new-york", NYC, [(offp(NYC, -5, 3), 50.0), (offp(NYC, 3, -2), 40.0), (offp(NYC, 0, 0), 64.0)], rings=[wr("p5", a - 3, "W88: 5.3 KM"), rk("p5", a + 0.6)], labels=[fl(NYC, 0.28, 0.3, 45, "UNDER 5X THE RADIUS", a + 0.5, YELLOW), fl(NYC, -0.28, -0.3, 45, "5 PSI: 5.3 KM TO 25 KM", a + 1.5, WHITE)], step=2.4)
a, b = S("p44"), W("p44", "adds")
CT("c5-midtown", a, b, "new-york", NYC, [(NYC, 22.0), (NYC, 14.0), (NYC, 20.0)], rings=[wr("p5", a + 0.3, "W88: 5 PSI")], cities=[mk(offp(NYC, 0, 1.0), "MIDTOWN", a + 0.4, WHITE, "dot", 7)], labels=[fl(NYC, -0.28, 0.3, 18, "ALREADY MUCH OF MIDTOWN", W("p44", "covers"), YELLOW)])
a, b = b, S("p45")
CT("c5-cost", a, b, "new-york", NYC, [(NYC, 30.0), (NYC, 56.0), (NYC, 70.0)], rings=[wr("p5", a - 3, "W88: 5 PSI"), rk("p5", a + 0.6)], labels=[fl(NYC, -0.28, 0.3, 50, "EACH EXTRA KM COSTS MORE BOMB", W("p44", "extra"), YELLOW)])
a, b = S("p45"), W("p45", "Fifty")
CT("c5-hiro", a, b, "hiroshima", HIRO, [(HIRO, 30.0), (HIRO, 18.0)], tag="REAL HISTORY", source="US DOE; Hiroshima Peace Memorial Museum", labels=[fl(HIRO, -0.28, 0.3, 24, "HIROSHIMA, 1945: ABOUT 15 KT", a + 0.4, WHITE)])
a, b = b, W("p45", "blast")
num("c5-3000", a, b, "3,000X", "Hiroshima's energy", "fifty megatons against fifteen kilotons", RED, "SIMULATION")
a, b = b, S("p46")
num("c5-15x", a, b, "ABOUT 15X", "the blast radius", "only about fifteen times larger", YELLOW, "SIMULATION")
a, b = S("p46"), W("p46", "That")
CT("c5-hold1", a, b, "new-york", NYC, [(NYC, 50.0), (NYC, 66.0), (NYC, 30.0), (NYC, 20.0)], rings=[rk("p5", a + 0.4), wr("p5", W("p46", "while"), "W88: 5 PSI")], step=3.3,
   labels=[fl(NYC, -0.28, 0.3, 55, "STILL HEAVY DAMAGE HERE", a + 0.6, RED), fl(NYC, 0.0, 0.34, 28, "THE SMALLER WARHEAD", W("p46", "while"), YELLOW)])
a, b = b, S("p47")
CT("c5-hold3", a, b, "new-york", NYC, [(NYC, 20.0), (NYC, 44.0), (NYC, 66.0)], rings=[rk("p5", a - 3), wr("p5", a - 3, "W88: 5 PSI")], labels=[fl(NYC, -0.28, 0.3, 50, "THE WHOLE DIFFERENCE", a + 0.5, YELLOW)])
a, b = S("p47"), W("p47", "We")
RG("c5-1961r", a, b, [(NZ, 160), (NZ, 200)], burst={"at": NZ, "t": a + 0.1, "km": FX["fireball_km"], "fade": 7}, rings=[rg(NZ, 4.0, a + 0.8, WHITE, "1961: ABOUT 8 KM WIDE", False)], labels=[fl(NZ, 0.28, -0.3, 180, "ENGINE: ABOUT 9 KM", a + 1.6, RED)], tag="SIMULATION")
a, b = b, S("p48")
CT("c5-estimate", a, b, "new-york", NYC, [(NYC, 20.0), (NYC, 14.0)], rings=[rk("fire", a + 0.2)], labels=[fl(NYC, -0.28, 0.3, 17, "AN ESTIMATE, NOT A MATCH", a + 0.5, YELLOW)])

# ================================================================== Chapter 06 [SIMULATION]
a = chapter("c6-card", S("p48"), 3.7, "CHAPTER 06", "The day after", "SIMULATION")
Z5 = zn(circ(NYC, FX["psi5_km"]), 0.1, RED, "5 PSI ZONE", 0.20, False, 2.4, True)
b = S("p49")
RG("c6-zone", a, b, [(NYC, 150), (NYC, 220)], zones=[dict(Z5)], labels=[fl(NYC, 0.0, 0.34, 180, "THE MORNING AFTER: A ZONE", a + 0.6, YELLOW)], clock="", clockLabel="")
a, b = S("p49"), W("p49", "Hospitals")
CT("c6-inside", a, b, "new-york", NYC, [(NYC, 80.0), (NYC, 66.0), (NYC, 80.0)], rings=[rk("p5", a - 3)], labels=[fl(NYC, -0.28, 0.3, 70, "ABOUT 25 KM FROM TIMES SQUARE", a + 0.5, WHITE), fl(NYC, 0.28, -0.3, 70, "DESTROYED OR HEAVILY DAMAGED", W("p49", "destroyed"), RED)])
a, b = b, W("p49", "On")
CT("c6-services", a, b, "new-york", NYC, [(NYC, 30.0), (NYC, 20.0)], rings=[rk("p5", a - 3)], labels=[lb([-73.9768, 40.7392], "HOSPITALS: BELLEVUE", W("p49", "Hospitals"), WHITE), lb([-73.9467, 40.7570], "POWER: RAVENSWOOD", W("p49", "power"), WHITE), lb([-73.9645, 40.7855], "WATER: THE RESERVOIR", W("p49", "water"), WHITE), lb([-73.9772, 40.7527], "TRANSPORT: GRAND CENTRAL", W("p49", "transport"), WHITE)])
a, b = b, S("p50")
RG("c6-disc", a, b, [(NYC, 155), (NYC, 230), (NYC, 160)], zones=[dict(Z5)], labels=[fl(NYC, 0.0, 0.34, 190, "ONE DARK DISC, 50 KM ACROSS", a + 0.5, RED)], cities=[mk(NYC, "TIMES SQUARE: AT ITS MIDDLE", W("p49", "centre"), WHITE, "target", 8)])
a, b = S("p50"), W("p50", "Severny")
RG("c6-1961", a, b, [(NZ, 170), (NZ, 230)], tag="REAL HISTORY", source=SRC_T, rings=[rg(NZ, 55, a + 0.4, AMBER, "1961 DAMAGE, 55 KM", True)], burst={"at": NZ, "t": a - 6.0, "km": 4, "fade": 9}, cities=[mk(NZ, "TEST SITE", a + 0.3, AMBER, "target", 8)], labels=[fl(NZ, -0.28, 0.3, 250, "1961: DAMAGE REACHED FURTHER", a + 0.5, YELLOW)])
a, b = b, W("p50", "The")
RG("c6-severny", a, b, [(NZ, 200), (NZ, 340)], tag="REAL HISTORY", source=SRC_T, rings=[rg(NZ, 55, a + 0.3, AMBER, "SEVERNY: ABOUT 55 KM", False)], labels=[fl(NZ, -0.28, 0.3, 270, "BUILDINGS DESTROYED", W("p50", "wooden"), WHITE)])
a, b = b, S("p51")
RG("c6-low", a, b, [(NYC, 150), (NYC, 230)], rings=[rg(NYC, FX["psi5_km"], 0.1, RED, "ENGINE: 25 KM", False), rg(NYC, 55, a + 0.4, AMBER, "REAL 1961 DAMAGE: 55 KM", True)], labels=[fl(NYC, 0.0, 0.34, 180, "THE ENGINE MAY BE LOW", W("p50", "low"), YELLOW)])
a, b = S("p51"), W("p51", "An")
RG("c6-nofallout", a, b, [(NYC, 130), (NYC, 200)], zones=[dict(Z5)], labels=[fl(NYC, 0.0, 0.34, 160, "NO FALLOUT CLOUD ON THE MAP", a + 0.5, YELLOW)])
a, b = b, W("p51", "We")
CT("c6-airburst", a, b, "new-york", NYC, [(NYC, 30.0), (NYC, 16.0)], rings=[rk("fire", a - 3)], labels=[fl(NYC, -0.28, 0.3, 24, "FIREBALL CLEAR OF GROUND", a + 0.5, WHITE), fl(NYC, 0.28, -0.3, 24, "LITTLE LOCAL FALLOUT", W("p51", "little"), YELLOW)])
a, b = b, S("p52")
Z5B = zn(circ(NYC, FX["psi5_km"]), 0.05, RED, "5 PSI ZONE", 0.35, False, 3.2, True)
RG("c6-noplume", a, b, [(NYC, 120), (NYC, 80)], labels=[fl(NYC, 0.0, 0.34, 100, "WE DO NOT DRAW A PLUME", a + 0.05, WHITE)], zones=[Z5B])
a, b = S("p52"), W("p52", "Castle")
RG("c6-tamper", a, b, [(NZ, 400), (NZ, 600)], tag="REAL HISTORY", source=SRC_T, burst={"at": NZ, "t": a - 6.0, "km": 4, "fade": 9}, cities=[mk(NZ, "TSAR BOMBA, 1961", a + 0.3, AMBER, "target", 8)], labels=[fl(NZ, -0.28, 0.3, 500, "1961: FISSION ABOUT 1.5 MT", W("p52", "fission"), YELLOW)])
a, b = b, S("p53")
RG("c6-bravo", a, b, [(BIKINI, 500), (offp(BIKINI, 60, 20), 380), (BIKINI, 800)], tag="REAL HISTORY", source=SRC_B, rings=[rg(BIKINI, 76, a + 0.4, AMBER, "CASTLE BRAVO: 18,000 KM²", False)], cities=[mk(BIKINI, "BIKINI", a, BLUE, "dot", 8)])
a, b = S("p53"), W("p53", "On")
CT("c6-edge", a, b, "new-york", NYC, [(NYC, 130.0), (NYC, 150.0)], rings=RS("b", a - 3) + [rk("p1", a + 0.4)], labels=[fl(NYC, 0.0, 0.34, 140, "ONLY LIGHT DAMAGE", W("p53", "light"), TEAL)])
a, b = b, W("p53", "last")
RG("c6-storyedge", a, b, [(NYC, 200), (NYC, 260)], rings=[rg(NYC, FX["psi1_km"], 0.1, TEAL, "BROKEN WINDOWS", False), rg(NYC, FX["psi5_km"], 0.1, RED, None, False)], labels=[fl(NYC, 0.0, 0.34, 230, "THE EDGE OF THE STORY", a + 0.4, YELLOW)])
a, b = b, S("p54")
RG("c6-ordinary", a, b, [(offp(NYC, 35, 0), 170), (offp(NYC, 60, -5), 110)], rings=[rg(NYC, FX["psi1_km"], 0.1, TEAL, "1 PSI: WHERE IT ENDS", False)],
   labels=[lb(offp(NYC, 88, 8), "PAST IT: ORDINARY STREETS", a + 0.5, WHITE), lb([-73.83, 40.62], "JAMAICA BAY", a + 0.2, WHITE)])
a, b = S("p54"), S("p55")
RG("c6-nodead", a, b, [(NYC, 160), (NYC, 235)], step=3.4, zones=[dict(Z5)], labels=[fl(NYC, 0.0, 0.34, 190, "WE DO NOT COUNT THE DEAD", a + 0.4, YELLOW), fl(NYC, 0.0, -0.34, 190, "NO PUBLISHED STUDY: A GUESS", W("p54", "found"), WHITE)])
a, b = S("p55"), W("p55", "Tokyo")
CT("c6-lon", a, b, "london", LON, [(LON, 80.0), (LON, 66.0)], rings=[rk("fire", a - 3), rk("p5", a - 3)], labels=[fl(LON, -0.28, 0.3, 70, "LONDON: THE SAME MAP", a + 0.4, YELLOW)])
a, b = b, S("p56")
CT("c6-tok", a, b, "tokyo", TOK, [(TOK, 80.0), (TOK, 66.0)], rings=[rk("fire", a - 3), rk("p5", a - 3)], labels=[fl(TOK, -0.28, 0.3, 70, "TOKYO: THE SAME MAP", a + 0.4, YELLOW), fl(TOK, 0.28, -0.3, 70, "ONLY THE NAMES CHANGE", W("p55", "names"), WHITE)])
a, b = S("p56"), W("p56", "It")
RG("c6-stops", a, b, [(NYC, 200), (NYC, 260)], rings=[rg(NYC, FX["psi1_km"], 0.1, TEAL, "WHERE THE DAMAGE STOPS", False), rg(NYC, FX["psi5_km"], 0.1, RED, "5 PSI: HEAVY DAMAGE", False)])
a, b = b, W("p56", "How")
CT("c6-heart", a, b, "new-york", NYC, [(NYC, 56.0), (NYC, 30.0), (NYC, 20.0)], rings=[rk("p5", a - 3), wr("p5", a + 0.6, "W88: 5 PSI"), wr("b", a + 2.4, "W88: BURNS", AMBER)], labels=[fl(NYC, -0.28, 0.3, 40, "THE HEART OF THE CITY", a + 0.3, WHITE)])
a, b = b, W("p56", "Far")
G2("c6-need", a, b, [(a, 45, 20, 300), (b, 40, -40, 280)], markers=[mk(LON, "LONDON", 0.2, RED, "target", 8), mk(TOK, "TOKYO", 0.8, RED, "target", 8), mk(NYC, "NEW YORK", 1.4, RED, "target", 8)], caption="How much does a city need?")
a, b = b, S("p57")
CT("c6-far", a, b, "new-york", NYC, [(NYC, 100.0), (NYC, 20.0)], rings=[rk("p1", a - 3), rk("p5", a - 3), wr("p5", a + 1.0, "W88: 5 PSI")], labels=[fl(NYC, -0.28, 0.3, 60, "FAR LESS THAN 50 MEGATONS", a + 0.5, YELLOW)])

# ------------------------------------------------------------------ End slate
add(id="end", type="endslate", start=round(S("p57"), 3), end=END, tag="", title="Next scenario", line="The first fifteen minutes after a nuclear warning: what a city does and does not have time to do.")

# ------------------------------------------------------------------ audio plan and output
b0 = max(0.0, round(min(FL - 0.3, W("p02", "simulation") - 0.3), 2))
flash_ts = [s["start"] + s["flashT"] + 0.1 for s in shots if s.get("flashT") is not None] + [s["start"] + s["burst"]["t"] + 0.1 for s in shots if "burst" in s and s["burst"]["t"] >= 0]
booms = sorted(round(t, 2) for t in flash_ts)
episode = {"slug": EP.name, "fps": 60, "width": 1920, "height": 1080, "durationSeconds": END,
           "banner": {"start": b0, "end": round(b0 + 3.0, 2)},
           "musicPlan": [
               {"src": "bed_tense.mp3", "from": 0, "to": S("p05") + 1, "loop": [3, 92], "gain_db": -14},
               {"src": "bed.mp3", "from": S("p05") - 1, "to": S("p20") + 1, "loop": [2, 174], "gain_db": -17},
               {"src": "bed_tense.mp3", "from": S("p20") - 1, "to": END, "loop": [3, 92], "gain_db": -14},
           ],
           "sfxPlan": [{"src": "impact.mp3", "t": s["start"] + 0.15, "gain_db": -9} for s in shots if s["type"] == "chapter"]
                    + [{"src": "whoosh.mp3", "t": max(0, s["start"] - 0.4), "gain_db": -14} for s in shots if s["type"] == "stamp"]
                    + [{"src": "boom.mp3", "t": t, "gain_db": -4} for t in booms],
           "attribution": "Maps: Natural Earth (public domain); OpenStreetMap contributors (ODbL) via OpenFreeMap and OpenMapTiles. Imagery: NASA Blue Marble and Black Marble. Narration: AI-generated.",
           "shots": shots}
for s in shots:
    for key in ("markers", "cities", "ships"):
        for m in s.get(key, []):
            if m.get("label") in (None, ""):
                m.pop("label", None)
(EP / "episode.json").write_text(json.dumps(episode, indent=1, ensure_ascii=False), encoding="utf-8")
prev = 0
for s in shots:
    flag = "" if abs(s["start"] - prev) < 0.01 else f"  <-- gap/overlap {s['start'] - prev:+.2f}"
    print(f"{s['id']:14} {s['type']:9} {s['start']:7.1f} {s['end']:7.1f} {s['end'] - s['start']:5.1f}{flag}")
    prev = s["end"]
print(len(shots), "shots,", episode["durationSeconds"], "s")
