"""Director pass for episode 028: builds episode.json from narration/timing.json, words.json and scenario.computed.json.
Run from the studio root:  python -m studio shotlist 028-false-alarm-to-real-launch
Payoff first: the Washington air burst (flash on "bursts", about 5.4 s, city shot under the banner), then the run-up
(the screen, the leader), real false alarms (Hawaii 2018, Petrov 1983, Norway 1995, 1980, the November 2026 app hacks),
the simulated decision clock, minute by minute (launches, flight times, seven impacts), ring by ring for one Washington
warhead, and the day after. Submarine launch areas are always labelled "(location simulated)". No death toll anywhere.
Actors: Russia amber, US blue, Ukraine teal, red only for strikes and SIMULATION. All times are absolute seconds.
"""
import math
import json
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
FX = ST["bar-dc"]["effects"]
FXB = ST["okh-bangor"]["effects"]
GZ = [ST["bar-dc"]["target_lon"], ST["bar-dc"]["target_lat"]]
GZ = [-77.0558, 38.8719]  # the Pentagon (scenario target is the city centre of the strike; the air burst is shown above the Pentagon)
CITY = "washington"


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


def mmss(s):
    s = int(round(abs(s)))
    return f"{s // 60:02d}:{s % 60:02d}"


def CKU(a, at_t, minutes, label, rate=1):
    """a ticking 'T+mm:ss' clock that reads `minutes` at video time at_t"""
    return {"clock": "T+" + mmss(minutes * 60 - (at_t - a) * rate), "clockLabel": label, "clockRate": rate}


def CKD(a, s0, label, rate=1):
    """a 'T-mm:ss' countdown that reads s0 story seconds at time a"""
    return {"clock": "T-" + mmss(s0), "clockLabel": label, "clockRate": rate}


def FIX(clock, label):
    return {"clock": clock, "clockLabel": label, "clockRate": 0}


def arc(p, q, t0, t1, color=RED, width=2.5, loft=0.3):
    return {"from": p, "to": q, "t0": t0, "t1": t1, "color": color, "width": width, "loft": loft}


# places (lon, lat)
HON, HILO, MAUI, KAUAI = [-157.86, 21.31], [-155.09, 19.72], [-156.33, 20.8], [-159.37, 21.98]
HAW = [-157.4, 20.7]
MOSCOW, SERP, NDAK = [37.62, 55.75], [37.41, 54.91], [-100.3, 47.6]
ANDOYA, SPITS, OLEN = [16.0, 69.3], [15.6, 78.2], [33.5, 68.1]
WASH, WHITEH, CAPITOL = [-77.04, 38.9], [-77.0365, 38.8977], [-77.0091, 38.8899]
BANGOR, KINGS = [ST["okh-bangor"]["target_lon"], ST["okh-bangor"]["target_lat"]], [ST["bar-kingsbay"]["target_lon"], ST["bar-kingsbay"]["target_lat"]]
MINOT, WARREN = [ST["tat-minot"]["target_lon"], ST["tat-minot"]["target_lat"]], [ST["tey-warren"]["target_lon"], ST["tey-warren"]["target_lat"]]
OFFUTT, MALM = [ST["nt-offutt"]["target_lon"], ST["nt-offutt"]["target_lat"]], [ST["dom-malm"]["target_lon"], ST["dom-malm"]["target_lat"]]
TAT, TEY, NTAG, DOMB = [45.58, 51.67], [40.55, 56.85], [60.0, 57.9], [59.84, 51.09]
BAR, OKH = [35.0, 72.0], [150.0, 55.0]
KYIV = [30.52, 50.45]
HLUS, HLRU, HLUA = [hl("840", BLUE, 0.07)], [hl("643", AMBER, 0.09)], [hl("804", TEAL, 0.09)]
HG = [{"iso": "643", "color": AMBER}, {"iso": "840", "color": BLUE}]
SRC_H = "FCC report on the 2018 Hawaii alert; KPBS/NPR; Wikipedia"
SRC_P = "Arms Control Association, 2019-12; Wikipedia, 1983 incident"
SRC_N = "Wikipedia, Norwegian rocket incident; Smithsonian Magazine"
SRC_8 = "Arms Control Association, 2019-12; Gulf News"
SRC_X = "Al Jazeera, 2 Nov 2026; Newsweek"
SRC_D = "Carnegie Endowment, 2024-11"
SRC_C = "CRS IF10521; Senate Foreign Relations hearing, 2017-11-14"
SRC_M = "FAS, The Expiration of New START"
SIMTAG = {"tag": "SIMULATION"}
ICB = [(TAT, MINOT), (TEY, WARREN), (NTAG, OFFUTT), (DOMB, MALM)]
SLB = [(OKH, BANGOR), (BAR, WASH), (BAR, KINGS)]
CLK_FALSE = "SINCE THE FALSE ALERT"
CLK_ORDER = "SINCE THE ORDER"

# ================================================================== Cold open [SIMULATION]
FLT = round(W("p01", "bursts") + 0.05, 2)
S2, S3, S4, S5 = S("p02"), S("p03"), S("p04"), S("p05")
a, b = 0.0, FLT
RG("open-run", a, b, [(offp(GZ, 320, 50), 950), (offp(GZ, 140, 20), 480), (GZ, 220)], step=2.7, highlight=HLUS, **CKU(a, FLT, 28.2, CLK_FALSE),
   ships=[ship([[-70.2, 40.3], [-74.0, 39.5], GZ], 0.0, b, "pla", RED, "INBOUND", 26, t=0.0)],
   cities=[mk(WASH, "WASHINGTON", 0.0, BLUE, "dot", 8), mk(GZ, "THE PENTAGON", 0.0, RED, "target", 8)], labels=[lb([-76.2, 37.6], "CHESAPEAKE BAY", 0.0, WHITE), lb([-76.61, 39.29], "BALTIMORE", 0.0, WHITE)])
a, b = FLT, S2
CN("open-flash", a, b, [(offp(GZ, 0, -1.2), 34), (offp(GZ, 0, -1.2), 28), (offp(GZ, 0, -1.2), 24)], step=1.4, flash=a + 0.1, **CKU(a, FLT, 28.2, CLK_FALSE), rings=[rk("fire", a + 0.9)],
   labels=[lb(GZ, "THE PENTAGON", a + 0.4, WHITE), lb(CAPITOL, "U.S. CAPITOL", a + 0.8, WHITE)])
a, b = S2, S3
CN("open-notreal", a, b, [(offp(GZ, 0, -1.5), 26), (offp(GZ, 0, -1.5), 34), (offp(GZ, 0, -1.5), 42)], step=2.6, **CKU(a, a, 28.2 + (a - FLT) / 60, CLK_FALSE),
   rings=[rk("fire", a - 1), rk("p20", a + 0.4), rk("p5", a + 1.8)],
   labels=[lb(offp(GZ, -9, 3), "IT HAS NOT HAPPENED", W("p02", "not"), YELLOW), lb(offp(GZ, 11, -6), "SIMULATION", W("p02", "simulation"), RED)])
a, b = S3, W("p03", "in")
G2("open-earlier", a, b, [("s", 50, -30, 190), (a + 1.3, 49, -20, 205), (b, 48, -14, 215)], markers=[mk(WASH, "WASHINGTON", 0.2, BLUE, "dot", 7)], highlight=HG, **FIX("T+00:00", "28 MINUTES EARLIER"),
   caption="Twenty-eight minutes earlier.")
a, b = b, W("p03", "none")
G2("open-screen", a, b, [(a, 52, 20, 180), (a + 2.2, 56, 60, 175), (b, 58, 90, 170)], highlight=HG, **CKD(a, 360, "TO DECIDE", 1),
   markers=[mk(BAR, "BARENTS SEA (LOCATION SIMULATED)", 1.2, AMBER, "sub", 7)],
   arcs=[arc(TAT, MINOT, 0.4, 3.0, YELLOW, 2, 0.35), arc(TEY, WARREN, 0.6, 3.2, YELLOW, 2, 0.35), arc(BAR, WASH, W("p03", "launches") - a, W("p03", "launches") - a + 1.4, YELLOW, 2, 0.3)],
   caption="In a bunker, a screen shows missile launches.")
a, b = b, S4
RG("open-none", a, b, [([-20.0, 52.0], 8200), ([-8.0, 52.0], 6600)], step=1.5, highlight=HLUS + HLRU, **CKD(a, 350, "TO DECIDE", 1),
   lines=[ln(TAT, offp(TAT, -2500, 900), a, a + 1.5, YELLOW, None, True, 3), ln(BAR, offp(BAR, -2100, -500), a + 0.3, a + 1.8, YELLOW, None, True, 3)],
   labels=[lb([-30.0, 60.0], "NONE OF THEM IS REAL", a + 0.2, YELLOW), lb(MOSCOW, "MOSCOW", a + 0.5, AMBER)])
a, b = S4, W("p04", "how")
RG("open-leader", a, b, [(offp(MOSCOW, 100, 0), 1500), (MOSCOW, 700)], step=2.0, highlight=HLRU, **CKD(a, 355, "TO DECIDE", 1),
   cities=[mk(MOSCOW, "THE LEADER", a, AMBER, "dot", 9)], labels=[lb(offp(MOSCOW, 260, 150), "MINUTES TO DECIDE", W("p04", "minutes"), YELLOW)])
a, b = b, W("p04", "and")
G2("open-how", a, b, [(a, 60, 60, 190), (a + 1.4, 55, 20, 200), (b, 50, -20, 210)], highlight=HG, **CKD(a, 340, "TO DECIDE", 1),
   arcs=[arc(TAT, WASH, 0.2, 2.4, RED, 2.5, 0.3), arc(BAR, WASH, 0.5, 2.7, RED, 2.5, 0.3)], caption="How does a false alarm become a launch?")
a, b = b, S5
G2("open-before", a, b, [(a, 48, -20, 190), (a + 1.5, 40, 20, 205), (b, 52, 20, 215)], tag="REAL HISTORY", highlight=HG,
   markers=[mk(HON, "HAWAII 2018", 0.2, YELLOW, "ring", 7), mk(MOSCOW, "MOSCOW 1983", 0.9, YELLOW, "ring", 7), mk(ANDOYA, "NORWAY 1995", 1.6, YELLOW, "ring", 7), mk(WASH, "WASHINGTON 1980", 2.3, YELLOW, "ring", 7)],
   caption="What has stopped it before?")

# ================================================================== Chapter 01 [REAL DATA]
a = chapter("c1-card", S5, 3.7, "CHAPTER 01", "A Saturday morning in Hawaii", "REAL DATA")
b = W("p05", "phones")
RG("c1-hawaii", a, b, [(offp(HAW, 40, 0), 1100), (HAW, 620)], step=2.5, tag="REAL DATA", source=SRC_H, **FIX("08:08 LOCAL", "13 JANUARY 2018"),
   cities=[mk(HON, "HONOLULU", a, WHITE, "dot", 8), mk(HILO, "HILO", a + 0.5, WHITE, "dot", 8)], labels=[lb(offp(HAW, -30, 80), "ABOUT 8:08 A.M.", W("p05", "eight-oh-eight"), YELLOW)])
a, b = b, W("p05", "ballistic")
RG("c1-buzz", a, b, [(HON, 650), (offp(HON, 60, -40), 420)], step=2.0, tag="REAL DATA", source=SRC_H, **FIX("08:08 LOCAL", "13 JANUARY 2018"),
   cities=[mk(HON, None, a, RED, "ring", 9), mk(MAUI, None, a + 0.4, RED, "ring", 9), mk(HILO, None, a + 0.8, RED, "ring", 9), mk(KAUAI, None, a + 1.1, RED, "ring", 9)],
   rings=[rg(HON, 40, W("p05", "buzz"), RED, None, False), rg(MAUI, 40, W("p05", "once"), RED, None, False)], labels=[lb(offp(HON, 60, 70), "PHONES ACROSS HAWAII", W("p05", "phones"), WHITE)])
a, b = b, W("p05", "seek")
RG("c1-quote1", a, b, [(offp(HAW, -40, 0), 900), (offp(HAW, 40, -30), 540)], step=2.2, tag="REAL DATA", source=SRC_H, **FIX("08:08 LOCAL", "13 JANUARY 2018"),
   cities=[mk(HON, "HONOLULU", a, RED, "ring", 9)], labels=[lb(offp(HAW, -20, 90), "BALLISTIC MISSILE THREAT", a + 0.2, RED)], caption="\"Ballistic missile threat inbound to Hawaii.\"")
