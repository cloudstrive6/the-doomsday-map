"""Director pass for episode 027: builds episode.json from narration/timing.json, words.json and scenario.computed.json.
Run from the studio root:  python -m studio shotlist 027-poseidon-us-port-wave
Payoff first: the 2 Mt harbour burst in New York Bay at about 4 s (city shot, flash on "nuclear", under the banner),
then the run-up (Poseidon, the claim), real data, history (Bikini, Seal), the trigger, minute by minute, ring by ring and the day after.
No wave height is shown anywhere on screen (the engine does not model water; no study scales a shot like this to a harbour).
Actors: Russia amber, US blue, the weapon amber until the burst, red only for strikes and SIMULATION. All times are absolute seconds.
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
            if "t" in it and key in ("labels", "cities") and it["t"] <= a + 0.01:
                del it["t"]  # present from the first frame (no fade-in)
            elif "t" in it:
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


# ------------------------------------------------------------------ extra helpers
ST = {s["id"]: s for s in sc["strikes"]}
FX = ST["poseidon-nyharbor"]["effects"]
GZ = [ST["poseidon-nyharbor"]["target_lon"], ST["poseidon-nyharbor"]["target_lat"]]
LAU = [ST["poseidon-nyharbor"]["launch_lon"], ST["poseidon-nyharbor"]["launch_lat"]]
CITY = "new-york"


def circ(c, km, n=72):
    return [offp(c, km * math.cos(2 * math.pi * i / n), km * math.sin(2 * math.pi * i / n)) for i in range(n)]


def RG(sid, a, b, pts, step=4.4, **kw):
    R(sid, a, b, ZP(a, b, pts, step), **kw)


def CT(sid, a, b, city, gz, pts, rings=(), flash=None, tag="SIMULATION", step=4.4, **kw):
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


def CN(sid, a, b, pts, **kw):
    CT(sid, a, b, CITY, GZ, pts, **kw)


def fl(c, fx, fy, w, text, t, color=WHITE):
    return lb(offp(c, fx * w, fy * w * 0.56), text, t, color)


def rk(key, t, F=FX):
    d = {"fire": {"km": F["fireball_km"], "label": "FIREBALL", "color": WHITE}, "p20": {"km": F["psi20_km"], "label": "20 PSI", "color": ORANGE},
         "p5": {"km": F["psi5_km"], "label": "5 PSI", "color": RED}, "b": {"km": F["thermal3_km"], "label": "BURNS", "color": AMBER},
         "p1": {"km": F["psi1_km"], "label": "1 PSI", "color": TEAL}}[key]
    d = dict(d)
    d["t"] = t
    d["angle"] = {"fire": 300, "p20": 20, "p5": 80, "b": 150, "p1": 200}[key]
    return d


def RS(upto, a):
    order = ["fire", "p20", "p5", "b", "p1"]
    return [rk(k, a - 1) for k in order[:order.index(upto) + 1]]


def G2(sid, a, b, keys, **kw):
    ks = [(0 if t == "s" else round(t - a, 2), la, lo, s) for t, la, lo, s in keys]
    add(id=sid, type="globe", start=round(a, 3), end=round(b, 3), tag=kw.pop("tag", "SIMULATION"), sun=SUN,
        camera=[{"t": t, "lat": la, "lon": lo, "scale": round(s * 1.75)} for t, la, lo, s in ks], **kw)


def num(sid, a, b, value, label, sub=None, color=WHITE, tag="SIMULATION", **kw):
    add(id=sid, type="number", start=round(a, 3), end=round(b, 3), tag=tag, value=value, label=label, sub=sub, color=color, **kw)


def HRS(a, b):
    return {"clock": "T+00:00", "clockLabel": "SINCE THE BURST", "clockRate": 1}


DA = {"clock": "DAY 01", "clockLabel": "THE DAY AFTER", "clockRate": 0}

# places (lon, lat)
BAYONNE, REDHOOK, BKLYN, JC, LMAN = [-74.115, 40.668], [-74.008, 40.676], [-73.95, 40.65], [-74.06, 40.72], [-74.012, 40.707]
SIN, NARR, PORT, QUEENS, LISOUTH = [-74.09, 40.64], [-74.045, 40.605], [-74.15, 40.69], [-73.83, 40.72], [-73.55, 40.62]
NYC = [-74.0, 40.71]
SEVM = [39.83, 64.56]
BIKINI, ENEW, NZ = [165.5, 11.6], [162.35, 11.5], [174.8, -36.6]
WASH = [-77.04, 38.9]
HLUS, HLRU = [hl("840", BLUE, 0.07)], [hl("643", AMBER, 0.09)]
SRC_P = "The War Zone, 29 October 2025; Bulletin of the Atomic Scientists, 2026"
SRC_K = "Sevmash; Bulletin of the Atomic Scientists, 2026"
SRC_C = "Operation Crossroads; US Navy and DOE histories"
SRC_T = "Project Seal; ONR study, 1968 (Van Dorn, Le Mehaute, Hwang)"
SRC_E = "FAS, expiration of New START; Bulletin of the Atomic Scientists"
PATH = [[-72.8, 39.8], [-73.4, 40.15], [-73.93, 40.5], [-74.02, 40.58], [-74.05, 40.625], GZ]


def pl(path, f):
    f = max(0.0, min(1.0, f)) * (len(path) - 1)
    k = min(int(f), len(path) - 2)
    return lerp(path[k], path[k + 1], f - k)


def TORP(a, b, f0, f1, label=None, size=26, t=None, path=None, color=AMBER, n=8):
    p = path or PATH
    pts = [pl(p, f0 + (f1 - f0) * i / n) for i in range(n + 1)]
    return ship(pts, a, b, "pla", color, label, size, t=(a + 0.02 if t is None else t))


ATC = offp(BIKINI, -11, 0)
ATOLL_PTS = [offp(ATC, 22 * math.cos(2 * math.pi * i / 72), 14 * math.sin(2 * math.pi * i / 72)) for i in range(72)]  # schematic reef outline, about 44 x 28 km


def bikini_fix():
    """Bikini region shots: widen to the lagoon (100 to 165 km), draw the atoll outline, name it, keep labels clear of the edges."""
    for sh in shots:
        if sh["type"] != "region" or sh["view"]["center"] != BIKINI:
            continue
        for k in sh["camera"]:
            k["widthKm"] = round(100 + (k["widthKm"] - 150) * 0.4, 1)
            k["center"] = offp(BIKINI, -6, 0)
        sh["view"] = {"center": sh["camera"][0]["center"], "widthKm": sh["camera"][0]["widthKm"]}
        sh["zones"] = [zn(ATOLL_PTS, 0.05, WHITE, None, 0.10, False, 2.4, True)]
        for i, l in enumerate(sh.get("labels", [])):
            l["at"] = offp(BIKINI, 12, 19 + 6 * i)
        sh.setdefault("labels", []).append({"at": offp(ATC, -4, -18), "text": "BIKINI ATOLL, MARSHALL ISLANDS", "color": WHITE})


shots_end = None

# ================================================================== Cold open [SIMULATION]
FLT = round(W("p01", "nuclear") + 0.05, 2)
S2, S3, S4, S5, S6 = S("p02"), S("p03"), S("p04"), S("p05"), S("p06")
a, b = 0.0, FLT
RG("open-run", a, b, [([-73.3, 40.3], 230), (offp(GZ, 0, 0), 150)], step=2.0, highlight=HLUS, clock="T-00:04", clockLabel="UNTIL THE BURST", clockRate=1,
   ships=[TORP(a, b, 0.2, 1.0, "POSEIDON", 28)], lines=[ln(PATH[i], PATH[i + 1], 0.3 + 0.7 * i / 5, 0.3 + 0.7 * (i + 1) / 5, AMBER, None, True, 3) for i in range(5)],
   cities=[mk(GZ, "UPPER NEW YORK BAY", 0.0, RED, "target", 8), mk(NYC, "NEW YORK CITY", 0.4, BLUE, "dot", 8)],
   labels=[lb([-73.2, 40.82], "LONG ISLAND", 0.8, WHITE)])
a, b = FLT, S2
CN("open-flash", a, b, [(offp(GZ, 0, -1.5), 28), (offp(GZ, 0, -1.5), 24), (offp(GZ, 0, -1.5), 20)], step=1.5, flash=a + 0.1, clock="T+00:00", clockLabel="THE BURST", clockRate=1, rings=[rk("fire", a + 0.9)],
   labels=[lb(REDHOOK, "RED HOOK", a + 0.3, WHITE), lb(BAYONNE, "BAYONNE", a + 0.6, WHITE)])
a, b = S2, S3
CN("open-notreal", a, b, [(offp(GZ, 0, -1.5), 22), (offp(GZ, 0, -1.5), 26), (offp(GZ, 0, -1.5), 29)], step=2.5, clock="T+00:08", clockLabel="THE BURST", clockRate=1, rings=[rk("fire", a - 1), rk("p20", a + 0.4), rk("p5", a + 1.8)],
   labels=[lb(offp(GZ, -8, 3), "IT HAS NOT HAPPENED", W("p02", "not"), YELLOW), lb(offp(GZ, 12, -6), "SIMULATION", a + 1.0, RED)])
a, b = S3, W("p03", "In")
G2("open-sub-a", a, b, [("s", 52, -40, 190), (a + 2.6, 50, -30, 205), (b - 0.1, 48, -22, 215)], markers=[mk(SEVM, None, 0.1, AMBER, "base", 7)], arcs=[{"from": SEVM, "to": [-40.0, 47.0], "t0": 0.5, "t1": 5.0, "color": AMBER, "width": 2.5, "loft": 0.25}],
   highlight=[{"iso": "643", "color": AMBER}, {"iso": "840", "color": BLUE}], caption="Three days earlier.")
a, b = b, S4
RG("open-sub-b", a, b, [([-45.0, 46.0], 2600), ([-55.0, 44.0], 2200), ([-62.0, 42.5], 1900)], step=2.4, highlight=HLUS + HLRU, clock="T-72:00", clockLabel="BEFORE THE BURST", clockRate=0,
   ships=[ship([[-42.0, 47.5], [-52.0, 45.0], [-62.0, 42.0]], a, b, "pla", AMBER, "WEAPON LEAVES SUBMARINE", 24)],
   labels=[lb([-40.0, 51.0], "ATLANTIC OCEAN", a + 0.2, WHITE), lb([-70.0, 38.0], "THE ORDER HAS BEEN GIVEN", W("p03", "order"), YELLOW)],
   cities=[mk(NYC, "NEW YORK", a + 1.0, BLUE, "dot", 8)])
a, b = S4, W("p04", "It")
RG("open-pos", a, b, [([-60.0, 43.0], 2000), ([-66.0, 41.5], 1500)], step=2.4, highlight=HLUS, clock="T-72:00", clockLabel="BEFORE THE BURST", clockRate=0,
   ships=[ship([[-62.0, 42.0], [-68.0, 40.5]], a, b, "pla", AMBER, "POSEIDON", 26)], labels=[lb([-62.0, 46.0], "RUSSIA'S NUCLEAR TORPEDO", W("p04", "Poseidon"), AMBER)], cities=[mk(NYC, "NEW YORK", a, BLUE, "dot", 8)])
a, b = b, W("p04", "and")
RG("open-reactor", a, b, [([-66.0, 41.5], 1400), ([-69.0, 40.8], 1000)], step=2.4, highlight=HLUS,
   ships=[ship([[-68.0, 40.5], [-71.0, 39.9]], a, b, "pla", AMBER, "OWN SMALL REACTOR", 26)], cities=[mk(NYC, "NEW YORK", a, BLUE, "dot", 8)], clock="T-72:00", clockLabel="BEFORE THE BURST", clockRate=0)
a, b = b, S5 - 0.6
num("open-mt", a, b, "ABOUT 2 MT", "one estimate of the warhead", "never published by Russia", AMBER, "SIMULATION", source="The War Zone; Bulletin of the Atomic Scientists")
a, b = b, W("p05", "at")
RG("open-claim", a, b, [(offp(GZ, 80, 20), 330), (GZ, 200)], step=2.0, highlight=HLUS, ships=[TORP(a, b, 0.5, 0.95, None, 26)],
   labels=[lb(offp(GZ, 20, 60), "STATE TV CLAIM: A HUGE WAVE", W("p05", "wave"), AMBER)], cities=[mk(NYC, "NEW YORK", a + 0.3, BLUE, "dot", 8)])
a, b = b, S6
CN("open-could", a, b, [(GZ, 40), (GZ, 26)], step=1.8, labels=[lb(REDHOOK, "RED HOOK", a + 0.2, WHITE), lb(BAYONNE, "BAYONNE", a + 0.5, WHITE), lb(offp(GZ, 0, 6), "COULD IT?", W("p05", "Could"), YELLOW)])

# ================================================================== Chapter 01 [REAL DATA]
a = chapter("c1-card", S6, 3.7, "CHAPTER 01", "A hull in the White Sea", "REAL DATA")
KH = [39.83, 64.58]
b = W("p06", "and")
RG("c1-yard", a, b, [(offp(KH, 20, 0), 300), (offp(KH, 0, 0), 180)], step=2.2, tag="REAL DATA", source=SRC_K, highlight=HLRU,
   cities=[mk(KH, "SEVMASH YARD", a + 0.1, AMBER, "base", 8), mk([40.54, 64.54], "ARKHANGELSK", a + 0.4, AMBER, "dot", 8)], labels=[lb(offp(KH, 40, 25), "SUBMARINE KHABAROVSK", W("p06", "Khabarovsk"), WHITE)],
   caption="17 August 2026.")
a, b = b, S("p07")
RG("c1-trials", a, b, [(offp(KH, 20, 0), 220), ([38.0, 65.6], 420), ([38.0, 66.0], 520)], step=2.0, tag="REAL DATA", source=SRC_K, highlight=HLRU,
   ships=[ship([KH, [38.5, 65.3], [37.5, 65.9]], a, b, "ally", AMBER, "FIRST SEA TRIALS", 24)], labels=[lb([36.0, 66.6], "WHITE SEA", W("p06", "White"), WHITE)])
a, b = S("p07"), W("p07", "Russia")
RG("c1-spec", a, b, [(offp(KH, 20, 0), 250), (offp(KH, 40, 20), 190)], step=2.2, tag="REAL DATA", source=SRC_K, highlight=HLRU,
   ships=[ship([KH, [39.4, 64.9]], a, b, "ally", AMBER, None, 24)], labels=[lb(offp(KH, 60, 40), "ABOUT 135 M LONG", W("p07", "thirty-five"), WHITE), lb(offp(KH, 60, 30), "SIX TUBES", W("p07", "six"), WHITE)])
a, b = b, S("p08")
RG("c1-built", a, b, [(offp(KH, 20, 10), 260), (offp(KH, 100, 40), 420)], step=2.4, tag="REAL DATA", source=SRC_K, highlight=HLRU,
   labels=[lb(offp(KH, 60, 60), "BUILT TO CARRY POSEIDON", W("p07", "carry"), AMBER)], cities=[mk(KH, "SEVMASH", a, AMBER, "base", 8)])
a, b = b, W("p08", "dive")
RG("c1-pos", a, b, [(KH, 600), ([36.0, 66.0], 800)], step=2.4, tag="REAL DATA", source=SRC_P, highlight=HLRU,
   labels=[lb(offp(KH, 100, 100), "POSEIDON: ABOUT 20 M LONG", a + 0.3, AMBER)])
a, b = b, W("p08", "Its")
num("c1-depth", a, b, "1,000 M", "reported maximum depth", "far deeper than any harbour", AMBER, "REAL DATA", source=SRC_P)
a, b = b, W("p08", "enough")
G2("c1-range", a, b, [(a, 55, 30, 200), (a + 2.4, 52, -10, 215), (b, 50, -30, 205)], tag="REAL DATA", source=SRC_P, highlight=[{"iso": "643", "color": AMBER}, {"iso": "840", "color": BLUE}],
   markers=[mk(SEVM, "RUSSIAN PORT", 0.1, AMBER, "base", 7)], arcs=[{"from": SEVM, "to": [-70.0, 40.5], "t0": 0.4, "t1": round(b - a - 0.1, 2), "color": AMBER, "width": 2.5, "loft": 0.2}])
a, b = b, S("p09")
G2("c1-atlantic", a, b, [(a, 50, -35, 215), (a + 2.2, 45, -50, 230), (b, 42, -62, 235)], tag="REAL DATA", source=SRC_P, highlight=[{"iso": "643", "color": AMBER}, {"iso": "840", "color": BLUE}],
   markers=[mk(NYC, "NEW YORK", 0.4, BLUE, "dot", 7)], arcs=[{"from": SEVM, "to": NYC, "t0": 0.0, "t1": round(b - a - 0.3, 2), "color": AMBER, "width": 2.5, "loft": 0.2}], caption="About 10,000 km: enough to cross the Atlantic.")
a, b = S("p09"), W("p09", "Either")
RG("c1-speed", a, b, [([-45.0, 46.0], 3200), ([-50.0, 45.0], 2500), ([-55.0, 44.0], 3000)], step=2.6, tag="REAL DATA", source=SRC_P, highlight=HLUS + HLRU,
   ships=[ship([[-12.0, 52.0], [-60.0, 42.0]], a + 0.4, b, "pla", AMBER, "50 KNOTS", 24), ship([[-12.0, 49.0], [-73.0, 40.0]], a + 0.4, b, "pla", AMBER, "100 KNOTS", 24)],
   labels=[lb([-50.0, 51.0], "SPEED DEPENDS ON WHO YOU ASK", a + 0.5, WHITE), lb([-55.0, 54.0], "SOMEWHERE FROM 50...", W("p09", "fifty"), WHITE), lb([-50.0, 38.0], "...TO 100 KNOTS", W("p09", "hundred"), WHITE)], cities=[mk(NYC, "NEW YORK", a, BLUE, "dot", 8)])
a, b = b, S("p10") + 0.3
RG("c1-days", a, b, [([-45.0, 46.0], 3200), ([-60.0, 42.0], 2000)], step=2.4, tag="REAL DATA", source=SRC_P, highlight=HLUS, clock="T-72:00", clockLabel="AN OCEAN TAKES DAYS", clockRate=0,
   ships=[ship([[-30.0, 47.0], [-72.0, 40.2]], a, b, "pla", AMBER, "DAYS TO CROSS", 24)], cities=[mk(NYC, "NEW YORK", a, BLUE, "dot", 8)])
a, b = b, W("p10", "that")
stamp("c1-march", a, b + 0.6, "MARCH 2026", "Bulletin of the Atomic Scientists", WHITE, "REAL DATA", source="Bulletin of the Atomic Scientists, Nuclear Notebook 2026")
a, b = b + 0.6, S("p11")
RG("c1-notop", a, b, [([30.0, 62.0], 2500), ([38.0, 64.0], 1500)], step=2.4, tag="REAL DATA", source="Bulletin of the Atomic Scientists, 2026", highlight=HLRU,
   labels=[lb([40.0, 69.0], "NOT YET BELIEVED OPERATIONAL", a + 0.4, YELLOW)], cities=[mk(KH, "SEVMASH", a, AMBER, "base", 8)])
a, b = S("p11"), S("p12")
RG("c1-shown", a, b, [([35.0, 62.0], 3000), ([36.0, 66.0], 1700)], step=1.6, tag="REAL DATA", source=SRC_P, highlight=HLRU,
   labels=[lb([48.0, 70.0], "WHAT HAS RUSSIA SHOWN?", a + 0.2, YELLOW)], cities=[mk(KH, "SEVMASH", a, AMBER, "base", 8)])

# ================================================================== Chapter 02 [REAL HISTORY]
a = chapter("c2-card", S("p12"), 3.7, "CHAPTER 02", "A claim, and a very old idea", "REAL HISTORY")
b = a + 3.5
stamp("c2-oct", a, b, "29 OCTOBER 2025", "Putin: Poseidon tested the day before", AMBER, "REAL HISTORY", source=SRC_P)
a, b = b, W("p12", "No")
RG("c2-claim", a, b, [([40.0, 64.0], 1800), ([36.0, 66.0], 1300)], step=2.6, tag="REAL HISTORY", source=SRC_P, highlight=HLRU,
   labels=[lb([48.0, 70.0], "REACTOR RUN FROM A SUBMARINE", W("p12", "running"), AMBER)], cities=[mk([37.62, 55.75], "MOSCOW", a + 0.2, AMBER, "dot", 8)])
a, b = b, S("p13")
RG("c2-unconf", a, b, [([38.0, 64.0], 1500), ([38.0, 66.0], 2000)], step=2.4, tag="REAL HISTORY", source=SRC_P, highlight=HLRU,
   labels=[lb([50.0, 70.0], "NO INDEPENDENT CONFIRMATION", W("p12", "independent"), YELLOW)])
a, b = S("p13"), W("p13", "In")
G2("c2-older", a, b, [(a, 40, -20, 200), (a + 1.2, 25, 100, 210), (b, 15, 165, 215)], tag="REAL HISTORY", source=SRC_C, markers=[mk(BIKINI, "BIKINI ATOLL", 1.0, WHITE, "dot", 7)], caption="The idea is older than that.")
a, b = b, b + 3.6
stamp("c2-1946", a, b, "1946 · BIKINI", "Operation Crossroads, Baker: 23 kt under the lagoon", AMBER, "REAL HISTORY", source=SRC_C)
a, b = b, W("p13", "threw")
RG("c2-lagoon", a, b, [(BIKINI, 300), (BIKINI, 200)], step=2.0, tag="REAL HISTORY", source=SRC_C, cities=[mk(BIKINI, "BIKINI LAGOON", a + 0.2, WHITE, "target", 8)], labels=[lb(offp(BIKINI, 30, 28), "23 KT UNDER THE LAGOON", a + 0.6, WHITE)])
a, b = b, W("p13", "nine")
RG("c2-bikini", a, b, [(BIKINI, 200), (BIKINI, 160)], step=2.4, tag="REAL HISTORY", source=SRC_C, cities=[mk(BIKINI, "BIKINI LAGOON", a + 0.2, WHITE, "target", 8)],
   labels=[lb(offp(BIKINI, 25, 25), "WATER COLUMN: ABOUT 1,800 M", W("p13", "column"), WHITE)])
a, b = b, S("p14")
RG("c2-ships", a, b, [(BIKINI, 170), (BIKINI, 220)], step=2.2, tag="REAL HISTORY", source=SRC_C,
   ships=[ship([offp(BIKINI, -26 + 9 * i, -7 + 4 * i), offp(BIKINI, -26 + 9 * i, -7 + 4 * i)], a, b, "us", WHITE, "ABOUT 9 SHIPS SANK" if i == 0 else None, 20, t=a + 0.1, wake=False) for i in range(3)], legend=[{"text": "TARGET FLEET", "color": WHITE}, {"text": "SHOT POINT, BAKER", "color": RED}],
   cities=[mk(BIKINI, None, a, RED, "target", 8)], labels=[lb(offp(BIKINI, 30, -25), "REST COULD NOT BE SCRUBBED", W("p13", "rest"), YELLOW)])
shots[-1]["ships"][0]["sunkAt"] = 2.0
a, b = S("p14"), W("p14", "It")
RG("c2-splash", a, b, [(BIKINI, 220), (offp(BIKINI, 0, 0), 300)], step=2.6, tag="REAL HISTORY", source=SRC_C, cities=[mk(BIKINI, "BIKINI LAGOON", a, WHITE, "target", 8)],
   labels=[lb(offp(BIKINI, 30, 30), "A BIG LOCAL SPLASH", W("p14", "splash"), WHITE), lb(offp(BIKINI, 30, 22), "AND A RADIOACTIVE MIST", W("p14", "radioactive"), AMBER)])
a, b = b, W("p14", "In")
G2("c2-ocean", a, b, [(a, 15, 170, 215), (a + 2.4, 10, 210, 195), (b, 0, 230, 170)], tag="REAL HISTORY", source=SRC_T, caption="Not a wave that crossed an ocean.")
a, b = b, W("p14", "explosions")
stamp("c2-1968", a, b, "1968", "US Navy study: explosions make poor waves", AMBER, "REAL HISTORY", source=SRC_T)
a, b = b, S("p15")
RG("c2-energy", a, b, [(BIKINI, 300), (BIKINI, 220)], step=2.6, tag="REAL HISTORY", source=SRC_T, cities=[mk(BIKINI, None, a, WHITE, "target", 8)],
   labels=[lb(offp(BIKINI, 40, 40), "MOST ENERGY LOST ON THE WAY IN", W("p14", "energy"), YELLOW)])
a, b = S("p15"), W("p15", "even")
stamp("c2-1944", a, b, "1944", "US and New Zealand: the tsunami bomb", AMBER, "REAL HISTORY", source=SRC_T)
a, b = b, W("p15", "found")
RG("c2-seal", a, b, [(NZ, 400), (offp(NZ, 0, 0), 250)], step=2.4, tag="REAL HISTORY", source=SRC_T, cities=[mk(NZ, "NEW ZEALAND", a + 0.2, WHITE, "dot", 8)],
   labels=[lb(offp(NZ, 40, 40), "THOUSANDS OF SMALL CHARGES", W("p15", "thousands"), WHITE)])
a, b = b, S("p16")
RG("c2-onenot", a, b, [(NZ, 250), (NZ, 400)], step=2.2, tag="REAL HISTORY", source=SRC_T, cities=[mk(NZ, None, a, WHITE, "dot", 8)],
   labels=[lb(offp(NZ, 40, 40), "ONE EXPLOSION WOULD NOT DO IT", W("p15", "explosion"), YELLOW)])
a, b = S("p16"), W("p16", "This")
RG("c2-weak", a, b, [(offp(GZ, 20, 30), 400), (GZ, 200)], step=2.4, tag="REAL HISTORY", source=SRC_T, highlight=HLUS, cities=[mk(NYC, "NEW YORK", a, BLUE, "dot", 8)],
   labels=[lb(offp(GZ, 60, 50), "THE WAVE: THE WEAK PART", W("p16", "weak"), YELLOW)])
a, b = b, S("p17")
CN("c2-oneharbour", a, b, [(GZ, 80), (GZ, 40), (GZ, 24)], step=2.4, rings=[rk("fire", W("p16", "warhead"))], labels=[lb(REDHOOK, "RED HOOK", a + 0.3, WHITE), lb(BAYONNE, "BAYONNE", a + 0.6, WHITE), lb(offp(GZ, 0, 4), "ONE WARHEAD, ONE HARBOUR", W("p16", "harbour"), RED)])

# ================================================================== Chapter 03 [SIMULATION]
a = chapter("c3-card", S("p17"), 3.7, "CHAPTER 03", "The trigger", "SIMULATION")
b = W("p17", "and")
RG("c3-ocean", a, b, [([-60.0, 41.0], 1800), ([-68.0, 40.5], 1200)], step=2.4, highlight=HLUS, clock="T-06:00", clockLabel="BEFORE THE BURST", clockRate=0,
   ships=[ship([[-52.0, 42.5], [-70.0, 39.9]], a, b, "pla", AMBER, "NOT STOPPED", 26)], labels=[lb([-62.0, 45.0], "IT CROSSES THE OCEAN", W("p17", "crosses"), WHITE)], cities=[mk(NYC, "NEW YORK", a, BLUE, "dot", 8)])
a, b = b, S("p18")
RG("c3-bay", a, b, [(offp(GZ, 20, -60), 200), (GZ, 150)], step=2.0, highlight=HLUS, clock="T-00:20", clockLabel="BEFORE THE BURST", clockRate=1,
   ships=[TORP(a, b, 0.2, 1.0, "ENTERS THE BAY", 26)], cities=[mk(GZ, "UPPER NEW YORK BAY", a, RED, "target", 8), mk(NYC, "NEW YORK", a + 0.3, BLUE, "dot", 8)])
a, b = S("p18"), W("p18", "Poseidon")
RG("c3-why", a, b, [([-20.0, 50.0], 6000), ([-20.0, 48.0], 5000)], step=1.5, tag="SIMULATION", highlight=HLUS + HLRU,
   labels=[lb([-20.0, 56.0], "WHY WOULD ANYONE BUILD THIS?", a + 0.2, YELLOW)], cities=[mk(NYC, "NEW YORK", a, BLUE, "dot", 8), mk([37.62, 55.75], "MOSCOW", a, AMBER, "dot", 8)])
a, b = b, W("p18", "James")
G2("c3-icbm", a, b, [(a, 55, 20, 190), (a + 2.8, 48, -20, 205), (b, 42, -50, 210)], tag="SIMULATION", highlight=[{"iso": "643", "color": AMBER}, {"iso": "840", "color": BLUE}],
   markers=[mk(NYC, "NEW YORK", 0.2, BLUE, "dot", 7), mk(WASH, "WASHINGTON", 0.5, BLUE, "dot", 7)],
   arcs=[{"from": [40.0, 56.0], "to": NYC, "t0": 0.3, "t1": 4.8, "color": AMBER, "width": 2, "loft": 0.35}, {"from": [40.0, 56.0], "to": WASH, "t0": 0.8, "t1": 5.0, "color": AMBER, "width": 2, "loft": 0.35}], caption="Missiles can already reach American cities.")
a, b = b, b + 3.6
stamp("c3-mattis", a, b, "MARCH 2018", "James Mattis: it does not change the strategic balance", WHITE, "REAL DATA", source="Wikipedia, Status-6; Bulletin of the Atomic Scientists")
a, b = b, S("p19")
RG("c3-around", a, b, [([-72.0, 40.0], 900), ([-73.5, 40.3], 450), ([-73.9, 40.5], 220)], step=2.6, highlight=HLUS,
   ships=[TORP(a, b, 0.0, 0.8, "GOES AROUND MISSILE DEFENCES", 26, path=[[-69.0, 39.5]] + PATH)],
   labels=[lb([-71.0, 42.0], "DEFENCES WATCH THE SKY", W("p18", "watch"), YELLOW)], cities=[mk(NYC, "NEW YORK", a, BLUE, "dot", 8)])
a, b = S("p19"), W("p19", "beside")
CN("c3-target", a, b, [(offp(GZ, 3, 3), 60), (GZ, 28)], step=2.4, labels=[lb(GZ, "UPPER NEW YORK BAY", a + 0.2, RED), lb(BAYONNE, "BAYONNE", W("p19", "Bayonne"), WHITE), lb(REDHOOK, "RED HOOK", W("p19", "Red"), WHITE)])
a, b = b, W("p19", "Ships")
CN("c3-port", a, b, [(offp(GZ, -3, 0), 36), (offp(GZ, -6, 2), 44)], step=2.6, labels=[lb(PORT, "PORT NEWARK AREA", W("p19", "port"), AMBER), lb(offp(GZ, -2, 4), "ONE OF AMERICA'S BUSIEST", W("p19", "busiest"), YELLOW), lb(QUEENS, "QUEENS", a + 0.5, WHITE), lb([-74.0305, 40.7127], "MANHATTAN", a + 0.4, WHITE)])
a, b = b, S("p20")
RG("c3-ships", a, b, [(offp(GZ, 10, 0), 220), (offp(GZ, -5, 5), 160), (offp(GZ, 0, 0), 190)], step=3.0, highlight=HLUS, labels=[lb(offp(GZ, -20, 24), "SHIPS AND CRANES", W("p19", "cranes"), WHITE), lb(offp(GZ, 20, 18), "FUEL", W("p19", "fuel"), AMBER), lb(offp(GZ, 20, -18), "CHANNELS", W("p19", "channels"), WHITE), lb(offp(GZ, -25, -16), "A FEW SQUARE KM OF WATER", W("p19", "few"), YELLOW)],
   ships=[ship([[-73.2, 40.4], GZ], a, b, "cargo", WHITE, "CARGO SHIPS", 20, t=a + 0.1), ship([[-73.9, 40.35], GZ], a + 0.6, b, "tanker", WHITE, "TANKERS", 20, t=a + 0.6), ship([[-74.4, 40.3], BAYONNE], a + 1.0, b, "cargo", WHITE, None, 20, t=a + 1.0)],
   cities=[mk(GZ, None, a, RED, "target", 8)])
a, b = S("p20"), W("p20", "and")
CN("c3-channel", a, b, [(GZ, 30), (GZ, 22)], step=2.4, labels=[lb(NARR, "THE NARROWS", a + 0.2, WHITE), lb(offp(GZ, 0, 3), "CHANNELS: ABOUT 15 M DEEP", W("p20", "dredged"), YELLOW)])
a, b = b, W("p20", "So")
add(id="c3-depth", type="bars", start=round(a, 3), end=round(b, 3), tag="REAL DATA", title="DEPTH IN METRES", sub="harbour channel vs Poseidon's reported maximum",
    bars=[{"label": "HARBOUR CHANNEL", "value": 15, "display": "ABOUT 15 M", "color": BLUE}, {"label": "POSEIDON, REPORTED", "value": 1000, "display": "ABOUT 1,000 M", "color": AMBER}], source="FAS, Norfolk channels (US harbour comparison); The War Zone")
a, b = b, W("p20", "closer")
CN("c3-shallow", a, b, [(GZ, 24), (GZ, 18)], step=2.4, rings=[{"at": GZ, "km": 0.5, "color": RED, "label": "NOT A DEEP BURST", "t": a + 0.5, "dashed": False, "angle": 300}],
   labels=[lb(offp(GZ, 0, 3), "A SHALLOW BURST", W("p20", "shallow"), YELLOW)])
a, b = b, W("p20", "and", 2)
RG("c3-bikini2", a, b, [(BIKINI, 300), (BIKINI, 200)], step=2.2, tag="REAL HISTORY", source=SRC_C, cities=[mk(BIKINI, "BIKINI LAGOON, 1946", a, WHITE, "target", 8)],
   labels=[lb(offp(BIKINI, 35, 35), "CLOSER TO BIKINI THAN OCEAN", W("p20", "Bikini"), YELLOW)])
a, b = b, S("p21")
RG("c3-ringed", a, b, [(offp(GZ, 0, 0), 200), (GZ, 150)], step=2.2, highlight=HLUS, cities=[mk(GZ, None, a, RED, "target", 8), mk(BKLYN, "BROOKLYN", W("p20", "land"), BLUE, "dot", 8), mk(JC, "NEW JERSEY", a + 0.3, BLUE, "dot", 8), mk(SIN, "STATEN ISLAND", a + 0.6, BLUE, "dot", 8)],
   labels=[lb(offp(GZ, 0, 22), "RINGED BY LAND ON EVERY SIDE", W("p20", "ringed"), YELLOW)])
a, b = S("p21"), W("p21", "so")
add(id="c3-split", type="split", start=round(a, 3), end=round(b, 3), tag="SIMULATION", left={"title": "AIR BURST", "sub": "the engine has it", "color": WHITE, "kind": "airburst"}, right={"title": "GROUND BURST", "sub": "the engine has it", "color": ORANGE, "kind": "groundburst"})
a, b = b, W("p21", "It")
CN("c3-standin", a, b, [(GZ, 30), (GZ, 20)], step=2.4, rings=[{"at": GZ, "km": 0.6, "color": ORANGE, "label": "GROUND BURST = STAND-IN", "t": a + 0.5, "dashed": False, "angle": 300}],
   labels=[lb(offp(GZ, 0, 3), "A SHOT ON THE HARBOUR BED", W("p21", "harbour"), WHITE)])
a, b = b, W("p21", "and", 2)
CN("c3-calib", a, b, [(GZ, 20), (GZ, 28)], step=2.0, labels=[lb(offp(GZ, 0, 3), "NOT AN UNDERWATER CALIBRATION", a + 0.3, YELLOW)])
a, b = b, S("p22")
CN("c3-unmeasured", a, b, [(GZ, 28), (GZ, 40)], step=2.0, labels=[lb(offp(GZ, 0, 3), "NO ONE HAS MEASURED IT", W("p21", "measured"), RED), lb(BKLYN, "BROOKLYN", a + 0.4, WHITE)])
a, b = S("p22"), S("p22") + 3.6
stamp("c3-newstart", a, b, "FEBRUARY 2026", "New START expired", WHITE, "REAL DATA", source=SRC_E)
a, b = b, W("p22", "Poseidon")
G2("c3-notreaty", a, b, [(a, 50, -20, 190), (a + 2.4, 55, 20, 195), (b, 55, 10, 190)], tag="REAL DATA", source=SRC_E, highlight=[{"iso": "643", "color": AMBER}, {"iso": "840", "color": BLUE}], caption="No treaty limits either side's forces.")
a, b = b, S("p23")
RG("c3-never", a, b, [([-20.0, 50.0], 5000), ([30.0, 62.0], 3000)], step=2.2, tag="REAL DATA", source=SRC_E, highlight=HLRU + HLUS,
   labels=[lb([20.0, 68.0], "POSEIDON: NEVER COUNTED", W("p22", "never"), AMBER)], cities=[mk(KH, "SEVMASH", a, AMBER, "base", 8)])
a, b = S("p23"), S("p24")
RG("c3-clockq", a, b, [(offp(GZ, 30, -30), 260), (GZ, 150)], step=1.6, highlight=HLUS, labels=[lb(offp(GZ, -20, 22), "THE CLOCK FROM THE SHORE", a + 0.3, YELLOW)],
   cities=[mk(GZ, "UPPER NEW YORK BAY", a, RED, "target", 8), mk(NYC, "NEW YORK", a + 0.3, BLUE, "dot", 8)])

# ================================================================== Chapter 04 [SIMULATION]: minute by minute
a = chapter("c4-card", S("p24"), 3.7, "CHAPTER 04", "Minute by minute", "SIMULATION")
b = W("p24", "takes")
RG("c4-sub", a, b, [([-40.0, 46.0], 3500), ([-50.0, 44.0], 2600)], step=2.4, highlight=HLUS, clock="T-72:00", clockLabel="BEFORE THE BURST", clockRate=0,
   ships=[ship([[-40.0, 47.0], [-52.0, 44.0]], a, b, "pla", AMBER, "LEAVES ITS SUBMARINE", 26)], labels=[lb([-46.0, 51.0], "FAR OUT IN THE ATLANTIC", a + 0.3, WHITE)],
   short={"camera": [{"t": 0, "center": [-46.0, 46.0], "widthKm": 3000}, {"t": 6, "center": [-50.0, 44.0], "widthKm": 2300}], "ships": [{"path": [[-40.0, 47.0], [-52.0, 44.0]], "t0": 0, "t1": round(b - a, 2), "kind": "pla", "color": AMBER, "size": 26, "wake": True, "label": "LEAVES ITS SUBMARINE"}], "labels": [{"at": [-46.0, 51.0], "text": "FAR OUT IN THE ATLANTIC", "color": WHITE}]})
a, b = b, S("p25")
RG("c4-days", a, b, [([-52.0, 43.0], 2800), ([-62.0, 41.0], 2000)], step=2.4, highlight=HLUS, clock="T-70:00", clockLabel="BEFORE THE BURST", clockRate=0,
   ships=[ship([[-52.0, 44.0], [-66.0, 40.5]], a, b, "pla", AMBER, "AN OCEAN TAKES DAYS", 26)], labels=[lb([-56.0, 47.5], "NOTHING ON THE SURFACE", W("p24", "nothing"), YELLOW)], cities=[mk(NYC, "NEW YORK", a, BLUE, "dot", 8)])
a, b = S("p25"), W("p25", "No")
RG("c4-turn", a, b, [([-70.0, 40.0], 1000), ([-72.5, 40.3], 700), ([-73.4, 40.3], 450)], step=2.2, highlight=HLUS, clock="T-06:00", clockLabel="BEFORE THE BURST", clockRate=0,
   ships=[ship([[-69.0, 39.6], [-71.5, 39.9], [-72.8, 40.1]], a, b, "pla", AMBER, "TURNS TOWARD THE COAST, SLOWS", 26)], cities=[mk(NYC, "NEW YORK", a, BLUE, "dot", 8)])
a, b = b, W("p25", "because")
add(id="c4-radar", type="radar", start=round(a, 3), end=round(b, 3), tag="SIMULATION", title="AIR DEFENCE RADAR", lines=[{"k": "BALLISTIC LAUNCHES", "v": "0"}, {"k": "MISSILES RISING", "v": "0"}, {"k": "WARNING", "v": "NONE"}], tracks=0, big="NO WARNING", bigColor="#FFD23F", footer="SIMULATION")
a, b = b, S("p26")
RG("c4-sky", a, b, [(offp(GZ, -20, 30), 260), (offp(GZ, 0, 10), 180)], step=2.0, highlight=HLUS, ships=[TORP(a, b, 0.5, 0.8, "NOTHING FALLS FROM THE SKY", 26)], cities=[mk(NYC, "NEW YORK", a, BLUE, "dot", 8)])
a, b = S("p26"), W("p26", "sonar")
RG("c4-contact", a, b, [(offp(GZ, -10, -10), 240), (GZ, 170)], step=2.0, highlight=HLUS, ships=[TORP(a, b, 0.7, 0.9, "ONE FAINT CONTACT", 22)], labels=[lb(offp(GZ, -30, 20), "AN OFFICER, SOMEWHERE", W("p26", "officer"), WHITE)])
a, b = b, W("p26", "In")
add(id="c4-sonar", type="radar", start=round(a, 3), end=round(b, 3), tag="SIMULATION", title="SONAR SCREEN", lines=[{"k": "CONTACTS", "v": "1"}, {"k": "CLASSIFICATION", "v": "UNKNOWN"}], tracks=1, big="WHAT IS IT?", bigColor="#FFD23F", footer="SIMULATION")
a, b = b, W("p26", "and", 2)
RG("c4-notime", a, b, [(GZ, 150), (offp(GZ, 5, 3), 200)], step=2.2, highlight=HLUS, clock="T-00:30", clockLabel="BEFORE THE BURST", clockRate=1,
   ships=[TORP(a, b, 0.85, 0.97, None, 24)], labels=[lb(offp(GZ, -20, 24), "NOT ENOUGH TIME TO DECIDE", W("p26", "enough"), RED)])
a, b = b, S("p27")
CN("c4-noise", a, b, [(GZ, 40), (GZ, 30)], step=2.4, clock="T-00:10", clockLabel="BEFORE THE BURST", clockRate=1, labels=[lb(offp(GZ, 0, 6), "LOST IN HARBOUR NOISE", W("p26", "lost"), YELLOW), lb(REDHOOK, "RED HOOK", a + 0.3, WHITE), lb(BAYONNE, "BAYONNE", a + 0.6, WHITE)])
# p27: minute zero
BOOM = W("p27", "warhead")
a, b = b, BOOM - 0.1
CN("c4-zero", a, b, [(GZ, 30), (GZ, 24)], step=2.4, clock="T-00:04", clockLabel="UNTIL THE BURST", clockRate=1, labels=[lb(offp(GZ, -5, 5), "5:12 PM", W("p27", "Five"), WHITE), lb(offp(GZ, 6, -4), "LOW SUN ON THE WATER", W("p27", "sun"), AMBER)])
a, b = b, S("p28")
CN("c4-flash", a, b, [(GZ, 26), (GZ, 20), (GZ, 16)], step=1.4, flash=a + 0.1, clock="T+00:00", clockLabel="MINUTE ZERO", clockRate=1, rings=[rk("fire", a + 1.0)], labels=[lb(offp(GZ, 0, 5), "THE WARHEAD GOES OFF", a + 0.5, RED)])
a, b = b, W("p28", "The", 2)
CN("c4-light", a, b, [(GZ, 18), (GZ, 26)], step=2.4, clock="T+00:04", clockLabel="SINCE THE BURST", clockRate=1, rings=[rk("fire", a - 1)], labels=[lb(offp(GZ, 0, 5), "FLAT WHITE LIGHT, OVER WATER", W("p28", "light"), WHITE)])
a, b = b, W("p28", "Much")
CN("c4-fire", a, b, [(GZ, 26), (GZ, 14)], step=2.4, clock="T+00:09", clockLabel="SINCE THE BURST", clockRate=1, rings=[rk("fire", a + 0.2)], labels=[fl(GZ, 0.2, 0.3, 14, "FIREBALL: 1.6 KM RADIUS", W("p28", "radius"), WHITE)])
a, b = b, S("p29")
CN("c4-overwater", a, b, [(GZ, 14), (GZ, 22)], step=2.6, clock="T+00:14", clockLabel="SINCE THE BURST", clockRate=1, rings=[rk("fire", a - 1)], labels=[lb(offp(GZ, 0, 5), "MUCH OF IT OVER WATER", a + 0.2, YELLOW)])
a, b = S("p29"), W("p29", "and")
CN("c4-column", a, b, [(GZ, 22), (GZ, 16)], step=2.2, clock="T+00:20", clockLabel="SINCE THE BURST", clockRate=1, rings=[rk("fire", a - 1)], labels=[lb(offp(GZ, 0, 4), "A COLUMN RISES", W("p29", "column"), WHITE)])
a, b = b, W("p29", "as")
CN("c4-surge", a, b, [(GZ, 16), (GZ, 30)], step=2.0, clock="T+00:25", clockLabel="SINCE THE BURST", clockRate=1, rings=[rk("fire", a - 1)], labels=[lb(offp(GZ, 0, 6), "CONTAMINATED BASE SURGE", W("p29", "contaminated"), AMBER)])
a, b = b, W("p29", "in")
RG("c4-bikini", a, b, [(BIKINI, 220), (BIKINI, 160)], step=2.2, tag="REAL HISTORY", source=SRC_C, cities=[mk(BIKINI, "BIKINI, 1946", a, WHITE, "target", 8)], labels=[lb(offp(BIKINI, 25, 25), "AS AT BIKINI", W("p29", "Bikini"), YELLOW)])
a, b = b, S("p30")
RG("c4-umbrella", a, b, [(ENEW, 200), (ENEW, 150)], step=2.2, tag="REAL HISTORY", source="Operation Hardtack I; DOE history", cities=[mk(ENEW, "ENEWETAK, 1958", a, WHITE, "target", 8)], labels=[lb(offp(ENEW, 25, 22), "HARDTACK UMBRELLA", W("p29", "Hardtack"), YELLOW)])
a, b = S("p30"), W("p30", "It")
CN("c4-shock", a, b, [(GZ, 18), (GZ, 30)], step=2.2, clock="T+00:34", clockLabel="SINCE THE BURST", clockRate=1, rings=[{"at": GZ, "km": FX["psi5_km"], "color": RED, "label": "THE SHOCK", "t": a + 0.4, "dashed": True, "angle": 80}])
a, b = b, W("p30", "and", 2)
CN("c4-cross", a, b, [(GZ, 26), (GZ, 32)], step=2.6, clock="T+00:40", clockLabel="SINCE THE BURST", clockRate=1, rings=[{"at": GZ, "km": FX["psi5_km"], "color": RED, "label": "SHOCK", "t": a - 1, "dashed": True, "angle": 80}],
   labels=[lb(BKLYN, "BROOKLYN", W("p30", "Brooklyn"), WHITE), lb(JC, "JERSEY CITY", W("p30", "Jersey"), WHITE)])
a, b = b, S("p31")
CN("c4-glass", a, b, [(GZ, 32), (GZ, 24)], step=2.6, clock="T+00:46", clockLabel="SINCE THE BURST", clockRate=1, labels=[lb(offp(GZ, 0, 6), "THE GLASS GOES FIRST", W("p30", "glass"), YELLOW)])
a, b = S("p31"), W("p31", "Inside")
CN("c4-ten", a, b, [(GZ, 30), (GZ, 24)], step=2.4, clock="T+01:00", clockLabel="SINCE THE BURST", clockRate=30, rings=RS("p20", a), labels=[lb(offp(GZ, 0, 6), "MINUTE ONE TO TEN", a + 0.3, WHITE)])
a, b = b, W("p31", "Crews")
CN("c4-noone", a, b, [(GZ, 24), (GZ, 16)], step=2.4, clock="T+03:30", clockLabel="SINCE THE BURST", clockRate=30, rings=RS("p20", a), labels=[lb(offp(GZ, 0, 4), "NO ONE LEFT TO RESPOND", W("p31", "left"), RED)])
a, b = b, W("p31", "and")
CN("c4-crews", a, b, [(GZ, 28), (GZ, 44)], step=2.4, clock="T+05:30", clockLabel="SINCE THE BURST", clockRate=30, rings=RS("p5", a), labels=[lb(offp(GZ, 8, 9), "CREWS AT THE DAMAGE EDGE", W("p31", "edge"), BLUE)])
a, b = b, S("p32")
RG("c4-water", a, b, [(GZ, 150), (offp(GZ, 0, 0), 200)], step=2.2, highlight=HLUS, clock="T+08:00", clockLabel="SINCE THE BURST", clockRate=30, zones=[zn(circ(GZ, FX["psi5_km"]), a + 0.2, RED, "THE ONE PLACE NOBODY CAN REACH BY WATER", 0.18, True, 2.4, True)])
a, b = S("p32"), S("p33")
CN("c4-howfar", a, b, [(GZ, 24), (GZ, 48)], step=2.4, rings=RS("p20", a), labels=[lb(offp(GZ, 0, 7), "HOW FAR DOES EACH REACH?", a + 0.2, YELLOW)])

# ================================================================== Chapter 05 [SIMULATION]: ring by ring
a = chapter("c5-card", S("p33"), 3.7, "CHAPTER 05", "One warhead, ring by ring", "SIMULATION")
RC = {"clock": "T+00:10", "clockLabel": "SINCE THE BURST", "clockRate": 0}
b = W("p33", "Inside")
CN("c5-fire", a, b, [(GZ, 8), (GZ, 6)], step=2.4, rings=[rk("fire", a + 0.3)], clock="T+00:10", clockLabel="SINCE THE BURST", clockRate=0, labels=[fl(GZ, 0.3, 0.3, 7, "FIREBALL: 1.6 KM RADIUS", a + 0.4, WHITE)])
a, b = b, W("p33", "burst")
CN("c5-nothing", a, b, [(GZ, 6), (GZ, 9)], step=2.4, rings=[rk("fire", a - 1)], clock="T+00:10", clockLabel="SINCE THE BURST", clockRate=0, labels=[fl(GZ, 0.0, 0.3, 7, "NOTHING IS LEFT STANDING", W("p33", "nothing"), RED)])
a, b = b, W("p33", "as")
CN("c5-crater", a, b, [(GZ, 9), (GZ, 14)], step=2.2, rings=[rk("fire", a - 1)], clock="T+00:10", clockLabel="SINCE THE BURST", clockRate=0, labels=[fl(GZ, 0.0, 0.3, 11, "COLUMN AND SURGE, NO CRATER", W("p33", "column"), AMBER)])
a, b = b, S("p34")
CN("c5-bikini", a, b, [(GZ, 14), (GZ, 18)], step=2.4, rings=[rk("fire", a - 1)], clock="T+00:10", clockLabel="SINCE THE BURST", clockRate=0, labels=[fl(GZ, 0.0, 0.3, 14, "AS AT BIKINI", a + 0.3, YELLOW)])
a, b = S("p34"), W("p34", "This")
CN("c5-20", a, b, [(GZ, 5), (GZ, 6)], step=2.8, rings=[rk("fire", a - 1), rk("p20", W("p34", "twenty"))], clock="T+00:20", clockLabel="SINCE THE BURST", clockRate=0, labels=[fl(GZ, 0.3, 0.3, 5.5, "20 PSI: 1.4 KM", W("p34", "pounds"), ORANGE)])
a, b = b, S("p35")
CN("c5-harbour", a, b, [(GZ, 6), (GZ, 12), (GZ, 12)], step=2.6, rings=[rk("fire", a - 1), rk("p20", a - 1)], clock="T+00:20", clockLabel="SINCE THE BURST", clockRate=0,
   labels=[lb(REDHOOK, "RED HOOK TERMINALS", W("p34", "terminals"), WHITE), lb(BAYONNE, "BAYONNE PIERS", W("p34", "piers"), WHITE), lb(offp(GZ, 0, 3), "PIERS AND SHIPS: DESTROYED", W("p34", "destroyed"), RED)])
a, b = S("p35"), W("p35", "Ordinary")
CN("c5-5", a, b, [(GZ, 12), (GZ, 22)], step=2.6, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", W("p35", "five"))], clock="T+00:30", clockLabel="SINCE THE BURST", clockRate=0, labels=[fl(GZ, 0.3, 0.3, 17, "5 PSI: 6.8 KM", W("p35", "pounds"), RED)])
a, b = b, W("p35", "ring")
CN("c5-houses", a, b, [(GZ, 22), (GZ, 26)], step=2.4, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1)], clock="T+00:30", clockLabel="SINCE THE BURST", clockRate=0,
   labels=[lb(BKLYN, "BROOKLYN", a + 0.4, WHITE), lb(offp(GZ, 0, 8), "ORDINARY HOUSES DO NOT SURVIVE", W("p35", "houses"), YELLOW)])
a, b = b, W("p35", "By")
CN("c5-area", a, b, [(GZ, 26), (GZ, 24)], step=2.4, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1)], clock="T+00:30", clockLabel="SINCE THE BURST", clockRate=0,
   zones=[zn(circ(GZ, FX["psi5_km"]), a + 0.3, RED, None, 0.2, False, 2.4, True)], labels=[lb(offp(GZ, 0, 7), "146 KM² INSIDE THE RING", W("p35", "forty-six"), RED)])
a, b = b, W("p35", "Narrows")
CN("c5-port", a, b, [(offp(GZ, -3, 0), 24), (offp(GZ, -4, 0), 26)], step=2.2, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1)], clock="T+00:30", clockLabel="SINCE THE BURST", clockRate=0,
   labels=[lb(PORT, "THE PORT", W("p35", "port"), WHITE)])
a, b = b, W("p35", "and", 3)
CN("c5-narrows", a, b, [(offp(GZ, -2, -2), 22), (offp(GZ, -3, -3), 26)], step=2.4, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1)], clock="T+00:30", clockLabel="SINCE THE BURST", clockRate=0,
   labels=[lb(NARR, "NARROWS BRIDGE APPROACHES", W("p35", "bridge"), WHITE), lb(SIN, "STATEN ISLAND, NORTH SHORE", W("p35", "Staten"), WHITE)])
a, b = b, S("p36")
CN("c5-manhattan", a, b, [(offp(GZ, 2, 3), 26), (offp(GZ, 2, 4), 22)], step=2.4, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1)], clock="T+00:30", clockLabel="SINCE THE BURST", clockRate=0,
   labels=[lb(LMAN, "LOWER MANHATTAN", W("p35", "Manhattan"), WHITE), lb(JC, "JERSEY CITY", W("p35", "Jersey"), WHITE)])
a, b = S("p36"), W("p36", "That")
CN("c5-burns", a, b, [(GZ, 28), (GZ, 38)], step=2.8, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", W("p36", "fourteen"))], clock="T+00:40", clockLabel="SINCE THE BURST", clockRate=0, labels=[fl(GZ, 0.3, 0.32, 33, "BURNS: 14 KM", W("p36", "kilometres"), AMBER)])
a, b = b, S("p37")
CN("c5-skin", a, b, [(GZ, 38), (GZ, 42)], step=2.8, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", a - 1)], clock="T+00:40", clockLabel="SINCE THE BURST", clockRate=0, labels=[fl(GZ, 0.0, 0.34, 40, "THIRD-DEGREE BURNS ON SKIN", W("p36", "third-degree"), YELLOW)])
a, b = S("p37"), W("p37", "windows")
CN("c5-1", a, b, [(GZ, 42), (GZ, 56)], step=2.8, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", a - 1), rk("p1", W("p37", "pound"))], clock="T+00:50", clockLabel="SINCE THE BURST", clockRate=0, labels=[fl(GZ, 0.3, 0.34, 50, "1 PSI: 18.5 KM", W("p37", "square"), TEAL)])
a, b = b, W("p37", "That")
CN("c5-glass", a, b, [(GZ, 56), (GZ, 62)], step=2.6, rings=RS("p1", a), clock="T+00:50", clockLabel="SINCE THE BURST", clockRate=0, labels=[fl(GZ, 0.0, 0.36, 60, "WINDOWS BREAK ACROSS THE BAY", W("p37", "break"), YELLOW)])
a, b = b, S("p38")
CN("c5-edge", a, b, [(GZ, 62), (GZ, 66)], step=2.4, rings=RS("p1", a), clock="T+00:50", clockLabel="SINCE THE BURST", clockRate=0, labels=[fl(GZ, 0.0, 0.36, 64, "THE EDGE OF THE MAP", W("p37", "edge"), WHITE)])
a, b = b, W("p38", "engine")
CN("c5-wave", a, b, [(GZ, 44), (GZ, 32)], step=2.4, labels=[lb(offp(GZ, 0, 6), "NOW THE WAVE", W("p38", "wave"), YELLOW), lb(NARR, "THE NARROWS", a + 0.8, WHITE)],
   short={"cities": [mk(GZ, "UPPER NEW YORK BAY", None, RED, "target", 8)], "labels": [{"at": offp(GZ, 0, 6), "text": "NOW THE WAVE", "color": YELLOW}, {"at": offp(GZ, 0, -5), "text": "UPPER NEW YORK BAY", "color": RED}, {"at": NARR, "text": "THE NARROWS", "color": WHITE}]})
a, b = b, W("p38", "bay")
CN("c5-noheight", a, b, [(GZ, 32), (GZ, 26), (GZ, 30)], step=2.6, labels=[lb(offp(GZ, 0, 5), "ENGINE DOES NOT MODEL WATER", a + 0.1, WHITE), lb(offp(GZ, 0, 3.5), "NO STUDY SCALES TO A HARBOUR", W("p38", "study"), WHITE), lb(offp(GZ, 0, -4), "WE GIVE NO HEIGHT", W("p38", "give"), RED)])
a, b = b, W("p38", "surge")
CN("c5-enclosed", a, b, [(GZ, 26), (GZ, 40)], step=2.2, labels=[lb(offp(GZ, 0, 6), "A SHALLOW, ENCLOSED BAY", W("p38", "shallow"), YELLOW), lb(BKLYN, "BROOKLYN", a + 0.4, WHITE)])
a, b = b, W("p38", "How")
RG("c5-surge", a, b, [(offp(GZ, 0, -20), 170), (offp(GZ, 0, 0), 170)], step=2.2, highlight=HLUS,
   lines=[ln([-73.9, 40.5], NARR, a + 0.2, a + 1.8, WHITE, "SURGE THROUGH THE NARROWS", False, 3), ln(NARR, GZ, a + 1.8, a + 3.0, WHITE, None, False, 3)], labels=[lb(offp(GZ, 30, 20), "SLOSH ALONG THE SHORES", W("p38", "slosh"), WHITE)])
a, b = b, W("p38", "only")
CN("c5-nobody", a, b, [(GZ, 30), (GZ, 26)], step=2.0, labels=[lb(offp(GZ, 0, 5), "HOW HIGH? NOBODY KNOWS", a + 0.2, YELLOW)])
a, b = b, W("p38", "three")
RG("c5-baker", a, b, [(BIKINI, 200), (BIKINI, 160)], step=2.4, tag="REAL HISTORY", source=SRC_C, cities=[mk(BIKINI, "BAKER, 1946: 23 KT", a, WHITE, "target", 8)],
   labels=[lb(offp(BIKINI, 28, 25), "THE ONLY WAVE WE CAN QUOTE", W("p38", "quote"), YELLOW)])
a, b = b, S("p39")
RG("c5-fell", a, b, [(BIKINI, 160), (BIKINI, 230)], step=2.4, tag="REAL HISTORY", source=SRC_C, cities=[mk(BIKINI, "BAKER: MEASURED 300 M OUT", a, WHITE, "target", 8)], rings=[rg(BIKINI, 4, a + 0.3, RED, None, False)],
   labels=[lb(offp(BIKINI, 38, 30), "FELL OFF QUICKLY WITH DISTANCE", W("p38", "quickly"), YELLOW)])
a, b = S("p39"), W("p39", "and")
num("c5-87", a, b, "87 TIMES", "Baker's yield: this simulation's warhead", "23 kt against about 2,000 kt", ORANGE, "SIMULATION", source="Scenario engine; Operation Crossroads")
a, b = b, W("p39", "That", 2)
CN("c5-scaled", a, b, [(GZ, 30), (GZ, 24)], step=2.2, labels=[lb(offp(GZ, 0, 5), "NOBODY HAS SCALED THAT UP", W("p39", "nobody"), RED)])
a, b = b, W("p39", "A")
CN("c5-honest", a, b, [(GZ, 24), (GZ, 36)], step=2.4, labels=[lb(offp(GZ, 0, 6), "THE HONEST ANSWER", W("p39", "honest"), YELLOW)])
a, b = b, W("p39", "A", 2)
CN("c5-local", a, b, [(GZ, 36), (GZ, 22)], step=2.2, labels=[lb(offp(GZ, 0, 4), "LOCAL SURGE: PLAUSIBLE", W("p39", "violent"), AMBER)])
a, b = b, W("p39", "experts")
RG("c5-claim", a, b, [(offp(GZ, 20, 20), 200), (offp(GZ, 20, 20), 300)], step=2.4, highlight=HLUS, cities=[mk(NYC, "NEW YORK", a, BLUE, "dot", 8)],
   labels=[lb(offp(GZ, 40, 40), "THE CLAIM: NOT A FINDING", W("p39", "claim"), RED)])
a, b = b, S("p40")
RG("c5-unreal", a, b, [(offp(GZ, 20, 20), 300), (offp(GZ, 40, 30), 200)], step=2.4, highlight=HLUS, cities=[mk(NYC, "NEW YORK", a, BLUE, "dot", 8)],
   labels=[lb(offp(GZ, 50, 55), "EXPERTS: UNREALISTIC", W("p39", "unrealistic"), YELLOW)])
a, b = S("p40"), W("p40", "What")
CN("c5-geometry", a, b, [(GZ, 66), (GZ, 50)], step=2.4, rings=RS("p1", a), labels=[fl(GZ, 0.0, 0.36, 58, "THE RINGS ARE ONLY GEOMETRY", W("p40", "geometry"), WHITE)])
a, b = b, W("p40", "So")
RG("c5-diffmap", a, b, [(offp(GZ, 20, 10), 220), (offp(GZ, 40, 10), 300)], step=2.4, highlight=HLUS, cities=[mk(NYC, "NEW YORK", a, BLUE, "dot", 8)], labels=[lb(offp(GZ, 30, 35), "A DIFFERENT MAP, BY THE HOUR", W("p40", "different"), YELLOW)])
a, b = b, S("p41")
RG("c5-morning", a, b, [(offp(GZ, 40, 10), 300), (offp(GZ, 40, 10), 220)], step=1.6, highlight=HLUS, labels=[lb(offp(GZ, 50, 45), "WHAT IS LEFT BY MORNING?", W("p40", "left"), YELLOW)], cities=[mk(GZ, None, a, RED, "target", 8)])

# ================================================================== Chapter 06 [SIMULATION]: the day after
a = chapter("c6-card", S("p41"), 3.7, "CHAPTER 06", "The day after", "SIMULATION")
b = W("p41", "channel")
CN("c6-harbour", a, b, [(GZ, 18), (GZ, 14)], step=2.4, **DA, rings=[rk("fire", 0.2), rk("p20", 0.2)], labels=[lb(offp(GZ, 0, 4), "FIRST CHANGE: THE HARBOUR", a + 0.1, YELLOW)])
a, b = b, W("p41", "At")
CN("c6-blocked", a, b, [(GZ, 14), (GZ, 24)], step=2.2, **DA, rings=[rk("fire", 0.2), rk("p20", 0.2)],
   zones=[zn(circ(GZ, 1.0), a + 0.2, RED, "CHANNEL BLOCKED BY WRECKS", 0.2, True, 2.4, True)], labels=[lb(offp(GZ, 0, -4), "WATER CONTAMINATED", W("p41", "contaminated"), AMBER)])
a, b = b, W("p41", "Only")
RG("c6-bikini", a, b, [(BIKINI, 200), (BIKINI, 150)], step=2.2, tag="REAL HISTORY", source=SRC_C, cities=[mk(BIKINI, "BIKINI, 1946", a, WHITE, "target", 8)],
   labels=[lb(offp(BIKINI, 25, 22), "HOSING AND SCRUBBING FAILED", W("p41", "hosing"), YELLOW)])
a, b = b, S("p42")
RG("c6-sand", a, b, [(BIKINI, 150), (BIKINI, 200)], step=2.2, tag="REAL HISTORY", source=SRC_C, cities=[mk(BIKINI, None, a, WHITE, "target", 8)],
   labels=[lb(offp(BIKINI, 30, 25), "ONLY SANDBLASTING WORKED", W("p41", "sandblasting"), YELLOW)])
PL = {"at": GZ, "bearing": 112, "lengthKm": 110, "widthKm": 22, "color": YELLOW, "label": "ASSUMED DRIFT"}
a, b = S("p42"), W("p42", "In")
RG("c6-plume0", a, b, [(offp(GZ, 20, -5), 150), (offp(GZ, 25, -8), 170)], step=2.6, **DA, highlight=HLUS, cities=[mk(GZ, None, a, RED, "target", 8)],
   plume=dict(PL, t0=a + 0.6, t1=b - 0.2), labels=[lb(offp(GZ, -8, 22), "SECOND CHANGE: THE PLUME", a + 0.3, YELLOW)])
a, b = b, W("p42", "so")
RG("c6-wind", a, b, [(offp(GZ, 25, -8), 170), (offp(GZ, 30, -10), 200)], step=2.6, **DA, highlight=HLUS, cities=[mk(GZ, None, a, RED, "target", 8)],
   plume=dict(PL, t0=0.0, t1=b - a - 0.2), labels=[lb(offp(GZ, -20, 24), "WIND FROM THE WNW (ASSUMED)", W("p42", "wind"), YELLOW)])
a, b = b, W("p42", "That")
RG("c6-across", a, b, [(offp(GZ, 30, -10), 200), (offp(GZ, 45, -15), 260)], step=2.2, **DA, highlight=HLUS, cities=[mk(GZ, None, a, RED, "target", 8), mk(BKLYN, "BROOKLYN", W("p42", "Brooklyn"), BLUE, "dot", 8), mk(QUEENS, "QUEENS", W("p42", "Queens"), BLUE, "dot", 8), mk(LISOUTH, "LONG ISLAND SOUTH SHORE", W("p42", "south"), BLUE, "dot", 8)],
   plume=dict(PL, t0=0.0, t1=b - a - 0.2))
a, b = b, W("p42", "Water")
RG("c6-choice", a, b, [(offp(GZ, 45, -15), 260), (offp(GZ, 60, -20), 340)], step=2.4, **DA, highlight=HLUS, plume=dict(PL, t0=0.0, t1=b - a - 0.2), cities=[mk(GZ, None, a, RED, "target", 8)],
   labels=[lb(offp(GZ, 20, 45), "THAT WIND IS OUR CHOICE", W("p42", "choice"), YELLOW), lb(offp(GZ, 40, 33), "REAL WIND WOULD DIFFER", W("p42", "Real"), WHITE)])
a, b = b, S("p43")
RG("c6-surge", a, b, [(offp(GZ, 20, -5), 200), (GZ, 150)], step=2.8, **DA, highlight=HLUS, cities=[mk(GZ, None, a, RED, "target", 8)],
   labels=[lb(offp(GZ, 20, 30), "LESS FALLOUT, HOT SURGE", W("p42", "less"), AMBER)], plume=dict(PL, t0=0.0, t1=b - a - 0.2))
a, b = S("p43"), W("p43", "The", 2)
CN("c6-dark", a, b, [(GZ, 44), (GZ, 36)], step=2.4, **DA, rings=RS("b", a), labels=[lb(offp(GZ, 0, 8), "THIRD CHANGE: DARK", a + 0.2, YELLOW)])
a, b = b, W("p43", "so")
CN("c6-waterfront", a, b, [(GZ, 36), (GZ, 28)], step=2.4, **DA, rings=RS("b", a), labels=[lb(LMAN, "LOWER MANHATTAN", a + 0.2, WHITE), lb(offp(GZ, 0, 6), "THE WATERFRONT", W("p43", "waterfront"), RED)])
a, b = b, W("p43", "and", 3)
CN("c6-power", a, b, [(GZ, 28), (GZ, 24)], step=2.4, **DA, rings=RS("b", a), labels=[lb(offp(GZ, 0, 6), "POWER AND PHONE NETWORKS STOP", W("p43", "power"), YELLOW)])
a, b = b, W("p43", "How")
CN("c6-terminals", a, b, [(offp(GZ, -3, 0), 22), (offp(GZ, -4, 0), 18)], step=2.2, **DA, rings=RS("p20", a), labels=[lb(PORT, "CONTAINER TERMINALS EMPTY", W("p43", "container"), WHITE)])
a, b = b, W("p43", "Every")
CN("c6-howlong", a, b, [(GZ, 24), (GZ, 36)], step=2.6, **DA, rings=RS("b", a), labels=[lb(offp(GZ, 0, 6), "HOW LONG: NO STUDY SAYS", W("p43", "long"), YELLOW)])
a, b = b, S("p44")
CN("c6-ring", a, b, [(GZ, 40), (GZ, 56)], step=2.6, **DA, rings=RS("p1", a), labels=[fl(GZ, 0.0, 0.36, 48, "RINGS, NOT A COUNT OF PEOPLE", W("p43", "figure"), WHITE)])
OUTS = [([-66.0, 41.0], [-71.0, 40.4]), ([-66.0, 39.5], [-70.8, 40.0]), ([-66.5, 38.2], [-70.6, 39.6])]
a, b = S("p44"), W("p44", "Ships")
RG("c6-sea", a, b, [([-72.0, 40.2], 700), ([-71.0, 40.2], 560)], step=2.4, **DA, highlight=HLUS, cities=[mk(NYC, "NEW YORK", a, RED, "target", 8)],
   labels=[lb([-68.0, 43.5], "FOURTH CHANGE: OUT AT SEA", a + 0.2, YELLOW)], ships=[ship([p, q], a, a + 4.0, "cargo", WHITE, None, 20, t=a + 0.1 * i) for i, (p, q) in enumerate(OUTS)])
a, b = b, W("p44", "and")
RG("c6-nodock", a, b, [([-71.0, 40.2], 560), ([-71.0, 40.2], 600)], step=2.4, **DA, highlight=HLUS, cities=[mk(NYC, "NEW YORK", a, RED, "target", 8)],
   ships=[ship([p, q], a, b, "cargo", WHITE, "NOWHERE TO DOCK" if i == 0 else None, 20, t=a) for i, (p, q) in enumerate([([-66.0, 41.0], [-71.0, 40.4]), ([-66.0, 39.5], [-70.8, 40.0]), ([-66.5, 38.2], [-70.6, 39.6])])], labels=[lb([-68.0, 42.5], "CONTAMINATED CHANNEL TO AVOID", W("p44", "contaminated"), AMBER)])
a, b = b, W("p44", "their")
RG("c6-turn", a, b, [([-71.0, 40.2], 600), ([-70.0, 40.0], 700)], step=2.4, **DA, highlight=HLUS, cities=[mk(NYC, "NEW YORK", a, RED, "target", 8)],
   ships=[ship([[-70.6, 40.2], [-70.0, 41.8]], a, b, "cargo", WHITE, "THEY SLOW AND TURN", 20, t=a), ship([[-70.5, 39.8], [-72.5, 37.8]], a, b, "cargo", WHITE, None, 20, t=a), ship([[-70.8, 40.0], [-68.5, 38.6]], a, b, "cargo", WHITE, None, 20, t=a)])
a, b = b, S("p45")
RG("c6-routes", a, b, [([-70.0, 40.0], 700), ([-72.0, 40.0], 1100)], step=2.6, **DA, highlight=HLUS, cities=[mk(NYC, "NEW YORK", a, RED, "target", 8)],
   labels=[lb([-69.0, 43.5], "OTHER PORTS: NOT MODELLED", W("p44", "ports"), YELLOW)],
   ships=[ship([[-70.6, 40.2], [-69.0, 42.5]], a, b, "cargo", WHITE, None, 20, t=a), ship([[-70.5, 39.8], [-74.5, 36.5]], a, b, "cargo", WHITE, None, 20, t=a)])
a, b = S("p45"), W("p45", "Retaliate")
G2("c6-question", a, b, [(a, 40, -70, 210), (a + 2.4, 40, -73, 220), (b, 39, -76, 225)], **DA, highlight=[{"iso": "840", "color": BLUE}], markers=[mk(NYC, "NEW YORK", 0.2, RED, "target", 7), mk(WASH, "WASHINGTON", 2.5, BLUE, "dot", 7)], caption="What does Washington do?")
a, b = b, W("p45", "In")
RG("c6-options", a, b, [(WASH, 700), (offp(WASH, 100, 60), 900)], step=2.2, **DA, highlight=HLUS, cities=[mk(WASH, "WASHINGTON", a, BLUE, "dot", 8), mk(NYC, None, a, RED, "target", 8)],
   labels=[lb(offp(WASH, 80, -80), "RETALIATE", W("p45", "Retaliate"), RED), lb(offp(WASH, 80, -100), "WAIT", W("p45", "wait"), YELLOW), lb(offp(WASH, 80, -120), "OR NEGOTIATE", W("p45", "negotiate"), TEAL)])
a, b = b, S("p46")
RG("c6-never", a, b, [(offp(WASH, 100, 60), 900), (offp(GZ, 0, 0), 500)], step=2.2, **DA, highlight=HLUS, cities=[mk(NYC, "NEW YORK", a, RED, "target", 8)], labels=[lb(offp(GZ, 0, 70), "THE ANSWER IS NEVER GIVEN", W("p45", "never"), YELLOW)])
a, b = S("p46"), W("p46", "with")
RG("c6-night", a, b, [(offp(GZ, 20, -5), 220), (offp(GZ, 20, -5), 170)], step=2.4, **DA, highlight=HLUS, cities=[mk(GZ, "THE HARBOUR, DARK", a + 0.3, RED, "target", 8)],
   labels=[lb(offp(GZ, -6, 24), "A BUSY AMERICAN HARBOUR", W("p46", "busiest"), WHITE)])
a, b = b, S("p47")
RG("c6-final", a, b, [(offp(GZ, 25, -6), 170), (offp(GZ, 45, -12), 260), (offp(GZ, 60, -15), 340)], step=2.4, **DA, highlight=HLUS, cities=[mk(GZ, None, a, RED, "target", 8)],
   plume=dict(PL, t0=a + 0.2, t1=b - 0.3), labels=[lb(offp(GZ, 20, 38), "A PLUME LEANING EAST", W("p46", "plume"), YELLOW)])

bikini_fix()

# ------------------------------------------------------------------ End slate
add(id="end", type="endslate", start=round(S("p47"), 3), end=END, tag="", title="Next scenario", line="False alarm to real launch: Petrov, 1983, and a simulated spoofed warning.")

# ------------------------------------------------------------------ audio plan and output
b0 = max(0.0, round(min(FLT - 0.3, W("p02", "simulation") - 0.3), 2))
flash_ts = [s["start"] + s["flashT"] + 0.1 for s in shots if s.get("flashT") is not None] + [s["start"] + s["burst"]["t"] + 0.1 for s in shots if "burst" in s and s["burst"]["t"] >= 0]
booms = sorted(round(t, 2) for t in flash_ts)
episode = {"slug": EP.name, "fps": 60, "width": 1920, "height": 1080, "durationSeconds": END,
           "banner": {"start": b0, "end": round(b0 + 3.0, 2)},
           "musicPlan": [
               {"src": "bed_tense.mp3", "from": 0, "to": S("p06") + 1, "loop": [3, 92], "gain_db": -14},
               {"src": "bed.mp3", "from": S("p06") - 1, "to": S("p17") + 1, "loop": [2, 174], "gain_db": -17},
               {"src": "bed_tense.mp3", "from": S("p17") - 1, "to": END, "loop": [3, 92], "gain_db": -14},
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
    dur = s["end"] - s["start"]
    flag += "  <-- SHORT" if dur < 1.2 else ""
    print(f"{s['id']:14} {s['type']:9} {s['start']:7.1f} {s['end']:7.1f} {dur:5.1f}{flag}")
    prev = s["end"]
print(len(shots), "shots,", episode["durationSeconds"], "s")
