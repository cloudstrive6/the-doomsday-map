"""Director pass for episode 025: builds episode.json from narration/timing.json, words.json and scenario.computed.json.
Run from the studio root:  python -m studio shotlist 025-taiwan-strait-nuclear-warning-shot
Payoff first: the 8 kt air burst over open Pacific east of Taiwan at about 4 s (flash on "nuclear", under the banner),
then the run-up (one DF-26, 6.2 minutes), the 2024 ICBM test, the near misses, the simulated trigger, the first
seventy-two hours, the rings (an open-water city file, nothing built to show), and the day after.
Actors: China amber, Taiwan teal, US blue, Japan white, the missile red; red only for strikes and SIMULATION.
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





ST = {s["id"]: s for s in sc["strikes"]}
FX = ST["df26-warning"]["effects"]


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
    d["angle"] = {"fire": 300, "p20": 20, "p5": 80, "b": 150, "p1": 200}[key]
    return d


def RS(upto, t):
    order = ["fire", "p20", "p5", "b", "p1"]
    return [rk(k, t) for k in order[:order.index(upto) + 1]]


def G2(sid, a, b, keys, **kw):
    """globe shot, keys (t_abs or 's', lat, lon, scale)"""
    ks = [(0 if t == "s" else round(t - a, 2), la, lo, s) for t, la, lo, s in keys]
    add(id=sid, type="globe", start=round(a, 3), end=round(b, 3), tag=kw.pop("tag", "SIMULATION"), sun=SUN,
        camera=[{"t": t, "lat": la, "lon": lo, "scale": round(s * 1.75)} for t, la, lo, s in ks], **kw)


def num(sid, a, b, value, label, sub=None, color=WHITE, tag="SIMULATION", **kw):
    add(id=sid, type="number", start=round(a, 3), end=round(b, 3), tag=tag, value=value, label=label, sub=sub, color=color, **kw)




def STAT(clock, label, rate=0):
    return {"clock": clock, "clockLabel": label, "clockRate": rate}


# ------------------------------------------------------------------ places (lon, lat); nuclear numbers come from the engine only
BRG26 = [ST["df26-warning"]["launch_lon"], ST["df26-warning"]["launch_lat"]]
GZ = [ST["df26-warning"]["target_lon"], ST["df26-warning"]["target_lat"]]
BRG17 = [ST["df17-kadena"]["launch_lon"], ST["df17-kadena"]["launch_lat"]]
KAD = [ST["df17-kadena"]["target_lon"], ST["df17-kadena"]["target_lat"]]
BOMB = [ST["jassm-fujian"]["launch_lon"], ST["jassm-fujian"]["launch_lat"]]
FUJ = [ST["jassm-fujian"]["target_lon"], ST["jassm-fujian"]["target_lat"]]
F26 = ST["df26-warning"]["flight_min"] * 60          # 372 story seconds
HUAL, YONA, XIA, KIN, MATSU = [121.6, 23.98], [123.0, 24.45], [118.09, 24.48], [118.4, 24.45], [119.95, 26.16]
TPE, HSIN, YOKO, TOK = [121.56, 25.04], [120.97, 24.8], [139.67, 35.28], [139.7, 35.7]
HAIN, FPOLY, WASH, MOSC, SHENZ, BEIJ = [110.3, 19.6], [-145.0, -15.0], [-77.04, 38.9], [37.62, 55.75], [114.06, 22.54], [116.4, 39.9]
HIRO, NAG, CAMB = [132.45, 34.39], [129.87, 32.75], [-71.1, 42.37]
TW = [121.0, 23.8]
STR = [120.0, 24.8]
PHIL = [128.0, 22.0]
HLC = [hl("156", AMBER, 0.08)]
HLT = [hl("158", TEAL, 0.12)]
HLJ = [hl("392", WHITE, 0.06)]
HLU = [hl("840", BLUE, 0.10)]
HLCT = HLC + HLT
HLALL = HLC + HLT + HLJ
LEG = [{"text": "CHINA", "color": AMBER}, {"text": "TAIWAN", "color": TEAL}, {"text": "US AND JAPAN", "color": BLUE}]
SRC_A15 = "Reuters; China defence ministry statement, 25 September 2024"
SRC_FAS = "FAS Status of World Nuclear Forces 2026; Pentagon China Military Power Report 2025"
SRC_H = "US State Dept Office of the Historian; CRS; Taiwan government records"
SRC_BB = "Bloomberg Economics, February 2026"


def pos(s):
    return lerp(BRG26, GZ, s / F26)


def flyS(a, b, s0, s1, label=None, size=26, color=RED):
    return ship([pos(s0), pos(s1)], a, b, "pla", color, label, size, t=a + 0.02)


def TCK(a, b, s0, s1, label="SINCE LAUNCH"):
    s0, s1 = int(s0), int(s1)
    return {"clock": f"T+{s0 // 60:02d}:{s0 % 60:02d}", "clockLabel": label, "clockRate": round((s1 - s0) / (b - a), 2)}


def TCD(a, b, s0, s1, label="UNTIL THE BURST"):
    r0 = int(F26) - int(s0)
    return {"clock": f"T-{r0 // 60:02d}:{r0 % 60:02d}", "clockLabel": label, "clockRate": round((s1 - s0) / (b - a), 2)}


def circ_gz(km):
    return circ(GZ, km)


def OPEN(sid, a, b, w0, w1, rings=(), step=3.4, flash=None, **kw):
    pts = [(GZ, w0), (GZ, w1)]
    if abs(w0 - w1) < 0.1 * w0:
        pts = [(GZ, w0), (GZ, w0 * 0.78), (GZ, w1)]
    CT(sid, a, b, "open-pacific-sim", GZ, pts, rings=rings, flash=flash, step=step, **kw)


def ring_all(t):
    return [rk(k, t) for k in ('fire', 'p20', 'p5', 'b', 'p1')]


# ================================================================== Cold open [SIMULATION]
FL = round(W("p01", "nuclear") + 0.05, 2)
a, b = 0.0, FL
RG("open-run", a, b, [([119.5, 24.4], 1900), ([121.8, 24.0], 1500), ([123.4, 23.4], 1150)], step=1.4, tag="SIMULATION", **TCD(a, b, 0, F26), highlight=HLCT,
   ships=[ship([pos(0), pos(F26 * 0.97)], 0.05, b, "pla", RED, "DF-26", 28, t=0.05)],
   cities=[mk(BRG26, None, 0.1, AMBER, "base", 8), mk(GZ, "OPEN PACIFIC", 0.4, RED, "target", 8)],
   labels=[lb([121.0, 23.6], "TAIWAN", 0.3, TEAL), lb([115.3, 25.9], "SOUTHERN CHINA", 0.2, AMBER)])
a, b = FL, S("p02")
RG("open-flash", a, b, [(GZ, 1000), (GZ, 640), (GZ, 460)], step=1.5, tag="SIMULATION", clock="T+00:00", clockLabel="THE BURST", clockRate=1, highlight=HLALL,
   burst={"at": GZ, "t": a + 0.12, "km": 25, "fade": 7},
   rings=[rg(GZ, 25, a + 0.9, WHITE, "FIREBALL (NOT TO SCALE)", False)],
   labels=[lb(offp(GZ, 0, 130), "8 KT AIR BURST (SIMULATED)", a + 0.8, WHITE), lb([122.9, 24.0], "YONAGUNI, JAPAN", a + 1.8, WHITE), lb([121.7, 23.3], "TAIWAN", a + 2.4, TEAL)])
a, b = b, S("p03")
RG("open-notreal", a, b, [(GZ, 520), ([122.9, 24.0], 1100), ([121.2, 24.2], 1800)], step=2.8, tag="SIMULATION", clock="T+00:30", clockLabel="THE BURST", clockRate=1, highlight=HLALL,
   burst={"at": GZ, "t": a - 5.0, "km": 20, "fade": 9},
   cities=[mk(GZ, "OPEN WATER", a + 0.3, RED, "target", 8)], labels=[lb([121.3, 25.9], "IT HAS NOT HAPPENED", W("p02", "not"), YELLOW), lb([124.6, 21.8], "SIMULATION", a + 1.0, RED)])
a, b = S("p03"), W("p03", "The")
RG("open-brigade", a, b, [([115.0, 25.4], 1500), (BRG26, 900), (BRG26, 620)], step=2.4, tag="SIMULATION", **STAT("T-06:12", "UNTIL THE BURST"), caption="Six minutes earlier.", highlight=HLCT,
   cities=[mk(BRG26, "MISSILE BRIGADE (LOCATION SIMULATED)", a + 0.3, AMBER, "base", 8)], labels=[lb(offp(BRG26, 0, 150), "SOUTHERN CHINA", a + 0.1, AMBER), lb(offp(BRG26, 120, -110), "ONE ORDER", W("p03", "one"), RED)])
a, b = b, W("p03", "Nobody")
RG("open-either", a, b, [(offp(BRG26, 100, 0), 1100), (offp(BRG26, 150, 0), 800), (offp(BRG26, 250, 0), 1300)], step=2.4, tag="SIMULATION", **STAT("T-06:12", "UNTIL THE BURST"), highlight=HLCT,
   cities=[mk(BRG26, None, a, AMBER, "base", 8)], labels=[lb(offp(BRG26, -80, 110), "NUCLEAR WARHEAD", W("p03", "nuclear"), RED), lb(offp(BRG26, -80, 60), "OR CONVENTIONAL", W("p03", "conventional"), YELLOW)],
   ships=[ship([BRG26, offp(BRG26, 120, 10)], W("p03", "launcher"), b, "pla", RED, "ON ITS LAUNCHER", 26)])
a, b = b, S("p04")
T0 = a + 0.3
RG("open-fly", a, b, [([116.4, 24.8], 1700), ([119.5, 24.3], 2000), ([121.8, 24.0], 1900)], step=2.6, tag="SIMULATION", **cd(a, b, T0, b - 0.3, F26), highlight=HLCT,
   ships=[fly(a, b, BRG26, GZ, T0, b - 0.3, "NUCLEAR OR NOT?", 26)], cities=[mk(GZ, None, a, RED, "target", 8)],
   labels=[lb([119.6, 22.8], "NOBODY CAN TELL WHICH", W("p03", "Nobody") + 0.3, YELLOW)])
a, b = S("p04"), W("p04", "and")
RG("open-why1", a, b, [(GZ, 700), (offp(GZ, -60, 0), 1100)], step=2.6, tag="SIMULATION", highlight=HLCT, clock="T+00:30", clockLabel="THE BURST", clockRate=1,
   cities=[mk(GZ, "OPEN WATER", a + 0.2, RED, "target", 8)], labels=[lb(offp(GZ, 0, 160), "WHY FIRE AT OPEN WATER?", a + 0.5, YELLOW)])
a, b = b, S("p05")
RG("open-why2", a, b, [([128.0, 28.0], 2600), ([131.0, 29.0], 3600)], step=2.6, tag="SIMULATION", highlight=HLALL + HLU, legend=LEG,
   cities=[mk(GZ, None, a, RED, "target", 8), mk(YOKO, "YOKOSUKA", a + 0.4, BLUE, "base", 8)], labels=[lb([128.0, 31.5], "WHAT DOES AMERICA DO NEXT?", W("p04", "America"), YELLOW)])

# ================================================================== Chapter 01 [REAL DATA]
a = chapter("c1-card", S("p05"), 3.7, "CHAPTER 01", "The line China says it will not cross", "REAL DATA")
b = W("p05", "into")
RDt = lambda sid, a, b, pts, step=3.6, **kw: RG(sid, a, b, pts, step, tag=kw.pop("tag", "REAL DATA"), **kw)
RHt = lambda sid, a, b, pts, step=3.6, **kw: RG(sid, a, b, pts, step, tag=kw.pop("tag", "REAL HISTORY"), **kw)
RDt("c1-hainan", a, b, [(HAIN, 1500), (offp(HAIN, 300, 0), 2400)], step=2.6, source=SRC_A15, caption="25 September 2024.", highlight=HLC,
    cities=[mk(HAIN, "HAINAN ISLAND", W("p05", "Hainan") - 0.3, AMBER, "base", 8)], labels=[lb(offp(HAIN, 0, 200), "CHINA FIRES AN ICBM", W("p05", "intercontinental"), RED)])
a, b = b, W("p05", "It")
G2("c1-icbm", a, b, [(a, 5, 130, 260), (a + 3.0, -2, 170, 280), (b, -8, -165, 260)], tag="REAL DATA", source=SRC_A15, highlight=[{"iso": "156", "color": AMBER}],
   markers=[mk(HAIN, "HAINAN", 0.0, AMBER, "base", 7), mk(FPOLY, "PACIFIC, NEAR FRENCH POLYNESIA", round(W("p05", "Pacific") - a, 2), RED, "target", 7)],
   arcs=[{"from": HAIN, "to": FPOLY, "t0": 0.2, "t1": round(b - a - 0.4, 2), "color": RED, "width": 3, "loft": 0.5}], caption="A dummy warhead, about 11,500 km.")
a, b = b, W("p05", "published")
G2("c1-warned", a, b, [(a, 20, -170, 230), (a + 3.0, 25, -130, 250), (b, 30, -105, 260)], tag="REAL DATA", source=SRC_A15, highlight=[{"iso": "156", "color": AMBER}, {"iso": "840", "color": BLUE}],
   markers=[mk(BEIJ, "CHINA", 0.0, AMBER, "base", 7), mk(WASH, "UNITED STATES", round(W("p05", "United") - a, 2), BLUE, "dot", 7)],
   arcs=[{"from": BEIJ, "to": WASH, "t0": round(W("p05", "warned") - a, 2), "t1": round(b - a - 0.2, 2), "color": YELLOW, "width": 2.5, "loft": 0.3}], caption="It warned the US and others first.")
a, b = b, S("p06")
RDt("c1-photos", a, b, [(HAIN, 1800), (offp(HAIN, 400, 200), 2800)], step=2.0, source=SRC_A15, highlight=HLC,
    cities=[mk(HAIN, "HAINAN ISLAND", a, AMBER, "base", 8)], labels=[lb(offp(HAIN, 0, 250), "PHOTOGRAPHS PUBLISHED", W("p05", "photographs"), YELLOW)])
a, b = S("p06"), W("p06", "One")
G2("c1-1980", a, b, [(a, -5, -170, 230), (a + 3.0, 5, 150, 250), (b, 15, 120, 230)], tag="REAL DATA", source=SRC_A15, highlight=[{"iso": "156", "color": AMBER}],
   markers=[mk(HAIN, "HAINAN", 0.0, AMBER, "base", 7), mk(FPOLY, "OPEN OCEAN", round(W("p06", "open") - a, 2), RED, "target", 7), mk([-100, 10], "FIRST SINCE 1980", round(W("p06", "since") - a, 2), YELLOW, "ring", 7)], arcs=[{"from": HAIN, "to": FPOLY, "t0": 0.0, "t1": 1.5, "color": RED, "width": 3, "loft": 0.5}],
   caption="The first of that range into open ocean since 1980.")
a, b = b, W("p06", "from")
RDt("c1-harvard", a, b, [([-170.0, 30.0], 7000), ([-150.0, 32.0], 8500)], step=2.6, source="Harvard analyst, cited in Reuters; see research.md A15", highlight=HLU,
    labels=[lb([-150.0, 40.0], "ONE HARVARD ANALYST SPECULATED", W("p06", "Harvard"), WHITE), lb([-150.0, 36.0], "A SIGNAL TO DETER AMERICA", W("p06", "deter"), YELLOW)])
a, b = b, W("p06", "China")
RDt("c1-fight", a, b, [(offp(TW, 100, 0), 1700), (offp(TW, 150, 0), 1300)], step=2.6, source="Harvard analyst, cited in Reuters; see research.md A15", highlight=HLCT,
    cities=[mk(TPE, "TAIWAN", a + 0.2, TEAL, "dot", 8)], labels=[lb([124.5, 26.2], "NUCLEAR WEAPONS", W("p06", "nuclear"), RED), lb([124.5, 25.4], "IN A FIGHT OVER TAIWAN", W("p06", "fight"), WHITE)])
a, b = b, W("p06", "our")
RDt("c1-seen", a, b, [(HAIN, 2400), (offp(HAIN, 500, 100), 3000)], step=2.8, source=SRC_A15, highlight=HLC, labels=[lb(offp(HAIN, 100, 300), "CHINA CHOSE TO BE SEEN", W("p06", "chose"), AMBER)])
a, b = b, S("p07")
RG("c1-copies", a, b, [([119.6, 24.2], 1700), ([121.0, 23.8], 1300)], step=2.6, tag="SIMULATION", highlight=HLCT,
   lines=[ln(BRG26, GZ, a + 0.3, a + 2.6, RED, "OUR WARNING SHOT", True, 2.6)], cities=[mk(BRG26, None, a, AMBER, "base", 8), mk(GZ, None, a + 0.3, RED, "target", 8)])
a, b = S("p07"), W("p07", "built")
RG("c1-keep", a, b, [(GZ, 900), (offp(GZ, -80, 0), 1300)], step=3.0, tag="SIMULATION", highlight=HLCT, cities=[mk(GZ, "OPEN WATER", a + 0.2, RED, "target", 8)],
   labels=[lb(offp(GZ, 0, 190), "KEEP THAT IN MIND", a + 0.2, WHITE)])
a, b = b, S("p08")
RG("c1-question", a, b, [(offp(GZ, -80, 0), 1300), (offp(GZ, -200, 30), 1800)], step=3.2, tag="SIMULATION", highlight=HLCT, cities=[mk(GZ, None, a, RED, "target", 8)],
   labels=[lb(offp(GZ, -80, 280), "BUILT TO BE SEEN", a + 0.2, YELLOW), lb(offp(GZ, -80, 210), "THAT IS THE QUESTION", W("p07", "question"), WHITE)])
a, b = S("p08"), W("p08", "at")
RDt("c1-nfu", a, b, [([108.0, 33.0], 3400), ([112.0, 33.0], 3000)], step=2.6, source="China defence white paper, 23 July 2019", highlight=HLC, countryLabels=[cl("156", "CHINA", AMBER)],
    labels=[lb([108.0, 27.0], "DECLARED POLICY", W("p08", "declared"), WHITE)])
a, b = b, W("p08", "Some")
stamp("c1-nfu-stamp", a, b, "NO FIRST USE", "At any time and under any circumstances", AMBER, "REAL DATA", source="China defence white paper, 23 July 2019")
a, b = b, S("p09")
RDt("c1-little", a, b, [([112.0, 33.0], 3000), ([112.0, 31.0], 2400), ([114.0, 30.0], 2800)], step=3.0, source="Bulletin of the Atomic Scientists; Pentagon 2025", highlight=HLC, countryLabels=[cl("156", "CHINA", AMBER)],
    labels=[lb([108.0, 27.0], "SOME ANALYSTS SEE", W("p08", "Some"), WHITE), lb([108.0, 25.5], "LITTLE EVIDENCE IT CHANGED", W("p08", "little"), YELLOW)])
a, b = S("p09"), W("p09", "only")
num("c1-620", a, b, "620", "estimated warheads", "China, start of 2026", AMBER, "REAL DATA", countTo=620, source=SRC_FAS)
a, b = b, W("p09", "Pentagon")
num("c1-34", a, b, "34", "deployed on long-range missiles", "the rest in reserve", AMBER, "REAL DATA", countTo=34, source=SRC_FAS)
a, b = b, S("p10")
num("c1-1000", a, b, "1,000+", "expected by 2030", "Pentagon projection", YELLOW, "REAL DATA", source=SRC_FAS)
a, b = S("p10"), W("p10", "below")
RDt("c1-first", a, b, [([108.0, 33.0], 3400), ([110.0, 31.0], 2800)], step=2.4, source="Pentagon China Military Power Report 2025", highlight=HLC, countryLabels=[cl("156", "CHINA", AMBER)],
    labels=[lb([108.0, 26.0], "FIRST TIME: A NUMBER", W("p10", "first"), WHITE), lb([108.0, 25.0], "FOR LOW-YIELD WARHEADS", W("p10", "low-yield"), YELLOW)])
a, b = b, W("p10", "One")
num("c1-10kt", a, b, "<10 KT", "low-yield warheads", "the first Pentagon yield estimate", AMBER, "REAL DATA", source="Pentagon China Military Power Report 2025")
a, b = b, W("p10", "whose")
RDt("c1-df26", a, b, [(offp(BRG26, 1200, 0), 5200), (offp(BRG26, 1500, 100), 6200), (offp(BRG26, 1200, 100), 5600)], step=3.4, source="CSIS Missile Threat; Pentagon 2025", highlight=HLCT + HLJ,
    rings=[rg(BRG26, 4000, a + 0.4, AMBER, "DF-26: ABOUT 4,000 KM", False)], cities=[mk(BRG26, "DF-26 BRIGADE (SIMULATED)", a + 0.2, AMBER, "base", 8)])
a, b = b, S("p11")
RDt("c1-swap", a, b, [(BRG26, 1000), (offp(BRG26, 100, 0), 700)], step=3.0, source="CSIS Missile Threat; Pentagon 2025", highlight=HLC,
   cities=[mk(BRG26, None, a, AMBER, "base", 8)], labels=[lb(offp(BRG26, 0, 150), "ONE WARHEAD SLOT", W("p10", "swapped"), WHITE), lb(offp(BRG26, -50, 95), "NUCLEAR OR CONVENTIONAL", W("p10", "nuclear"), RED)])
a, b = S("p11"), S("p12")
RG("c1-edge", a, b, [([122.0, 26.0], 3200), ([125.0, 27.0], 2400)], step=2.6, tag="REAL DATA", highlight=HLALL, countryLabels=[cl("158", "TAIWAN", TEAL), cl("392", "JAPAN", WHITE)],
   labels=[lb([124.5, 23.0], "THE EDGE OF WHAT?", W("p11", "edge"), YELLOW)])

# ================================================================== Chapter 02 [REAL HISTORY]
a = chapter("c2-card", S("p12"), 3.7, "CHAPTER 02", "Three times it came close", "REAL HISTORY")
b = W("p12", "Planning")
RHt("c2-1958", a, b, [(offp(KIN, 100, 100), 700), (offp(KIN, 60, 140), 520)], step=2.7, source=SRC_H, caption="1958.", highlight=HLC + HLT,
    cities=[mk(KIN, "KINMEN", W("p12", "Kinmen") - 0.3, TEAL, "dot", 8), mk(MATSU, "MATSU", W("p12", "Matsu"), TEAL, "dot", 8), mk(XIA, "XIAMEN", a + 0.3, AMBER, "dot", 8)],
    labels=[lb(offp(KIN, -90, 170), "SHELLED, SUPPLIES CUT OFF", W("p12", "cut"), RED)])
a, b = b, W("p12", "favoured")
RHt("c2-papers", a, b, [(offp(KIN, 150, 120), 1500), (offp(KIN, 220, 80), 1100)], step=2.6, source="Papers revealed 2021; see research.md B2", highlight=HLC + HLT,
    labels=[lb(offp(KIN, 0, 300), "PAPERS REVEALED IN 2021", W("p12", "papers"), WHITE)])
a, b = b, W("p12", "Kinmen", 2)
RHt("c2-strikes", a, b, [(offp(KIN, 300, 100), 1700), (offp(KIN, 450, 100), 1300)], step=2.6, source="Papers revealed 2021; see research.md B2", highlight=HLC + HLT,
    labels=[lb(offp(KIN, 150, 300), "US PLANNERS FAVOURED", W("p12", "favoured"), WHITE), lb(offp(KIN, 150, 240), "NUCLEAR STRIKES ON AIR BASES", W("p12", "nuclear"), RED)])
a, b = b, S("p13")
RHt("c2-xiamen", a, b, [(offp(KIN, 0, 0), 180), (offp(KIN, 0, 0), 240)], step=2.6, source=SRC_H, highlight=HLC + HLT,
    cities=[mk(KIN, "KINMEN", a, TEAL, "dot", 8), mk(XIA, "XIAMEN", a + 0.3, AMBER, "dot", 8)], lines=[ln(KIN, XIA, a + 0.5, a + 1.6, WHITE, "ABOUT 10 KM", False, 2.5)])
a, b = S("p13"), W("p13", "before")
RHt("c2-1996", a, b, [(TW, 1100), (offp(TW, 0, 60), 1400)], step=3.0, source=SRC_H, caption="March 1996.", highlight=HLCT,
    labels=[lb([123.5, 25.9], "MISSILES NEAR TAIWAN", W("p13", "missiles"), RED)], cities=[mk(TPE, "TAIPEI", a + 0.5, TEAL, "dot", 8)])
a, b = b, W("p13", "America")
RHt("c2-vote", a, b, [(offp(TW, 0, 100), 1200), (offp(TW, 50, 100), 900)], step=2.6, source=SRC_H, highlight=HLCT, cities=[mk(TPE, "TAIPEI", a + 0.2, TEAL, "dot", 8)],
    labels=[lb([123.5, 25.9], "ITS FIRST DIRECT VOTE", W("p13", "first"), WHITE)])
a, b = b, W("p13", "with")
RHt("c2-indep", a, b, [(offp(TW, 300, 0), 1800), (offp(TW, 200, 0), 1300)], step=2.8, source=SRC_H, highlight=HLCT,
    ships=[ship([[131.0, 27.5], [124.0, 24.0]], a + 0.2, b, "us", BLUE, "USS INDEPENDENCE GROUP", 22)], labels=[lb([125.5, 26.3], "TAIWAN'S EAST COAST", W("p13", "east"), TEAL)])
a, b = b, W("p13", "Our")
RHt("c2-nimitz", a, b, [(offp(TW, 400, -100), 2000), (offp(TW, 300, -100), 1500)], step=3.0, source=SRC_H, highlight=HLCT,
    ships=[ship([[131.0, 27.5], [124.0, 24.0]], 0, b, "us", BLUE, None, 22), ship([[132.0, 17.0], [128.0, 20.5]], a + 0.2, b, "us", BLUE, "USS NIMITZ HEADING IN", 22)])
a, b = b, S("p14")
RG("c2-line", a, b, [(offp(TW, 100, 0), 1400), (offp(TW, 200, 0), 1900)], step=3.2, tag="SIMULATION", highlight=HLCT,
   lines=[ln(BRG26, GZ, a + 0.5, a + 2.4, RED, None, True, 2.6)], cities=[mk(GZ, None, a, RED, "target", 8)], labels=[lb(offp(GZ, -40, 200), "IF A SIDE CROSSES THE LINE?", W("p13", "crosses"), YELLOW)])
a, b = S("p14"), W("p14", "eleven")
RHt("c2-2022", a, b, [(offp(TW, 100, 0), 1900), (offp(TW, 100, 100), 1500)], step=2.6, source="Taiwan Ministry of National Defense; Japan Ministry of Defense", highlight=HLCT + HLU, caption="August 2022.",
    labels=[lb([124.5, 26.4], "AFTER THE US SPEAKER'S VISIT", W("p14", "visit"), WHITE)], cities=[mk(TPE, "TAIPEI", a + 0.3, TEAL, "dot", 8)])
a, b = b, W("p14", "Five")
num("c2-11", a, b, "11", "ballistic missiles in about two hours", "August 2022", RED, "REAL HISTORY", countTo=11, source=SRC_H)
a, b = b, W("p14", "Our")
RHt("c2-eez", a, b, [(offp(YONA, 100, 0), 1300), (offp(YONA, 150, -50), 1800)], step=3.0, source="Japan Ministry of Defense, 4 August 2022", highlight=HLCT + HLJ,
    cities=[mk(YONA, "YONAGUNI", a + 0.3, WHITE, "dot", 8)], labels=[lb(offp(YONA, 100, -230), "FIVE FELL INSIDE", W("p14", "fell") - 0.2, RED), lb(offp(YONA, 100, -290), "JAPAN'S ECONOMIC ZONE", W("p14", "Japan's"), WHITE)])
a, b = b, S("p15")
RG("c2-japan", a, b, [(offp(YONA, 120, 0), 1000), (offp(GZ, -90, 30), 1300), (offp(GZ, -90, 30), 1700)], step=2.6, tag="SIMULATION", highlight=HLCT + HLJ,
   cities=[mk(YONA, None, a + 0.3, WHITE, "dot", 8), mk(GZ, "SIMULATED BURST POINT", W("p14", "close"), RED, "target", 8)], labels=[lb(offp(YONA, -20, 45), "YONAGUNI, JAPAN", a + 0.3, WHITE), lb(offp(YONA, -10, -180), "JAPAN CLOSE TO THE FIRE", W("p14", "same"), YELLOW)],
   countryLabels=[cl("156", "CHINA", AMBER), cl("158", "TAIWAN", TEAL), cl("392", "JAPAN", WHITE)])
a, b = S("p15"), W("p15", "On")
RDt("c2-steady", a, b, [(TW, 1100), (offp(TW, 0, 60), 1400)], step=2.6, source="Taiwan Ministry of National Defense, 1 December 2026", highlight=HLCT,
    cities=[mk(TPE, "TAIPEI", a + 0.2, TEAL, "dot", 8)], labels=[lb([123.8, 25.9], "TODAY: STEADY, NOT EXTREME", W("p15", "steady"), WHITE)])
a, b = b, W("p15", "Nothing")
RDt("c2-today", a, b, [(TW, 1100), (offp(TW, 0, 30), 1500)], step=2.8, source="Taiwan Ministry of National Defense, 1 December 2026", highlight=HLCT,
    cities=[mk(TPE, "TAIPEI", a + 0.2, TEAL, "dot", 8)], labels=[lb([123.8, 25.9], "1 DECEMBER: TAIWAN'S MINISTRY", a + 0.3, WHITE), lb([123.8, 25.2], "NO UNUSUAL SIGNS", W("p15", "unusual"), TEAL)])
a, b = b, S("p16")
RDt("c2-noreport", a, b, [(offp(TW, 0, 30), 1500), (offp(TW, 0, 0), 1100), (offp(TW, 50, 0), 1500)], step=2.8, source="Taiwan Ministry of National Defense, 1 December 2026", highlight=HLCT,
    labels=[lb([123.8, 25.9], "NOTHING SAYS A WAR IS COMING", W("p15", "war") - 0.4, YELLOW)])
a, b = S("p16"), W("p16", "In")
RG("c2-speed", a, b, [(offp(TW, 0, 0), 1500), (offp(TW, 100, 0), 2000)], step=2.6, tag="REAL HISTORY", highlight=HLALL, labels=[lb([124.5, 27.0], "WHAT THEY SHARE: SPEED", W("p16", "speed"), YELLOW)])
a, b = b, W("p16", "So")
T0 = a + 0.3
RG("c2-six", a, b, [([119.6, 24.2], 2000), ([121.5, 23.8], 1500)], step=2.6, tag="SIMULATION", **cd(a, b, T0, b - 0.3, F26, "SIMULATED STEP"), highlight=HLCT,
   ships=[fly(a, b, BRG26, GZ, T0, b - 0.3, None, 24)], labels=[lb([119.6, 22.6], "LAUNCH TO BURST: 6.2 MINUTES", W("p16", "six"), RED)])
a, b = b, S("p17")
RG("c2-normal", a, b, [(STR, 1100), (STR, 800)], step=2.6, tag="SIMULATION", highlight=HLCT, cities=[mk(TPE, "TAIPEI", a, TEAL, "dot", 8), mk(HSIN, "HSINCHU", a + 0.3, TEAL, "dot", 8)],
   labels=[lb([119.0, 25.9], "A NORMAL DAY", a + 0.2, WHITE), lb([119.0, 23.2], "HOW DOES IT BECOME THAT?", W("p16", "normal"), YELLOW)])

# ================================================================== Chapter 03 [SIMULATION]
a = chapter("c3-card", S("p17"), 3.7, "CHAPTER 03", "The trigger", "SIMULATION")
b = W("p17", "sink")
SH = [[118.2, 25.0], [118.5, 24.7], [118.3, 24.3]]
RG("c3-fleet", a, b, [(STR, 800), (STR, 620)], step=2.6, tag="SIMULATION", legend=LEG, highlight=HLCT,
   ships=[ship([[118.1, 24.9 + 0.2 * i], [119.7, 24.7 + 0.2 * i]], a + 0.3 + 0.2 * i, a + 6.0, "pla", AMBER, "CHINESE LANDING FLEET" if i == 0 else None, 20) for i in range(4)],
   labels=[lb([119.0, 23.6], "THE TAIWAN STRAIT", a + 0.2, WHITE)])
a, b = b, W("p17", "about")
RG("c3-sink", a, b, [(STR, 620), (offp(STR, 40, 0), 480), (offp(STR, 20, 0), 700)], step=2.6, tag="SIMULATION", legend=LEG, highlight=HLCT,
   ships=[ship([[118.1, 24.9 + 0.2 * i], [119.7, 24.7 + 0.2 * i]], 0, b, "pla", AMBER, "CHINESE LANDING FLEET" if i == 0 else None, 20, t=0.05) for i in range(4)] +
   [ship([[121.5, 23.4], [120.6, 24.2]], a + 0.2, b, "us", BLUE, "US FORCES", 22), ship([[121.8, 26.0], [120.6, 25.4]], a + 0.4, b, "ally", WHITE, "JAPANESE FORCES", 22)],
   labels=[lb([120.0, 23.6], "FLEET SUNK", W("p17", "sink"), RED)])
a, b = b, W("p17", "That")
RG("c3-130", a, b, [(STR, 700), (offp(STR, 20, 20), 550)], step=2.8, tag="SIMULATION", highlight=HLCT,
   lines=[ln([119.75, 25.5], [120.95, 25.05], a + 0.3, a + 1.8, WHITE, "ABOUT 130 KM AT ITS NARROWEST", False, 3)], cities=[mk(TPE, None, a, TEAL, "dot", 6)])
a, b = b, S("p18")
RG("c3-assume", a, b, [(STR, 800), (offp(STR, 100, 0), 1300)], step=2.2, tag="SIMULATION", highlight=HLCT, labels=[lb([119.0, 23.5], "OUR ASSUMPTION", a + 0.1, YELLOW), lb([119.0, 22.9], "NOT A FORECAST", W("p17", "not"), RED)])
a, b = S("p18"), W("p18", "In")
RG("c3-study", a, b, [([-77.0, 40.0], 2600), ([-74.5, 40.5], 3300)], step=2.2, tag="REAL DATA", source="CSIS and MIT, Confronting Armageddon (reported December 2024)", highlight=HLU,
   cities=[mk(WASH, "CSIS, WASHINGTON", a + 0.2, BLUE, "dot", 8), mk(CAMB, "MIT, CAMBRIDGE", a + 0.8, BLUE, "dot", 8)], labels=[lb([-76.0, 37.0], "BASED ON A REAL STUDY", W("p18", "follows"), WHITE)])
a, b = b, W("p18", "greatest")
RG("c3-war", a, b, [([-76.0, 40.0], 3400), ([-72.0, 41.0], 2600)], step=2.6, tag="REAL DATA", source="CSIS and MIT, Confronting Armageddon (reported December 2024)", highlight=HLU,
   cities=[mk(WASH, "CSIS", a + 0.2, BLUE, "dot", 8), mk(CAMB, "MIT", W("p18", "MIT"), BLUE, "dot", 8)], labels=[lb([-76.0, 36.0], "A LARGE WARGAME", W("p18", "large"), WHITE)])
a, b = b, S("p19")
RG("c3-defeat", a, b, [(STR, 1500), (offp(STR, -100, 0), 2200), (offp(STR, -50, 0), 1700)], step=3.0, tag="REAL DATA", source="CSIS and MIT, Confronting Armageddon (reported December 2024)", highlight=HLCT,
   labels=[lb([121.0, 27.0], "GREATEST NUCLEAR PRESSURE", W("p18", "greatest"), YELLOW), lb([121.0, 26.3], "WHEN CHINA'S TEAM FACED DEFEAT", W("p18", "faced"), RED)])
a, b = S("p19"), W("p19", "One")
MIDK = [round((BRG17[0] + KAD[0]) / 2, 3), round((BRG17[1] + KAD[1]) / 2 + 0.3, 3)]


def wide(w0=1900, w1=1750):
    return [{"t": 0, "center": MIDK, "widthKm": w0}, {"t": 6, "center": MIDK, "widthKm": w1}]


DFL = lambda t0, t1, lab=None: [ln(BRG17, KAD, t0, t1, RED, lab, True, 2.5)]
KADM = lambda: mk(KAD, "KADENA AIR BASE", 0.1, BLUE, "target", 8)
RG("c3-18h", a, b, [(BRG17, 1200), (offp(BRG17, 300, 0), 1700)], step=2.6, tag="SIMULATION", **STAT("T-18:00", "HOURS BEFORE THE SHOT"), highlight=HLCT,
   labels=[lb([117.0, 27.5], "18 HOURS BEFORE", a + 0.2, YELLOW), lb([117.0, 26.9], "CHINA ANSWERS CONVENTIONALLY", W("p19", "answers"), WHITE)],
   short={"camera": wide(), "cities": [KADM(), mk(BRG17, "DF-17 BRIGADE", 0.1, AMBER, "base", 8)], "lines": DFL(0.2, 1.4, "1,087 KM"), "labels": [lb(offp(MIDK, 0, 330), "CHINA ANSWERS CONVENTIONALLY", 0.3, WHITE)]})
a, b = b, W("p19", "flies")
RG("c3-df17", a, b, [(BRG17, 900), (offp(BRG17, 150, 0), 650)], step=2.6, tag="SIMULATION", **STAT("T-18:00", "HOURS BEFORE THE SHOT"), highlight=HLC,
   cities=[mk(BRG17, "DF-17 BRIGADE, FUJIAN (SIMULATED)", a + 0.2, AMBER, "base", 8)], labels=[lb(offp(BRG17, 60, 90), "ONE HYPERSONIC MISSILE", W("p19", "hypersonic"), RED)],
   short={"camera": wide(), "cities": [KADM(), mk(BRG17, "DF-17 BRIGADE", 0.1, AMBER, "base", 8)], "lines": DFL(0.1, 0.8, "1,087 KM"), "labels": [lb(offp(MIDK, 0, 330), "ONE HYPERSONIC MISSILE", 0.3, RED)]})
a, b = b, W("p19", "engine")
T0 = a + 0.2
RG("c3-df17-fly", a, b, [(offp(BRG17, 500, 80), 2000), (offp(BRG17, 900, 160), 2400), (offp(BRG17, 1000, 200), 1900)], step=2.8, tag="SIMULATION", **cd(a, b, T0, b - 0.2, 438, "SINCE LAUNCH"), highlight=HLALL,
   ships=[fly(a, b, BRG17, KAD, T0, b - 0.2, "DF-17", 26)], cities=[mk(KAD, "KADENA AIR BASE", a + 0.3, BLUE, "target", 8)], lines=[ln(BRG17, KAD, a + 0.3, a + 2.0, RED, "1,087 KM", True, 2.5)],
   short={"camera": wide(2000, 1750), "legend": None})
a, b = b, S("p20")
RG("c3-seven", a, b, [(KAD, 700), (offp(KAD, 40, 0), 500)], step=2.4, tag="SIMULATION", **STAT("T+07:18", "SINCE LAUNCH"), highlight=HLJ, rings=[rg(KAD, 15, a + 0.3, RED, "CONVENTIONAL IMPACT", False)],
   cities=[mk(KAD, "KADENA AIR BASE", a, BLUE, "base", 8)], labels=[lb(offp(KAD, -60, 100), "ABOUT 7 MINUTES: CONVENTIONAL", a + 0.4, RED)],
   short={"camera": [{"t": 0, "center": offp(KAD, -450, 0), "widthKm": 1500}, {"t": 6, "center": offp(KAD, -300, 0), "widthKm": 1100}], "lines": DFL(0, 0.1), "cities": [mk(KAD, "KADENA AIR BASE", 0, BLUE, "base", 8)], "labels": [lb(offp(KAD, -450, 220), "ABOUT 7 MINUTES: CONVENTIONAL", 0.4, RED)]})
a, b = S("p20"), W("p20", "Hitting")
RG("c3-kadena", a, b, [(offp(KAD, 0, 0), 500), (offp(KAD, 20, 0), 360)], step=3.0, tag="SIMULATION", highlight=HLJ, cities=[mk(KAD, "KADENA AIR BASE", a + 0.2, BLUE, "base", 8)],
   labels=[lb(offp(KAD, -30, 60), "WHERE US AIRCRAFT FLY FROM", W("p20", "aircraft"), WHITE)],
   short={"camera": [{"t": 0, "center": offp(KAD, -300, 0), "widthKm": 1100}, {"t": 6, "center": offp(KAD, -250, 0), "widthKm": 1000}], "lines": DFL(0, 0.1), "rings": [rg(KAD, 15, 0.1, RED, None, False)], "labels": [lb(offp(KAD, -300, 200), "WHERE US AIRCRAFT FLY FROM", W("p20", "aircraft") - a, WHITE)]})
a, b = b, W("p20", "A")
RG("c3-japan", a, b, [(offp(KAD, -300, 0), 1500), (offp(KAD, -100, 0), 2200)], step=2.6, tag="SIMULATION", highlight=HLJ + HLT, countryLabels=[cl("392", "JAPAN", WHITE)],
   cities=[mk(KAD, "KADENA", a, BLUE, "base", 8)], labels=[lb([128.0, 28.5], "JAPAN IS DRAGGED IN", W("p20", "Japan"), YELLOW)])
a, b = b, S("p21")
RG("c3-pm", a, b, [(offp(YONA, 400, 400), 3000), (offp(YONA, 100, 100), 2300), (STR, 1800)], step=3.0, tag="REAL DATA", source="Japanese Diet, 7 November 2025", highlight=HLCT + HLJ,
   caption="A Japanese prime minister: a blockade could be survival-threatening.", labels=[lb([121.0, 26.5], "BLOCKADE OF TAIWAN:", W("p20", "blockade"), WHITE), lb([121.0, 25.8], "SURVIVAL-THREATENING", W("p20", "survival-threatening"), RED)],
   short={"camera": [{"t": 0, "center": [124.0, 25.5], "widthKm": 1700}, {"t": 4, "center": [124.0, 25.5], "widthKm": 1500}], "legend": None,
          "labels": [lb([126.0, 25.9], "BLOCKADE OF TAIWAN:", round(W("p20", "blockade") - a, 2), WHITE), lb([126.0, 23.6], "SURVIVAL-THREATENING", round(W("p20", "survival-threatening") - a, 2), RED)]})
a, b = S("p21"), W("p21", "But")
RG("c3-quiet", a, b, [(STR, 1500), (offp(STR, 300, 0), 2400)], step=2.6, tag="SIMULATION", **STAT("T+06:00:00", "SINCE KADENA STRIKE", 600), highlight=HLALL, labels=[lb([121.0, 26.5], "18 HOURS: NOTHING NUCLEAR", a + 0.3, WHITE)])
a, b = b, W("p21", "What")
RG("c3-rungs", a, b, [(offp(STR, 300, 0), 2400), (offp(GZ, -400, 100), 1800)], step=2.6, tag="SIMULATION", **STAT("T+18:00:00", "SINCE KADENA STRIKE", 0), highlight=HLALL, cities=[mk(BRG26, None, a, AMBER, "base", 8)],
   labels=[lb([118.0, 27.5], "A LOSING GOVERNMENT", a + 0.2, AMBER), lb([118.0, 26.7], "HAS FEWER RUNGS LEFT", W("p21", "fewer"), RED)])
a, b = b, S("p22")
RG("c3-next", a, b, [(offp(GZ, -400, 100), 1800), (offp(GZ, -100, 0), 1100)], step=2.3, tag="SIMULATION", highlight=HLALL, labels=[lb([121.0, 26.8], "WHAT DOES IT REACH FOR NEXT?", a + 0.2, YELLOW)])

# ================================================================== Chapter 04 [SIMULATION]
a = chapter("c4-card", S("p22"), 3.7, "CHAPTER 04", "The first seventy-two hours", "SIMULATION")
b = W("p22", "The", 2)
RG("c4-h0", a, b, [(BRG26, 900), (offp(BRG26, 150, 0), 1400)], step=2.8, tag="SIMULATION", **STAT("H+00:00", "HOUR ZERO"), highlight=HLC, rings=[rg(BRG26, 90, a + 0.2, RED, None, False)],
   cities=[mk(BRG26, "DF-26 BRIGADE (SIMULATED)", a + 0.1, AMBER, "base", 8)], ships=[ship([BRG26, offp(BRG26, 250, 20)], a + 0.4, b, "pla", RED, "ONE DF-26", 26)],
   labels=[lb(offp(BRG26, 0, 170), "HOUR ZERO: LAUNCH", a + 0.3, RED)])
a, b = b, S("p23")
RG("c4-8kt", a, b, [(offp(BRG26, 300, 0), 1700), (offp(BRG26, 600, 0), 2400)], step=2.7, tag="SIMULATION", **STAT("H+00:00", "HOUR ZERO"), highlight=HLCT,
   ships=[flyS(a, b, 0, 120, None, 26)], labels=[lb([118.0, 27.5], "8 KT: AN ASSUMPTION", W("p22", "eight"), RED), lb([118.0, 26.7], "UNDER THE 10 KT MARKER", W("p22", "ten-kiloton"), YELLOW)])
a, b = S("p23"), W("p23", "about")
RG("c4-aim", a, b, [(offp(GZ, -150, 0), 1400), (offp(GZ, -100, 0), 1000)], step=2.8, tag="SIMULATION", highlight=HLCT, cities=[mk(GZ, "AIM POINT: OPEN PACIFIC", W("p23", "aim") + 0.3, RED, "target", 8)])
a, b = b, W("p23", "No")
RG("c4-hualien", a, b, [(offp(GZ, -150, 0), 1000), (offp(GZ, -170, 0), 1300)], step=3.0, tag="SIMULATION", highlight=HLCT, cities=[mk(HUAL, "HUALIEN", a + 0.2, TEAL, "dot", 8), mk(GZ, "AIM POINT", a, RED, "target", 8)],
   lines=[ln(HUAL, GZ, a + 0.3, a + 1.8, WHITE, None, True, 2)], labels=[lb(offp(GZ, -170, 170), "EAST OF HUALIEN, OPEN WATER", W("p23", "east"), YELLOW)])
a, b = b, S("p24")
RG("c4-noship", a, b, [(GZ, 700), (GZ, 480), (GZ, 640)], step=2.7, tag="SIMULATION", highlight=HLCT, rings=[rg(GZ, 40, a + 0.3, RED, "BLAST RINGS", False)], cities=[mk(GZ, None, a, RED, "target", 8)],
   labels=[lb(offp(GZ, 0, 140), "NO SHIP INSIDE THE RINGS", W("p23", "ship"), TEAL)])
M0, M1 = S("p24") + 0.2, W("p24", "That") - 0.2
a, b = S("p24"), W("p24", "Strait")
RG("c4-fujian", a, b, [(offp(BRG26, 200, 50), 1000), (offp(BRG26, 450, 80), 1500)], step=2.6, tag="SIMULATION", **cd(a, b, M0, M1, F26), highlight=HLCT,
   ships=[fly(a, b, BRG26, GZ, M0, M1, "DF-26", 26)], labels=[lb([116.5, 26.6], "ACROSS FUJIAN", a + 0.3, AMBER)])
a, b = b, W("p24", "Taiwan")
RG("c4-strait", a, b, [(offp(STR, 100, 0), 1500), (offp(STR, 300, 0), 1700)], step=2.8, tag="SIMULATION", **cd(a, b, M0, M1, F26), highlight=HLCT,
   ships=[fly(a, b, BRG26, GZ, M0, M1, "DF-26", 26)], labels=[lb([119.4, 26.0], "THE STRAIT", a + 0.3, WHITE)])
a, b = b, W("p24", "That")
RG("c4-over", a, b, [(offp(TW, 100, 0), 1500), (offp(TW, 400, 0), 1700)], step=2.8, tag="SIMULATION", **cd(a, b, M0, M1, F26), highlight=HLCT,
   ships=[fly(a, b, BRG26, GZ, M0, M1, "DF-26", 26)], labels=[lb([121.0, 26.0], "OVER TAIWAN ITSELF", a + 0.3, TEAL), lb([125.5, 21.8], "THEN OPEN WATER", W("p24", "falls"), RED)])
a, b = b, S("p25")
RG("c4-path", a, b, [(offp(TW, 200, 0), 1900), (offp(TW, 0, 0), 2500)], step=2.8, tag="SIMULATION", highlight=HLCT, lines=[ln(BRG26, GZ, a + 0.2, a + 1.6, RED, None, True, 2.6)], cities=[mk(GZ, None, a, RED, "target", 8)],
   labels=[lb([123.4, 27.0], "OUR CHOICE OF PATH", W("p24", "choice"), YELLOW), lb([123.4, 26.2], "NOT A KNOWN CHINESE PLAN", W("p24", "known"), WHITE)])
a, b = S("p25"), W("p25", "China's")
RG("c4-choice", a, b, [(offp(GZ, -100, 0), 1300), (offp(GZ, -200, 0), 1800)], step=2.6, tag="SIMULATION", highlight=HLCT, cities=[mk(GZ, None, a, RED, "target", 8)],
   labels=[lb(offp(GZ, -100, 280), "A WARNING SHOT: OUR CHOICE", a + 0.3, YELLOW), lb(offp(GZ, -100, 220), "NOT CHINESE DOCTRINE", W("p25", "not"), WHITE)],
   short={"cities": [mk(GZ, "SIMULATED BURST POINT", 0.05, RED, "target", 8)], "camera": [{"t": 0, "center": offp(GZ, -150, 0), "widthKm": 1000}, {"t": 6, "center": offp(GZ, -250, 0), "widthKm": 1300}]})
a, b = b, W("p25", "warning", 2)
RG("c4-nfu", a, b, [(offp(BRG26, 200, 400), 2500), (offp(BRG26, 400, 400), 3000)], step=2.6, tag="REAL DATA", source="China defence white paper, 23 July 2019", highlight=HLC, countryLabels=[cl("156", "CHINA", AMBER)],
   labels=[lb([121.0, 31.0], "DECLARED: NO FIRST USE", W("p25", "no"), AMBER)], short={"caption": None})
a, b = b, W("p25", "The", 2)
RG("c4-assume", a, b, [(offp(GZ, -300, 0), 2200), (offp(GZ, -200, 0), 1500)], step=2.6, tag="SIMULATION", highlight=HLCT, cities=[mk(GZ, None, a, RED, "target", 8)],
   labels=[lb(offp(GZ, -200, 300), "OUR ASSUMPTION ABOUT", a + 0.2, YELLOW), lb(offp(GZ, -200, 240), "A LOSING GOVERNMENT", W("p25", "losing"), WHITE)])
a, b = b, W("p25", "without")
RG("c4-1945", a, b, [(GZ, 2400), (offp(GZ, -150, 0), 1700)], step=3.0, tag="SIMULATION", highlight=HLCT, cities=[mk(GZ, None, a, RED, "target", 8)],
   labels=[lb(offp(GZ, -150, 330), "THE LINE HELD SINCE 1945", W("p25", "line"), WHITE)])
a, b = b, S("p26")
RG("c4-noone", a, b, [(GZ, 900), (GZ, 560)], step=2.2, tag="SIMULATION", highlight=HLCT, rings=[rg(GZ, 30, a + 0.2, RED, None, False)], cities=[mk(GZ, None, a, RED, "target", 8)],
   labels=[lb(offp(GZ, 0, 160), "WITHOUT KILLING ANYONE", a + 0.2, TEAL)],
   short={"camera": [{"t": 0, "center": offp(GZ, -200, 0), "widthKm": 950}, {"t": 4, "center": offp(GZ, -180, 0), "widthKm": 800}]})
a, b = S("p26"), W("p26", "bursts")
T0 = a
RG("c4-62", a, b, [(GZ, 1100), (GZ, 700)], step=2.2, tag="SIMULATION", **TCD(a, b, 0, F26 * 0.97), ships=[ship([pos(F26 * 0.75), pos(F26 * 0.99)], a, b, "pla", RED, "DF-26", 26, t=a + 0.02)], highlight=HLCT,
   cities=[mk(GZ, None, a, RED, "target", 8)], labels=[lb(offp(GZ, 0, 190), "6.2 MINUTES LATER", a + 0.2, YELLOW)],
   short={"camera": [{"t": 0, "center": offp(GZ, -250, 0), "widthKm": 1000}, {"t": 6, "center": offp(GZ, -200, 0), "widthKm": 800}]})
a, b = b, W("p26", "simulation")
RG("c4-burst", a, b, [(GZ, 650), (GZ, 420)], step=1.8, tag="SIMULATION", clock="T+06:12", clockLabel="SINCE LAUNCH", clockRate=1, highlight=HLCT, burst={"at": GZ, "t": a + 0.12, "km": 25, "fade": 6},
   rings=[rg(GZ, 25, a + 0.9, WHITE, None, False)], labels=[lb(offp(GZ, 0, 110), "AIR BURST OVER THE SEA", a + 0.8, WHITE)],
   short={"camera": [{"t": 0, "center": offp(GZ, -170, 0), "widthKm": 850}, {"t": 4, "center": offp(GZ, -150, 0), "widthKm": 700}]})
a, b = b, W("p26", "nuclear")
RG("c4-doubt0", a, b, [(offp(GZ, -200, 0), 1500), (offp(GZ, -350, 0), 2000)], step=2.8, tag="SIMULATION", **STAT("T-06:12", "WHAT OBSERVERS KNEW"), highlight=HLCT,
   ships=[ship([pos(0), pos(F26 * 0.97)], 0, b, "pla", RED, None, 24, t=0.05)], labels=[lb([121.5, 26.3], "SIX MINUTES IN THE AIR", a + 0.3, WHITE), lb([121.5, 25.4], "NO OBSERVER COULD SAY", W("p26", "observer"), YELLOW)])
a, b = b, W("p26", "That")
RG("c4-doubt", a, b, [(offp(GZ, -350, 0), 2000), (offp(GZ, -250, 0), 1400), (offp(GZ, -250, 0), 1000)], step=2.8, tag="SIMULATION", **STAT("T-06:12", "WHAT OBSERVERS KNEW"), highlight=HLCT,
   ships=[ship([pos(0), pos(F26 * 0.97)], 0, b, "pla", RED, None, 24, t=0.05)],
   labels=[lb([121.5, 26.3], "A NUCLEAR WARHEAD?", W("p26", "nuclear"), RED), lb([121.5, 25.4], "OR A CONVENTIONAL ONE?", W("p26", "conventional"), YELLOW)])
a, b = b, W("p26", "built")
RG("c4-half", a, b, [(GZ, 900), (offp(GZ, 50, 0), 1300)], step=2.6, tag="SIMULATION", highlight=HLCT, cities=[mk(GZ, None, a, RED, "target", 8)],
   labels=[lb(offp(GZ, 0, 230), "THE SECOND HALF OF THE ANSWER", a + 0.2, YELLOW)],
   short={"camera": [{"t": 0, "center": offp(GZ, -250, 0), "widthKm": 1100}, {"t": 6, "center": offp(GZ, -220, 0), "widthKm": 1200}]})
a, b = b, S("p27")
RG("c4-seen", a, b, [(offp(GZ, 50, 0), 1300), (offp(GZ, -100, 0), 1900)], step=2.8, tag="SIMULATION", highlight=HLCT, cities=[mk(GZ, None, a, RED, "target", 8)],
   labels=[lb(offp(GZ, 0, 290), "BUILT TO BE SEEN", a + 0.2, WHITE), lb(offp(GZ, 0, 230), "THE DOUBT KEPT ALIVE", W("p26", "doubt"), YELLOW)])
a, b = S("p27"), W("p27", "Japan's")
G2("c4-phone", a, b, [(a, 35, 20, 170), (a + 3.0, 40, -20, 200), (b, 35, -60, 190)], tag="SIMULATION", highlight=[{"iso": "840", "color": BLUE}, {"iso": "156", "color": AMBER}], **STAT("H+01:00", "HOURS 1 TO 6", 0),
   markers=[mk(WASH, "WASHINGTON", 0.0, BLUE, "dot", 7), mk(BEIJ, "BEIJING", 0.0, AMBER, "dot", 7)], arcs=[{"from": WASH, "to": BEIJ, "t0": round(W("p27", "phone") - a, 2), "t1": round(b - a - 0.2, 2), "color": YELLOW, "width": 2.5, "loft": 0.4}],
   caption="Leaders talk by phone.")
a, b = b, W("p27", "None")
RG("c4-tokyo", a, b, [(offp(TOK, -100, -150), 1200), (offp(TOK, 20, -50), 800), (offp(YOKO, 80, -150), 1000)], step=2.6, tag="SIMULATION", **STAT("H+03:00", "HOURS 1 TO 6", 0), highlight=HLJ,
   ships=[ship([YOKO, [140.5, 33.5]], W("p27", "carrier"), b, "us", BLUE, "THE CARRIER GETS UNDER WAY", 24)],
   cities=[mk(TOK, "TOKYO", a + 0.2, WHITE, "dot", 8), mk(YOKO, "YOKOSUKA", W("p27", "Yokosuka"), BLUE, "base", 8)], labels=[lb(offp(TOK, -200, 150), "JAPAN'S CABINET MEETS", W("p27", "cabinet"), WHITE)])
a, b = b, S("p28")
RG("c4-sail", a, b, [(offp(YOKO, 80, -150), 1000), (offp(YOKO, 150, -250), 1500)], step=2.4, tag="SIMULATION", **STAT("H+06:00", "HOURS 1 TO 6", 0), highlight=HLJ,
   ships=[ship([[140.5, 33.5], [141.5, 31.5]], a, b, "us", BLUE, None, 24, t=0.05)], labels=[lb(offp(YOKO, -100, 120), "NONE OF THIS IS SOURCED", a + 0.2, YELLOW), lb(offp(YOKO, -100, 60), "IT IS OUR ASSUMPTION", W("p27", "assumption"), WHITE)])
a, b = S("p28"), W("p28", "nuclear")
RG("c4-h9", a, b, [(offp(PHIL, 300, 300), 3000), (offp(PHIL, 100, 300), 2300)], step=2.4, tag="SIMULATION", **STAT("H+09:00", "HOUR NINE", 0), legend=LEG, highlight=HLALL + HLU,
   cities=[mk(BOMB, "US FORCES (SIMULATED)", a + 0.3, BLUE, "base", 8)], labels=[lb([128.0, 30.5], "HOUR NINE: THREE ANSWERS", a + 0.2, WHITE)],
   short={"legend": None, "camera": [{"t": 0, "center": offp(FUJ, 700, -100), "widthKm": 2000}, {"t": 6, "center": offp(FUJ, 800, -100), "widthKm": 2200}],
          "labels": [lb(offp(BOMB, 250, -200), "US FORCES (SIMULATED)", 0.1, BLUE), lb(offp(FUJ, 0, 170), "FUJIAN", 0.1, AMBER)],
          "cities": [mk(BOMB, None, 0.1, BLUE, "base", 8), mk(FUJ, None, 0.1, AMBER, "target", 8)], "lines": [ln(BOMB, FUJ, 0.1, 1.5, RED, None, True, 2.5)]})
a, b = b, W("p28", "conventional")
RG("c4-nuc-reply", a, b, [(offp(PHIL, 100, 300), 2300), (offp(PHIL, 300, 300), 1700)], step=2.6, tag="SIMULATION", **STAT("H+09:00", "HOUR NINE", 0), legend=LEG, highlight=HLALL + HLU, short={"legend": None},
   labels=[lb([128.0, 28.5], "1: NUCLEAR REPLY", W("p28", "nuclear"), RED), lb([128.0, 27.6], "LOW-YIELD TRIDENT, ABOUT 5 KT", W("p28", "Trident"), YELLOW)])
a, b = b, W("p28", "diplomacy")
RG("c4-conv", a, b, [(offp(PHIL, 300, 300), 1700), (offp(PHIL, 0, 300), 2400)], step=2.4, tag="SIMULATION", **STAT("H+09:00", "HOUR NINE", 0), legend=LEG, highlight=HLALL + HLU, short={"legend": None},
   labels=[lb([128.0, 28.5], "2: A CONVENTIONAL REPLY", a + 0.2, WHITE)])
a, b = b, S("p29")
RG("c4-diplo", a, b, [(offp(PHIL, 0, 300), 2400), (offp(PHIL, 200, 300), 3200)], step=2.4, tag="SIMULATION", **STAT("H+09:00", "HOUR NINE", 0), legend=LEG, highlight=HLALL + HLU, short={"legend": None, "camera": [{"t": 0, "center": offp(PHIL, -100, 300), "widthKm": 2400}, {"t": 6, "center": offp(PHIL, 100, 300), "widthKm": 3200}]},
   labels=[lb([128.0, 28.5], "3: DIPLOMACY", a + 0.2, TEAL)])
a, b = S("p29"), W("p29", "launches")
RG("c4-middle", a, b, [(offp(BOMB, -300, 0), 2400), (BOMB, 1500)], step=2.4, tag="SIMULATION", **STAT("H+09:00", "HOUR NINE", 0), legend=LEG, highlight=HLALL, short={"legend": None},
   ships=[ship([[128.0, 25.2], BOMB], a + 0.3, b, "us", BLUE, "US BOMBER (SIMULATED)", 24)], labels=[lb(offp(BOMB, 0, 200), "THE MIDDLE ONE: CONVENTIONAL", a + 0.2, YELLOW)])
a, b = b, W("p29", "It")
T0 = a + 0.2
RG("c4-jassm", a, b, [(BOMB, 1500), (offp(BOMB, -300, 0), 2200)], step=2.6, tag="SIMULATION", **STAT("H+09:00", "HOUR NINE", 0), legend=LEG, highlight=HLALL, short={"legend": None},
   ships=[ship([BOMB, offp(BOMB, -200, 0)], a + 0.2, b, "us", RED, "ONE CRUISE MISSILE", 24)], rings=[rg(BOMB, 60, a + 0.2, RED, None, False)], lines=[ln(BOMB, FUJ, a + 0.5, a + 2.8, RED, "AT A MISSILE BRIGADE IN FUJIAN", True, 2.5)])
a, b = b, W("p29", "It", 2)
T1 = a + 0.2
RG("c4-jassm-fly", a, b, [(offp(STR, 400, 0), 3200), (offp(STR, 300, 0), 2600), (offp(STR, -100, 0), 2000)], step=2.4, tag="SIMULATION", **cd(a, b, T1, b - 0.3, 3600), highlight=HLALL,
   ships=[fly(a, b, BOMB, FUJ, T1, b - 0.3, "JASSM-ER", 24, RED, "pla")], labels=[lb([122.0, 27.2], "ABOUT 856 KM", a + 0.4, YELLOW)])
a, b = b, S("p30")
RG("c4-land", a, b, [(FUJ, 1200), (FUJ, 700)], step=2.4, tag="SIMULATION", **STAT("H+10:00", "HOUR TEN"), highlight=HLC, rings=[rg(FUJ, 25, a + 0.3, RED, None, False)], cities=[mk(FUJ, "MISSILE BRIGADE (SIMULATED)", a + 0.3, AMBER, "base", 8)],
   labels=[lb(offp(FUJ, 0, 140), "LANDS AT HOUR TEN", W("p29", "lands"), RED)],
   short={"rings": [rg(FUJ, 35, 0.2, RED, None, False), rg(FUJ, 70, 0.6, RED, None, False)], "burst": {"at": FUJ, "t": 0.15, "km": 8, "fade": 2},
          "cities": [mk(FUJ, None, 0.3, AMBER, "base", 8)],
          "labels": [lb(offp(FUJ, -230, -150), "MISSILE BRIGADE (SIMULATED)", 0.3, AMBER), lb(offp(FUJ, -150, 140), "IMPACT", 0.5, RED)]})
a, b = S("p30"), W("p30", "CSIS")
RG("c4-whynot", a, b, [(offp(STR, 300, 0), 2800), (offp(STR, 100, 0), 2200)], step=2.4, tag="SIMULATION", highlight=HLALL, countryLabels=[cl("156", "CHINA", AMBER), cl("158", "TAIWAN", TEAL), cl("392", "JAPAN", WHITE)],
   cities=[mk(TPE, "TAIPEI", a + 0.2, TEAL, "dot", 8), mk(GZ, "SIMULATED BURST POINT", a + 0.5, RED, "target", 8)], lines=[ln(BRG26, GZ, a + 0.6, a + 2.0, RED, None, True, 2.6)], labels=[lb([123.4, 27.6], "WHY NOT NUCLEAR?", a + 0.2, YELLOW)])
a, b = b, W("p30", "extra")
RG("c4-csis", a, b, [([-76.0, 39.5], 2600), ([-74.5, 40.0], 3300)], step=2.6, tag="REAL DATA", source="CSIS and MIT, Confronting Armageddon (reported December 2024)", highlight=HLU,
   cities=[mk(WASH, "CSIS AND MIT WARGAME", a + 0.2, BLUE, "dot", 8)], labels=[lb([-76.0, 36.5], "THE AUTHORS JUDGED:", a + 0.4, WHITE)])
a, b = b, W("p30", "One")
RG("c4-little", a, b, [([-76.0, 39.5], 3300), ([-76.0, 39.5], 2800), (offp(STR, 300, 300), 3200)], step=2.6, tag="REAL DATA", source="CSIS and MIT, Confronting Armageddon (reported December 2024)", highlight=HLU + HLC,
   labels=[lb([-76.0, 36.5], "EXTRA US TACTICAL WEAPONS:", a + 0.1, WHITE), lb([-76.0, 35.7], "LITTLE EFFECT ON BEIJING", W("p30", "little"), YELLOW)])
a, b = b, W("p30", "which")
RG("c4-rand", a, b, [(offp(FUJ, 300, 100), 2000), (offp(FUJ, 500, 100), 2600)], step=2.6, tag="REAL DATA", source="RAND, Denial Without Disaster (2024)", highlight=HLALL,
   labels=[lb([121.0, 28.0], "ONE RAND STUDY WARNS", a + 0.2, WHITE)])
a, b = b, W("p30", "So")
RG("c4-rand2", a, b, [(offp(FUJ, 500, 100), 2600), (offp(FUJ, 300, 100), 2000), (FUJ, 1500)], step=2.6, tag="REAL DATA", source="RAND, Denial Without Disaster (2024)", highlight=HLALL,
   cities=[mk(FUJ, "WHICH TARGETS AMERICA HITS", a + 0.2, BLUE, "target", 8)], labels=[lb([121.0, 28.0], "CAN RAISE OR LOWER", W("p30", "raise"), YELLOW), lb([121.0, 27.2], "BEIJING'S NUCLEAR THRESHOLD", W("p30", "threshold"), RED)])
a, b = b, S("p31")
RG("c4-onetarget", a, b, [(offp(FUJ, 300, 0), 1800), (FUJ, 1100)], step=2.6, tag="SIMULATION", highlight=HLC, cities=[mk(FUJ, "ONE TARGET", a + 0.2, AMBER, "target", 8)], labels=[lb(offp(FUJ, 0, 180), "ONE TARGET, THEN STOP", W("p30", "chooses"), WHITE)])
a, b = S("p31"), W("p31", "What")
RG("c4-72", a, b, [(offp(STR, 300, 0), 3600), (offp(STR, 500, 0), 2800)], step=2.4, tag="SIMULATION", **STAT("H+72:00", "HOUR SEVENTY-TWO"), highlight=HLALL, labels=[lb([121.0, 28.0], "HOUR 10 TO HOUR 72", a + 0.2, WHITE), lb([121.0, 27.2], "NO FURTHER NUCLEAR WEAPON", W("p31", "nuclear"), TEAL)])
a, b = b, S("p32")
RG("c4-what", a, b, [(GZ, 2600), (GZ, 1100)], step=2.4, tag="SIMULATION", highlight=HLCT, cities=[mk(GZ, None, a, RED, "target", 8)], labels=[lb(offp(GZ, 0, 350), "WHAT DID ONE WARHEAD DO?", a + 0.2, YELLOW)])

# ================================================================== Chapter 05 [SIMULATION]
a = chapter("c5-card", S("p32"), 3.7, "CHAPTER 05", "One warhead, ring by ring", "SIMULATION")
b = W("p32", "Inside")
OPEN("c5-fire", a, b, 2.0, 1.4, step=2.6, rings=[rk("fire", W("p32", "fireball"))], clock="T+06:12", clockLabel="SINCE LAUNCH", clockRate=1,
     labels=[lb(offp(GZ, 0.35, 0.25), "AIR BURST OVER OPEN SEA", W("p32", "hundred"), WHITE)])
a, b = b, S("p33")
OPEN("c5-20", a, b, 1.4, 2.2, step=2.4, rings=[rk("fire", a - 1), rk("p20", W("p32", "twenty"))], clock="T+06:20", clockLabel="SINCE LAUNCH", clockRate=1,
     labels=[lb(offp(GZ, 0.5, 0.35), "INSIDE: THE HEAVIEST BLAST", W("p32", "two"), ORANGE)])
a, b = S("p33"), W("p33", "On")
OPEN("c5-5", a, b, 6.0, 8.0, step=3.0, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", W("p33", "five"))], clock="T+06:25", clockLabel="SINCE LAUNCH", clockRate=1,
     labels=[lb(offp(GZ, 1.2, 0.9), "RING THREE: 5 PSI", W("p33", "kilometres"), RED)])
a, b = b, W("p33", "area")
OPEN("c5-land", a, b, 8.0, 6.5, step=2.4, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1)], clock="T+06:30", clockLabel="SINCE LAUNCH", clockRate=1,
     labels=[lb(offp(GZ, 1.4, 1.0), "ON LAND: FLATTENS MOST HOUSES", W("p33", "flatten"), YELLOW)])
a, b = b, S("p34")
OPEN("c5-area", a, b, 6.5, 9.5, step=2.4, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1)], clock="T+06:35", clockLabel="SINCE LAUNCH", clockRate=1,
     zones=[zn(circ_gz(FX["psi5_km"]), a + 0.3, RED, None, 0.22, False, 2.4, True)], labels=[lb(offp(GZ, 1.8, -1.2), "ABOUT 5.8 KM² INSIDE", W("p33", "five", 3), RED)])
a, b = S("p34"), W("p34", "Windows")
OPEN("c5-burns", a, b, 9.5, 8.0, step=2.4, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", W("p34", "burns"))], clock="T+06:40", clockLabel="SINCE LAUNCH", clockRate=1,
     labels=[lb(offp(GZ, 2.2, 1.6), "THIRD-DEGREE BURNS: 1.5 KM", W("p34", "reach"), AMBER)])
a, b = b, W("p34", "Those")
OPEN("c5-1psi", a, b, 8.0, 16.0, step=2.2, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", a - 1), rk("p1", W("p34", "three"))], clock="T+06:45", clockLabel="SINCE LAUNCH", clockRate=1,
     labels=[lb(offp(GZ, 3.5, 2.5), "WINDOWS BREAK OUT TO 3.7 KM", W("p34", "break"), TEAL)])
a, b = b, W("p34", "Beyond")
OPEN("c5-whole", a, b, 16.0, 13.0, step=2.6, rings=ring_all(a - 1), clock="T+06:50", clockLabel="SINCE LAUNCH", clockRate=1,
     labels=[lb(offp(GZ, 3.8, -2.6), "ENGINE NUMBERS: 8 KT BURST", W("p34", "engine's"), WHITE), lb(offp(GZ, -3.5, 3.0), "THE WHOLE PHYSICAL FOOTPRINT", W("p34", "whole"), YELLOW)])
a, b = b, S("p35")
OPEN("c5-beyond", a, b, 13.0, 26.0, step=2.8, rings=ring_all(a - 1), clock="T+06:55", clockLabel="SINCE LAUNCH", clockRate=1,
     labels=[lb(offp(GZ, 0, 4.4), "BEYOND 3.7 KM: NO BLAST EFFECT", a + 0.4, RED)])
a, b = S("p35"), W("p35", "Nagasaki")
CT("c5-hiro", a, b, "hiroshima", [132.4536, 34.3955], [(HIROC := [132.4536, 34.3955], 24.0), (HIROC, 14.0)], step=3.0, tag="REAL HISTORY", source="FAS 2026; Pentagon 2025", labels=[fl(HIROC, -0.3, 0.3, 24, "HIROSHIMA: ABOUT 15,000 TONS", W("p35", "Hiroshima"), AMBER)])
a, b = b, W("p35", "Eight")
add(id="c5-bars", type="bars", start=round(a, 3), end=round(b, 3), tag="REAL HISTORY", title="HIROSHIMA, NAGASAKI AND OUR BURST", sub="Kilotons of TNT", source=SRC_FAS,
    bars=[{"label": "OUR BURST", "value": 8, "display": "8 KT", "color": RED}, {"label": "HIROSHIMA", "value": 15, "display": "15 KT", "color": AMBER}, {"label": "NAGASAKI", "value": 21, "display": "21 KT", "color": AMBER}])
a, b = b, S("p36")
OPEN("c5-half", a, b, 16.0, 11.0, step=2.8, rings=ring_all(a - 1), clock="T+07:00", clockLabel="SINCE LAUNCH", clockRate=1, labels=[lb(offp(GZ, 4.0, 2.8), "ABOUT HALF OF HIROSHIMA", a + 0.2, YELLOW)])
a, b = S("p36"), W("p36", "Some")
OPEN("c5-fallout", a, b, 14.0, 24.0, step=2.8, rings=ring_all(a - 1), clock="T+07:10", clockLabel="SINCE LAUNCH", clockRate=1, labels=[lb(offp(GZ, -5.0, 4.0), "OPEN SEA: LITTLE LOCAL FALLOUT", a + 0.3, YELLOW)])
a, b = b, S("p37")
OPEN("c5-nomodel", a, b, 24.0, 40.0, step=3.0, rings=ring_all(a - 1), clock="T+07:20", clockLabel="SINCE LAUNCH", clockRate=1,
     labels=[lb(offp(GZ, -7.0, 5.5), "SOME ENTERS AIR AND WATER", a + 0.2, WHITE), lb(offp(GZ, 7.0, -5.5), "WHERE IT GOES: NOT MODELLED", W("p36", "does"), RED)])
a, b = S("p37"), W("p37", "The")
OPEN("c5-nobody", a, b, 16.0, 11.0, step=2.8, rings=ring_all(a - 1), clock="T+07:30", clockLabel="SINCE LAUNCH", clockRate=1, labels=[lb(offp(GZ, -3.5, 2.7), "NOBODY INSIDE ANY RING", a + 0.3, TEAL)])
a, b = b, W("p37", "Everything")
RG("c5-sea", a, b, [(GZ, 600), (offp(GZ, -80, 0), 1200)], step=2.2, tag="SIMULATION", highlight=HLCT, rings=[rg(GZ, 4, a + 0.1, RED, None, False)], cities=[mk(GZ, None, a, RED, "target", 8)], labels=[lb(offp(GZ, 0, 140), "ALMOST NOTHING DONE TO THE SEA", a + 0.3, WHITE)])
a, b = b, S("p38")
RG("c5-where", a, b, [(offp(GZ, -80, 0), 1200), (offp(TW, 100, 0), 2400)], step=2.6, tag="SIMULATION", highlight=HLALL, countryLabels=[cl("158", "TAIWAN", TEAL), cl("392", "JAPAN", WHITE)], cities=[mk(GZ, None, a, RED, "target", 8)],
   labels=[lb([125.5, 28.0], "IT ALL HAPPENS ELSEWHERE", W("p37", "Everything"), YELLOW)])

# ================================================================== Chapter 06 [SIMULATION]
a = chapter("c6-card", S("p38"), 3.7, "CHAPTER 06", "The day after", "SIMULATION")
DA = {"clock": "DAY 01", "clockLabel": "THE DAY AFTER", "clockRate": 0}
lanes = [[[120.4, 21.0], [119.6, 26.0], [120.6, 30.5]], [[121.6, 22.5], [120.8, 25.8], [122.0, 30.0]]]
b = W("p38", "About")
RG("c6-lanes", a, b, [(offp(STR, 300, 100), 1500), (offp(STR, 300, 100), 1100)], step=2.6, tag="SIMULATION", **DA, highlight=HLCT, source="Bloomberg Economics, 2026; one estimate",
   ships=[ship(lanes[i % 2] if i % 2 == 0 else lanes[i % 2][::-1], 0, b + 0.01, "cargo", WHITE, "TRADE LANE" if i == 0 else None, 20, t=0.05 + 0.3 * i) for i in range(4)],
   labels=[lb([123.8, 28.6], "OVER A FIFTH OF SEA TRADE", W("p38", "fifth"), YELLOW)])
a, b = b, W("p38", "In", 2)
RG("c6-trade", a, b, [(offp(STR, 300, 100), 1300), (offp(STR, 500, 100), 1700)], step=2.8, tag="SIMULATION", **DA, highlight=HLCT, source="Bloomberg Economics, 2026; one estimate",
   ships=[ship(lanes[i % 2] if i % 2 == 0 else lanes[i % 2][::-1], 0, b + 0.01, "cargo", WHITE, None, 20, t=0.05 + 0.3 * i) for i in range(4)],
   labels=[lb([124.0, 28.8], "ABOUT $2.45 TRILLION IN 2022", W("p38", "two"), WHITE), lb([124.0, 27.9], "ONE ESTIMATE", W("p38", "estimate"), YELLOW)])
a, b = b, S("p39")
RG("c6-turn", a, b, [(offp(STR, 500, 100), 1700), (offp(STR, 300, 100), 1300), (offp(STR, 100, 100), 1900)], step=3.2, tag="SIMULATION", **DA, highlight=HLCT,
   ships=[ship(lanes[0], 0, a + 3.0, "cargo", WHITE, None, 20, t=0.05), ship(lanes[1][::-1], 0, a + 3.0, "cargo", WHITE, None, 20, t=0.05)] +
   [ship([lanes[0][1], [lanes[0][1][0] + 0.2 * k, lanes[0][1][1] - 1.5]], a + 2.0, b, "cargo", RED, "SHIPS TURN AWAY" if k == 1 else None, 20, t=a + 2.0) for k in (1, -1)],
   labels=[lb([124.0, 28.8], "INSURERS PULL WAR-RISK COVER", W("p38", "insurers"), RED)])
a, b = S("p39"), W("p39", "Taiwan")
RG("c6-chips", a, b, [(offp(HSIN, 100, 0), 800), (HSIN, 500)], step=2.4, tag="SIMULATION", **DA, highlight=HLT, cities=[mk(HSIN, "HSINCHU", a + 0.2, TEAL, "dot", 8), mk(TPE, "TAIPEI", a + 0.6, TEAL, "dot", 8)],
   labels=[lb(offp(HSIN, 70, 70), "THE MAP CHANGES AT THE CHIPS", a + 0.2, YELLOW)])
a, b = b, W("p39", "If")
num("c6-62", a, b, "62%", "of the most advanced logic chips", "Taiwan's share, by Bloomberg's count", TEAL, "REAL DATA", countTo=62, suffix="%", source=SRC_BB)
a, b = b, S("p40")
CT("c6-hsinchu", a, b, "hsinchu", HSIN, [(HSIN, 60.0), (HSIN, 30.0), (HSIN, 45.0)], step=2.8, **DA, labels=[fl(HSIN, -0.3, 0.3, 60, "SHIPS DIVERT", a + 0.3, WHITE), fl(HSIN, 0.25, -0.3, 40, "FACTORIES STOP ORDERING", W("p39", "factories"), YELLOW),
   fl(HSIN, 0.1, 0.1, 30, "THE DELAY SHOWS HERE FIRST", W("p39", "delay"), RED)])
a, b = S("p40"), W("p40", "ten")
RG("c6-money", a, b, [(offp(TW, 100, 0), 2600), (offp(TW, 300, 0), 3400)], step=2.4, tag="SIMULATION", **DA, highlight=HLALL, labels=[lb([125.0, 28.5], "BLOOMBERG: A US-CHINA WAR", a + 0.3, WHITE)])
a, b = b, W("p40", "nine")
num("c6-106", a, b, "$10.6T", "first-year cost of a US-China war", "Bloomberg Economics, February 2026", RED, "REAL DATA", countTo=10.6, decimals=1, prefix="$", suffix="T", source=SRC_BB)
a, b = b, W("p40", "That")
num("c6-96", a, b, "9.6%", "of world output", "its estimate, first year", AMBER, "REAL DATA", countTo=9.6, decimals=1, suffix="%", source=SRC_BB)
a, b = b, S("p41")
RG("c6-notthis", a, b, [(offp(TW, 100, 0), 2200), (offp(TW, 200, 0), 3000)], step=3.0, tag="SIMULATION", **DA, highlight=HLALL, labels=[lb([125.0, 28.0], "ITS ESTIMATE FOR A WAR", a + 0.2, WHITE), lb([125.0, 27.2], "NOT FOR THIS SCENARIO", W("p40", "not"), YELLOW)])
a, b = S("p41"), W("p41", "US")
RG("c6-quiet", a, b, [(offp(TW, 100, 0), 3000), ([60.0, 45.0], 8000)], step=2.6, tag="SIMULATION", **DA, highlight=HLALL, labels=[lb([122.0, 28.0], "THE WARNING CHANNELS", a + 0.2, WHITE), lb([122.0, 27.2], "GO QUIET", W("p41", "quiet"), RED)])
a, b = b, W("p41", "Leaders")
G2("c6-start", a, b, [(a, 45, -20, 170), (a + 3.0, 50, 10, 190), (b, 50, 40, 170)], tag="REAL DATA", source="Arms Control Association; research.md A27", highlight=[{"iso": "840", "color": BLUE}, {"iso": "643", "color": AMBER}],
   markers=[mk(WASH, "UNITED STATES", 0.0, BLUE, "dot", 7), mk(MOSC, "RUSSIA", 0.2, AMBER, "dot", 7)], caption="New START expired in February 2026.")
a, b = b, W("p41", "though")
RDt("c6-shenzhen", a, b, [(offp(SHENZ, 200, 0), 1500), (SHENZ, 800)], step=2.8, source="CBS News; research.md A2", highlight=HLC, cities=[mk(SHENZ, "SHENZHEN, 19 NOVEMBER 2026", a + 0.2, AMBER, "dot", 8)],
    labels=[lb(offp(SHENZ, 60, 80), "NO WINNERS IN A NUCLEAR WAR", W("p41", "winners"), WHITE), lb(offp(SHENZ, 60, 40), "AND KEEP TALKING", W("p41", "keep"), TEAL)])
a, b = b, W("p41", "China")
RDt("c6-cbs", a, b, [(SHENZ, 800), (offp(SHENZ, 100, 100), 1300)], step=2.6, source="CBS News; research.md A2", highlight=HLC, cities=[mk(SHENZ, "SHENZHEN", a, AMBER, "dot", 8)],
    labels=[lb(offp(SHENZ, 60, 80), "CBS: ACHIEVED LITTLE", a + 0.3, YELLOW)])
a, b = b, S("p42")
RDt("c6-nojoin", a, b, [(offp(BEIJ, 0, -600), 3600), (BEIJ, 2400)], step=2.8, source="Arms Control Association; research.md A27", highlight=HLC, countryLabels=[cl("156", "CHINA", AMBER)],
    cities=[mk(BEIJ, "BEIJING", a + 0.3, AMBER, "dot", 8)], labels=[lb([116.4, 44.0], "NOT IN ARMS CONTROL TALKS", W("p41", "joined"), RED)])
a, b = S("p42"), W("p42", "After")
G2("c6-1945", a, b, [(a, 35, 130, 190), (a + 3.0, 33, 135, 240), (b, 30, 140, 220)], tag="REAL HISTORY", source="Public record", highlight=[{"iso": "392", "color": WHITE}],
   markers=[mk(HIRO, "HIROSHIMA, 1945", 0.2, WHITE, "dot", 7), mk(NAG, "NAGASAKI, 1945", 0.6, WHITE, "dot", 7)], caption="Since 1945, no nuclear weapon used in war.")
a, b = b, W("p42", "simulation")
G2("c6-plan", a, b, [(a, 30, 140, 220), (a + 3.0, 35, 90, 160), (b, 30, 60, 150)], tag="SIMULATION", highlight=[{"iso": "156", "color": AMBER}, {"iso": "840", "color": BLUE}, {"iso": "643", "color": AMBER}, {"iso": "392", "color": WHITE}],
   markers=[mk(BEIJ, "BEIJING", 0.0, AMBER, "dot", 7), mk(TOK, "TOKYO", 0.0, WHITE, "dot", 7), mk(WASH, "WASHINGTON", 0.2, BLUE, "dot", 7), mk(MOSC, "MOSCOW", 0.4, AMBER, "dot", 7)],
   caption="Every government plans as if someone can.")
a, b = b, S("p43")
RG("c6-end", a, b, [(offp(GZ, -150, 0), 1500), (offp(GZ, -250, 0), 1100), (offp(TW, 100, 0), 1500)], step=2.8, tag="SIMULATION", **DA, highlight=HLALL, countryLabels=[cl("156", "CHINA", AMBER), cl("158", "TAIWAN", TEAL)],
   rings=[rg(GZ, 30, a + 0.2, RED, None, False)], cities=[mk(GZ, "HOUR ZERO", a + 0.2, RED, "target", 8), mk(TPE, "TAIPEI", a + 1.5, TEAL, "dot", 8)],
   labels=[lb(offp(GZ, 60, -230), "THE LINE, CROSSED ONCE", a + 0.3, RED)])

# ------------------------------------------------------------------ End slate
add(id="end", type="endslate", start=round(S("p43"), 3), end=END, tag="", title="Next scenario", line="Poland: one Iskander on the Rzeszow logistics hub, and NATO's first sixty minutes.")

# ------------------------------------------------------------------ audio plan and output
b0 = max(0.0, round(min(FL - 0.3, W("p02", "simulation") - 0.3), 2))
flash_ts = [s["start"] + s["flashT"] + 0.1 for s in shots if s.get("flashT") is not None] + [s["start"] + s["burst"]["t"] + 0.1 for s in shots if "burst" in s and s["burst"]["t"] >= 0]
booms = sorted(round(t, 2) for t in flash_ts)
episode = {"slug": EP.name, "fps": 60, "width": 1920, "height": 1080, "durationSeconds": END,
           "banner": {"start": b0, "end": round(b0 + 3.0, 2)},
           "musicPlan": [
               {"src": "bed_tense.mp3", "from": 0, "to": S("p05") + 1, "loop": [3, 92], "gain_db": -14},
               {"src": "bed.mp3", "from": S("p05") - 1, "to": S("p17") + 1, "loop": [2, 174], "gain_db": -17},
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
    print(f"{s['id']:14} {s['type']:9} {s['start']:7.1f} {s['end']:7.1f} {s['end'] - s['start']:5.1f}{flag}")
    prev = s["end"]
print(len(shots), "shots,", episode["durationSeconds"], "s")