a, b = b, S("p06")
RG("c1-quote2", a, b, [(offp(HAW, 40, -30), 540), (offp(HAW, -60, 20), 1000), (HAW, 760)], step=2.5, tag="REAL DATA", source=SRC_H, **FIX("08:08 LOCAL", "13 JANUARY 2018"),
   cities=[mk(HON, None, a, RED, "ring", 9)], labels=[lb(offp(HAW, 20, 100), "SEEK IMMEDIATE SHELTER", a + 0.2, YELLOW), lb(offp(HAW, 40, -90), "THIS IS NOT A DRILL", W("p05", "not"), RED)],
   caption="\"Seek immediate shelter. This is not a drill.\"")
a, b = S("p06"), W("p06", "it")
num("c1-million", a, b + 0.8, "ABOUT 1 MILLION", "people got the alert", "across Hawaii", WHITE, "REAL DATA", source=SRC_H)
a, b = b + 0.8, W("p06", "not")
RG("c1-agency", a, b, [(HON, 500), (offp(HON, 40, -20), 760)], step=2.2, tag="REAL DATA", source=SRC_H, cities=[mk(HON, "STATE AGENCY, HONOLULU", a, WHITE, "dot", 8)],
   labels=[lb(offp(HON, 50, 50), "A CIVIL ALERT", W("p06", "civil"), YELLOW)])
a, b = b, W("p06", "the")
RG("c1-nomil", a, b, [(offp(HON, 20, 0), 760), (HON, 420)], step=2.0, tag="REAL DATA", source=SRC_H, cities=[mk(HON, None, a, WHITE, "dot", 8)],
   labels=[lb(offp(HON, 40, 50), "NOT A MILITARY SYSTEM", W("p06", "military"), YELLOW)])
a, b = b, W("p06", "the", 3)
stamp("c1-fcc", a, b, "THE FCC FOUND", "a worker took a drill for the real thing", WHITE, "REAL DATA", source=SRC_H)
a, b = b, W("p06", "and")
num("c1-38", a, b, "38 MINUTES", "to correct the alert", None, RED, "REAL DATA", countTo=38, suffix=" MINUTES", source=SRC_H)
a, b = b, S("p07")
RG("c1-cancel", a, b, [(offp(HAW, 30, 0), 620), (offp(HAW, -40, -10), 960)], step=2.2, tag="REAL DATA", source=SRC_H, cities=[mk(HON, None, a, RED, "ring", 9)],
   labels=[lb(offp(HAW, 40, 80), "NO PROCEDURE TO CANCEL IT", W("p06", "procedure"), YELLOW)])
a, b = S("p07"), W("p07", "the")
add(id="c1-keep", type="timeline", start=round(a, 3), end=round(b, 3), tag="REAL DATA", title="HAWAII: FALSE ALERT TO CORRECTION", sub="minutes", total=38, unit="MIN",
    segments=[{"from": 0, "to": 38, "label": "38 MINUTES", "color": RED}], cursorTo=38, source=SRC_H)
a, b = b, S("p08")
add(id="c1-bunker", type="bars", start=round(a, 3), end=round(b, 3), tag="SIMULATION", title="MINUTES TO ACT", sub="Hawaii, 2018, against our simulated bunker",
    bars=[{"label": "HAWAII, 2018: TO CORRECT", "value": 38, "display": "38 MIN", "color": RED}, {"label": "OUR SIMULATION: TO DECIDE", "value": 6, "display": "6 MIN (OUR CHOICE)", "color": YELLOW}])
a, b = S("p08"), W("p08", "what")
RG("c1-phone", a, b, [(HAW, 620), (offp(HAW, 20, 0), 900)], step=2.0, tag="REAL DATA", source=SRC_H, cities=[mk(HON, "HAWAII: A PHONE ALERT", a, WHITE, "dot", 8)])
a, b = b, S("p09")
RG("c1-military", a, b, [(offp(MOSCOW, -400, 0), 3600), (offp(MOSCOW, 100, 0), 2000)], step=2.0, tag="REAL DATA", highlight=HLRU + HLUS,
   labels=[lb(offp(MOSCOW, -300, 400), "WHEN THE MACHINE WAS MILITARY", W("p08", "military"), YELLOW)], cities=[mk(MOSCOW, "MOSCOW", a, AMBER, "dot", 8)])

# ================================================================== Chapter 02 [REAL HISTORY]
a = chapter("c2-card", S("p09"), 3.7, "CHAPTER 02", "The screens that were wrong", "REAL HISTORY")
b = W("p09", "lieutenant")
RG("c2-moscow", a, b, [(offp(MOSCOW, 40, -60), 800), (offp(SERP, 0, 10), 330)], step=2.4, tag="REAL HISTORY", source=SRC_P, highlight=HLRU, **FIX("00:14 MOSCOW", "26 SEPTEMBER 1983"),
   cities=[mk(MOSCOW, "MOSCOW", a, AMBER, "dot", 8)], labels=[lb(offp(SERP, 30, 20), "JUST AFTER MIDNIGHT", W("p09", "midnight"), YELLOW)])
a, b = b, W("p09", "sees")
RG("c2-petrov", a, b, [(offp(SERP, 0, 40), 460), (offp(SERP, -10, 40), 340), (offp(SERP, 20, 30), 540)], step=2.6, tag="REAL HISTORY", source=SRC_P, highlight=HLRU, **FIX("00:14 MOSCOW", "26 SEPTEMBER 1983"),
   cities=[mk(SERP, "EARLY-WARNING BUNKER", a, AMBER, "base", 8)], labels=[lb(offp(SERP, 15, 28), "LT COL STANISLAV PETROV", W("p09", "Petrov"), WHITE), lb(offp(SERP, 25, -35), "WATCHING FOR AMERICAN LAUNCHES", W("p09", "launches"), YELLOW)])
a, b = b, W("p09", "he")
G2("c2-five", a, b, [(a, 55, -40, 200), (a + 2.6, 60, 0, 215), (b, 62, 30, 225)], tag="REAL HISTORY", source=SRC_P, highlight=HG, **FIX("00:14 MOSCOW", "26 SEPTEMBER 1983"),
   markers=[mk(MOSCOW, "MOSCOW", 0.1, AMBER, "dot", 7)], arcs=[arc(NDAK, MOSCOW, W("p09", "one") - a, W("p09", "one") - a + 2.2, RED, 2.5, 0.3)] + [arc(offp(NDAK, 80 * i, -30 * i), MOSCOW, W("p09", "four") - a + 0.2 * i, W("p09", "four") - a + 2.2, RED, 2, 0.3) for i in range(1, 5)],
   caption="One missile, then four more.")
a, b = b, W("p09", "and")
RG("c2-reasons", a, b, [([-60.0, 52.0], 7000), ([-20.0, 52.0], 7600)], step=2.0, tag="REAL HISTORY", source=SRC_P, highlight=HLUS + HLRU,
   labels=[lb([-60.0, 52.0], "A REAL STRIKE WOULD NOT", W("p09", "real"), YELLOW), lb([-60.0, 47.0], "BEGIN WITH FIVE", W("p09", "five"), YELLOW)])
a, b = b, W("p09", "sunlight")
RG("c2-radar", a, b, [(offp(MOSCOW, 50, 0), 1500), (offp(MOSCOW, 100, 40), 1000)], step=2.0, tag="REAL HISTORY", source=SRC_P, highlight=HLRU,
   labels=[lb(offp(MOSCOW, 60, -110), "GROUND RADAR: NOTHING", W("p09", "radar"), WHITE), lb(offp(MOSCOW, 140, 120), "PETROV JUDGES IT FALSE", W("p09", "judges"), YELLOW)], cities=[mk(MOSCOW, "MOSCOW", a, AMBER, "dot", 8)])
a, b = b, S("p10")
RG("c2-sun", a, b, [(NDAK, 2200), (offp(NDAK, 0, -50), 1200), (NDAK, 700)], step=2.5, tag="REAL HISTORY", source=SRC_P, highlight=HLUS,
   cities=[mk(NDAK, "NORTH DAKOTA", a + 0.4, BLUE, "dot", 8)], labels=[lb(offp(NDAK, 30, 80), "SUNLIGHT ON HIGH CLOUDS", a + 0.3, YELLOW), lb(offp(NDAK, 30, -60), "FOOLED THE SATELLITES", W("p09", "fooled"), WHITE)])
a, b = S("p10"), W("p10", "in")
RG("c2-doubt", a, b, [(offp(SERP, 10, 0), 500), (offp(SERP, -20, 0), 260)], step=2.0, tag="REAL HISTORY", source=SRC_P, highlight=HLRU, cities=[mk(SERP, "PETROV'S BUNKER", a, AMBER, "base", 8)],
   labels=[lb(offp(SERP, 20, 30), "MINUTES, AND A DOUBT", W("p10", "minutes"), YELLOW)])
a, b = b, S("p11")
RG("c2-nodoubt", a, b, [(offp(MOSCOW, 100, -60), 1800), (offp(MOSCOW, 40, 0), 900)], step=2.4, highlight=HLRU, **CKD(a, 360, "TO DECIDE", 0),
   cities=[mk(MOSCOW, "IN OUR SIMULATION", a, AMBER, "dot", 8)], labels=[lb(offp(MOSCOW, 130, 150), "NOBODY HAS THE DOUBT", W("p10", "nobody"), RED)])
# Norway 1995
a, b = S("p11"), S("p11") + 3.9
stamp("c2-1995", a, b, "25 JANUARY 1995", "A Norwegian science rocket", WHITE, "REAL HISTORY", source=SRC_N)
a, b = b, W("p11", "a", 2)
RG("c2-rocket", a, b, [(offp(ANDOYA, 100, 150), 1700), (offp(ANDOYA, 60, 220), 1250)], step=2.4, tag="REAL HISTORY", source=SRC_N,
   cities=[mk(ANDOYA, "ANDOYA, NORWAY", a, WHITE, "dot", 8)], ships=[ship([ANDOYA, offp(ANDOYA, 60, 500)], a + 0.5, b, "ally", WHITE, "SCIENCE ROCKET", 22, t=a + 0.5)],
   labels=[lb(offp(ANDOYA, 200, 380), "STUDYING THE AURORA", W("p11", "aurora"), WHITE)])
a, b = b, W("p11", "because")
RG("c2-radar95", a, b, [(offp(OLEN, -300, 150), 1900), (offp(OLEN, -200, 250), 1300)], step=2.2, tag="REAL HISTORY", source=SRC_N, highlight=HLRU,
   cities=[mk(OLEN, "RUSSIAN RADAR", a, AMBER, "base", 8), mk(ANDOYA, None, a, WHITE, "dot", 8)], lines=[ln(OLEN, offp(ANDOYA, 60, 500), a + 0.3, a + 1.6, AMBER, None, True, 3)],
   labels=[lb(offp(OLEN, -80, 150), "READ AS A SUBMARINE MISSILE", W("p11", "submarine-launched"), RED)])
a, b = b, W("p11", "president")
RG("c2-notice", a, b, [(offp(OLEN, 100, 0), 1000), (offp(OLEN, 300, -100), 1500)], step=2.2, tag="REAL HISTORY", source=SRC_N, highlight=HLRU, cities=[mk(OLEN, "RADAR CREWS", a, AMBER, "base", 8)],
   labels=[lb(offp(OLEN, 220, 120), "NOTICE NEVER REACHED THEM", W("p11", "notice"), YELLOW)])
a, b = b, W("p11", "and")
RG("c2-yeltsin", a, b, [(offp(MOSCOW, 0, 0), 600), (offp(MOSCOW, 40, 20), 340)], step=1.8, tag="REAL HISTORY", source=SRC_N, highlight=HLRU, cities=[mk(MOSCOW, "PRESIDENT YELTSIN", a, AMBER, "dot", 9)],
   labels=[lb(offp(MOSCOW, 60, -60), "THE NUCLEAR BRIEFCASE", W("p11", "briefcase"), WHITE)])
a, b = b, W("p11", "russia's")
RG("c2-first", a, b, [(offp(MOSCOW, 30, 0), 400), (offp(MOSCOW, -80, 40), 800)], step=2.4, tag="REAL HISTORY", source=SRC_N, highlight=HLRU, cities=[mk(MOSCOW, "MOSCOW", a, AMBER, "dot", 9)],
   labels=[lb(offp(MOSCOW, 100, 100), "ACTIVATES IT", W("p11", "activates"), RED), lb(offp(MOSCOW, 100, -90), "REPORTEDLY A FIRST", W("p11", "reportedly"), YELLOW)])
