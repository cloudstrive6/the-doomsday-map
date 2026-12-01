"""Director pass for episode 024: builds episode.json from narration/timing.json, words.json and scenario.computed.json.
Run from the studio root:  python -m studio shotlist 024-first-fifteen-minutes-nuclear-warning
Payoff first: the 100 kt air burst over downtown Seattle at about 2.8 s (flash on "nuclear", under the banner), then the
run-up (one submarine missile, 13.3 minutes), the Hawaii false alert of 2018, the near misses, the minute-by-minute
simulation, the rings, and the day after. Actors: United States and Seattle blue, Soviet or Russian amber, the missile red,
red only for strikes and SIMULATION. All times are absolute seconds.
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
FX = ST["slbm-seattle"]["effects"]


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
    d["angle"] = {"fire": 60, "p20": 110, "p5": 160, "b": 205, "p1": 250}[key]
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




# ------------------------------------------------------------------ places (lon, lat); the nuclear numbers come from the engine only
SEA = [ST["slbm-seattle"]["target_lon"], ST["slbm-seattle"]["target_lat"]]
LAUNCH = [ST["slbm-seattle"]["launch_lon"], ST["slbm-seattle"]["launch_lat"]]
FLIGHT_S = round(ST["slbm-seattle"]["flight_min"] * 60)          # 798 story seconds
PC = [-147.0, 48.0]                                                # Pacific view centre
HI, OAHU = [-157.5, 20.7], [-157.86, 21.31]
WASH, COLO = [-77.04, 38.9], [-104.84, 38.74]
LON, MOSC, SERP = [-0.13, 51.5], [37.62, 55.75], [37.4, 54.9]
ANDOYA, OLEN = [16.0, 69.3], [33.9, 68.1]
HOKK = [142.8, 43.2]
US_HL = [hl("840", BLUE, 0.10)]
SRC_HI = "FCC report, 2018; Hawaii EMA review, 2018"


def pos(s):
    return lerp(LAUNCH, SEA, s / FLIGHT_S)


def flyS(a, b, s0, s1, label=None, size=26, color=RED):
    """the missile between story seconds s0 and s1 of its flight, drawn across video seconds a..b"""
    return ship([pos(s0), pos(s1)], a, b, "pla", color, label, size, t=a + 0.02)


def TCK(a, b, s0, s1, label="SINCE LAUNCH"):
    s0, s1 = int(s0), int(s1)
    return {"clock": f"T+{s0 // 60:02d}:{s0 % 60:02d}", "clockLabel": label, "clockRate": round((s1 - s0) / (b - a), 2)}


def TCD(a, b, s0, s1, label="UNTIL THE BURST"):
    """a countdown clock from FLIGHT_S - s0 to FLIGHT_S - s1 story seconds remaining"""
    r0 = FLIGHT_S - int(s0)
    return {"clock": f"T-{r0 // 60:02d}:{r0 % 60:02d}", "clockLabel": label, "clockRate": round((s1 - s0) / (b - a), 2)}


def STAT(clock, label, rate=0):
    return {"clock": clock, "clockLabel": label, "clockRate": rate}


def Rg(sid, a, b, pts, step=4.6, tag="SIMULATION", **kw):
    RG(sid, a, b, pts, step, tag=tag, **kw)


def RDt(sid, a, b, pts, step=4.6, **kw):
    kw.setdefault("tag", "REAL DATA")
    RG(sid, a, b, pts, step, **kw)


def RHt(sid, a, b, pts, step=4.6, **kw):
    kw.setdefault("tag", "REAL HISTORY")
    RG(sid, a, b, pts, step, **kw)


def SEAL(sid, a, b, w0, w1, rings=(), flash=None, step=4.6, **kw):
    CT(sid, a, b, "seattle", SEA, [(SEA, w0), (SEA, w1)], rings=rings, flash=flash, step=step, **kw)


def ring_all(t):
    return [rk(k, t) for k in ('fire', 'p20', 'p5', 'b', 'p1')]


def lbl(c, w, fx, fy, text, t, color=WHITE):
    return fl(c, fx, fy, w, text, t, color)


# ================================================================== Cold open [SIMULATION]
FL = round(W("p01", "nuclear") + 0.05, 2)
a, b = 0.0, FL
Rg("open-run", a, b, [(PC, 4800), (offp(SEA, -300, 0), 2200)], step=1.4, **TCD(a, b, 0, FLIGHT_S), ships=[flyS(a, b, 0, FLIGHT_S, "ONE MISSILE", 28)],
   cities=[mk(SEA, "SEATTLE", 0.2, BLUE, "target", 8), mk(LAUNCH, None, 0.1, WHITE, "sub", 8)], labels=[lb(offp(LAUNCH, 0, 300), "NORTH PACIFIC", 0.5, WHITE)])
a, b = FL, W("p02", "built")
CT("open-flash", a, b, "seattle", SEA, [(SEA, 12.0), (SEA, 22.0)], rings=[rk("fire", a + 0.9), rk("p5", a + 2.0)], flash=a + 0.1, clock="T+00:00", clockLabel="THE BURST", clockRate=1,
   labels=[lb(offp(SEA, -5.0, 3.2), "100 KT AIR BURST (SIMULATED)", a + 0.7, WHITE), lb(offp(SEA, 2.5, -3.0), "DOWNTOWN SEATTLE", a + 1.7, YELLOW)])
a, b = b, S("p03")
Rg("open-notreal", a, b, [(offp(SEA, 0, 0), 240), (offp(SEA, 0, 60), 800)], clock="T+00:05", clockLabel="THE BURST", clockRate=1, burst={"at": SEA, "t": a - 6.0, "km": 10, "fade": 9},
   highlight=US_HL, cities=[mk(SEA, "SEATTLE", a + 0.3, BLUE, "dot", 8)], labels=[fl(offp(SEA, 0, 60), -0.28, 0.3, 700, "IT HAS NOT HAPPENED", W("p02", "not"), YELLOW)])
a, b = S("p03"), W("p03", "fires")
Rg("open-sub", a, b, [(PC, 5400), (offp(PC, -500, 0), 3800)], step=2.4, **STAT("T-13:18", "BEFORE THE BURST"), caption="Thirteen minutes earlier.", highlight=US_HL,
   lines=[ln(LAUNCH, SEA, a + 0.4, a + 2.0, YELLOW, None, True, 2)],
   cities=[mk(LAUNCH, "SUBMARINE (POSITION SIMULATED)", a + 0.3, WHITE, "sub", 9), mk(SEA, "SEATTLE", a + 0.2, BLUE, "target", 8)], labels=[lb(offp(PC, 0, -800), "NORTH PACIFIC", a + 0.1, WHITE), lb(offp(PC, 300, 800), "07:30 PACIFIC TIME", W("p03", "North"), YELLOW)])
a, b = b, W("p03", "Infrared")
Rg("open-launch", a, b, [(LAUNCH, 1600), (offp(LAUNCH, 300, -40), 2400)], step=2.0, **TCK(a, b, 0, 90),
   ships=[flyS(a, b, 0, 90, "ONE MISSILE", 28)], rings=[rg(LAUNCH, 120, a + 0.1, RED, None, False)], cities=[mk(LAUNCH, None, a, WHITE, "sub", 8)], labels=[lb(offp(LAUNCH, 250, 420), "SUBMARINE FIRES", a + 0.2, RED)])
a, b = b, W("p03", "Nobody")
G2("open-ir", a, b, [(a, 52, -175, 330), (a + 2.0, 50, -165, 380), (b, 50, -150, 330)],
   markers=[mk(LAUNCH, "LAUNCH HEAT SEEN", round(W("p03", "heat") - a, 2), RED, "ring", 7), mk(SEA, "SEATTLE", 0.3, BLUE, "dot", 6)], caption="Infrared satellites see the launch within moments.", **TCK(a, b, 30, 40))
a, b = b, S("p04")
SEAL("open-nobody", a, b, 40.0, 16.0, step=2.6, **STAT("07:30", "PACIFIC TIME"), labels=[lbl(SEA, 40, -0.3, 0.3, "SEATTLE, BEFORE SUNRISE", a + 0.2, WHITE), lbl(SEA, 22, 0.25, -0.3, "NOBODY KNOWS YET", W("p03", "knows"), YELLOW)])
a, b = S("p04"), W("p04", "How")
Rg("open-between", a, b, [(PC, 4800), (offp(PC, 200, 0), 4200), (offp(PC, 400, 0), 3800)], step=2.8, **TCK(a, b, 0, FLIGHT_S), ships=[flyS(a, b, 0, FLIGHT_S, "LAUNCH TO FLASH", 26)], cities=[mk(SEA, "SEATTLE", a, BLUE, "target", 8), mk(LAUNCH, "LAUNCH", a, WHITE, "sub", 8)],
   labels=[lb(offp(PC, 0, -700), "ALMOST NO TIME", W("p04", "almost"), RED), lb(offp(PC, 100, 800), "ABOUT 3,580 KM", a + 0.3, YELLOW)])
a, b = b, S("p05")
SEAL("open-howmuch", a, b, 30.0, 14.0, step=2.2, **STAT("T-13:18", "UNTIL THE BURST"), labels=[lbl(SEA, 30, -0.3, 0.3, "HOW MUCH TIME?", a + 0.2, YELLOW), lbl(SEA, 20, 0.25, -0.3, "WHAT COULD ANYONE DO?", W("p04", "what"), WHITE)])

# ================================================================== Chapter 01 [REAL DATA]
a = chapter("c1-card", S("p05"), 3.7, "CHAPTER 01", "The warning that went wrong", "REAL DATA")
b = W("p05", "who")
RDt("c1-hawaii", a, b, [(offp(HI, 40, 0), 900), (offp(HI, 20, 0), 650)], source=SRC_HI, caption="13 January 2018.", highlight=US_HL, **STAT("08:00", "HAWAII TIME"),
    cities=[mk(OAHU, "HONOLULU", W("p05", "Hawaii") - 0.4, BLUE, "dot", 8)], labels=[lb(offp(HI, -150, 110), "HAWAII", W("p05", "Hawaii"), BLUE)])
a, b = b, W("p05", "sends")
RDt("c1-drill", a, b, [(offp(OAHU, 0, 0), 320), (offp(OAHU, 10, 0), 220)], source=SRC_HI, highlight=US_HL, **STAT("08:00", "HAWAII TIME"),
    cities=[mk(OAHU, "STATE EMERGENCY OFFICE", a + 0.2, BLUE, "base", 8)], labels=[lb(offp(OAHU, 50, 60), "A DRILL BELIEVED REAL", W("p05", "believes"), YELLOW)])
a, b = b, S("p06")
isl = [[-159.5, 22.05], [-156.3, 20.8], [-155.5, 19.6]]
RDt("c1-alert", a, b, [(offp(HI, 0, 20), 700), (offp(HI, 30, 10), 900), (offp(HI, 30, 0), 1100)], step=2.4, source=SRC_HI, highlight=US_HL, **STAT("08:07", "HAWAII TIME"),
    cities=[mk(OAHU, "HONOLULU", a, BLUE, "dot", 8)], lines=[ln(OAHU, isl[i], a + 0.3 + 0.35 * i, a + 1.6 + 0.35 * i, RED, "LIVE MISSILE ALERT" if i == 0 else None, False, 3) for i in range(3)],
    labels=[lb(offp(HI, 40, -180), "TO PHONES ACROSS THE ISLANDS", W("p05", "phones"), RED)])
a, b = S("p06"), W("p06", "For")
RDt("c1-correct", a, b, [(offp(HI, 0, 0), 800), (offp(HI, 20, 0), 560)], step=2.0, source=SRC_HI, highlight=US_HL, **STAT("08:45", "CORRECTION SENT"),
    cities=[mk(OAHU, "HONOLULU", a, BLUE, "dot", 8)], labels=[lb(offp(HI, -120, 150), "FALSE ALARM: 08:45", W("p06", "correction"), TEAL)])
a, b = b, S("p07")
RDt("c1-38", a, b, [(offp(HI, 0, 0), 900), (offp(HI, 0, 0), 600)], step=2.2, source=SRC_HI, highlight=US_HL, **TCK(a, b, 0, 38 * 60, "SINCE THE ALERT"),
    cities=[mk(OAHU, "HONOLULU", a, BLUE, "dot", 8)], labels=[lb(offp(HI, -150, 150), "38 MINUTES", a + 0.2, RED), lb(offp(HI, 100, -130), "PEOPLE BELIEVED A MISSILE WAS COMING", W("p06", "believed"), WHITE)])
a, b = S("p07"), W("p07", "and")
RDt("c1-siren", a, b, [(offp(OAHU, 0, 0), 420), (offp(OAHU, 0, 0), 260)], source=SRC_HI, caption="Weeks earlier, late 2017.", highlight=US_HL,
    cities=[mk(OAHU, "HONOLULU", a, BLUE, "dot", 8)], labels=[lb(offp(OAHU, 40, 55), "NUCLEAR ATTACK SIREN ADDED", W("p07", "siren"), YELLOW)])
a, b = b, W("p07", "The")
KOR = [127.0, 39.0]
RDt("c1-1215", a, b, [(offp(HI, 0, 0), 900), (offp(HI, -2500, 600), 6500), (offp(KOR, -2800, -300), 8200)], step=3.6, source=SRC_HI, highlight=US_HL + [hl("408", AMBER, 0.08)],
    cities=[mk(OAHU, "HAWAII", a, BLUE, "target", 8), mk(KOR, "NORTH KOREA", W("p07", "North"), AMBER, "base", 8)],
    lines=[ln(KOR, OAHU, W("p07", "North"), W("p07", "was") + 1.0, AMBER, None, True, 3)],
    labels=[lb(offp(HI, 0, 700), "2017 PLANNING ESTIMATE:", W("p07", "twenty"), WHITE), lb(offp(HI, 0, 520), "12 TO 15 MINUTES OF WARNING", W("p07", "twelve"), YELLOW)])
a, b = b, S("p08")
RDt("c1-review", a, b, [(offp(HI, 20, 0), 700), (offp(HI, 0, 0), 520), (offp(HI, 40, 0), 800)], step=3.8, source=SRC_HI, highlight=US_HL, cities=[mk(OAHU, "HONOLULU", a, BLUE, "dot", 8)],
    labels=[lb(offp(HI, -120, 150), "STATE REVIEW:", a + 0.1, WHITE), lb(offp(HI, 80, 120), "INSUFFICIENT MANAGEMENT CONTROLS", W("p07", "insufficient"), YELLOW), lb(offp(HI, 80, 70), "POOR SOFTWARE DESIGN", W("p07", "poor"), YELLOW), lb(offp(HI, 80, 20), "HUMAN FACTORS", W("p07", "human"), YELLOW)])
a, b = S("p08"), W("p08", "The", 2)
RDt("c1-fcc", a, b, [(WASH, 900), (WASH, 650)], source=SRC_HI, highlight=US_HL, cities=[mk(WASH, "WASHINGTON", a, BLUE, "dot", 8)],
    labels=[lb(offp(WASH, -110, 100), "FCC: HUMAN ERROR", W("p08", "human"), YELLOW), lb(offp(WASH, 100, -90), "INADEQUATE SAFEGUARDS", W("p08", "inadequate"), RED)])
a, b = b, W("p08", "and", 2)
RDt("c1-fired", a, b, [(offp(OAHU, 0, 0), 500), (offp(OAHU, 0, 0), 330)], step=3.3, source=SRC_HI, highlight=US_HL, cities=[mk(OAHU, "HONOLULU", a, BLUE, "dot", 8)],
    labels=[lb(offp(OAHU, 60, 55), "WORKER FIRED: 26 JANUARY", W("p08", "fired"), RED)])
a, b = b, S("p09")
RDt("c1-resign", a, b, [(offp(OAHU, 0, 0), 330), (offp(OAHU, 0, 0), 520), (offp(OAHU, 0, 0), 420)], step=2.4, source=SRC_HI, highlight=US_HL, cities=[mk(OAHU, "HONOLULU", a, BLUE, "dot", 8)],
    labels=[lb(offp(OAHU, 60, 70), "STATE EMERGENCY CHIEF RESIGNED", W("p08", "administrator") - 0.3, YELLOW), lb(offp(OAHU, 60, 40), "FOUR DAYS LATER", W("p08", "four"), WHITE)])
a, b = S("p09"), W("p09", "In", 2)
Rg("c1-hold", a, b, [(PC, 4800), (offp(PC, 300, 0), 4000)], step=3.6, **TCD(a, b, 0, FLIGHT_S, "OUR OPENING"), ships=[flyS(W("p09", "simulation") - 0.2, b, 0, FLIGHT_S, "ONE MISSILE", 26)],
   cities=[mk(SEA, "SEATTLE", a, BLUE, "target", 8), mk(LAUNCH, None, a, WHITE, "sub", 8)], labels=[lb(offp(PC, 0, -800), "OUR OPENING: 13 MINUTES", W("p09", "whole"), YELLOW), lb(offp(PC, 0, 800), "HOLD THAT NUMBER", a + 0.2, WHITE)])
a, b = b, S("p10")
RDt("c1-almost3", a, b, [(offp(HI, 0, 0), 700), (offp(HI, 0, 0), 520), (offp(HI, 0, 0), 800)], step=3.8, source=SRC_HI, highlight=US_HL, **TCK(a, b, 0, 38 * 60, "SINCE THE ALERT"), cities=[mk(OAHU, "HONOLULU", a, BLUE, "dot", 8)],
    labels=[lb(offp(HI, -140, 150), "HAWAII: THE CORRECTION ALONE", W("p09", "correction"), WHITE), lb(offp(HI, 100, -130), "ALMOST 3 TIMES AS LONG", W("p09", "almost"), RED)])
a, b = S("p10"), W("p10", "United")
G2("c1-ir", a, b, [(a, 40, -150, 300), (a + 3.0, 45, -130, 340), (b, 45, -100, 300)], tag="REAL DATA", source="US Space Force and Lockheed Martin SBIRS and Next-Gen OPIR releases",
   markers=[mk([-150, 50], "HEAT OF A LAUNCH", round(W("p10", "heat") - a, 2), RED, "ring", 8), mk(COLO, "US WARNING CHAIN", round(W("p10", "chain") - a, 2), BLUE, "base", 7)],
   caption="Infrared satellites watch for the heat of a launch.")
a, b = b, S("p11")
RDt("c1-low", a, b, [(offp(COLO, -300, 400), 5200), (offp(COLO, 100, 300), 3800), (offp(COLO, 400, 200), 4400)], step=4.0, source="CFR, UCS on launch on warning", highlight=US_HL,
    cities=[mk(WASH, "WASHINGTON", a, BLUE, "dot", 8), mk(COLO, "COLORADO", a + 0.5, BLUE, "base", 8)],
    lines=[ln(COLO, WASH, W("p10", "weapons"), W("p10", "weapons") + 1.5, YELLOW, None, True, 3)],
    labels=[lb(offp(COLO, 0, 900), "LAUNCH-ON-WARNING OPTION", W("p10", "launch-on-warning"), YELLOW), lb(offp(COLO, 0, -1000), "LAUNCH ON DETECTION OF AN INCOMING THREAT", W("p10", "detection"), WHITE)])
a, b = S("p11"), W("p11", "no")
stamp("c1-feb", a, b, "5 FEBRUARY 2026", "New START expires", WHITE, "REAL DATA", source="US State Department; Arms Control Association")
a, b = b, W("p11", "New")
RDt("c1-notreaty", a, b, [([-20, 55], 9500), ([-20, 55], 8800)], step=3.9, highlight=US_HL + [hl("643", AMBER, 0.10)],
    countryLabels=[cl("840", "UNITED STATES", BLUE), cl("643", "RUSSIA", AMBER)], labels=[lb([-20, 62], "NO TREATY LIMITS EITHER ARSENAL", W("p11", "treaty"), YELLOW)])
a, b = b, W("p11", "Doomsday")
stamp("c1-startexp", a, b, "NEW START EXPIRED", "nothing replaced it", RED, "REAL DATA", source="Arms Control Association")
a, b = b, W("p11", "closest")
num("c1-85", a, b, "85 SECONDS", "to midnight on the Doomsday Clock", "Bulletin of the Atomic Scientists", WHITE, "REAL DATA", countTo=85, suffix=" SECONDS", source="Bulletin of the Atomic Scientists")
a, b = b, S("p12")
G2("c1-closest", a, b, [(a, 30, -40, 300), (b, 35, -30, 330)], tag="REAL DATA", caption="The closest it has ever been.", source="Bulletin of the Atomic Scientists")
a, b = S("p12"), W("p12", "and")
Rg("c1-q1", a, b, [(PC, 4800), (offp(SEA, -400, 100), 2600)], step=2.0, **STAT("T-13:18", "UNTIL THE BURST"), ships=[flyS(a, b, 0, 300, None, 26)], cities=[mk(SEA, "SEATTLE", a, BLUE, "target", 8)],
   labels=[lb(offp(SEA, -700, 600), "HOW MUCH TIME", W("p12", "time"), YELLOW), lb(offp(SEA, -700, 450), "DOES A REAL WARNING LEAVE?", W("p12", "warning"), WHITE)])
a, b = b, S("p13")
G2("c1-q2", a, b, [(a, 45, -50, 300), (a + 2.0, 50, -20, 340), (b, 50, 20, 300)], tag="REAL HISTORY",
   markers=[mk(COLO, "1979", round(W("p12", "how", 2) - a + 0.4, 2), AMBER, "ring", 7), mk(SERP, "1983", round(W("p12", "how", 2) - a + 1.2, 2), AMBER, "ring", 7), mk(ANDOYA, "1995", round(W("p12", "how", 2) - a + 2.0, 2), AMBER, "ring", 7)],
   caption="How often has the chain nearly failed?")

# ================================================================== Chapter 02 [REAL HISTORY]
a = chapter("c2-card", S("p13"), 3.7, "CHAPTER 02", "How fast, and how close", "REAL HISTORY")
b = W("p13", "submarine")
G2("c2-russia", a, b, [(a, 62, 10, 300), (b, 62, -30, 330)], tag="REAL DATA", source="Global Zero; CRS; CFR",
   markers=[mk(MOSC, "RUSSIA", 0.3, AMBER, "base", 7), mk(WASH, "UNITED STATES", 0.5, BLUE, "target", 7)],
   arcs=[{"from": MOSC, "to": WASH, "t0": round(W("p13", "flight") - a, 2), "t1": round(b - a - 0.1, 2), "color": RED, "width": 3, "loft": 0.4}], caption="Russia to the United States: roughly thirty minutes.")
a, b = b, S("p14")
RDt("c2-sub", a, b, [(offp(SEA, -500, -100), 2600), (offp(SEA, -300, -50), 1600)], step=3.2, source="Federation of American Scientists; CRS", highlight=US_HL, **TCK(a, b, 0, 600, "SUBMARINE MISSILE"),
    ships=[ship([offp(SEA, -1100, 0), SEA], W("p13", "fired"), b - 0.2, "pla", RED, None, 24)], cities=[mk(SEA, "US COAST", a + 0.2, BLUE, "target", 8)],
    labels=[lb(offp(SEA, -700, 300), "SUBMARINE MISSILE NEAR A COAST", W("p13", "submarine"), RED), lb(offp(SEA, -500, -330), "10 TO 15 MINUTES", W("p13", "ten"), YELLOW)])
a, b = S("p14"), W("p14", "took")
RHt("c2-uk", a, b, [(offp(LON, 0, 150), 1100), (offp(LON, 0, 100), 750)], step=4.1, source="Wikipedia, Four-minute warning", highlight=[hl("826", BLUE, 0.10)],
    cities=[mk(LON, "LONDON", a + 0.4, BLUE, "dot", 8)], labels=[lb(offp(LON, -150, 280), "BRITAIN'S FOUR-MINUTE WARNING", W("p14", "four-minute"), YELLOW)])
a, b = b, S("p15")
RHt("c2-4min", a, b, [(LON, 520), (LON, 330), (LON, 420)], step=3.0, source="Wikipedia, Four-minute warning", highlight=[hl("826", BLUE, 0.10)], **STAT("T-04:00", "CONFIRMED LAUNCH TO IMPACT", 1),
    cities=[mk(LON, "LONDON", a, BLUE, "dot", 8)], rings=[rg(LON, 40, W("p14", "impact"), RED, "IMPACT", False)], labels=[lb(offp(LON, -60, 70), "ABOUT 4 MINUTES", W("p14", "four"), YELLOW)])
a, b = S("p15"), W("p15", "The")
RDt("c2-leader", a, b, [(WASH, 1100), (WASH, 800)], step=4.3, source="UCS; CFR", highlight=US_HL, cities=[mk(WASH, "WASHINGTON", a + 0.2, BLUE, "target", 8)],
    labels=[lb(offp(WASH, -130, 120), "HOW LONG TO DECIDE?", a + 0.2, WHITE), lb(offp(WASH, 130, -110), "ANALYSTS DISAGREE", W("p15", "disagree"), YELLOW)])
a, b = b, W("p15", "The", 2)
num("c2-ucs", a, b, "10 MIN", "Union of Concerned Scientists: perhaps", None, YELLOW, "REAL DATA", source="Union of Concerned Scientists")
a, b = b, S("p16")
num("c2-cfr", a, b, "A FEW MOMENTS", "Council on Foreign Relations: only", None, RED, "REAL DATA", source="Council on Foreign Relations")
a, b = S("p16"), W("p16", "On")
stamp("c2-near", a, b, "THE NEAR MISSES", "1979 · 1980 · 1983 · 1995", AMBER, "REAL HISTORY")
a, b = b, W("p16", "test")
RHt("c2-1979", a, b, [(COLO, 900), (COLO, 520)], step=3.7, source="Wikipedia, 1979 NORAD false alarm", caption="9 November 1979.", cities=[mk(COLO, "NORAD, CHEYENNE MOUNTAIN", a + 0.3, BLUE, "base", 8)])
a, b = b, W("p16", "NORAD")
RHt("c2-1979b", a, b, [(COLO, 520), (COLO, 380)], step=2.9, source="Wikipedia, 1979 NORAD false alarm", cities=[mk(COLO, "NORAD, CHEYENNE MOUNTAIN", a, BLUE, "base", 8)],
    labels=[lb(offp(COLO, 60, 55), "TEST SOFTWARE: A SOVIET ATTACK", W("p16", "simulating"), RED), lb(offp(COLO, 60, 25), "SHOWN ON REAL WARNING DISPLAYS", W("p16", "real"), YELLOW)])
a, b = b, W("p16", "and")
RHt("c2-intercept", a, b, [(COLO, 800), (COLO, 1100)], step=3.6, source="Wikipedia, 1979 NORAD false alarm",
    cities=[mk(COLO, "NORAD", a, BLUE, "base", 8)] + [mk(offp(COLO, -120 + 60 * i, 100 - 40 * (i % 2)), "10 INTERCEPTORS" if i == 0 else None, a + 0.2 + 0.12 * i, BLUE, "dot", 6) for i in range(5)])
a, b = b, S("p17")
RHt("c2-airborne", a, b, [(offp(COLO, 100, 50), 1200), (offp(WASH, -400, 0), 3400)], step=4.6, source="Wikipedia, 1979 NORAD false alarm", highlight=US_HL,
    ships=[ship([COLO, offp(COLO, 450, 120)], W("p16", "airborne"), b - 0.3, "us", WHITE, None, 26)],
    cities=[mk(WASH, "WASHINGTON", a, BLUE, "dot", 8)], labels=[lb(offp(COLO, 100, 160), "AIRBORNE COMMAND POST TAKES OFF", W("p16", "airborne"), YELLOW), lb(offp(COLO, 100, 80), "THE PRESIDENT NOT ABOARD", W("p16", "without"), WHITE)])
a, b = S("p17"), W("p17", "was")
RHt("c2-bz", a, b, [(WASH, 1000), (WASH, 700)], step=4.2, source="National Security Archive; Wikipedia, 1979 NORAD false alarm", highlight=US_HL, cities=[mk(WASH, "WASHINGTON", a, BLUE, "dot", 8)],
    labels=[lb(offp(WASH, -100, 100), "NATIONAL SECURITY ADVISER", a + 0.2, WHITE), lb(offp(WASH, 100, -90), "ZBIGNIEW BRZEZINSKI", W("p17", "Zbigniew"), YELLOW)])
a, b = b, W("p17", "then")
num("c2-250", a, b, "250", "missiles reported at first (about)", None, RED, "REAL HISTORY", countTo=250, prefix="ABOUT ", source="National Security Archive")
a, b = b, W("p17", "He")
num("c2-2200", a, b, "2,200", "then about this many", None, RED, "REAL HISTORY", countTo=2200, prefix="ABOUT ", source="National Security Archive")
a, b = b, W("p17", "He", 2)
PENT, WHSE = [-77.056, 38.871], [-77.0365, 38.8977]
RHt("c2-minute", a, b, [(WASH, 520), (WASH, 380), (WASH, 460)], step=2.2, source="National Security Archive", highlight=US_HL, **STAT("T-01:00", "FROM CALLING THE PRESIDENT", 1),
    cities=[mk(WHSE, "WHITE HOUSE", a, BLUE, "target", 8), mk(PENT, "PENTAGON", a + 0.2, BLUE, "base", 8)], lines=[ln(PENT, WHSE, W("p17", "minute"), W("p17", "minute") + 1.2, YELLOW, None, True, 3)],
    labels=[lb(offp(WASH, -90, 90), "A MINUTE FROM CALLING THE PRESIDENT", W("p17", "minute"), YELLOW), lb(offp(WASH, 60, -90), "THEN A THIRD CALL: NOTHING", W("p17", "third"), TEAL)])
a, b = b, W("p17", "Our")
add(id="c2-bars1", type="bars", start=round(a, 3), end=round(b, 3), tag="REAL HISTORY", title="The window he understood", sub="minutes to decide, 1979", source="National Security Archive; research A26",
    bars=[{"label": "Brzezinski: 3 to 7 min", "value": 7, "display": "3 TO 7 MIN", "color": AMBER}, {"label": "Others: near 10 min", "value": 10, "display": "NEAR 10 MIN", "color": AMBER}])
a = b
b = round(a + 4.2, 2)
add(id="c2-bars2", type="bars", start=round(a, 3), end=round(b, 3), tag="SIMULATION", title="Our submarine allows", sub="minutes of warning", source="Scenario engine; National Security Archive",
    bars=[{"label": "Brzezinski: 3 to 7 min", "value": 7, "display": "3 TO 7 MIN", "color": AMBER}, {"label": "Others: near 10 min", "value": 10, "display": "NEAR 10 MIN", "color": AMBER}, {"label": "Our simulation: 13 min", "value": 13.3, "display": "13.3 MIN", "color": RED}])
a, b = b, S("p18")
Rg("c2-ours13", a, b, [(PC, 4800), (offp(SEA, -900, 0), 3000)], step=2.4, **TCD(a, b, 0, 100, "OUR WINDOW"), ships=[flyS(a, b, 0, 100, None, 26)], cities=[mk(SEA, "SEATTLE", a, BLUE, "target", 8), mk(LAUNCH, None, a, WHITE, "sub", 8)],
   labels=[lb(offp(PC, 0, 800), "OUR SUBMARINE: 13 MINUTES", a + 0.2, RED)])
a, b = S("p18"), W("p18", "Soviet")
stamp("c2-1983", a, b, "26 SEPTEMBER 1983", "Soviet early warning", AMBER, "REAL HISTORY", source="Wikipedia, 1983 Soviet nuclear false alarm")
a, b = b, W("p18", "Lieutenant")
RHt("c2-1983b", a, b, [(SERP, 1500), (SERP, 800), (SERP, 500)], step=2.9, source="Wikipedia, 1983 Soviet nuclear false alarm", highlight=[hl("643", AMBER, 0.08)],
    cities=[mk(SERP, "EARLY-WARNING CENTRE (AREA)", a + 0.2, AMBER, "base", 8)], labels=[lb(offp(SERP, 120, 80), "ONE AMERICAN MISSILE REPORTED", W("p18", "one"), RED), lb(offp(SERP, 120, 40), "THEN FOUR MORE", W("p18", "four"), RED)])
a, b = b, W("p18", "cause")
RHt("c2-petrov", a, b, [(offp(SERP, -300, 100), 2600), (offp(SERP, -60, 30), 1200)], step=2.1, source="Wikipedia, 1983 Soviet nuclear false alarm",
    labels=[lb(offp(SERP, 200, -150), "JUDGED: A COMPUTER ERROR", W("p18", "judged"), YELLOW), lb(offp(SERP, -450, 300), "REPORTED US LAUNCH", a + 0.3, RED)], highlight=[hl("643", AMBER, 0.10)],
    lines=[ln(offp(SERP, -1100, 450), SERP, a + 0.3, a + 2.6, RED, None, True, 3)],
    cities=[mk(MOSC, "MOSCOW", a + 0.4, AMBER, "dot", 8), mk(SERP, "LT COL STANISLAV PETROV", W("p18", "Petrov"), WHITE, "base", 8)])
a, b = b, W("p18", "In")
RHt("c2-clouds", a, b, [(SERP, 900), (offp(SERP, 300, 0), 2200)], step=4.9, source="Wikipedia, 1983 Soviet nuclear false alarm", cities=[mk(SERP, "SERPUKHOV AREA", a, AMBER, "base", 8)],
    labels=[lb(offp(SERP, 0, 280), "THE CAUSE: SUNLIGHT ON HIGH CLOUDS", W("p18", "sunlight"), YELLOW), lb(offp(SERP, 0, -260), "NOTHING WAS COMING", W("p18", "Nothing"), TEAL)])
a, b = b, S("p19")
Rg("c2-simreal", a, b, [(PC, 4800), (offp(SEA, -800, 0), 2400)], step=2.8, **TCK(a, b, 0, 200), ships=[flyS(a, b, 0, 200, "OUR MISSILE IS REAL", 28)], cities=[mk(SEA, "SEATTLE", a, BLUE, "target", 8)],
   labels=[lb(offp(PC, 0, 800), "IN OUR SIMULATION: NO DOUBT", W("p18", "nobody"), RED)])
a, b = S("p19"), W("p19", "Russian")
RHt("c2-1995", a, b, [(offp(ANDOYA, 100, 0), 1100), (offp(ANDOYA, 200, 0), 1500)], step=2.4, source="Wikipedia, Norwegian rocket incident", caption="1995.", cities=[mk(ANDOYA, "ANDOYA, NORWAY", W("p19", "Norwegian"), BLUE, "base", 8)],
    ships=[ship([ANDOYA, offp(ANDOYA, 300, 250)], W("p19", "rocket"), b - 0.1, "pla", WHITE, "RESEARCH ROCKET", 20)])
a, b = b, W("p19", "The")
RHt("c2-radar", a, b, [(offp(OLEN, -300, -100), 1500), (offp(OLEN, -100, 0), 1100)], step=3.0, source="Wikipedia, Norwegian rocket incident", highlight=[hl("643", AMBER, 0.08)],
    cities=[mk(ANDOYA, "ANDOYA", a, BLUE, "base", 8), mk(OLEN, "RUSSIAN RADAR (AREA)", W("p19", "radar"), AMBER, "base", 8)],
    lines=[ln(OLEN, offp(ANDOYA, 100, 50), W("p19", "radar"), W("p19", "radar") + 1.6, AMBER, None, True, 3)], labels=[lb(offp(OLEN, 0, 280), "LOOKED LIKE A TRIDENT", W("p19", "Trident"), RED)])
a, b = b, W("p19", "and")
RHt("c2-briefcase", a, b, [(MOSC, 1200), (MOSC, 900)], step=3.7, source="Wikipedia, Norwegian rocket incident", highlight=[hl("643", AMBER, 0.08)],
    cities=[mk(MOSC, "MOSCOW", a, AMBER, "dot", 8)], labels=[lb(offp(MOSC, 150, 120), "THE NUCLEAR BRIEFCASE", W("p19", "briefcase"), YELLOW), lb(offp(MOSC, 150, -110), "BROUGHT TO PRESIDENT YELTSIN", W("p19", "President"), WHITE)])
a, b = b, S("p20")
RHt("c2-ten", a, b, [([26, 62.3], 3600), ([27, 62.0], 3100)], step=2.7, source="Wikipedia, Norwegian rocket incident", highlight=[hl("643", AMBER, 0.08)], **STAT("T-10:00", "ALLOTTED TO DECIDE", 1),
    cities=[mk(MOSC, "MOSCOW", a, AMBER, "dot", 8), mk(ANDOYA, "ANDOYA, NORWAY", a + 0.2, BLUE, "base", 8)], lines=[ln(ANDOYA, MOSC, a + 0.4, a + 3.0, WHITE, None, True, 3)],
    labels=[lb(offp(MOSC, 250, 350), "ONE ACCOUNT:", W("p19", "one"), WHITE), lb(offp(MOSC, 250, 250), "TRACKING USED MOST OF THE 10 MINUTES", W("p19", "tracking"), YELLOW)])
a, b = S("p20"), W("p20", "What")
G2("c2-false", a, b, [(a, 55, -30, 300), (b, 55, 10, 330)], tag="REAL HISTORY",
   markers=[mk(COLO, "1979: FALSE ALARM", 0.3, AMBER, "ring", 7), mk(SERP, "1983: FALSE ALARM", 1.1, AMBER, "ring", 7), mk(ANDOYA, "1995: FALSE ALARM", 1.9, AMBER, "ring", 7)], caption="Every one ended in a false alarm.")
a, b = b, S("p21")
Rg("c2-real", a, b, [(PC, 4800), (offp(SEA, -900, 0), 2800)], step=2.3, **TCD(a, b, 0, 300, "IF THE MISSILE IS REAL"), ships=[flyS(a, b, 0, 300, None, 28)], cities=[mk(SEA, "SEATTLE", a, BLUE, "target", 8), mk(LAUNCH, None, a, WHITE, "sub", 8)],
   labels=[lb(offp(PC, 0, 800), "THE SAME CLOCK, A REAL MISSILE", W("p20", "real"), RED)])

# ================================================================== Chapter 03 [SIMULATION]
a = chapter("c3-card", S("p21"), 3.7, "CHAPTER 03", "The trigger", "SIMULATION")
b = W("p21", "No")
SEAL("c3-winter", a, b, 60.0, 30.0, step=3.0, **STAT("07:30", "PACIFIC TIME"), labels=[lbl(SEA, 60, -0.3, 0.3, "SEATTLE, WINTER MORNING", a + 0.1, WHITE), lbl(SEA, 40, 0.25, -0.3, "BEFORE SUNRISE", W("p21", "before"), YELLOW)])
a, b = b, W("p21", "The")
Rg("c3-nocrisis", a, b, [(PC, 5200), (offp(PC, 100, 0), 4600)], step=3.8, highlight=US_HL, cities=[mk(SEA, "SEATTLE", a, BLUE, "dot", 8)],
   labels=[lb(offp(PC, -200, 800), "NO CRISIS LEADS UP TO IT", a + 0.2, WHITE), lb(offp(PC, -200, 600), "NO GOVERNMENT IS NAMED", W("p21", "government"), YELLOW)])
a, b = b, S("p22")
Rg("c3-clock", a, b, [(offp(SEA, -300, 0), 2400), (offp(SEA, -200, 0), 1400)], step=3.3, **STAT("T-13:18", "THE SUBJECT IS THE CLOCK", 1), cities=[mk(SEA, "SEATTLE", a, BLUE, "target", 8)], labels=[lb(offp(SEA, -500, 330), "THE CLOCK, NOT THE WAR", W("p21", "clock"), YELLOW)])
a, b = S("p22"), W("p22", "fires")
Rg("c3-sub", a, b, [(offp(PC, -300, 0), 4200), (offp(LAUNCH, 300, 0), 2600)], step=2.4, highlight=US_HL, lines=[ln(LAUNCH, SEA, a + 0.4, a + 2.0, YELLOW, None, True, 2)],
   cities=[mk(LAUNCH, "SUBMARINE (POSITION SIMULATED)", W("p22", "position"), WHITE, "sub", 9), mk(SEA, "SEATTLE", a + 0.2, BLUE, "target", 8)], labels=[lb(offp(LAUNCH, -300, 380), "NORTH PACIFIC", W("p22", "North"), WHITE)])
a, b = b, W("p22", "We")
Rg("c3-bulava", a, b, [(LAUNCH, 1800), (offp(LAUNCH, 200, -30), 2600)], step=2.5, **TCK(a, b, 0, 80), ships=[flyS(a, b, 0, 80, "BULAVA-CLASS, ONE WARHEAD", 26)], rings=[rg(LAUNCH, 100, a + 0.1, RED, None, False)], cities=[mk(LAUNCH, None, a, WHITE, "sub", 8)],
   labels=[lb(offp(LAUNCH, 200, 380), "ONE MISSILE", a + 0.3, RED), lb(offp(LAUNCH, -200, -380), "MODELLED ON THE BULAVA CLASS", W("p22", "Bulava"), YELLOW)])
a, b = b, W("p22", "range")
num("c3-100", a, b, "100 KT", "yield we assume", "the low end of the published range", RED, "SIMULATION", countTo=100, suffix=" KT")
a, b = b, S("p23")
add(id="c3-range", type="bars", start=round(a, 3), end=round(b, 3), tag="SIMULATION", title="That choice is ours", sub="published range for the Bulava class, kilotons", source="Barents Observer; research C",
    bars=[{"label": "Low end (our choice)", "value": 100, "display": "100 KT", "color": RED}, {"label": "High end", "value": 150, "display": "150 KT", "color": AMBER}])
a, b = S("p23"), W("p23", "Fired")
G2("c3-pole", a, b, [(a, 70, -80, 300), (a + 3.5, 75, -110, 340), (b, 62, -120, 300)], tag="SIMULATION",
   markers=[mk([60, 70], "OVER THE POLE: ICBM", 0.0, WHITE, "ring", 7), mk(SEA, "SEATTLE", 0.0, BLUE, "target", 7)],
   arcs=[{"from": [60, 70], "to": SEA, "t0": 0.0, "t1": round(b - a - 0.2, 2), "color": RED, "width": 3, "loft": 0.5}], caption="An ICBM over the pole: about thirty minutes.")
a, b = b, W("p23", "We")
Rg("c3-sea", a, b, [(offp(SEA, -800, 0), 2800), (offp(SEA, -600, 0), 1800)], step=3.0, ships=[ship([offp(SEA, -1500, 100), SEA], a + 0.2, b - 0.2, "pla", RED, "FROM THE SEA: SOONER", 26)], cities=[mk(SEA, "SEATTLE", a, BLUE, "target", 8)])
a, b = b, S("p24")
Rg("c3-place", a, b, [(PC, 4800), (offp(PC, 200, 0), 4000)], step=3.5, ships=[flyS(a, b, 0, FLIGHT_S, None, 24)], lines=[ln(LAUNCH, SEA, a + 0.2, a + 1.5, YELLOW, None, True, 2)],
   cities=[mk(LAUNCH, "LAUNCH POINT: OUR CHOICE", W("p23", "launch"), WHITE, "sub", 8), mk(SEA, "SEATTLE", a, BLUE, "target", 8)],
   labels=[lb(offp(PC, 0, -800), "LANDS INSIDE THE PUBLISHED 10 TO 15 MINUTES", W("p23", "inside"), YELLOW)])
a, b = S("p24"), W("p24", "We")
SEAL("c3-target", a, b, 40.0, 18.0, step=2.8, labels=[lbl(SEA, 40, -0.3, 0.3, "DOWNTOWN SEATTLE", W("p24", "downtown"), RED), lbl(SEA, 25, 0.25, -0.3, "A REAL COASTAL CITY", W("p24", "coastal"), WHITE)])
a, b = b, W("p24", "if")
Rg("c3-geo", a, b, [(offp(PC, 500, 0), 3200), (offp(PC, 200, 0), 5000)], step=2.2, highlight=US_HL, lines=[ln(LAUNCH, SEA, a + 0.2, a + 1.8, YELLOW, None, True, 2)],
   cities=[mk(SEA, "SEATTLE", a, BLUE, "target", 8), mk(LAUNCH, "SUBMARINE", a + 0.2, WHITE, "sub", 8)], labels=[lb(offp(PC, 0, -800), "THE PACIFIC APPROACH", W("p24", "Pacific"), WHITE), lb(offp(PC, 0, -950), "CHOSEN FOR ITS GEOGRAPHY", W("p24", "geography"), YELLOW)])
a, b = b, S("p25")
SEAL("c3-noclaim", a, b, 18.0, 30.0, step=3.0, labels=[lbl(SEA, 24, -0.3, 0.3, "NO CLAIM ABOUT SEATTLE'S WARNING", W("p24", "claim"), YELLOW)])
a, b = S("p25"), W("p25", "and")
Rg("c3-km", a, b, [(PC, 4800), (offp(PC, 100, 0), 4200)], step=2.6, lines=[ln(LAUNCH, SEA, a + 0.2, a + 1.8, YELLOW, "3,580 KM", False, 3)], cities=[mk(LAUNCH, None, a, WHITE, "sub", 8), mk(SEA, "SEATTLE", a, BLUE, "target", 8)],
   labels=[lb(offp(PC, 0, -800), "DISTANCE: ABOUT 3,580 KM", W("p25", "distance"), YELLOW)])
a, b = b, S("p26")
T0 = a + 0.2
Rg("c3-flight", a, b, [(PC, 4800), (offp(PC, 300, 0), 4000)], step=2.2, **cd(a, b, T0, b - 0.3, FLIGHT_S), ships=[fly(a, b, LAUNCH, SEA, T0, b - 0.3, "ONE MISSILE", 26)], cities=[mk(SEA, "SEATTLE", a, BLUE, "target", 8)],
   labels=[lb(offp(PC, 0, 800), "FLIGHT: 13.3 MINUTES", W("p25", "thirteen"), RED)])
a, b = S("p26"), W("p26", "What")
Rg("c3-leaves", a, b, [(offp(LAUNCH, 200, 0), 2600), (LAUNCH, 1600)], step=2.0, **STAT("07:30", "PACIFIC TIME"), rings=[rg(LAUNCH, 100, W("p26", "leaves"), RED, None, False)], cities=[mk(LAUNCH, "SUBMARINE", a, WHITE, "sub", 8)],
   ships=[ship([LAUNCH, offp(LAUNCH, 250, 40)], W("p26", "leaves"), b + 6, "pla", RED, None, 24)], labels=[lb(offp(LAUNCH, 100, 320), "07:30: LEAVES THE WATER", W("p26", "leaves"), RED)])
a, b = b, S("p27")
Rg("c3-firstmin", a, b, [(LAUNCH, 1500), (LAUNCH, 900)], step=3.3, **TCK(a, b, 0, 60), cities=[mk(LAUNCH, "SUBMARINE", a, WHITE, "sub", 8)], rings=[rg(LAUNCH, 60, a + 0.2, RED, None, False)], labels=[lb(offp(LAUNCH, 100, 220), "WHAT HAPPENS IN THE FIRST MINUTE?", W("p26", "What"), YELLOW)])

# ================================================================== Chapter 04 [SIMULATION]
a = chapter("c4-card", S("p27"), 3.7, "CHAPTER 04", "Minute by minute", "SIMULATION")
b = S("p28")
Rg("c4-m0", a, b, [(LAUNCH, 900), (offp(LAUNCH, 200, 0), 1400)], step=2.7, **TCK(a, b, 0, 60), ships=[flyS(a, b, 0, 60, None, 26)], rings=[rg(LAUNCH, 90, W("p27", "heat"), RED, "HEAT SEEN", False)], cities=[mk(LAUNCH, None, a, WHITE, "sub", 8)],
   labels=[lb(offp(LAUNCH, -80, 220), "MINUTE ZERO", a + 0.2, WHITE), lb(offp(LAUNCH, 200, -220), "INFRARED SATELLITES SEE THE HEAT", W("p27", "infrared"), YELLOW)])
a, b = S("p28"), W("p28", "stage")
Rg("c4-assess", a, b, [(offp(PC, -300, 0), 4600), (offp(PC, -200, 0), 3600), (PC, 3000)], step=2.4, **TCK(a, b, 60, 240, "MINUTES 1 TO 4"), ships=[flyS(a, b, 60, 240, None, 26)],
   labels=[lb(offp(PC, -300, 800), "MINUTES 1 TO 4: ASSESSMENT", a + 0.2, WHITE), lb(offp(PC, 200, -500), "ARE THE SENSORS RIGHT?", W("p28", "whether"), YELLOW)])
a, b = b, W("p28", "in")
Rg("c4-false", a, b, [(PC, 3000), (offp(PC, 200, 0), 3600)], step=3.0, **TCK(a, b, 240, 300, "MINUTES 1 TO 4"), ships=[flyS(a, b, 240, 300, None, 26)], labels=[lb(offp(PC, 0, 700), "WHERE FALSE ALARMS HAVE BEEN CAUGHT", W("p28", "false"), RED)])
a, b = b, W("p28", "then")
stamp("c4-1980", a, b, "1980", "A failed computer chip", AMBER, "REAL HISTORY", source="Wikipedia, 1980 NORAD false alarm")
a, b = b, W("p28", "and", 2)
num("c4-200", a, b, "200", "submarine missiles reported, after two", None, RED, "REAL HISTORY", countTo=200, source="Wikipedia, 1980 NORAD false alarm")
a, b = b, S("p29")
RHt("c4-judged", a, b, [([-91, 39.3], 3200), ([-93, 39.2], 2900)], step=4.0, source="Wikipedia, 1980 NORAD false alarm", highlight=US_HL, cities=[mk(COLO, "NORAD, CHEYENNE MOUNTAIN", a + 0.2, BLUE, "base", 8), mk(WASH, "WASHINGTON", a + 0.2, BLUE, "dot", 8)], lines=[ln(COLO, WASH, a + 0.5, a + 2.5, YELLOW, None, True, 2)],
    labels=[lb(offp(COLO, 100, 300), "JUDGED FALSE WITHIN A FEW MINUTES", W("p28", "judged"), TEAL)])
a, b = S("p29"), W("p29", "before")
RHt("c4-airborne80", a, b, [(offp(COLO, 250, 50), 1500), (offp(COLO, 450, 100), 2200)], step=2.6, source="Wikipedia, 1980 NORAD false alarm", highlight=US_HL, cities=[mk(COLO, "NORAD, CHEYENNE MOUNTAIN", a, BLUE, "base", 8)],
    ships=[ship([COLO, offp(COLO, 450, 120)], W("p29", "airborne"), b - 0.3, "us", WHITE, None, 26)],
    labels=[lb(offp(COLO, 100, 330), "THAT NIGHT, 1980:", a + 0.2, WHITE), lb(offp(COLO, 100, 270), "ONE AIRBORNE COMMAND POST TAKES OFF", W("p29", "airborne"), YELLOW)])
a, b = b, S("p30")
Rg("c4-chain", a, b, [(offp(WASH, -1200, 0), 3400), (offp(WASH, -1100, 0), 4000), (offp(WASH, -1300, 100), 3600)], step=3.6, highlight=US_HL,
   cities=[mk(COLO, "ANALYSTS", W("p29", "chain") - 0.3, BLUE, "dot", 8), mk(WASH, "LEADERS", W("p29", "people"), BLUE, "dot", 8), mk(SEA, "THE CITY", W("p29", "deciding"), BLUE, "target", 8)],
   lines=[ln(COLO, WASH, W("p29", "chain"), W("p29", "chain") + 1.4, YELLOW, None, False, 3), ln(WASH, SEA, W("p29", "deciding"), W("p29", "deciding") + 1.6, YELLOW, None, False, 3)],
   labels=[lb(offp(COLO, 0, 600), "A CHAIN OF PEOPLE DECIDING", a + 0.2, WHITE), lb(offp(COLO, 0, -700), "EACH LINK TAKES TIME", W("p29", "link"), RED)])
a, b = S("p30"), W("p30", "That")
Rg("c4-m5a", a, b, [(offp(SEA, -300, 0), 1500), (offp(SEA, -200, 0), 900)], step=3.9, **TCK(a, b, 240, 300), ships=[flyS(a, b, 240, 300, None, 26)], cities=[mk(SEA, "SEATTLE", a, BLUE, "target", 8)], highlight=US_HL,
   labels=[lb(offp(SEA, -450, 280), "PUBLIC ALERT: ABOUT MINUTE 5", W("p30", "alert"), YELLOW)])
a, b = b, S("p31")
Rg("c4-eight", a, b, [(PC, 3800), (offp(PC, 300, 0), 3200)], step=2.8, **TCD(a, b, 300, 480, "UNTIL THE BURST"), ships=[flyS(a, b, 300, 480, None, 26)], cities=[mk(SEA, "SEATTLE", a, BLUE, "target", 8)],
   labels=[lb(offp(PC, 0, 700), "OUR CHOICE, NOT ANY CITY'S PROCEDURE", W("p30", "choice"), WHITE), lb(offp(PC, 0, -600), "ABOUT 8 MINUTES LEFT", W("p30", "eight"), RED)])
a, b = S("p31"), W("p31", "and")
SEAL("c4-m5b", a, b, 40.0, 24.0, step=3.6, **TCK(a, b, 300, 310), labels=[lbl(SEA, 40, -0.3, 0.3, "MINUTE 5: THE ALERT GOES OUT", a + 0.2, YELLOW)])
a, b = b, W("p31", "Hawaii's")
phones = [offp(SEA, -4 + 1.6 * i, 2.5 - 1.2 * ((i * 5) % 4)) for i in range(6)]
SEAL("c4-phones", a, b, 18.0, 14.0, step=2.7, **TCK(a, b, 310, 330), cities=[mk(phones[i], "EVERY PHONE IN RANGE" if i == 0 else None, W("p31", "phone") + 0.15 * i, YELLOW, "dot", 8) for i in range(6)])
a, b = b, W("p31", "after")
RDt("c4-hilesson", a, b, [(OAHU, 600), (OAHU, 400)], step=3.4, source="Wikipedia, 2018 Hawaii false missile alert", highlight=US_HL, cities=[mk(OAHU, "HONOLULU", a, BLUE, "dot", 8)],
    labels=[lb(offp(OAHU, 70, 70), "HAWAII'S LESSON: A CLEAR MESSAGE", W("p31", "lesson"), YELLOW)])
a, b = b, W("p31", "and", 2)
RDt("c4-two", a, b, [(OAHU, 420), (OAHU, 300)], step=4.1, source="Wikipedia, 2018 Hawaii false missile alert", highlight=US_HL, cities=[mk(OAHU, "HONOLULU", a, BLUE, "dot", 8)],
    labels=[lb(offp(OAHU, 60, 55), "SINCE 2018: TWO PEOPLE TO SEND", W("p31", "two"), TEAL)])
a, b = b, S("p32")
RDt("c4-cancel", a, b, [(OAHU, 320), (OAHU, 520)], step=3.4, source="Wikipedia, 2018 Hawaii false missile alert", highlight=US_HL, cities=[mk(OAHU, "HONOLULU", a, BLUE, "dot", 8)],
    labels=[lb(offp(OAHU, 60, 55), "A CANCEL COMMAND THAT WORKS IN SECONDS", W("p31", "cancel"), TEAL)])
a, b = S("p32"), W("p32", "Agencies")
RDt("c4-fcc", a, b, [(WASH, 900), (WASH, 650)], step=5.7, source="FCC, July 2018", highlight=US_HL, cities=[mk(WASH, "WASHINGTON", a, BLUE, "dot", 8)],
    labels=[lb(offp(WASH, -110, 110), "FCC RULES, JULY 2018", W("p32", "July"), YELLOW)])
a, b = b, S("p33")
RDt("c4-fcc2", a, b, [(WASH, 340), (offp(WASH, -200, 0), 1800), (offp(WASH, -500, 0), 3200)], step=3.6, source="FCC, July 2018", highlight=US_HL, cities=[mk(WASH, "WASHINGTON", a, BLUE, "dot", 8)],
    labels=[lb(offp(WASH, -60, 50), "AGENCIES MUST REPORT FALSE ALERTS", W("p32", "report"), TEAL), lb(offp(WASH, -60, -60), "SYSTEMS MUST REJECT INVALID SIGNATURES", W("p32", "reject"), TEAL)])
a, b = S("p33"), W("p33", "by")
RDt("c4-japan", a, b, [(offp(HOKK, -200, -200), 1800), (HOKK, 1000)], step=2.6, source="Reuters, 2017-08-29; Wikipedia, J-Alert", highlight=[hl("392", WHITE, 0.06)], cities=[mk(HOKK, "HOKKAIDO", W("p33", "Hokkaido"), WHITE, "dot", 8)],
    labels=[lb(offp(HOKK, -300, 220), "JAPAN, 2017", W("p33", "Japan"), WHITE), lb(offp(HOKK, 200, -100), "A MISSILE OVER HOKKAIDO", W("p33", "missile"), RED)])
a, b = b, W("p33", "Our")
RDt("c4-jp2", a, b, [(HOKK, 900), (HOKK, 600)], step=4.6, source="Reuters, 2017-08-29; Wikipedia, J-Alert", highlight=[hl("392", WHITE, 0.06)], **TCK(a, b, 0, 120, "ALERT SPEED, BY REPORTS"), cities=[mk(HOKK, "HOKKAIDO", a, WHITE, "dot", 8)],
    labels=[lb(offp(HOKK, 100, 100), "PHONES AND SIRENS: ABOUT 1 TO 2 MINUTES", W("p33", "within"), YELLOW)])
a, b = b, S("p34")
Rg("c4-jp3", a, b, [(offp(SEA, -300, 0), 1200), (offp(SEA, -100, 0), 800)], step=4.3, highlight=US_HL, cities=[mk(SEA, "SEATTLE", a, BLUE, "dot", 8)],
   labels=[lb(offp(SEA, -350, 200), "OUR MINUTE 5: AN ASSUMPTION", W("p33", "assumption"), YELLOW), lb(offp(SEA, -350, 140), "SLOWER THAN THAT", W("p33", "slower"), WHITE)])
a, b = S("p34"), W("p34", "get")
SEAL("c4-m6", a, b, 40.0, 18.0, step=2.9, **TCK(a, b, 360, 372), labels=[lbl(SEA, 40, -0.3, 0.3, "MINUTE 6", a + 0.2, WHITE), lbl(SEA, 24, 0.25, -0.3, "OFFICIAL MESSAGE AFTER A DETONATION", W("p34", "official"), YELLOW)])
a, b = b, W("p34", "Ready.gov")
SEAL("c4-phrases", a, b, 16.0, 12.0, step=2.3, **TCK(a, b, 372, 380), labels=[lbl(SEA, 16, -0.3, 0.3, "GET INSIDE", W("p34", "get"), WHITE), lbl(SEA, 16, 0.2, 0.0, "STAY INSIDE", W("p34", "stay"), WHITE), lbl(SEA, 16, -0.3, -0.3, "STAY TUNED", W("p34", "tuned") - 0.5, WHITE)])
a, b = b, S("p35")
SEAL("c4-basement", a, b, 12.0, 8.0, step=2.9, **TCK(a, b, 380, 390), labels=[lbl(SEA, 12, -0.3, 0.3, "READY.GOV: A BASEMENT", W("p34", "basement"), TEAL), lbl(SEA, 10, 0.25, -0.3, "OR THE MIDDLE OF A LARGE BUILDING", W("p34", "middle"), TEAL)])
a, b = S("p35"), W("p35", "The")
Rg("c4-m10", a, b, [(offp(SEA, -500, 0), 1800), (offp(SEA, -250, 0), 1100)], step=3.2, **TCD(a, b, 600, 640, "UNTIL THE BURST"), ships=[flyS(a, b, 600, 640, None, 26)], highlight=US_HL, cities=[mk(SEA, "SEATTLE", a, BLUE, "target", 8)],
   labels=[lb(offp(SEA, -500, 300), "MINUTE 10: THREE MINUTES REMAIN", W("p35", "Three"), RED)],
   short={"camera": [{"t": 0, "center": [-124.9, 47.6], "widthKm": 700}, {"t": 1.6, "center": [-124.0, 47.6], "widthKm": 520}, {"t": 3.29, "center": [-123.4, 47.6], "widthKm": 380}]})
a, b = b, S("p36")
SEAL("c4-notmod", a, b, 36.0, 22.0, step=3.7, **STAT("T-03:00", "UNTIL THE BURST", 1), labels=[lbl(SEA, 36, -0.3, 0.32, "TRAFFIC: NOT MODELLED", W("p35", "traffic"), YELLOW), lbl(SEA, 36, 0.28, 0.15, "PHONE NETWORKS: NOT MODELLED", W("p35", "phone"), YELLOW),
   lbl(SEA, 36, -0.3, -0.25, "CROWDS: NOT MODELLED", W("p35", "crowds"), YELLOW), lbl(SEA, 30, 0.2, -0.33, "WE DO NOT COUNT WHO REACHES WHAT", W("p35", "count"), WHITE)])
a, b = S("p36"), W("p36", "official")
SEAL("c4-m11", a, b, 18.0, 10.0, step=3.1, **STAT("T-02:00", "UNTIL THE BURST", 1), labels=[lbl(SEA, 18, -0.3, 0.32, "MINUTES 11 AND 12", a + 0.2, WHITE), lbl(SEA, 14, 0.25, -0.3, "WHERE TO STAND", W("p36", "where"), YELLOW)])
a, b = b, S("p37")
SEAL("c4-official", a, b, 12.0, 8.0, step=3.2, **STAT("T-01:00", "UNTIL THE BURST", 1), labels=[lbl(SEA, 12, -0.3, 0.3, "A BASEMENT OR THE MIDDLE OF A LARGE BUILDING", W("p36", "basement"), TEAL), lbl(SEA, 10, 0.25, -0.3, "STAY INSIDE", W("p36", "stay"), TEAL),
   lbl(SEA, 10, -0.3, -0.3, "THE OFFICIAL LINE, NOT OURS", W("p36", "not"), WHITE)])
a, b = S("p37"), W("p37", "bursts") - 0.15
Rg("c4-m13", a, b, [(offp(SEA, -300, 0), 1000), (offp(SEA, -100, 0), 500), (SEA, 260)], step=2.2, **TCD(a, b, 780, 798, "UNTIL THE BURST"), ships=[flyS(a, b, 780, 798, None, 26)], highlight=US_HL, cities=[mk(SEA, "SEATTLE", a, BLUE, "target", 8)],
   labels=[lb(offp(SEA, -300, 150), "MINUTE 13", a + 0.3, RED)])
a, b = b, S("p38")
CT("c4-burst", a, b, "seattle", SEA, [(SEA, 12.0), (SEA, 16.0)], rings=[rk("fire", a + 0.9)], flash=a + 0.1, clock="T+13:18", clockLabel="SINCE LAUNCH", clockRate=1,
   labels=[lb(offp(SEA, -3.5, 2.4), "AIR BURST OVER DOWNTOWN", a + 0.8, WHITE), lb(offp(SEA, 2.8, -2.6), "07:43", W("p37", "Seven"), YELLOW)])

# ================================================================== Chapter 05 [SIMULATION]
a = chapter("c5-card", S("p38"), 3.7, "CHAPTER 05", "One warhead, ring by ring", "SIMULATION")
b = W("p39", "an")
CT("c5-open", a, b, "seattle", SEA, [(SEA, 8.0), (SEA, 5.0)], step=3.2, rings=[rk("fire", a - 1)], clock="T+13:20", clockLabel="SINCE LAUNCH", clockRate=1,
   labels=[lb(offp(SEA, -1.8, 1.4), "ONE WARHEAD, 100 KILOTONS", W("p39", "warhead"), WHITE)])
a, b = b, S("p40")
CT("c5-air", a, b, "seattle", SEA, [(SEA, 5.0), (SEA, 7.0)], step=3.2, rings=[rk("fire", a - 1)], clock="T+13:25", clockLabel="SINCE LAUNCH", clockRate=1,
   labels=[lb(offp(SEA, 1.8, 1.2), "AIR BURST OVER DOWNTOWN", a + 0.2, WHITE), lb(offp(SEA, -1.8, -1.4), "EVERY NUMBER: FROM THE ENGINE", W("p39", "number"), YELLOW)])
a, b = S("p40"), W("p40", "Nothing")
CT("c5-fire", a, b, "seattle", SEA, [(SEA, 3.2), (SEA, 2.0)], step=3.6, rings=[rk("fire", W("p40", "fireball"))], clock="T+13:30", clockLabel="SINCE LAUNCH", clockRate=1, labels=[lb(offp(SEA, -0.9, 0.6), "FIREBALL: ABOUT 0.4 KM", W("p40", "reaches"), WHITE)])
a, b = b, S("p41")
CT("c5-fire2", a, b, "seattle", SEA, [(SEA, 2.0), (SEA, 3.0)], step=3.2, rings=[rk("fire", a - 1)], clock="T+13:34", clockLabel="SINCE LAUNCH", clockRate=1, labels=[lb(offp(SEA, 0.8, 0.6), "NOTHING BUILT SURVIVES INSIDE", W("p40", "Nothing"), RED)])
a, b = S("p41"), W("p41", "Heavily")
CT("c5-20", a, b, "seattle", SEA, [(SEA, 3.6), (SEA, 2.4)], step=3.4, rings=[rk("fire", a - 1), rk("p20", W("p41", "twenty"))], clock="T+13:36", clockLabel="SINCE LAUNCH", clockRate=1,
   labels=[lb(offp(SEA, 0.9, 0.7), "20 PSI OUT TO ABOUT 0.6 KM", W("p41", "six"), ORANGE)])
a, b = b, S("p42")
CT("c5-20b", a, b, "seattle", SEA, [(SEA, 2.4), (SEA, 3.4)], step=3.4, rings=[rk("fire", a - 1), rk("p20", a - 1)], clock="T+13:42", clockLabel="SINCE LAUNCH", clockRate=1,
   labels=[lb(offp(SEA, -0.9, 0.7), "HEAVY CONCRETE BUILDINGS FAIL", W("p41", "Heavily"), YELLOW)])
a, b = S("p42"), W("p42", "That")
CT("c5-5", a, b, "seattle", SEA, [(SEA, 6.0), (SEA, 4.2), (SEA, 5.5)], step=3.6, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", W("p42", "five"))], clock="T+13:46", clockLabel="SINCE LAUNCH", clockRate=1,
   labels=[lb(offp(SEA, -1.8, 1.4), "5 PSI OUT TO ABOUT 3 KM", W("p42", "three"), RED), lb(offp(SEA, 1.6, -1.4), "COLLAPSES MOST HOUSES", W("p42", "collapse"), YELLOW)])
a, b = b, S("p43")
CT("c5-area", a, b, "seattle", SEA, [(SEA, 5.5), (SEA, 8.0)], step=3.0, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1)], clock="T+13:55", clockLabel="SINCE LAUNCH", clockRate=1,
   zones=[zn(circ(SEA, FX["psi5_km"]), W("p42", "covers"), RED, None, 0.22, False, 2.4, True)], labels=[lb(offp(SEA, 1.8, -1.8), "ABOUT 31 KM² INSIDE", W("p42", "thirty-one"), RED)])
a, b = S("p43"), W("p43", "The")
CT("c5-burns", a, b, "seattle", SEA, [(SEA, 7.0), (SEA, 5.0)], step=3.2, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", W("p43", "reach"))], clock="T+14:00", clockLabel="SINCE LAUNCH", clockRate=1,
   labels=[lb(offp(SEA, 1.8, 1.8), "THIRD-DEGREE BURNS: ABOUT 4 KM", W("p43", "burns"), AMBER)])
a, b = b, S("p44")
CT("c5-light", a, b, "seattle", SEA, [(SEA, 5.0), (SEA, 9.0)], step=3.0, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", a - 1)], clock="T+14:05", clockLabel="SINCE LAUNCH", clockRate=1,
   labels=[lb(offp(SEA, -2.4, 1.8), "THE LIGHT ARRIVES FIRST", W("p43", "light"), WHITE), lb(offp(SEA, 2.4, -2.0), "THE BLAST FOLLOWS AFTER", W("p43", "blast"), ORANGE)])
a, b = S("p44"), W("p44", "and", 2)
CT("c5-1psi", a, b, "seattle", SEA, [(SEA, 9.0), (SEA, 14.0), (SEA, 12.0)], step=2.7, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", a - 1), rk("p1", W("p44", "one"))], clock="T+14:10", clockLabel="SINCE LAUNCH", clockRate=1,
   labels=[lb(offp(SEA, 3.5, 2.8), "1 PSI OUT TO ABOUT 8.5 KM", W("p44", "eight"), TEAL)])
a, b = b, S("p45")
CT("c5-glass", a, b, "seattle", SEA, [(SEA, 17.0), (SEA, 20.0)], step=2.7, rings=ring_all(a - 1), clock="T+14:20", clockLabel="SINCE LAUNCH", clockRate=1, labels=[lb(offp(SEA, -4.0, -3.0), "WINDOWS BREAK, THE GLASS FLIES", W("p44", "windows"), WHITE)])
a, b = S("p45"), W("p45", "lie")
CT("c5-take", a, b, "seattle", SEA, [(SEA, 20.0), (SEA, 22.0)], step=4.1, rings=ring_all(a - 1), clock="T+14:25", clockLabel="SINCE LAUNCH", clockRate=1, labels=[lb(offp(SEA, -3.5, 2.8), "READY.GOV: TAKE COVER", W("p45", "take"), YELLOW)])
a, b = b, W("p45", "and")
CT("c5-face", a, b, "seattle", SEA, [(SEA, 22.0), (SEA, 19.0)], step=3.2, rings=ring_all(a - 1), clock="T+14:30", clockLabel="SINCE LAUNCH", clockRate=1, labels=[lb(offp(SEA, -2.5, 2.0), "LIE FACE DOWN: PROTECT EXPOSED SKIN", W("p45", "face"), YELLOW)])
a, b = b, W("p45", "A")
CT("c5-inside", a, b, "seattle", SEA, [(SEA, 19.0), (SEA, 22.0)], step=3.3, rings=ring_all(a - 1), clock="T+14:35", clockLabel="SINCE LAUNCH", clockRate=1, labels=[lb(offp(SEA, -3.0, 2.4), "GO INSIDE AFTER THE SHOCK WAVE PASSES", W("p45", "inside"), YELLOW)])
a, b = b, W("p45", "and", 2)
CT("c5-out5", a, b, "seattle", SEA, [(SEA, 22.0), (SEA, 20.0)], step=3.0, rings=ring_all(a - 1), clock="T+14:40", clockLabel="SINCE LAUNCH", clockRate=1,
   cities=[mk(offp(SEA, 2.0, 1.2), "OUTDOORS: 5 PSI RING", W("p45", "outdoors"), RED, "target", 8)])
a, b = b, W("p45", "are")
CT("c5-in1", a, b, "seattle", SEA, [(SEA, 20.0), (SEA, 24.0)], step=3.0, rings=ring_all(a - 1), clock="T+14:43", clockLabel="SINCE LAUNCH", clockRate=1,
   cities=[mk(offp(SEA, 2.0, 1.2), None, a - 1, RED, "target", 8), mk(offp(SEA, -5.5, -3.0), "INDOORS: 1 PSI RING", W("p45", "indoors"), TEAL, "target", 8)])
a, b = b, S("p46")
CT("c5-diff", a, b, "seattle", SEA, [(SEA, 24.0), (SEA, 30.0)], step=4.5, rings=ring_all(a - 1), clock="T+14:46", clockLabel="SINCE LAUNCH", clockRate=1,
   cities=[mk(offp(SEA, 2.0, 1.2), None, a - 1, RED, "target", 8), mk(offp(SEA, -5.5, -3.0), None, a - 1, TEAL, "target", 8)], labels=[lb(offp(SEA, 0, 8.0), "VERY DIFFERENT PLACES", W("p45", "very"), YELLOW)])
a, b = S("p46"), W("p46", "The")
CT("c5-geom", a, b, "seattle", SEA, [(SEA, 26.0), (SEA, 20.0)], step=3.2, rings=ring_all(a - 1), clock="T+15:00", clockLabel="SINCE LAUNCH", clockRate=1, labels=[lb(offp(SEA, 0, 5.5), "THESE RINGS ARE GEOMETRY", W("p46", "geometry"), WHITE)])
a, b = b, W("p46", "There")
CT("c5-min", a, b, "seattle", SEA, [(SEA, 20.0), (SEA, 26.0)], step=3.9, rings=ring_all(a - 1), clock="T+15:04", clockLabel="SINCE LAUNCH", clockRate=1, labels=[lb(offp(SEA, 0, 5.5), "THE MINUTES DECIDE WHO IS WHERE", W("p46", "decide"), YELLOW)])
a, b = b, S("p47")
CT("c5-nostudy", a, b, "seattle", SEA, [(SEA, 26.0), (SEA, 34.0), (SEA, 28.0)], step=3.8, rings=ring_all(a - 1), clock="T+15:08", clockLabel="SINCE LAUNCH", clockRate=1,
   labels=[lb(offp(SEA, -4.0, 7.0), "NO PUBLISHED STUDY FOR THIS CITY AND YIELD", W("p46", "published"), YELLOW), lb(offp(SEA, 4.0, -7.0), "SO: NO DEATH TOLL", W("p46", "death"), RED)])
a, b = S("p47"), S("p48")
CT("c5-same", a, b, "seattle", SEA, [(SEA, 28.0), (SEA, 20.0), (SEA, 26.0)], step=2.7, rings=ring_all(a - 1), clock="T+15:20", clockLabel="SINCE LAUNCH", clockRate=1,
   labels=[lb(offp(SEA, -4.0, 5.0), "13 MINUTES OF WARNING", W("p47", "thirteen"), TEAL), lb(offp(SEA, 4.0, -5.0), "OR NONE: THE SAME RINGS", W("p47", "none"), RED)])
a, b = S("p48"), S("p49")
CT("c5-fade", a, b, "seattle", SEA, [(SEA, 22.0), (SEA, 44.0)], step=3.7, rings=ring_all(a - 1), clock="T+15:30", clockLabel="SINCE LAUNCH", clockRate=1,
   labels=[lb(offp(SEA, 0, 9.0), "THE LIGHT FADES", a + 0.2, WHITE), lb(offp(SEA, 0, -10.0), "WHAT HAS STOPPED WORKING?", W("p48", "stopped"), YELLOW)])

# ================================================================== Chapter 06 [SIMULATION]
a = chapter("c6-card", S("p49"), 3.7, "CHAPTER 06", "The day after", "SIMULATION")
DA = {"clock": "DAY 01", "clockLabel": "THE DAY AFTER", "clockRate": 0}
b = W("p49", "six")
CT("c6-circle", a, b, "seattle", SEA, [(SEA, 14.0), (SEA, 9.0), (SEA, 8.0)], step=3.2, rings=[rk("p5", a - 1)], zones=[zn(circ(SEA, FX["psi5_km"]), W("p49", "circle"), RED, None, 0.28, False, 3, True)], **DA,
   labels=[lb(offp(SEA, -3.0, 2.6), "A CIRCLE ABOUT 3 KM OUT", W("p49", "circle"), RED)])
a, b = b, S("p50")
CT("c6-ring", a, b, "seattle", SEA, [(SEA, 12.0), (SEA, 20.0)], step=3.7, rings=[rk("p5", a - 1), rk("p1", W("p49", "ring"))], zones=[zn(circ(SEA, FX["psi5_km"]), a - 1, RED, None, 0.28, False, 3, True)], **DA,
   labels=[lb(offp(SEA, -3.5, 3.0), "6 KM ACROSS", a + 0.2, RED), lb(offp(SEA, 3.0, -5.0), "OUT TO 8.5 KM: WINDOWS GONE", W("p49", "windows"), TEAL)])
a, b = S("p50"), W("p50", "We")
SEAL("c6-fallout", a, b, 30.0, 40.0, step=3.9, rings=[rk("p5", a - 1)], **DA, labels=[lbl(SEA, 30, -0.3, 0.32, "AIR BURST: LITTLE LOCAL FALLOUT", W("p50", "little"), YELLOW), lbl(SEA, 30, 0.25, -0.3, "THE ENGINE SAYS", W("p50", "engine"), WHITE)])
a, b = b, W("p50", "Ready.gov")
Rg("c6-wind", a, b, [(offp(SEA, 40, 40), 200), (offp(SEA, 70, 70), 300)], step=3.0, highlight=US_HL, **DA, zones=[zn(circ(SEA, FX["psi5_km"]), a, RED, None, 0.28, False, 3, True)],
   plume={"at": SEA, "bearing": 45, "lengthKm": 40, "widthKm": 8, "t0": W("p50", "carry"), "t1": b + 5, "color": ORANGE, "label": "THIN PLUME"},
   labels=[lb(offp(SEA, -50, 40), "WIND FROM THE SOUTH-WEST: OUR ASSUMPTION", W("p50", "wind"), YELLOW), lb(offp(SEA, 80, -20), "TO THE NORTH-EAST, INLAND", W("p50", "north-east"), WHITE)])
a, b = b, W("p50", "before")
Rg("c6-ten", a, b, [(offp(SEA, 60, 60), 280), (offp(SEA, 70, 70), 220)], step=2.6, highlight=US_HL, **STAT("T+10:00", "READY.GOV: SHELTER BEFORE FALLOUT"), zones=[zn(circ(SEA, FX["psi5_km"]), a - 1, RED, None, 0.28, False, 3, True)],
   plume={"at": SEA, "bearing": 45, "lengthKm": 40, "widthKm": 8, "t0": 0.0, "t1": a, "color": ORANGE, "label": "THIN PLUME"}, labels=[lb(offp(SEA, -40, 40), "10 MINUTES OR MORE TO FIND SHELTER", W("p50", "ten"), YELLOW)])
a, b = b, S("p51")
Rg("c6-arrives", a, b, [(offp(SEA, 70, 70), 220), (offp(SEA, 100, 100), 350)], step=3.0, highlight=US_HL, **DA, zones=[zn(circ(SEA, FX["psi5_km"]), a - 1, RED, None, 0.28, False, 3, True)],
   plume={"at": SEA, "bearing": 45, "lengthKm": 40, "widthKm": 8, "t0": 0.0, "t1": a, "color": ORANGE, "label": "THIN PLUME"}, labels=[lb(offp(SEA, 70, -30), "BEFORE FALLOUT ARRIVES", W("p50", "arrives"), RED)])
a, b = S("p51"), W("p51", "moving")
SEAL("c6-dil1", a, b, 24.0, 16.0, step=4.0, rings=ring_all(a - 1), **DA, labels=[lbl(SEA, 24, -0.3, 0.32, "ONE LIVERMORE MODEL", W("p51", "Livermore"), WHITE), lbl(SEA, 20, 0.25, -0.3, "MICHAEL DILLON, 2014", W("p51", "Michael"), YELLOW)])
a, b = b, W("p51", "Stanford's")
SEAL("c6-dil2", a, b, 16.0, 26.0, step=4.0, rings=ring_all(a - 1), **DA, cities=[mk(offp(SEA, -2.0, 1.0), "POOR SHELTER", a + 0.3, RED, "dot", 8), mk(offp(SEA, 4.0, 5.0), "BETTER SHELTER", W("p51", "better"), TEAL, "base", 8)],
     lines=[ln(offp(SEA, -2.0, 1.0), offp(SEA, 4.0, 5.0), W("p51", "within"), W("p51", "within") + 1.6, TEAL, "BY ABOUT 30 MINUTES", True, 3)])
a, b = b, W("p51", "It")
SEAL("c6-wein", a, b, 26.0, 20.0, step=3.6, rings=ring_all(a - 1), **DA, labels=[lbl(SEA, 24, -0.3, 0.32, "STANFORD'S LAWRENCE WEIN", a + 0.1, WHITE), lbl(SEA, 22, 0.25, -0.3, "DISAGREED", W("p51", "disagreed"), RED)])
a, b = b, S("p52")
SEAL("c6-disputed", a, b, 20.0, 12.0, step=4.0, rings=ring_all(a - 1), **DA, labels=[lbl(SEA, 20, -0.3, 0.3, "A DISPUTED MODEL, NOT ADVICE", W("p51", "disputed"), YELLOW)])
a, b = S("p52"), W("p52", "Stay")
SEAL("c6-shelters", a, b, 14.0, 9.0, step=3.9, **DA, labels=[lbl(SEA, 14, -0.3, 0.3, "READY.GOV: SHELTERS THAT WORK", a + 0.2, WHITE), lbl(SEA, 12, 0.25, 0.1, "BRICK AND CONCRETE BUILDINGS", W("p52", "brick"), TEAL), lbl(SEA, 12, -0.25, -0.1, "UNDERGROUND GARAGES", W("p52", "underground"), TEAL),
   lbl(SEA, 12, 0.25, -0.3, "SUBWAYS", W("p52", "subways"), TEAL)])
a, b = b, S("p53")
SEAL("c6-stay", a, b, 9.0, 14.0, step=3.0, **DA, labels=[lbl(SEA, 10, -0.3, 0.3, "STAY INSIDE FOR 24 HOURS", W("p52", "twenty-four"), YELLOW), lbl(SEA, 12, 0.25, -0.3, "TURN OFF AIR HANDLING", W("p52", "air"), WHITE)])
a, b = S("p53"), W("p53", "Food")
num("c6-clothes", a, b, "90%", "of radioactive material can come off with outer clothing", "Ready.gov", TEAL, "SIMULATION", countTo=90, suffix="%", source="Ready.gov")
a, b = b, S("p54")
stamp("c6-food", a, b, "FOOD INDOORS IS SAFE TO EAT", "Ready.gov", TEAL, "SIMULATION", source="Ready.gov")
a, b = S("p54"), W("p54", "That")
SEAL("c6-lll", a, b, 30.0, 20.0, step=3.1, rings=ring_all(a - 1), **DA, labels=[lbl(SEA, 30, -0.3, 0.32, "LIVERMORE RESEARCHERS:", a + 0.1, WHITE), lbl(SEA, 26, 0.25, -0.3, "EARLY SHELTERING REDUCES CASUALTIES", W("p54", "early"), TEAL)])
a, b = b, S("p55")
SEAL("c6-theirs", a, b, 20.0, 30.0, step=3.9, rings=ring_all(a - 1), **DA, labels=[lbl(SEA, 24, -0.3, 0.3, "THEIR FINDING, NOT OURS FOR SEATTLE", W("p54", "not"), YELLOW)])
a, b = S("p55"), S("p56")
SEAL("c6-notmodelled", a, b, 40.0, 90.0, step=4.5, **DA, rings=[rk("p1", a - 1)], labels=[lbl(SEA, 40, -0.3, 0.33, "PHONE ALERTS", a + 0.1, YELLOW), lbl(SEA, 40, 0.3, 0.18, "EMERGENCY CALLS", W("p55", "emergency"), YELLOW), lbl(SEA, 40, -0.3, -0.05, "HOSPITAL LOADS", W("p55", "hospital"), YELLOW),
   lbl(SEA, 40, 0.3, -0.2, "THE NEXT CHANGES ON A REAL MAP", W("p55", "next"), WHITE), lbl(SEA, 40, -0.2, -0.35, "NOT MODELLED", W("p55", "engine"), RED)])
a, b = S("p56"), W("p56", "get")
Rg("c6-warning", a, b, [(PC, 4800), (offp(PC, 300, 0), 4000)], step=3.0, **STAT("T-13:18", "THE WARNING", 0), cities=[mk(SEA, "SEATTLE", a, BLUE, "target", 8), mk(LAUNCH, None, a, WHITE, "sub", 8)], lines=[ln(LAUNCH, SEA, a + 0.2, a + 1.8, YELLOW, "13 MINUTES", False, 3)],
   labels=[lb(offp(PC, 0, -800), "THE WARNING: 13 MINUTES", W("p56", "thirteen"), YELLOW), lb(offp(PC, 0, 800), "THEN THREE PHRASES", W("p56", "instruction"), WHITE)])
a, b = b, S("p57")
SEAL("c6-phrases", a, b, 40.0, 14.0, step=3.1, **DA, labels=[lbl(SEA, 40, -0.3, 0.3, "GET INSIDE", W("p56", "get"), WHITE), lbl(SEA, 28, 0.2, 0.0, "STAY INSIDE", W("p56", "stay"), WHITE), lbl(SEA, 20, -0.25, -0.3, "STAY TUNED", W("p56", "tuned") - 0.5, YELLOW)])

# ------------------------------------------------------------------ End slate
add(id="end", type="endslate", start=round(S("p57"), 3), end=END, tag="", title="Next scenario", line="Russia seals the Baltic Sea: the Gulf of Finland and the Danish straits.")

# ------------------------------------------------------------------ audio plan and output
b0 = max(0.0, round(min(FL - 0.3, W("p02", "simulation") - 0.3), 2))
flash_ts = [s["start"] + s["flashT"] + 0.1 for s in shots if s.get("flashT") is not None] + [s["start"] + s["burst"]["t"] + 0.1 for s in shots if "burst" in s and s["burst"]["t"] >= 0]
booms = sorted(round(t, 2) for t in flash_ts)
episode = {"slug": EP.name, "fps": 60, "width": 1920, "height": 1080, "durationSeconds": END,
           "banner": {"start": b0, "end": round(b0 + 3.0, 2)},
           "musicPlan": [
               {"src": "bed_tense.mp3", "from": 0, "to": S("p05") + 1, "loop": [3, 92], "gain_db": -14},
               {"src": "bed.mp3", "from": S("p05") - 1, "to": S("p21") + 1, "loop": [2, 174], "gain_db": -17},
               {"src": "bed_tense.mp3", "from": S("p21") - 1, "to": END, "loop": [3, 92], "gain_db": -14},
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