a, b = b, W("p11", "rocket", 2)
add(id="c2-ten", type="timeline", start=round(a, 3), end=round(b, 3), tag="REAL HISTORY", title="RUSSIA, 1995: TIME TO DECIDE", sub="the process allowed about", total=10, unit="MIN",
    segments=[{"from": 0, "to": 10, "label": "ABOUT 10 MINUTES", "color": AMBER}], cursorTo=10, source=SRC_N)
a, b = b, W("p11", "no")
RG("c2-spits", a, b, [(offp(SPITS, 0, -100), 1500), (SPITS, 900)], step=2.0, tag="REAL HISTORY", source=SRC_N, cities=[mk(SPITS, "SPITSBERGEN", a, WHITE, "dot", 8)],
   labels=[lb(offp(SPITS, 100, 140), "THE ROCKET FALLS HERE", W("p11", "falls"), WHITE)], ships=[ship([offp(SPITS, -300, -300), SPITS], a, b, "ally", WHITE, None, 22, t=a)])
a, b = b, S("p12")
RG("c2-noorder", a, b, [(offp(ANDOYA, 200, 300), 2200), (offp(ANDOYA, 200, 300), 3000)], step=1.7, tag="REAL HISTORY", source=SRC_N, highlight=HLRU,
   labels=[lb(offp(ANDOYA, 300, 500), "NO ORDER WAS GIVEN", W("p11", "order"), YELLOW)], cities=[mk(ANDOYA, "ANDOYA", a, WHITE, "dot", 8)])
# 1980
a, b = S("p12"), W("p12", "a")
stamp("c2-1980", a, b, "3 JUNE 1980", "About 3 a.m., a NORAD computer", WHITE, "REAL HISTORY", source=SRC_8)
a, b = b, W("p12", "soviet")
num("c2-2200", a, b, "2,200", "Soviet missiles reported", "a computer fault; none were launched", RED, "REAL HISTORY", countTo=2200, source=SRC_8)
a, b = b, W("p12", "is")
RG("c2-adviser", a, b, [(offp(WASH, 300, 100), 1500), (offp(WASH, 20, 20), 420)], step=2.4, tag="REAL HISTORY", source=SRC_8, highlight=HLUS, cities=[mk(WHITEH, "WHITE HOUSE", a, BLUE, "dot", 8)],
   labels=[lb(offp(WASH, 60, 70), "NATIONAL SECURITY ADVISER", W("p12", "national"), WHITE)])
a, b = b, W("p12", "one", 2)
RG("c2-false", a, b, [(offp(WASH, 20, 20), 420), (offp(WASH, -60, 10), 700)], step=1.8, tag="REAL HISTORY", source=SRC_8, highlight=HLUS, cities=[mk(WHITEH, "WHITE HOUSE", a, BLUE, "dot", 8)],
   labels=[lb(offp(WASH, 100, 60), "ONE MINUTE FROM CALLING", W("p12", "calling"), YELLOW), lb(offp(WASH, 100, -50), "IT IS FALSE", W("p12", "false"), RED)])
a, b = b, S("p13")
stamp("c2-oneminute", a, b, "ONE MINUTE", "was all that was left", RED, "REAL HISTORY", source=SRC_8)
# the chain
a, b = S("p13"), W("p13", "in", 2)
G2("c2-chain", a, b, [(a, 52, -40, 195), (a + 3.0, 55, 0, 210), (b, 58, 35, 220)], tag="REAL HISTORY", source="Arms Control Association, 2019-12", highlight=HG,
   markers=[mk(MOSCOW, "1983: ONE PERSON", W("p13", "one") - a, YELLOW, "ring", 7), mk(ANDOYA, "1995: NO ORDER", W("p13", "second") - a, YELLOW, "ring", 7), mk(WASH, "1980: CAUGHT IN TIME", W("p13", "radar") - a, YELLOW, "ring", 7)],
   caption="A radar, a second system or one person broke the chain.")
a, b = b, W("p13", "ukraine")
RG("c2-nov", a, b, [(offp(KYIV, 600, 0), 3200), (KYIV, 1500)], step=2.2, tag="REAL DATA", source=SRC_X, highlight=HLUA + HLRU, **FIX("1-2 NOV 2026", "FAKE ALERTS"),
   labels=[lb(offp(KYIV, 80, 120), "EARLY NOVEMBER", a + 0.2, YELLOW), lb(offp(KYIV, 400, 330), "OFFICIAL ALERT APPS", W("p13", "official"), WHITE)])
a, b = b, W("p13", "they")
RG("c2-hacked", a, b, [(offp(KYIV, 300, 0), 2400), (offp(MOSCOW, -400, 0), 3300), (offp(MOSCOW, 100, 0), 2800)], step=3.0, tag="REAL DATA", source=SRC_X, highlight=HLUA + HLRU, **FIX("1-2 NOV 2026", "FAKE ALERTS"),
   cities=[mk(KYIV, "UKRAINE", a, TEAL, "dot", 8), mk(MOSCOW, "RUSSIA", W("p13", "russia"), AMBER, "dot", 8)], labels=[lb(offp(MOSCOW, 200, 400), "HACKED: FAKE NUCLEAR WARNINGS", W("p13", "pushed"), RED)])
a, b = b, W("p13", "but")
RG("c2-civil", a, b, [(offp(MOSCOW, 100, 0), 2800), (offp(MOSCOW, 100, 0), 2000)], step=1.7, tag="REAL DATA", source=SRC_X, highlight=HLRU, **FIX("1-2 NOV 2026", "FAKE ALERTS"),
   labels=[lb(offp(MOSCOW, 200, 250), "CIVIL APPS, NOT MILITARY", W("p13", "civil"), YELLOW)], cities=[mk(MOSCOW, None, a, AMBER, "dot", 8)])
a, b = b, S("p14")
G2("c2-spoof", a, b, [(a, 50, 30, 200), (a + 2.0, 48, -10, 215), (b, 45, -40, 225)], tag="REAL DATA", source=SRC_X, highlight=HG,
   caption="No longer only a thought experiment.")
a, b = S("p14"), S("p15")
RG("c2-ifnot", a, b, [(offp(MOSCOW, 200, 0), 2600), (MOSCOW, 900)], step=1.7, highlight=HLRU, **CKD(a, 360, "TO DECIDE", 0),
   cities=[mk(MOSCOW, "THE SCREEN", a, AMBER, "dot", 9)], labels=[lb(offp(MOSCOW, 300, 260), "WHAT IF THE DOUBT NEVER COMES?", a + 0.2, YELLOW)])

# ================================================================== Chapter 03 [SIMULATION]: the screen
a = chapter("c3-card", S("p15"), 3.7, "CHAPTER 03", "The screen", "SIMULATION")
b = W("p15", "and")
G2("c3-feed", a, b, [(a, 62, 90, 175), (a + 1.8, 62, 60, 185), (b, 62, 30, 195)], highlight=HG, caption="An early-warning feed shows launches.",
   markers=[mk(BAR, "BARENTS SEA (LOCATION SIMULATED)", 0.2, AMBER, "sub", 7), mk(OKH, "SEA OF OKHOTSK (LOCATION SIMULATED)", 0.6, AMBER, "sub", 7)],
   arcs=[arc(BAR, WASH, 0.8, 3.2, YELLOW, 2, 0.3), arc(OKH, BANGOR, 1.1, 3.5, YELLOW, 2, 0.3)])
a, b = b, W("p15", "it")
RG("c3-silos", a, b, [([50.5, 54.5], 2500), ([50.5, 54.5], 2000)], step=2.4, highlight=HLRU,
   cities=[mk(TAT, "TATISHCHEVO", W("p15", "silo"), AMBER, "base", 8), mk(TEY, "TEYKOVO", W("p15", "silo"), AMBER, "base", 8), mk(NTAG, "NIZHNY TAGIL", W("p15", "fields"), AMBER, "base", 8), mk(DOMB, "DOMBAROVSKY", W("p15", "fields") + 0.3, AMBER, "base", 8)],
   labels=[lb(offp(TEY, 500, 450), "SILO FIELDS", W("p15", "silo"), WHITE)])
a, b = b, W("p15", "name")
RG("c3-fault", a, b, [(offp(MOSCOW, 500, 0), 2200), (offp(MOSCOW, 300, 0), 1500)], step=2.4, highlight=HLRU,
   labels=[lb(offp(MOSCOW, 700, 300), "A FAULT OR A SPOOFED INPUT", W("p15", "fault"), RED)], cities=[mk(MOSCOW, "THE SCREEN", a, AMBER, "dot", 8)])
a, b = b, W("p15", "warned")
RG("c3-noname", a, b, [(offp(MOSCOW, 300, 0), 1500), (offp(MOSCOW, 500, 100), 2600)], step=2.4, highlight=HLRU,
   labels=[lb(offp(MOSCOW, 500, 300), "NO SYSTEM NAMED", W("p15", "system"), YELLOW), lb(offp(MOSCOW, 500, 200), "NO CAUSE NAMED", W("p15", "cause"), YELLOW)], cities=[mk(MOSCOW, None, a, AMBER, "dot", 8)])
a, b = b, W("p15", "petrov")
RG("c3-warned", a, b, [(offp(MOSCOW, 800, 100), 4200), (offp(MOSCOW, 900, 100), 3000)], step=2.4, highlight=HLRU, countryLabels=[cl("643", "RUSSIA: THE WARNED SIDE", AMBER)],
   cities=[mk(MOSCOW, "MOSCOW", a, AMBER, "dot", 8)])
a, b = b, W("p15", "no", 3)
G2("c3-history", a, b, [(a, 62, 20, 205), (a + 2.4, 65, 30, 220), (b, 66, 20, 230)], tag="REAL HISTORY", highlight=HG,
   markers=[mk(MOSCOW, "PETROV, 1983", 0.2, AMBER, "ring", 7), mk(ANDOYA, "NORWEGIAN ROCKET, 1995", W("p15", "norwegian") - a, AMBER, "ring", 7)], caption="Both are Russian-side history.")
a, b = b, S("p16")
RG("c3-nohack", a, b, [(offp(MOSCOW, 200, 100), 2800), (offp(MOSCOW, 300, 100), 1800)], step=2.4, highlight=HLRU, labels=[lb(offp(MOSCOW, 400, 300), "NONE KNOWN HACKED THIS WAY", W("p15", "known"), YELLOW)],
   cities=[mk(MOSCOW, "MILITARY SYSTEMS", a, AMBER, "base", 8)])
# the clock
a, b = S("p16"), W("p16", "the")
stamp("c3-m6", a, b, "MINUS SIX MINUTES", "the false alert begins", RED, "SIMULATION")
a, b = b, W("p16", "in")
RG("c3-alert", a, b, [(offp(MOSCOW, 300, 100), 1600), (MOSCOW, 700)], step=2.0, highlight=HLRU, **CKD(a, 360, "TO DECIDE", 1),
   cities=[mk(MOSCOW, "THE LEADER", a, AMBER, "dot", 9)], labels=[lb(offp(MOSCOW, 120, 70), "FIRST ALERT REACHES THE LEADER", W("p16", "alert"), WHITE), lb(offp(MOSCOW, 120, -70), "THE CLOCK STARTS", W("p16", "clock"), YELLOW)])
a, b = b, W("p16", "the", 5)
RG("c3-six", a, b, [(MOSCOW, 700), (offp(MOSCOW, -100, 0), 1300)], step=2.4, highlight=HLRU, **CKD(a, 330, "TO DECIDE", 1),
   cities=[mk(MOSCOW, "THE LEADER", a, AMBER, "dot", 9)], labels=[lb(offp(MOSCOW, 130, 90), "SIX MINUTES TO DECIDE", W("p16", "six", 2), YELLOW)])
a, b = b, W("p16", "for")
RG("c3-ourchoice", a, b, [(offp(MOSCOW, -100, 0), 1300), (offp(MOSCOW, 0, 40), 800)], step=1.6, highlight=HLRU, **CKD(a, 270, "TO DECIDE", 1),
   labels=[lb(offp(MOSCOW, 140, 100), "SIX IS OUR CHOICE", W("p16", "six", 3), RED), lb(offp(MOSCOW, 140, -80), "NOT A SOURCE FIGURE", W("p16", "not"), YELLOW)], cities=[mk(MOSCOW, None, a, AMBER, "dot", 9)])
a, b = b, W("p16", "about")
add(id="c3-scale", type="bars", start=round(a, 3), end=round(b, 3), tag="SIMULATION", title="MINUTES TO DECIDE", sub="our assumption against a real process", source="Wikipedia, Norwegian rocket incident",
    bars=[{"label": "OUR SIMULATION", "value": 6, "display": "6 MIN (OUR CHOICE)", "color": YELLOW}, {"label": "RUSSIA, 1995", "value": 10, "display": "ABOUT 10 MIN", "color": AMBER}])
a, b = b, S("p17")
RG("c3-us", a, b, [(offp(WASH, 100, 30), 1200), (offp(WASH, 20, 10), 500)], step=2.4, highlight=HLUS, cities=[mk(WHITEH, "WHITE HOUSE", a, BLUE, "dot", 8)],
   labels=[lb(offp(WASH, 120, 130), "RUSSIA, 1995: ABOUT 10 MIN", a + 0.3, AMBER), lb(offp(WASH, 120, 100), "SOME ANALYSTS: UNDER 10 MIN", W("p16", "under"), YELLOW)], source=SRC_C)
a, b = S("p17"), W("p17", "minus", 2)
stamp("c3-m5", a, b, "MINUS FIVE", "no second source", RED, "SIMULATION")
a, b = b, W("p17", "in")
stamp("c3-m4", a, b, "MINUS FOUR", "no one asks for more", RED, "SIMULATION")
a, b = b, W("p17", "no", 2)
RG("c3-nosecond", a, b, [(offp(MOSCOW, 100, 0), 1100), (offp(MOSCOW, 300, 80), 1700)], step=2.0, highlight=HLRU, **CKD(a, 240, "TO DECIDE", 1),
   labels=[lb(offp(MOSCOW, 200, 130), "NO SECOND SOURCE", W("p17", "second"), YELLOW)], cities=[mk(MOSCOW, "THE LEADER", a, AMBER, "dot", 9)])
a, b = b, W("p17", "that")
RG("c3-nodisagree", a, b, [(offp(MOSCOW, 300, 80), 1700), (offp(MOSCOW, 150, 0), 1000), (offp(MOSCOW, 150, 0), 650)], step=2.4, highlight=HLRU, **CKD(a, 210, "TO DECIDE", 1),
   labels=[lb(offp(MOSCOW, 250, 120), "NO RADAR DISAGREES", W("p17", "radar"), YELLOW), lb(offp(MOSCOW, 250, -90), "NO ONE ASKS FOR MORE TIME", W("p17", "officer"), YELLOW)], cities=[mk(MOSCOW, None, a, AMBER, "dot", 9)])
a, b = b, S("p18")
RG("c3-petrovnight", a, b, [(offp(SERP, 10, 0), 600), (offp(SERP, 10, 0), 300)], step=1.7, highlight=HLRU, cities=[mk(SERP, "PETROV'S BUNKER, 1983", a, AMBER, "base", 8)],
   labels=[lb(offp(SERP, 40, 50), "THE WHOLE DIFFERENCE", W("p17", "whole"), YELLOW)])
a, b = S("p18"), W("p18", "a")
G2("c3-flight", a, b, [(a, 55, -20, 190), (a + 1.2, 52, 10, 200), (b, 55, 40, 205)], highlight=HG, caption="The clock that matters is flight time.")
a, b = b, W("p18", "and")
G2("c3-30", a, b, [(a, 52, 20, 195), (a + 3.0, 50, -20, 205), (b, 46, -50, 215)], highlight=HG, **cd(a, b, a + 0.4, b - 0.2, 1800, "ICBM FLIGHT"),
   markers=[mk(WASH, "WASHINGTON", 0.3, BLUE, "dot", 7)], arcs=[arc(TAT, WASH, 0.4, b - a - 0.2, RED, 2.5, 0.35)], caption="From Russia: about thirty minutes.")
a, b = b, W("p18", "every")
G2("c3-sub", a, b, [(a, 60, 10, 200), (a + 1.5, 58, -20, 210), (b, 52, -50, 215)], highlight=HG, **cd(a, b, a + 0.2, b - 0.2, 1100, "SUBMARINE FLIGHT"),
   markers=[mk(WASH, "WASHINGTON", 0.3, BLUE, "dot", 7), mk(BAR, "BARENTS SEA (LOCATION SIMULATED)", 0.2, AMBER, "sub", 7)], arcs=[arc(BAR, WASH, 0.2, b - a - 0.2, RED, 2.5, 0.3)], caption="A submarine missile arrives sooner.")
a, b = b, S("p19")
add(id="c3-offclock", type="timeline", start=round(a, 3), end=round(b, 3), tag="SIMULATION", title="ABOUT 30 MINUTES OF FLIGHT", sub="every minute spent deciding comes off the clock", total=30, unit="MIN",
    segments=[{"from": 0, "to": 6, "label": "DECIDING (6, OUR CHOICE)", "color": YELLOW}, {"from": 6, "to": 30, "label": "WHAT IS LEFT", "color": RED}], cursorTo=6, source="Arms Control Association; Bulletin of the Atomic Scientists")
# options
OPT = [-77.0, 40.0]
a, b = S("p19"), W("p19", "answer")
RG("c3-options", a, b, [(offp(OPT, 100, 0), 2400), (offp(OPT, 50, 0), 1500)], step=2.2, highlight=HLUS, **CKD(a, 150, "TO DECIDE", 1), cities=[mk(WASH, "WASHINGTON", a, BLUE, "dot", 8)],
   labels=[lb(offp(OPT, -400, 350), "THE OPTIONS ARE THE REAL ONES", a + 0.2, WHITE), lb(offp(OPT, -350, 200), "1. WAIT FOR CONFIRMATION", W("p19", "wait"), TEAL)])
a, b = b, W("p19", "each")
RG("c3-opts2", a, b, [(offp(OPT, 50, 0), 1500), (offp(OPT, 150, 0), 2000)], step=2.4, highlight=HLUS, **CKD(a, 130, "TO DECIDE", 1), cities=[mk(WASH, "WASHINGTON", a, BLUE, "dot", 8)],
   labels=[lb(offp(OPT, -300, 280), "2. ANSWER ON WARNING", W("p19", "answer"), RED), lb(offp(OPT, -300, 160), "3. A LIMITED RESPONSE", W("p19", "limited"), YELLOW)])
a, b = b, S("p20")
RG("c3-cost", a, b, [(offp(OPT, 150, 0), 2000), (offp(OPT, 0, 0), 1100)], step=2.4, highlight=HLUS, **CKD(a, 95, "TO DECIDE", 1), cities=[mk(WASH, "WASHINGTON", a, BLUE, "dot", 8)],
   labels=[lb(offp(OPT, 200, 250), "EACH HAS A COST", W("p19", "cost"), YELLOW), lb(offp(OPT, 200, 130), "NO TIME TO WEIGH THEM", W("p19", "gives"), RED)])
a, b = S("p20"), W("p20", "adds")
stamp("c3-doctrine", a, b, "RUSSIA'S DOCTRINE", "rewritten in 2024", AMBER, "REAL DATA", source=SRC_D)
a, b = b, W("p20", "here")
RG("c3-verified", a, b, [(offp(MOSCOW, 100, 0), 1400), (offp(MOSCOW, 200, 60), 2200), (MOSCOW, 900)], step=2.8, tag="REAL DATA", source=SRC_D, highlight=HLRU, cities=[mk(MOSCOW, "MOSCOW", a, AMBER, "dot", 8)],
   labels=[lb(offp(MOSCOW, 200, 200), "ANSWER TO A VERIFIED LAUNCH", W("p20", "verified"), WHITE), lb(offp(MOSCOW, 200, -170), "READINGS DIFFER", W("p20", "readings"), YELLOW)])
a, b = b, W("p20", "that")
RG("c3-believes", a, b, [(MOSCOW, 900), (offp(MOSCOW, 0, 0), 500)], step=1.2, highlight=HLRU, **CKD(a, 60, "TO DECIDE", 1), cities=[mk(MOSCOW, "THE LEADER", a, AMBER, "dot", 9)],
   labels=[lb(offp(MOSCOW, 90, 60), "THE LEADER BELIEVES THE SCREEN", W("p20", "believes"), RED)])
a, b = b, S("p21")
RG("c3-notpred", a, b, [(offp(MOSCOW, 0, 0), 500), (offp(MOSCOW, 200, 100), 2400)], step=2.5, highlight=HLRU, cities=[mk(MOSCOW, None, a, AMBER, "dot", 9)],
   labels=[lb(offp(MOSCOW, 300, 250), "A CHOICE, NOT A PREDICTION", W("p20", "choice"), YELLOW), lb(offp(MOSCOW, 300, -200), "NOT A REAL LEADER'S CHOICE", W("p20", "of", 2), WHITE)])
a, b = S("p21"), W("p21", "the")
stamp("c3-m0", a, b, "MINUTE ZERO", "the order goes out", RED, "SIMULATION")
a, b = b, S("p22")
G2("c3-leaves", a, b, [(a, 58, 60, 195), (a + 2.0, 62, 20, 205), (b, 65, -20, 215)], highlight=HG, **CKU(a, a, 0, CLK_ORDER),
   arcs=[arc(TAT, WASH, 0.3, 4.0, RED, 2, 0.3), arc(BAR, WASH, 0.6, 4.2, RED, 2, 0.3), arc(OKH, BANGOR, 0.9, 4.5, RED, 2, 0.3)], caption="What leaves, and where does it land?")

# ================================================================== Chapter 04 [SIMULATION]: minute by minute
a = chapter("c4-card", S("p22"), 3.7, "CHAPTER 04", "Minute by minute", "SIMULATION")
b = W("p22", "and")
RG("c4-yars", a, b, [(offp(TAT, 250, 300), 1800), (offp(TAT, 250, 300), 1300)], step=2.0, highlight=HLRU, **CKU(a, a, 0, CLK_ORDER),
   cities=[mk(TAT, "TATISHCHEVO", a + 0.2, AMBER, "base", 8), mk(TEY, "TEYKOVO", W("p22", "teykovo"), AMBER, "base", 8)],
   ships=[ship([TAT, offp(TAT, -300, 400)], a + 0.4, b + 0.5, "pla", RED, "YARS", 22), ship([TEY, offp(TEY, -300, 400)], W("p22", "teykovo"), b + 2.5, "pla", RED, None, 22)])
a, b = b, W("p22", "from")
G2("c4-silos", a, b, [(a, 55, -30, 200), (a + 1.6, 48, -60, 220), (b, 45, -90, 235)], highlight=HG,
   markers=[mk(MINOT, "MINOT", W("p22", "minot") - a, RED, "target", 7), mk(WARREN, "F.E. WARREN", W("p22", "f.e") - a, RED, "target", 7)],
   arcs=[arc(TAT, MINOT, 0.2, 3.0, RED, 2.5, 0.3), arc(TEY, WARREN, 0.4, 3.2, RED, 2.5, 0.3)], **CKU(a, a, 0.2, CLK_ORDER))
a, b = b, W("p22", "a")
G2("c4-offutt", a, b, [(a, 58, 5, 195), (a + 2.4, 55, -40, 210), (b, 50, -70, 225)], highlight=HG, **CKU(a, a, 0.3, CLK_ORDER),
   markers=[mk(OFFUTT, "OFFUTT AFB: STRATCOM", W("p22", "offutt") - a, RED, "target", 7), mk(NTAG, "NIZHNY TAGIL", 0.2, AMBER, "base", 7)],
   arcs=[arc(TAT, MINOT, 0, 0.1, RED, 2.5, 0.3), arc(TEY, WARREN, 0, 0.1, RED, 2.5, 0.3), arc(NTAG, OFFUTT, 0.3, 3.4, RED, 2.5, 0.3)])
a, b = b, S("p23")
G2("c4-sarmat", a, b, [(a, 55, 40, 205), (a + 2.0, 52, -10, 220), (b, 50, -60, 230)], highlight=HG, **CKU(a, a, 0.5, CLK_ORDER),
   markers=[mk(DOMB, "DOMBAROVSKY", 0.2, AMBER, "base", 7), mk(MALM, "MALMSTROM", W("p22", "malmstrom") - a, RED, "target", 7)],
   arcs=[arc(TAT, MINOT, 0, 0.1, RED, 2.5, 0.3), arc(TEY, WARREN, 0, 0.1, RED, 2.5, 0.3), arc(NTAG, OFFUTT, 0, 0.1, RED, 2.5, 0.3), arc(DOMB, MALM, W("p22", "sarmat-class") - a, W("p22", "sarmat-class") - a + 3.0, RED, 3.5, 0.3)],
   caption="A Sarmat-class missile.")
a, b = S("p23"), W("p23", "fire")
G2("c4-subs", a, b, [(a, 70, 80, 175), (a + 2.4, 68, 100, 185), (b, 66, 120, 195)], highlight=HG, **CKU(a, a, 1.0, CLK_ORDER),
   markers=[mk(BAR, "BARENTS SEA (LOCATION SIMULATED)", W("p23", "positions") - a, AMBER, "sub", 7), mk(OKH, "SEA OF OKHOTSK (LOCATION SIMULATED)", W("p23", "positions") - a + 0.5, AMBER, "sub", 7)], caption="Minute one. Submarines, positions simulated.")
a, b = b, W("p23", "their", 2)
G2("c4-bulava", a, b, [(a, 75, 90, 195), (a + 2.2, 70, 40, 200), (b, 65, -10, 210)], highlight=HG, **CKU(a, a, 1.1, CLK_ORDER),
   markers=[mk(BAR, "BARENTS SEA (LOCATION SIMULATED)", 0.1, AMBER, "sub", 7), mk(OKH, "SEA OF OKHOTSK (LOCATION SIMULATED)", 0.1, AMBER, "sub", 7)],
   arcs=[arc(OKH, BANGOR, 0.2, 3.8, RED, 2.5, 0.3), arc(BAR, WASH, 0.4, 4.0, RED, 2.5, 0.3), arc(BAR, KINGS, 0.6, 4.2, RED, 2.5, 0.3)], caption="Bulava missiles.")
a, b = b, S("p24")
RG("c4-sublist", a, b, [([-100.0, 41.0], 6000), ([-98.0, 40.0], 4600)], step=3.0, highlight=HLUS, **CKU(a, a, 1.5, CLK_ORDER),
   cities=[mk(BANGOR, "BANGOR", W("p23", "bangor"), RED, "target", 8), mk(KINGS, "KINGS BAY", W("p23", "kings"), RED, "target", 8), mk(WASH, "WASHINGTON", W("p23", "washington"), RED, "target", 8)])
# the salvo
PLAINS = [-103.0, 44.0]
PL3 = [-106.2, 44.8]
a, b = S("p24"), W("p24", "thirty")
RG("c4-forty", a, b, [(offp(PLAINS, 0, 0), 2600), (offp(PLAINS, 150, 0), 2000), (offp(PLAINS, 150, -100), 1500)], step=2.6, highlight=HLUS, **FIX("T+00:00", "THE SALVO"),
   cities=[mk(MINOT, None, a, RED, "target", 8), mk(WARREN, None, a, RED, "target", 8)],
   labels=[lb(MINOT, "MINOT: 40 WARHEADS", W("p24", "forty"), RED), lb(WARREN, "F.E. WARREN: 40", W("p24", "warren"), RED)])
a, b = b, W("p24", "at", 4)
RG("c4-thirty", a, b, [(offp(PLAINS, 150, -100), 1500), (offp(PLAINS, -100, 0), 2300)], step=2.6, highlight=HLUS, **FIX("T+00:00", "THE SALVO"),
   cities=[mk(MINOT, None, a, RED, "target", 8), mk(WARREN, None, a, RED, "target", 8), mk(MALM, None, a, RED, "target", 8), mk(OFFUTT, None, W("p24", "two"), RED, "target", 8)],
   labels=[lb(MALM, "MALMSTROM: 30", W("p24", "thirty"), RED), lb(OFFUTT, "OFFUTT: 2", W("p24", "two"), RED)])
a, b = b, S("p25")
add(id="c4-bases", type="bars", start=round(a, 3), end=round(b, 3), tag="SIMULATION", title="WARHEADS AIMED AT EACH TARGET", sub="simulation assumption",
    bars=[{"label": "MINOT", "value": 40, "display": "40", "color": RED}, {"label": "F.E. WARREN", "value": 40, "display": "40", "color": RED}, {"label": "MALMSTROM", "value": 30, "display": "30", "color": RED},
          {"label": "OFFUTT", "value": 2, "display": "2", "color": RED}, {"label": "EACH SUBMARINE BASE", "value": 4, "display": "4", "color": RED}])
a, b = S("p25"), W("p25", "fifty")
num("c4-124", a, b, "124 WARHEADS", "in seven groups", "simulated salvo", RED, "SIMULATION", countTo=124, suffix=" WARHEADS")
a, b = b, W("p25", "a")
num("c4-mt", a, b, "50.4 MT", "in all", "the engine's total yield", RED, "SIMULATION", countTo=50.4, decimals=1, suffix=" MT")
a, b = b, W("p25", "the")
RG("c4-limited", a, b, [([-100.0, 41.0], 5200), ([-30.0, 52.0], 9000), ([20.0, 55.0], 7000)], step=2.8, highlight=HLUS + HLRU, **FIX("T+00:00", "THE SALVO"),
   labels=[lb([-100.0, 52.0], "A LIMITED SALVO", W("p25", "limited"), YELLOW), lb([10.0, 66.0], "ABOUT A TENTH OF RUSSIA'S", W("p25", "tenth"), AMBER)], cities=[mk(WASH, None, a, RED, "target", 8)])
a, b = b, S("p26")
RG("c4-assumed", a, b, [([-100.0, 41.0], 5600), ([-98.0, 40.0], 4200)], step=2.2, highlight=HLUS, labels=[lb([-100.0, 49.0], "THE SIZE IS OUR ASSUMPTION", W("p25", "size"), YELLOW), lb([-100.0, 31.0], "NOT A DOCTRINE", W("p25", "doctrine"), WHITE)],
   cities=[mk(p, None, a, RED, "target", 8) for p in (BANGOR, KINGS, WASH, MINOT, WARREN, OFFUTT, MALM)])
# the American side
a, b = S("p26"), W("p26", "there")
RG("c4-sensors", a, b, [([-96.0, 44.0], 5200), ([-92.0, 42.0], 4200)], step=2.2, highlight=HLUS, ships=[ship([[-60.0, 62.0], [-90.0, 48.0]], a, b, "pla", RED, None, 22), ship([[-130.0, 60.0], [-115.0, 48.5]], a + 0.2, b, "pla", RED, None, 22)],
   labels=[lb([-98.0, 36.0], "US SENSORS SEE THE LAUNCH", W("p26", "sensors"), BLUE)], cities=[mk(WASH, "WASHINGTON", a + 0.4, BLUE, "dot", 8)])
a, b = b, W("p26", "a")
RG("c4-president", a, b, [(offp(WASH, 100, 50), 900), (offp(WASH, 10, 10), 400), (offp(WASH, 60, 40), 650)], step=2.4, highlight=HLUS, source=SRC_C, cities=[mk(WHITEH, "WHITE HOUSE", a, BLUE, "dot", 8)],
   labels=[lb(offp(WASH, 100, 90), "THE PRESIDENT ALONE AUTHORIZES", W("p26", "president"), WHITE), lb(offp(WASH, 100, -50), "THE MILITARY ADVISES", W("p26", "military"), YELLOW)])
a, b = b, W("p26", "said")
RG("c4-hayden", a, b, [(offp(WASH, 60, 40), 650), (offp(WASH, -20, 10), 350)], step=1.9, highlight=HLUS, source="Michael Hayden, former CIA director; CRS IF10521", cities=[mk(WASH, None, a, BLUE, "dot", 8)],
   labels=[lb(offp(WASH, 70, 50), "FORMER CIA DIRECTOR HAYDEN", W("p26", "hayden"), WHITE)])
a, b = b, W("p26", "we")
RG("c4-speed", a, b, [(offp(WASH, -20, 10), 350), (offp(WASH, 150, 30), 1200)], step=2.7, highlight=HLUS, source="Michael Hayden, former CIA director; CRS IF10521", cities=[mk(WASH, None, a, BLUE, "dot", 8)],
   labels=[lb(offp(WASH, 200, 120), "DESIGNED FOR SPEED", W("p26", "speed"), YELLOW), lb(offp(WASH, 200, 20), "NOT TO DEBATE THE DECISION", W("p26", "debate"), YELLOW)], caption="Designed for speed and decisiveness.")
a, b = b, S("p27")
RG("c4-noprez", a, b, [(offp(WASH, 150, 30), 1200), (offp(WASH, 150, 30), 1900)], step=1.7, highlight=HLUS, labels=[lb(offp(WASH, 250, 150), "NO PRESIDENT NAMED OR SHOWN", W("p26", "name"), WHITE)], cities=[mk(WASH, None, a, BLUE, "dot", 8)])
a, b = S("p27"), W("p27", "so")
RG("c4-warning", a, b, [(offp(WASH, 150, 0), 1700), (offp(WASH, 100, 0), 1000)], step=2.2, highlight=HLUS, source=SRC_C, cities=[mk(WASH, None, a, BLUE, "dot", 8)],
   labels=[lb(offp(WASH, 100, 110), "POLICY RESTS ON A WARNING", W("p27", "warning"), WHITE), lb(offp(WASH, 100, -90), "NOT A DETONATION", W("p27", "detonation"), YELLOW)])
a, b = b, W("p27", "an", 2)
RG("c4-before", a, b, [(offp(WASH, 100, 0), 1000), (offp(WASH, 200, 20), 2200)], step=1.9, highlight=HLUS, source=SRC_C, cities=[mk(WASH, None, a, BLUE, "dot", 8)],
   labels=[lb(offp(WASH, 300, 150), "AN ANSWER CAN LEAVE", W("p27", "answer"), BLUE), lb(offp(WASH, 300, 40), "BEFORE ANY EXPLOSION", W("p27", "before"), YELLOW)])
a, b = b, W("p27", "wait")
RG("c4-senate", a, b, [(offp(WASH, 20, 10), 450), (offp(WASH, -20, 5), 330)], step=1.9, tag="REAL DATA", source=SRC_C, highlight=HLUS, cities=[mk(CAPITOL, "U.S. SENATE, 2017", a, WHITE, "dot", 8)],
   labels=[lb(offp(WASH, 50, 40), "A GENERAL TOLD SENATORS, 2017", W("p27", "general"), WHITE)])
a, b = b, W("p27", "we")
stamp("c4-waitstop", a, b, "\"WAIT. STOP.\"", "can be a valid response", WHITE, "REAL DATA", source=SRC_C)
a, b = b, S("p28")
RG("c4-nosecond", a, b, [(offp(WASH, 100, 0), 1500), (offp(WASH, 150, 20), 2400)], step=1.5, highlight=HLUS, labels=[lb(offp(WASH, 250, 150), "NO SECOND WAVE SHOWN", W("p27", "second"), YELLOW)], cities=[mk(WASH, None, a, BLUE, "dot", 8)])
# flight times
a, b = S("p28"), W("p28", "the", 2)
RG("c4-differ", a, b, [([-60.0, 52.0], 7000), ([-50.0, 50.0], 8800)], step=2.2, highlight=HLUS + HLRU, labels=[lb([-60.0, 63.0], "FLIGHT TIMES DIFFER BY WEAPON", W("p28", "differ"), YELLOW)],
   cities=[mk(WASH, None, a, BLUE, "dot", 8), mk(MOSCOW, None, a, AMBER, "dot", 8)])
a, b = b, W("p28", "the", 3)
add(id="c4-subtimes", type="bars", start=round(a, 3), end=round(b, 3), tag="SIMULATION", title="SUBMARINE MISSILES: FLIGHT TIME", sub="minutes, from the engine",
    bars=[{"label": "BANGOR", "value": ST["okh-bangor"]["flight_min"], "display": f"{ST['okh-bangor']['flight_min']:.1f}", "color": RED}, {"label": "WASHINGTON", "value": ST["bar-dc"]["flight_min"], "display": f"{ST['bar-dc']['flight_min']:.1f}", "color": RED},
          {"label": "KINGS BAY", "value": ST["bar-kingsbay"]["flight_min"], "display": f"{ST['bar-kingsbay']['flight_min']:.1f}", "color": RED}])
a, b = b, W("p28", "so")
add(id="c4-alltimes", type="bars", start=round(a, 3), end=round(b, 3), tag="SIMULATION", title="LAND MISSILES: FLIGHT TIME", sub="minutes, from the engine",
    bars=[{"label": "MINOT", "value": ST["tat-minot"]["flight_min"], "display": f"{ST['tat-minot']['flight_min']:.1f}", "color": RED}, {"label": "F.E. WARREN", "value": ST["tey-warren"]["flight_min"], "display": f"{ST['tey-warren']['flight_min']:.1f}", "color": RED},
          {"label": "OFFUTT", "value": ST["nt-offutt"]["flight_min"], "display": f"{ST['nt-offutt']['flight_min']:.1f}", "color": RED}, {"label": "MALMSTROM", "value": ST["dom-malm"]["flight_min"], "display": f"{ST['dom-malm']['flight_min']:.1f}", "color": RED}])
a, b = b, S("p29")
G2("c4-first", a, b, [(a, 62, 10, 195), (a + 2.8, 58, -30, 205), (b, 52, -60, 215)], highlight=HG, **CKU(a, a, 1.0, CLK_ORDER),
   markers=[mk(BAR, "BARENTS SEA (LOCATION SIMULATED)", 0.1, AMBER, "sub", 7), mk(TAT, "TATISHCHEVO", 0.1, AMBER, "base", 7)],
   arcs=[arc(TAT, MINOT, 0.2, 5.4, RED, 2.5, 0.3), arc(BAR, WASH, 1.0, 3.8, RED, 3, 0.3)], caption="The submarine warheads land first.")
# ---- impacts
def burst(at, t, km=14, fade=4):
    return {"at": at, "t": t, "km": km, "fade": fade}


SEA_PTS = [[-136.0, 53.0], BANGOR]
a, b = S("p29"), W("p29", "ground")
RG("c4-bangor-run", a, b, [([-124.0, 47.0], 1500), (offp(BANGOR, 10, 0), 800), (offp(BANGOR, 0, 0), 400)], step=2.2, highlight=HLUS, **CKU(a, b, 19.8, CLK_ORDER),
   ships=[ship(SEA_PTS, a + 0.3, b, "pla", RED, "BULAVA", 24, t=a + 0.3)], cities=[mk(BANGOR, "BANGOR, PUGET SOUND", W("p29", "bangor"), RED, "target", 8)],
   labels=[lb(offp(BANGOR, -80, 60), "THE FIRST IMPACT", W("p29", "first"), YELLOW)])
a, b = b, S("p30")
CT("c4-bangor", a, b, "bangor", BANGOR, [(offp(BANGOR, 0, -1), 26), (offp(BANGOR, 0, -1), 20), (offp(BANGOR, 0, -1), 16)], step=1.7, flash=a + 0.1, **CKU(a, a, 19.8, CLK_ORDER),
   rings=[rk("fire", a + 0.8, FXB), rk("p5", a + 1.6, FXB)], labels=[lb(offp(BANGOR, -4, 5), "GROUND BURSTS", a + 0.4, RED), lb(offp(BANGOR, 5, 6), "HEAVY LOCAL FALLOUT", W("p29", "heavy"), AMBER)])
a, b = S("p30"), W("p30", "four")
RG("c4-dc-run", a, b, [(offp(WASH, 250, 120), 1000), (offp(WASH, 80, 30), 450), (offp(WASH, 20, 5), 220)], step=2.2, highlight=HLUS, **CKU(a, b, 22.2, CLK_ORDER),
   ships=[ship([[-68.0, 42.0], [-73.0, 40.2], GZ], a + 0.2, b, "pla", RED, "BULAVA", 24, t=a + 0.2)], cities=[mk(WASH, "WASHINGTON", W("p30", "washington"), BLUE, "dot", 8), mk(GZ, "PENTAGON", a + 1.2, RED, "target", 8)])
a, b = b, S("p31")
CN("c4-dc-air", a, b, [(offp(GZ, 0, -1.2), 30), (offp(GZ, 0, -1.2), 38), (offp(GZ, 0, -1.2), 46)], step=2.4, flash=a + 0.1, **CKU(a, a, 22.2, CLK_ORDER), rings=[rk("fire", a + 0.8), rk("p5", a + 1.8)],
   labels=[lb(offp(GZ, -6, 4), "FOUR WARHEADS", W("p30", "four") + 0.2, RED), lb(offp(GZ, 9, -6), "150 KT EACH", W("p30", "hundred"), WHITE), lb(offp(GZ, 0, 10), "IN THE AIR", W("p30", "air"), YELLOW)])
a, b = S("p31"), W("p31", "then")
RG("c4-kings", a, b, [(offp(KINGS, 250, 100), 1000), (offp(KINGS, 0, 0), 400), (KINGS, 280)], step=1.7, highlight=HLUS, **CKU(a, W("p31", "kings") + 0.2, 24.8, CLK_ORDER),
   ships=[ship([[-68.0, 36.0], KINGS], a + 0.1, W("p31", "kings") + 0.2, "pla", RED, None, 24, t=a + 0.1)], burst=burst(KINGS, W("p31", "kings") + 0.2, 12, 4), cities=[mk(KINGS, "KINGS BAY, GEORGIA", a, RED, "target", 8)])
a, b = b, W("p31", "minot")
RG("c4-icbms", a, b, [([-100.0, 44.0], 5600), ([-98.0, 44.0], 4200)], step=2.2, highlight=HLUS, **CKU(a, a, 25.3, CLK_ORDER),
   ships=[ship([[-60.0, 66.0], MINOT], a, b, "pla", RED, "ICBMS", 22, t=a), ship([[-70.0, 66.0], WARREN], a, b, "pla", RED, None, 22, t=a), ship([[-80.0, 68.0], OFFUTT], a, b, "pla", RED, None, 22, t=a), ship([[-90.0, 68.0], MALM], a, b, "pla", RED, None, 22, t=a)],
   cities=[mk(p, None, a, RED, "target", 8) for p in (MINOT, WARREN, OFFUTT, MALM)])
for nm, p, w0, w1, mn, lab in [("minot", MINOT, "minot", "warren", 26.0, "MINOT"), ("warren", WARREN, "warren", "offutt", 26.5, "F.E. WARREN"), ("offutt", OFFUTT, "offutt", "malmstrom", 26.8, "OFFUTT"), ("malm", MALM, "malmstrom", "whole", 27.4, "MALMSTROM")]:
    a, b = b, W("p31", w1)
    RG(f"c4-{nm}", a, b, [(offp(p, 60, 20), 420), (p, 300)], step=1.5, highlight=HLUS, **CKU(a, a + 0.12, mn, CLK_ORDER), burst=burst(p, a + 0.12, 14, 3),
       cities=[mk(p, None, a, RED, "target", 8)], labels=[lb(offp(p, 55, 38), lab + " AFB", a + 0.3, WHITE)])
a, b = b, S("p32")
RG("c4-eight", a, b, [([-100.0, 42.0], 4300), ([-98.0, 42.0], 5600)], step=1.8, highlight=HLUS, **FIX("T+27:24", "LAST IMPACT"),
   cities=[mk(p, None, a, RED, "target", 8) for p in (BANGOR, KINGS, WASH, MINOT, WARREN, OFFUTT, MALM)], labels=[lb([-98.0, 49.0], "ALL LAND INSIDE EIGHT MINUTES", W("p31", "whole"), YELLOW)])
a, b = S("p32"), W("p32", "what")
RG("c4-back", a, b, [(offp(WASH, 120, 60), 800), (offp(WASH, 20, 10), 360)], step=2.0, highlight=HLUS, **FIX("T+22:12", "BACK TO THE BURST"), cities=[mk(WASH, "WASHINGTON", a, BLUE, "dot", 8), mk(GZ, None, a, RED, "target", 8)],
   caption="Back to minute twenty-two point two.")
a, b = b, S("p33")
CN("c4-one", a, b, [(offp(GZ, 0, -1), 60), (offp(GZ, 0, -1), 38)], step=2.4, **FIX("T+22:12", "BACK TO THE BURST"), labels=[lb(GZ, "ONE OF FOUR WARHEADS", W("p32", "one"), RED), lb(CAPITOL, "U.S. CAPITOL", a + 0.4, WHITE)])

# ================================================================== Chapter 05 [SIMULATION]: ring by ring
a = chapter("c5-card", S("p33"), 3.7, "CHAPTER 05", "One warhead, ring by ring", "SIMULATION")
R5 = FIX("T+22:12", "SINCE THE ORDER")
b = W("p33", "burst")
CN("c5-yield", a, b, [(offp(GZ, 0, -1), 50), (offp(GZ, 0, -1), 36)], step=2.4, **R5,
   labels=[lb(offp(GZ, -8, 6), "BULAVA: 150 KT", a + 0.2, RED), lb(offp(GZ, 8, -6), "A SIMULATED FIGURE", W("p33", "simulated"), YELLOW), lb(offp(GZ, 0, 10), "NO YIELD PUBLISHED", W("p33", "published"), WHITE)])
a, b = b, S("p34")
CN("c5-air", a, b, [(offp(GZ, 0, -0.5), 24), (offp(GZ, 0, -0.5), 14)], step=2.0, flash=a + 0.15, **R5, rings=[rk("fire", a + 1.0)],
   labels=[lb(offp(GZ, 0, 4), "AIR BURST ABOVE THE PENTAGON", a + 0.4, WHITE), lb(offp(GZ, 4, -3), "HEIGHT: OUR ASSUMPTION", W("p33", "height"), YELLOW)])
a, b = S("p34"), W("p34", "these")
CN("c5-four", a, b, [(GZ, 52), (GZ, 40)], step=2.2, **R5, labels=[lb(GZ, "FOUR WARHEADS AIMED HERE", W("p34", "four"), RED), lb(CAPITOL, "U.S. CAPITOL", a + 0.4, WHITE)])
a, b = b, S("p35")
CN("c5-one", a, b, [(GZ, 6), (GZ, 8)], step=1.5, **R5, rings=[rk("fire", a + 0.4)], labels=[lb(offp(GZ, 0.5, 0.4), "THESE RINGS ARE FOR ONE", a + 0.2, YELLOW)])
a, b = S("p35"), S("p36")
CN("c5-fire", a, b, [(GZ, 5), (GZ, 3.5), (GZ, 4.5)], step=2.0, **R5, rings=[rk("fire", a - 1)], labels=[lb(offp(GZ, 0.6, 0.45), "FIREBALL: ABOUT 450 M", a + 0.3, WHITE)])
a, b = S("p36"), W("p36", "little")
CN("c5-20", a, b, [(GZ, 5), (GZ, 7), (GZ, 9)], step=2.6, **R5, rings=RS("fire", a)[:1] + [rk("p20", W("p36", "seven"))], labels=[lb(offp(GZ, 0.9, -0.6), "ABOUT 730 M", W("p36", "seven"), ORANGE)])
a, b = b, S("p37")
CN("c5-little", a, b, [(GZ, 9), (GZ, 6)], step=2.0, **R5, rings=RS("p20", a), labels=[lb(offp(GZ, 1.0, -0.7), "LITTLE CONSTRUCTION SURVIVES", W("p36", "little"), YELLOW)])
a, b = S("p37"), W("p37", "over")
CN("c5-5psi", a, b, [(GZ, 12), (GZ, 18), (GZ, 24)], step=2.4, **R5, rings=RS("p20", a) + [rk("p5", W("p37", "three"))], labels=[fl(GZ, 0.2, 0.3, 20, "5 PSI: ABOUT 3.6 KM", W("p37", "three"), RED)])
a, b = b, S("p38")
CN("c5-40", a, b, [(GZ, 24), (GZ, 18)], step=2.2, **R5, rings=RS("p5", a), labels=[fl(GZ, 0.0, 0.34, 21, "OVER 40 SQUARE KM", W("p37", "forty"), YELLOW), fl(GZ, -0.2, -0.3, 21, "MOST BUILDINGS HEAVILY DAMAGED", W("p37", "most"), WHITE)])
a, b = S("p38"), S("p39")
CN("c5-burns", a, b, [(GZ, 22), (GZ, 30), (GZ, 36)], step=3.0, **R5, rings=RS("p5", a) + [rk("b", W("p38", "four"))], labels=[fl(GZ, -0.15, 0.3, 30, "THIRD-DEGREE BURNS: 4.9 KM", W("p38", "burns"), AMBER)])
a, b = S("p39"), W("p39", "shatters")
CN("c5-1psi", a, b, [(GZ, 36), (GZ, 46), (GZ, 54)], step=2.0, **R5, rings=RS("b", a) + [rk("p1", W("p39", "nine"))], labels=[fl(GZ, 0.1, -0.3, 46, "1 PSI: ABOUT 9.7 KM", W("p39", "pound"), TEAL)])
a, b = b, S("p40")
CN("c5-windows", a, b, [(GZ, 54), (GZ, 46)], step=2.4, **R5, rings=RS("p1", a), labels=[fl(GZ, 0.0, 0.34, 50, "SHATTERS WINDOWS", W("p39", "shatters"), TEAL)])
a, b = S("p40"), W("p40", "that")
CN("c5-fallout", a, b, [(GZ, 50), (GZ, 40), (GZ, 30)], step=2.4, **R5, rings=RS("p1", a), labels=[fl(GZ, 0.0, 0.34, 45, "HIGH BURST: LITTLE FALLOUT", W("p40", "little"), YELLOW)])
a, b = b, W("p40", "we")
num("c5-1of124", a, b, "1 OF 124", "warheads in the salvo", "this is one of the seven groups", RED, "SIMULATION")
a, b = b, W("p40", "and", 2)
RG("c5-notoll", a, b, [(offp(WASH, 100, 40), 700), (offp(WASH, 20, 10), 360)], step=2.4, highlight=HLUS, **R5, cities=[mk(GZ, None, a, RED, "target", 8)],
   labels=[lb(offp(WASH, 100, 80), "NO DEATH TOLL GIVEN", W("p40", "death"), YELLOW), lb(offp(WASH, 100, -50), "NO PUBLISHED STUDY COVERS IT", W("p40", "published"), WHITE)])
a, b = b, S("p41")
RG("c5-nocount", a, b, [(offp(WASH, 20, 10), 360), (offp(WASH, 80, 30), 600)], step=1.5, highlight=HLUS, **R5, cities=[mk(GZ, None, a, RED, "target", 8)], labels=[lb(offp(WASH, 80, 60), "WE DO NOT COMPUTE ONE", W("p40", "compute"), YELLOW)])

# ================================================================== Chapter 06 [SIMULATION]: the day after
a = chapter("c6-card", S("p41"), 3.7, "CHAPTER 06", "The day after", "SIMULATION")
DA = FIX("T+27:24", "AFTER THE SALVO")
b = W("p41", "with")
add(id="c6-gap", type="timeline", start=round(a, 3), end=round(b, 3), tag="SIMULATION", title="THE GAP: ABOUT 28 MINUTES", sub="from the false alert to Washington", total=28.2, unit="MIN",
    segments=[{"from": 0, "to": 6, "label": "DECIDING", "color": YELLOW}, {"from": 6, "to": 28.2, "label": "FLIGHT", "color": RED}], cursorTo=28.2)
a, b = b, S("p42")
G2("c6-middle", a, b, [(a, 55, 40, 195), (a + 1.2, 50, -10, 210), (b, 45, -50, 225)], highlight=HG, **DA, arcs=[arc(TAT, WASH, 0.1, 2.3, RED, 2.5, 0.3), arc(BAR, WASH, 0.2, 2.3, RED, 2.5, 0.3)], caption="One decision in the middle.")
GROUND = [BANGOR, KINGS, MINOT, WARREN, OFFUTT, MALM]
a, b = S("p42"), W("p42", "if")
RG("c6-plumes", a, b, [([-98.0, 40.0], 4600), ([-98.0, 40.0], 5800)], step=2.0, highlight=HLUS, **DA, cities=[mk(p, None, a + 0.3 + 0.3 * i, RED, "target", 8) for i, p in enumerate(GROUND)],
   labels=[lb([-98.0, 49.0], "GROUND BURSTS LEAVE PLUMES", a + 0.3, YELLOW)])
a, b = b, W("p42", "fallout")
RG("c6-wind", a, b, [([-98.0, 40.0], 5800), ([-105.0, 42.0], 4400)], step=2.6, highlight=HLUS, **DA, cities=[mk(p, None, a, RED, "target", 8) for p in GROUND],
   lines=[ln(offp([-125.0, 33.0], 0, -60 * i), offp([-112.0, 33.0], 0, -60 * i), a + 0.3 + 0.2 * i, a + 1.8, YELLOW, None, True, 3) for i in range(3)], labels=[lb([-118.0, 28.0], "ASSUMED WIND: FROM THE WEST", W("p42", "wind"), YELLOW)])
PLB = {"at": BANGOR, "bearing": 90, "lengthKm": 420, "widthKm": 70, "color": YELLOW, "label": "ASSUMED DRIFT"}
a, b = b, W("p42", "and")
RG("c6-bangor", a, b, [(offp(BANGOR, 220, 0), 900), (offp(BANGOR, 300, -20), 1300)], step=2.2, highlight=HLUS, **DA, cities=[mk(BANGOR, "BANGOR", a, RED, "target", 8)],
   plume=dict(PLB, t0=a + 0.5, t1=b - 0.2), labels=[lb(offp(BANGOR, 380, 150), "INLAND OVER WASHINGTON STATE", W("p42", "inland"), YELLOW)])
a, b = b, W("p42", "midwest")
SITES = [MINOT, MALM, WARREN, OFFUTT]
RG("c6-plains", a, b, [(offp(PLAINS, 150, 0), 2000), (offp(PLAINS, 450, -100), 3000), (offp(PLAINS, 650, -150), 3600)], step=2.6, highlight=HLUS, **DA,
   cities=[mk(MINOT, "MINOT", W("p42", "minot"), RED, "target", 8), mk(MALM, "MALMSTROM", W("p42", "malmstrom"), RED, "target", 8), mk(WARREN, "F.E. WARREN", W("p42", "warren"), RED, "target", 8), mk(OFFUTT, "OFFUTT", W("p42", "offutt"), RED, "target", 8)],
   lines=[ln(p, offp(p, 900, 0), a + 0.4 + 0.5 * i, a + 2.4 + 0.5 * i, YELLOW, None, True, 3) for i, p in enumerate(SITES)], labels=[lb(offp(PLAINS, 650, 330), "EAST ACROSS THE PLAINS", W("p42", "plains"), YELLOW)])
a, b = b, W("p42", "engine")
RG("c6-kings", a, b, [(offp(KINGS, 150, 40), 1200), (offp(KINGS, 330, 20), 1700)], step=2.6, highlight=HLUS, **DA, cities=[mk(KINGS, "KINGS BAY", a, RED, "target", 8)],
   plume=dict(PLB, at=KINGS, lengthKm=500, t0=a + 0.6, t1=b - 0.2), labels=[lb(offp(KINGS, 420, 160), "OUT OVER THE ATLANTIC", W("p42", "atlantic"), YELLOW)])
a, b = b, S("p43")
RG("c6-dironly", a, b, [([-98.0, 40.0], 5000), ([-98.0, 40.0], 6400)], step=2.6, highlight=HLUS, **DA, cities=[mk(p, None, a, RED, "target", 8) for p in GROUND],
   labels=[lb([-98.0, 50.0], "DIRECTION ONLY", W("p42", "direction"), YELLOW), lb([-98.0, 30.0], "NO DISTANCES SHOWN", W("p42", "distances"), WHITE)])
a, b = S("p43"), W("p43", "hold")
RG("c6-wings", a, b, [(PL3, 2300), (PL3, 1900), (offp(PL3, 100, 0), 2200)], step=2.6, highlight=HLUS, tag="REAL DATA", source=SRC_M,
   cities=[mk(MALM, "MALMSTROM", W("p43", "malmstrom"), BLUE, "base", 8), mk(MINOT, "MINOT", W("p43", "minot"), BLUE, "base", 8), mk(WARREN, "F.E. WARREN", W("p43", "warren"), BLUE, "base", 8)],
   labels=[lb(offp(PL3, 0, 580), "THREE MISSILE WINGS", a + 0.3, WHITE)])
a, b = b, W("p43", "in")
num("c6-400", a, b, "ABOUT 400", "Minuteman III missiles", "by one count", BLUE, "REAL DATA", countTo=400, prefix="ABOUT ", source=SRC_M)
a, b = b, W("p43", "and", 2)
RG("c6-struck", a, b, [(PL3, 2300), (PL3, 1900)], step=1.9, highlight=HLUS, **DA, cities=[mk(p, None, a, RED, "target", 8) for p in (MALM, MINOT, WARREN)],
   labels=[lb(offp(PL3, 0, 520), "ALL THREE FIELDS STRUCK", W("p43", "all"), RED)])
a, b = b, S("p44")
RG("c6-dark", a, b, [(PL3, 1900), (PL3, 2500)], step=2.0, highlight=HLUS, **DA, cities=[mk(p, None, a, RED, "target", 8) for p in (MALM, MINOT, WARREN)],
   zones=[zn(circ(p, 110), a + 0.3 + 0.4 * i, RED, None, 0.28, False, 2.2, True) for i, p in enumerate((MALM, MINOT, WARREN))], labels=[lb(offp(PL3, 0, 520), "MARKED DARK", W("p43", "dark"), YELLOW)])
a, b = S("p44"), W("p44", "places")
RG("c6-targets", a, b, [([-86.0, 40.0], 2900), ([-86.0, 40.0], 2300)], step=2.6, highlight=HLUS, cities=[mk(WASH, "WASHINGTON", W("p44", "washington"), RED, "target", 8), mk(OFFUTT, "OFFUTT: STRATCOM", W("p44", "offutt"), RED, "target", 8)])
a, b = b, S("p45")
RG("c6-decisions", a, b, [(offp(WASH, 40, 10), 700), (offp(WASH, 10, 0), 400)], step=1.7, highlight=HLUS, **DA, cities=[mk(GZ, None, a, RED, "target", 8), mk(WHITEH, "WHITE HOUSE", a, BLUE, "dot", 8)],
   labels=[lb(offp(WASH, 100, 80), "DECISION SITES ARE ON THE LIST", W("p44", "decisions"), YELLOW)])
a, b = S("p45"), W("p45", "as")
RG("c6-phones", a, b, [(offp(WASH, 400, 0), 2600), (offp(WASH, 400, 0), 1800)], step=1.6, highlight=HLUS, **DA,
   cities=[mk(WASH, None, a, RED, "ring", 9), mk([-87.63, 41.88], None, a + 0.5, RED, "ring", 9), mk([-74.0, 40.71], None, a + 0.9, RED, "ring", 9)], labels=[lb(offp(WASH, 500, 350), "ALERT PHONES: NEXT TO PANIC", W("p45", "carry"), YELLOW)])
a, b = b, W("p45", "thirty-eight")
RG("c6-hawaii", a, b, [(HAW, 1100), (HAW, 700)], step=1.7, tag="REAL DATA", source=SRC_H, cities=[mk(HON, "HAWAII, 2018", a, WHITE, "ring", 9)], labels=[lb(offp(HAW, 40, 100), "ABOUT A MILLION SCREENS", W("p45", "million"), WHITE)])
a, b = b, W("p45", "early")
num("c6-38", a, b, "38 MINUTES", "and no procedure to cancel it", None, RED, "REAL DATA", countTo=38, suffix=" MINUTES", source=SRC_H)
a, b = b, S("p46")
RG("c6-two", a, b, [(offp(KYIV, 600, 0), 2800), (offp(MOSCOW, -300, 0), 3600), (offp(MOSCOW, 100, 0), 3000)], step=2.9, tag="REAL DATA", source=SRC_X, highlight=HLUA + HLRU, **FIX("1-2 NOV 2026", "FAKE ALERTS"),
   cities=[mk(KYIV, "UKRAINE: 1 NOVEMBER", W("p45", "fake"), TEAL, "ring", 9), mk(MOSCOW, "RUSSIA: 2 NOVEMBER", W("p45", "two", 2), AMBER, "ring", 9)], labels=[lb(offp(KYIV, 700, 380), "TWO COUNTRIES, TWO DAYS", W("p45", "countries"), YELLOW)])
a, b = S("p46"), W("p46", "last")
RG("c6-stop", a, b, [([-98.0, 40.0], 5500), ([-98.0, 40.0], 4400)], step=2.4, highlight=HLUS, **FIX("T+27:24", "LAST IMPACT MODELLED"),
   cities=[mk(p, None, a + 0.3 * i, RED, "target", 8) for i, p in enumerate(GROUND + [WASH])], labels=[lb([-98.0, 49.0], "ONE SALVO, THEN STOP", W("p46", "salvo"), YELLOW)])
a, b = b, W("p46", "under")
RG("c6-last", a, b, [(offp(MALM, 50, 0), 1300), (MALM, 800)], step=1.2, highlight=HLUS, **FIX("T+27:24", "LAST IMPACT MODELLED"), cities=[mk(MALM, "MALMSTROM: MINUTE 27.4", a, RED, "target", 8)])
a, b = b, W("p46", "and", 2)
RG("c6-low", a, b, [([-98.0, 42.0], 4000), ([-90.0, 42.0], 5200)], step=2.2, highlight=HLUS, **DA, cities=[mk(p, None, a, RED, "target", 8) for p in GROUND],
   labels=[lb([-98.0, 51.0], "LAUNCH ON WARNING", W("p46", "launch"), BLUE), lb([-98.0, 31.0], "THE ANSWER IS ON ITS WAY", W("p46", "answer"), BLUE)])
a, b = b, S("p47")
RG("c6-notshown", a, b, [([-90.0, 42.0], 5200), ([-95.0, 42.0], 4300)], step=1.4, highlight=HLUS, **DA, cities=[mk(p, None, a, RED, "target", 8) for p in GROUND],
   labels=[lb([-98.0, 51.0], "WE DO NOT SHOW IT", W("p46", "show"), YELLOW)])
a, b = S("p47"), W("p47", "in")
G2("c6-stopped", a, b, [(a, 48, -20, 195), (a + 2.4, 50, 10, 210), (b, 52, 35, 220)], tag="REAL HISTORY", highlight=HG,
   markers=[mk(HON, "2018: CORRECTED", 0.2, TEAL, "ring", 7), mk(MOSCOW, "1983: STOPPED", 0.9, TEAL, "ring", 7), mk(ANDOYA, "1995: STOPPED", 1.6, TEAL, "ring", 7), mk(WASH, "1980: STOPPED", 2.3, TEAL, "ring", 7)],
   caption="Every real false alarm has been stopped.")
a, b = b, S("p48")
RG("c6-nothing", a, b, [([-98.0, 41.0], 4200), ([-98.0, 41.0], 5400), ([-98.0, 41.0], 6800)], step=3.7, highlight=HLUS, **DA,
   cities=[mk(p, None, a + 0.3 * i, RED, "target", 9) for i, p in enumerate(GROUND + [WASH])], labels=[lb([-98.0, 34.0], "HERE, NOTHING STOPS IT", W("p47", "nothing"), RED)])


# ------------------------------------------------------------------ context cities (no near-empty maps)
CTX = [("SAINT PETERSBURG", [30.3, 59.93]), ("NIZHNY NOVGOROD", [44.0, 56.33]), ("KAZAN", [49.1, 55.8]), ("SAMARA", [50.1, 53.2]), ("SARATOV", [46.0, 51.5]), ("VORONEZH", [39.2, 51.67]),
       ("YEKATERINBURG", [60.6, 56.84]), ("MURMANSK", [33.08, 68.97]), ("ARKHANGELSK", [40.54, 64.54]), ("VOLGOGRAD", [44.5, 48.7]), ("MINSK", [27.57, 53.9]), ("TULA", [37.62, 54.19]),
       ("RYAZAN", [39.7, 54.63]), ("KALUGA", [36.26, 54.51]), ("VLADIMIR", [40.4, 56.13]), ("TVER", [35.9, 56.86]), ("MOSCOW", MOSCOW), ("TROMSO", [18.96, 69.65]), ("BODO", [14.4, 67.28]), ("LONGYEARBYEN", [15.63, 78.22]),
       ("KHARKIV", [36.23, 49.99]), ("ODESA", [30.72, 46.48]), ("LVIV", [24.03, 49.84]), ("DNIPRO", [35.05, 48.46]),
       ("DENVER", [-104.99, 39.74]), ("OMAHA", [-95.93, 41.26]), ("MINNEAPOLIS", [-93.27, 44.98]), ("BISMARCK", [-100.78, 46.81]), ("BILLINGS", [-108.5, 45.78]), ("SALT LAKE CITY", [-111.89, 40.76]),
       ("KANSAS CITY", [-94.58, 39.1]), ("CHICAGO", [-87.63, 41.88]), ("SEATTLE", [-122.33, 47.61]), ("PORTLAND", [-122.68, 45.52]), ("CHEYENNE", [-104.82, 41.14]), ("GREAT FALLS", [-111.3, 47.5]),
       ("BOISE", [-116.2, 43.6]), ("ATLANTA", [-84.39, 33.75]), ("JACKSONVILLE", [-81.66, 30.33]), ("CHARLESTON", [-79.93, 32.78]), ("PHILADELPHIA", [-75.16, 39.95]), ("NEW YORK", [-74.0, 40.71]),
       ("RICHMOND", [-77.43, 37.54]), ("NORFOLK", [-76.29, 36.85]), ("DALLAS", [-96.8, 32.78]), ("HOUSTON", [-95.37, 29.76]), ("DETROIT", [-83.05, 42.33]), ("ST. LOUIS", [-90.2, 38.63]),
       ("SPOKANE", [-117.43, 47.66]), ("FARGO", [-96.79, 46.88]), ("SIOUX FALLS", [-96.73, 43.55]), ("MIAMI", [-80.19, 25.76]), ("ORLANDO", [-81.38, 28.54]), ("NASHVILLE", [-86.78, 36.16])]
MUTED = "#8FA0B5"


def kmxy(c, p):
    return ((p[0] - c[0]) * 111.32 * math.cos(math.radians(p[1])), (p[1] - c[1]) * KMY)


def add_context(minimum=6):
    for sh in shots:
        if sh["type"] != "region" or sh.get("tag") == "REAL DATA" and False:
            continue
        keys = sh.get("camera") or [{"center": sh["view"]["center"], "widthKm": sh["view"]["widthKm"]}]
        have = {tuple(c["at"]) for c in sh.get("cities", [])} | {tuple(l["at"]) for l in sh.get("labels", [])}
        n = len(sh.get("cities", [])) + len(sh.get("labels", []))
        if n >= minimum:
            continue
        add = []
        for name, p in CTX:
            ok = True
            for k in keys:
                x, y = kmxy(k["center"], p)
                w = k["widthKm"]
                if abs(x) > 0.36 * w or abs(y) > 0.36 * 0.56 * w:
                    ok = False
                    break
            if not ok or any(abs(kmxy(p, q)[0]) < 0.12 * keys[0]["widthKm"] and abs(kmxy(p, q)[1]) < 0.08 * keys[0]["widthKm"] for q in [list(h) for h in have]):
                continue
            add.append((name, p))
        for name, p in add[: max(0, minimum - n)]:
            sh.setdefault("cities", []).append({"at": p, "kind": "dot", "color": MUTED, "size": 6, "label": name})


add_context()

def clamp_labels(lim=0.78):
    """statement labels: pull the anchor inside the frame at every camera key (positional city markers are left alone)"""
    for sh in shots:
        if sh["type"] not in ("region", "city"):
            continue
        keys = sh.get("camera") or [dict(sh["view"])]
        for l in sh.get("labels", []):
            p = list(l["at"])
            for _ in range(4):
                for k in keys:
                    x, y = kmxy(k["center"], p)
                    w = k["widthKm"]
                    mx, my = lim * w / 2, lim * 0.5625 * w / 2
                    nx, ny = max(-mx, min(mx, x)), max(-my, min(my, y))
                    if (nx, ny) != (x, y):
                        p = offp(k["center"], nx, ny)
            l["at"] = p


clamp_labels()

# ------------------------------------------------------------------ vertical-cut overrides (Shorts only; the long video is unchanged)
# s1 opens on the Andoya map (not the stamp), s2 opens on Moscow with the countdown (not two stamps), s3 opens on the Bangor
# target with the flash inside 2 s; the source credit is hidden in Shorts (it sat under the subtitle plate).
SHORT_OVR = {
    "c2-1995": {"type": "region", "text": None, "line": None, "color": None, "source": None, "highlight": [],
                "view": {"center": offp(ANDOYA, 100, 150), "widthKm": 2100.0},
                "camera": [{"t": 0, "center": offp(ANDOYA, 100, 150), "widthKm": 2100.0}, {"t": 3.9, "center": offp(ANDOYA, 100, 150), "widthKm": 1700.0}],
                "cities": [mk(ANDOYA, "ANDOYA, NORWAY", None, WHITE, "dot", 8)],
                "ships": [ship([ANDOYA, offp(ANDOYA, 60, 500)], 0.3, 3.9, "ally", WHITE, "SCIENCE ROCKET", 22, t=0.3)],
                "labels": [lb(offp(ANDOYA, 330, 330), "25 JANUARY 1995", 0.0, WHITE)]},
    "c3-offclock": {"type": "region", "title": None, "sub": None, "total": None, "unit": None, "segments": None, "cursorTo": None, "highlight": HLRU + HLUS,
                    "view": {"center": [-15.0, 55.0], "widthKm": 9000.0},
                    "camera": [{"t": 0, "center": [-15.0, 55.0], "widthKm": 9000.0}, {"t": 5.06, "center": [-25.0, 52.0], "widthKm": 8000.0}],
                    "clock": "T-06:00", "clockLabel": "TO DECIDE", "clockRate": 0,
                    "cities": [mk(WASH, "WASHINGTON", None, BLUE, "dot", 8), mk(TAT, "RUSSIA", None, AMBER, "base", 8)],
                    "lines": [ln(TAT, WASH, 0.0, 3.5, RED, None, False, 4)],
                    "labels": [lb([-30.0, 60.0], "ABOUT 30 MINUTES OF FLIGHT", 0.5, RED)]},
    "c3-m5": {"type": "region", "text": None, "line": None, "color": None, "highlight": HLRU,
              "view": {"center": MOSCOW, "widthKm": 1100.0},
              "camera": [{"t": 0, "center": MOSCOW, "widthKm": 1100.0}, {"t": 3.5, "center": offp(MOSCOW, 40, 20), "widthKm": 1300.0}],
              "clock": "T-05:00", "clockLabel": "TO DECIDE", "clockRate": 0,
              "cities": [mk(MOSCOW, "THE LEADER", None, AMBER, "dot", 9)],
              "labels": [lb(offp(MOSCOW, 120, 130), "MINUS FIVE: NO SECOND SOURCE", 0.0, RED)]},
    "c3-m4": {"type": "region", "text": None, "line": None, "color": None, "highlight": HLRU,
              "view": {"center": offp(MOSCOW, 40, 20), "widthKm": 1300.0},
              "camera": [{"t": 0, "center": offp(MOSCOW, 40, 20), "widthKm": 1300.0}, {"t": 2.3, "center": offp(MOSCOW, 80, 40), "widthKm": 1050.0}],
              "clock": "T-04:00", "clockLabel": "TO DECIDE", "clockRate": 0,
              "cities": [mk(MOSCOW, "THE LEADER", None, AMBER, "dot", 9)],
              "labels": [lb(offp(MOSCOW, 120, 130), "MINUS FOUR: NO ONE ASKS", 0.0, RED)]},
    "c4-bangor-run": {"ships": [ship([[-128.0, 49.5], BANGOR], 0.0, 2.0, "pla", RED, "BULAVA", 24, t=0.0)],
                      "view": {"center": offp(BANGOR, -200, 0), "widthKm": 900.0},
                      "camera": [{"t": 0, "center": offp(BANGOR, -150, 0), "widthKm": 900.0}, {"t": 3.0, "center": offp(BANGOR, 0, 0), "widthKm": 500.0}, {"t": 6.04, "center": offp(BANGOR, 0, 0), "widthKm": 400.0}],
                      "cities": [mk(BANGOR, "BANGOR, PUGET SOUND", None, RED, "target", 8)],
                      "burst": {"at": BANGOR, "t": 2.0, "km": 14, "fade": 4},
                      "labels": [lb(offp(BANGOR, -80, 60), "THE FIRST IMPACT", 2.3, YELLOW)]},
}
for sh in shots:
    ov = dict(SHORT_OVR.get(sh["id"], {}))
    if sh.get("source"):
        ov.setdefault("source", None)
    if ov:
        sh["short"] = ov

# ------------------------------------------------------------------ End slate
add(id="end", type="endslate", start=round(S("p48"), 3), end=END, tag="", title="Next scenario", line="What if Russia seals the Baltic Sea: the Gulf of Finland and the Danish straits.")

# ------------------------------------------------------------------ audio plan and output
b0 = max(0.0, round(min(FLT - 0.3, W("p02", "simulation") - 0.3), 2))
flash_ts = [s["start"] + s["flashT"] + 0.1 for s in shots if s.get("flashT") is not None] + [s["burst"]["t"] + s["start"] + 0.1 for s in shots if "burst" in s and s["burst"]["t"] >= 0]
booms = sorted(round(t, 2) for t in flash_ts)
episode = {"slug": EP.name, "fps": 60, "width": 1920, "height": 1080, "durationSeconds": END,
           "banner": {"start": b0, "end": round(b0 + 3.0, 2)},
           "musicPlan": [
               {"src": "bed_tense.mp3", "from": 0, "to": S("p05") + 1, "loop": [3, 92], "gain_db": -14},
               {"src": "bed.mp3", "from": S("p05") - 1, "to": S("p15") + 1, "loop": [2, 174], "gain_db": -17},
               {"src": "bed_tense.mp3", "from": S("p15") - 1, "to": END, "loop": [3, 92], "gain_db": -14},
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
    flag += "  <-- LONG" if dur > 10 else ""
    print(f"{s['id']:14} {s['type']:9} {s['start']:7.1f} {s['end']:7.1f} {dur:5.1f}{flag}")
    prev = s["end"]
print(len(shots), "shots,", episode["durationSeconds"], "s")
