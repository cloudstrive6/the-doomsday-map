"""Director pass for episode 026: builds episode.json from narration/timing.json, words.json and scenario.computed.json.
Run from the studio root:  python -m studio shotlist 026-poland-rzeszow-first-sixty-minutes
Payoff first: the 10 kt air burst over Rzeszow-Jasionka at about 4 s (flash on "nuclear", under the banner), then the
run-up (one Iskander-M, 3.8 minutes), the hub, how long NATO takes, the trigger, the first sixty minutes, the rings
(city file rzeszow-jasionka, detail about 12 km, so the 1 psi ring at 3.9 km is shown at 26 km wide at most) and the day after.
Actors: Russia and Belarus amber, Ukraine teal, NATO and Poland blue, the missile red; red only for strikes and SIMULATION.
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
FX = ST["iskander-rzeszow"]["effects"]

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
GZ = [ST["iskander-rzeszow"]["target_lon"], ST["iskander-rzeszow"]["target_lat"]]
LAU = [ST["iskander-rzeszow"]["launch_lon"], ST["iskander-rzeszow"]["launch_lat"]]
FL_S = ST["iskander-rzeszow"]["flight_min"] * 60          # 228 story seconds
BREST, MINSK, MOSC = [23.66, 52.09], [27.56, 53.9], [37.62, 55.75]
WAR, LUB, RZ, LVIV, PRZ = [21.01, 52.23], [22.57, 51.25], [21.999, 50.041], [24.03, 49.84], [23.93, 50.80]
BRU, BER, PAR, LON, WASH = [4.35, 50.85], [13.4, 52.52], [2.35, 48.86], [-0.13, 51.51], [-77.04, 38.9]
BORDER = offp(GZ, 75, -8)
HLP, HLU, HLB, HLR = [hl("616", BLUE, 0.10)], [hl("804", TEAL, 0.10)], [hl("112", AMBER, 0.10)], [hl("643", AMBER, 0.08)]
HLPU = HLP + HLU
HLALL = HLP + HLU + HLB
HLEU = HLALL + HLR
LEG = [{"text": "POLAND AND NATO", "color": BLUE}, {"text": "UKRAINE", "color": TEAL}, {"text": "RUSSIA AND BELARUS", "color": AMBER}]
CPL = [cl("616", "POLAND", BLUE)]
CALL = [cl("616", "POLAND", BLUE), cl("804", "UKRAINE", TEAL), cl("112", "BELARUS", AMBER)]
SRC_A2 = "Polish defence ministry; Al Jazeera, 21 November 2026 (research.md A2, A3)"
SRC_A4 = "Defense One, 2023; Defense News, 2025 (research.md A4 to A7)"
SRC_A14 = "RUSI, 18 November 2025; FT via Moscow Times, 2025 (research.md A14)"
SRC_NATO = "NATO Article 4 timeline; North Atlantic Treaty text (research.md A20, A21, B2)"


def MC(t0, t1, s0, s1):
    """clock function: story seconds s0 at video t0 to s1 at t1; returns fn(a, b) -> clock dict for a shot [a, b]"""
    def f(a, b, label="SINCE LAUNCH"):
        sa = s0 + (s1 - s0) * (a - t0) / (t1 - t0)
        v = int(round(sa))
        return {"clock": f"T+{v // 3600:02d}:{(v % 3600) // 60:02d}" if v >= 3600 else f"T+{v // 60:02d}:{v % 60:02d}", "clockLabel": label, "clockRate": round((s1 - s0) / (t1 - t0), 2)}
    return f


def CD(a, b, s0, s1, label="UNTIL THE BURST"):
    r0 = int(round(FL_S - s0))
    return {"clock": f"T-{r0 // 60:02d}:{r0 % 60:02d}", "clockLabel": label, "clockRate": round((s1 - s0) / (b - a), 2)}


def circ_gz(km):
    return circ(GZ, km)


def OPEN(sid, a, b, w0, w1, rings=(), step=4.0, flash=None, mid=None, **kw):
    pts = [(GZ, w0), (GZ, w1)] if mid is None else [(GZ, w0), (GZ, mid), (GZ, w1)]
    CT(sid, a, b, "rzeszow-jasionka", GZ, pts, rings=rings, flash=flash, step=step, **kw)


def ring_all(t):
    return [rk(k, t) for k in ("fire", "p20", "p5", "b", "p1")]


def CTt(sid, a, b, pts, **kw):
    CT(sid, a, b, "rzeszow-jasionka", GZ, pts, **kw)


RGt = lambda sid, a, b, pts, step=4.0, **kw: RG(sid, a, b, pts, step, **kw)
FLY = lambda a, b, T0, T1, label=None, size=26: ship([lerp(LAU, GZ, max(0, (a - T0) / (T1 - T0))), lerp(LAU, GZ, min(1, (b - T0) / (T1 - T0)))], max(a, T0), min(b, T1), "pla", RED, label, size, t=max(a, T0) + 0.02)

# ================================================================== Cold open [SIMULATION]
FLT = round(W("p01", "nuclear") + 0.05, 2)
a, b = 0.0, FLT
RG("open-run", a, b, [([23.3, 51.15], 760), ([23.0, 50.9], 600), ([22.5, 50.5], 480)], step=1.4, tag="SIMULATION", **CD(a, b, 0, FL_S), highlight=HLALL,
   ships=[ship([lerp(LAU, GZ, 0.0), lerp(LAU, GZ, 0.97)], 0.05, b, "pla", RED, "ISKANDER-M", 28, t=0.05)],
   cities=[mk(GZ, "RZESZOW-JASIONKA", 0.1, RED, "target", 8), mk(WAR, "WARSAW", 0.3, BLUE, "dot", 8), mk(LUB, "LUBLIN", 0.5, BLUE, "dot", 8)],
   countryLabels=[cl("112", "BELARUS", AMBER), cl("804", "UKRAINE", TEAL)])
a, b = FLT, S("p02")
RG("open-flash", a, b, [(GZ, 420), (GZ, 300), (GZ, 200)], step=1.5, tag="SIMULATION", clock="T+03:48", clockLabel="THE BURST", clockRate=1, highlight=HLALL,
   burst={"at": GZ, "t": a + 0.12, "km": 14, "fade": 7},
   rings=[rg(GZ, 14, a + 0.9, WHITE, "FIREBALL (NOT TO SCALE)", False)],
   labels=[lb(offp(GZ, 0, 40), "10 KT AIR BURST (SIMULATED)", a + 0.8, WHITE), lb(offp(GZ, 70, -20), "UKRAINE, 75 KM", a + 1.8, TEAL)], countryLabels=[cl("804", "UKRAINE", TEAL)])
a, b = b, S("p03")
RG("open-notreal", a, b, [(GZ, 220), (offp(GZ, 20, 30), 380), (offp(GZ, 60, 80), 640)], step=2.8, tag="SIMULATION", clock="T+03:53", clockLabel="THE BURST", clockRate=1, highlight=HLALL,
   burst={"at": GZ, "t": a - 5.0, "km": 14, "fade": 9},
   cities=[mk(GZ, "RZESZOW-JASIONKA", a + 0.3, RED, "target", 8)], labels=[lb(offp(GZ, -90, 90), "IT HAS NOT HAPPENED", W("p02", "not"), YELLOW), lb(offp(GZ, 110, -80), "SIMULATION", a + 1.0, RED)])
# p03: the launch, four minutes earlier
a, b = S("p03"), W("p03", "truck")
RG("open-brest", a, b, [([22.0, 51.6], 900), (offp(LAU, -50, -40), 560), (offp(LAU, -30, -20), 420)], step=2.4, tag="SIMULATION", **CD(a, b, 0, 0), caption="Four minutes earlier.", highlight=HLALL,
   cities=[mk(BREST, "BREST", a + 0.3, AMBER, "dot", 8), mk(LAU, "LAUNCH SITE (SIMULATED)", W("p03", "forest"), AMBER, "base", 8)], countryLabels=[cl("112", "BELARUS", AMBER)])
a, b = b, W("p03", "Its")
RG("open-truck", a, b, [(offp(LAU, -60, -60), 640), (offp(LAU, -30, -30), 480), (offp(LAU, 0, 0), 360)], step=2.2, tag="SIMULATION", **CD(a, b, 0, 0), highlight=HLALL,
   cities=[mk(LAU, "FOREST CLEARING", a + 0.2, AMBER, "base", 8)], labels=[lb(offp(LAU, 40, 30), "EIGHT-WHEELED LAUNCHER", W("p03", "eight"), AMBER)])
a, b = b, S("p04")
T0 = W("p03", "One")
RG("open-rise", a, b, [(offp(LAU, 20, 10), 190), (offp(LAU, -30, -40), 330), (offp(LAU, -60, -90), 450)], step=1.6, tag="SIMULATION", **CD(a, b, 0, 20), highlight=HLALL,
   ships=[FLY(a, b, T0, S("p04") + 8, "ONE MISSILE RISES", 26)], cities=[mk(LAU, None, a, AMBER, "base", 8)], labels=[lb(offp(LAU, 80, 50), "ROOF OPENS", W("p03", "roof"), WHITE)])
a, b = S("p04"), W("p04", "So")
RG("open-oc", a, b, [(offp(GZ, 20, 80), 620), (offp(WAR, 40, -60), 520)], step=2.2, tag="SIMULATION", highlight=HLALL, **CD(a, b, 20, 70),
   ships=[FLY(a, b, T0, S("p04") + 8 + 2.0, None, 26)], cities=[mk(WAR, "OPERATIONAL COMMAND", a + 0.4, BLUE, "dot", 8), mk(GZ, None, a, RED, "target", 8)], labels=[lb(offp(WAR, 120, -100), "TRACKS IT IN REAL TIME", W("p04", "real"), WHITE)])
a, b = b, W("p04", "sixty")
RG("open-question", a, b, [(offp(GZ, -80, 150), 1300), (offp(GZ, -200, 250), 1900)], step=2.0, tag="SIMULATION", highlight=HLALL,
   cities=[mk(GZ, None, a, RED, "target", 8)], labels=[lb(offp(GZ, -250, 300), "THE QUESTION WE ANSWER", W("p04", "question"), YELLOW)])
a, b = b, S("p05")
RG("open-sixty", a, b, [(offp(GZ, -400, 200), 2600), (offp(GZ, -900, 100), 3200), (offp(BRU, 700, 0), 2600)], step=2.4, tag="SIMULATION", highlight=HLEU,
   cities=[mk(GZ, "RZESZOW", a, RED, "target", 8), mk(BRU, "NATO, BRUSSELS", a + 0.6, BLUE, "dot", 8)],
   labels=[lb(offp(BRU, 900, 250), "60 MINUTES: WHAT CAN NATO DO?", W("p04", "NATO"), YELLOW)])

# ================================================================== Chapter 01 [REAL DATA]
a = chapter("c1-card", S("p05"), 3.7, "CHAPTER 01", "The hub", "REAL DATA")
b = W("p05", "It")
CTt("c1-airport", a, b, [(offp(GZ, 0, -3.5), 20), (offp(GZ, 0, -3.0), 15)], step=2.4, tag="REAL DATA", source=SRC_A4,
    labels=[fl(GZ, 0.0, 0.14, 15, "RZESZOW-JASIONKA AIRPORT", a + 0.3, WHITE), fl(RZ, 0.0, -0.1, 15, "RZESZOW CITY, 8 KM SOUTH", W("p05", "city"), BLUE)])
a, b = b, W("p05", "wide-body")
CTt("c1-runway", a, b, [(GZ, 7.0), (GZ, 5.0)], step=2.4, tag="REAL DATA", source=SRC_A4, labels=[fl(GZ, 0.0, 0.3, 6, "3,200 M RUNWAY", a + 0.4, WHITE), fl(GZ, -0.2, -0.3, 6, "ONE OF POLAND'S LONGEST", W("p05", "longest"), YELLOW)])
a, b = b, S("p06")
RG("c1-jets", a, b, [(offp(GZ, -100, 60), 420), (offp(GZ, -60, 20), 300)], step=2.5, tag="REAL DATA", source=SRC_A4, highlight=HLPU, caption="Wide-body cargo jets, since 2022.",
   ships=[ship([offp(GZ, -230, 80 + 25 * i), offp(GZ, -8, 2)], a + 0.2 + 0.5 * i, b - 0.2, "cargo", BLUE, "CARGO JETS" if i == 0 else None, 20, t=a + 0.2 + 0.5 * i) for i in range(3)],
   cities=[mk(GZ, "RZESZOW-JASIONKA", a, BLUE, "base", 8)])
a, b = S("p06"), W("p06", "border")
RG("c1-trucks", a, b, [(offp(GZ, 30, -5), 260), (offp(GZ, 40, -5), 330)], step=2.2, tag="REAL DATA", source=SRC_A4, highlight=HLPU, countryLabels=[cl("804", "UKRAINE", TEAL)],
   ships=[ship([GZ, BORDER], W("p06", "goes"), W("p06", "about"), "cargo", BLUE, "EQUIPMENT TRUCKS", 20)], cities=[mk(GZ, "HUB", a + 0.2, BLUE, "base", 8)])
a, b = b, W("p06", "Poland's")
RG("c1-75", a, b, [(offp(GZ, 40, -5), 330), (offp(GZ, 50, -5), 240)], step=2.4, tag="REAL DATA", source=SRC_A4, highlight=HLPU, countryLabels=[cl("804", "UKRAINE", TEAL)],
   lines=[ln(GZ, BORDER, a + 0.2, a + 1.8, YELLOW, "ABOUT 75 KM", False, 3)], cities=[mk(GZ, None, a, BLUE, "base", 8), mk(BORDER, "BORDER", a + 1.8, TEAL, "dot", 8)])
a, b = b, W("p06", "ninety")
RG("c1-share", a, b, [(offp(GZ, 100, 40), 700), (offp(GZ, 50, 20), 520)], step=2.6, tag="REAL DATA", source=SRC_A4, highlight=HLPU,
   labels=[lb(offp(GZ, -20, 100), "POLAND'S DEFENCE MINISTRY DATA", a + 0.2, WHITE)], cities=[mk(GZ, None, a, BLUE, "base", 8)])
a, b = b, min(W("p06", "ninety") + 3.8, W("p06", "Other") - 0.3)
num("c1-90", a, b, "90 TO 95%", "of Western equipment for Ukraine", "Polish defence ministry data", BLUE, "REAL DATA", source="Defense News, January 2025 (research.md A5)")
a, b = b, W("p06", "eighty") + 0.4
RG("c1-other", a, b, [(offp(GZ, 40, 0), 800), (offp(GZ, 100, 0), 1200)], step=2.0, tag="REAL DATA", source=SRC_A4, highlight=HLPU, labels=[lb(offp(GZ, 150, 140), "OTHER REPORTS", W("p06", "Other"), WHITE)])
a, b = b, S("p07")
num("c1-80", a, b, "80%+", "of all aid crosses Poland", "other reports, 2026", BLUE, "REAL DATA", source="Euronews, 6 October 2026 (research.md A5)")
a, b = S("p07"), W("p07", "Patriot")
CTt("c1-guarded", a, b, [(GZ, 14), (GZ, 10)], step=2.4, tag="REAL DATA", source=SRC_A4, labels=[fl(GZ, 0.0, 0.25, 12, "THE HUB IS GUARDED", a + 0.4, BLUE)])
a, b = b, W("p07", "crewed")
CTt("c1-patriot", a, b, [(offp(GZ, 0.4, 0), 6.5), (offp(GZ, 0.4, 0), 4.5)], step=2.2, tag="REAL DATA", source=SRC_A4, labels=[fl(GZ, 0.05, 0.28, 5, "PATRIOT BATTERIES", a + 0.2, BLUE), fl(GZ, -0.15, -0.3, 5, "BESIDE THE RUNWAY SINCE 2022", W("p07", "since"), YELLOW)])
a, b = b, S("p08")
CTt("c1-crews", a, b, [(GZ, 5.0), (GZ, 8.0)], step=2.4, tag="REAL DATA", source=SRC_A4, labels=[fl(GZ, 0.0, 0.3, 6.5, "ROTATING ALLIED CREWS", a + 0.3, BLUE)])
a, b = S("p08"), W("p08", "This")
RG("c1-remember", a, b, [(offp(GZ, -20, 120), 650), (offp(GZ, 0, 40), 500)], step=2.4, tag="SIMULATION", **MC(S("p08"), S("p10"), 20, 30)(S("p08"), b, "SINCE LAUNCH"), highlight=HLALL,
   ships=[FLY(a, b, a - 1, b + 6, "THE MISSILE FROM THE FOREST", 26)], cities=[mk(GZ, None, a, RED, "target", 8)])
a, b = b, S("p09")
CTt("c1-going", a, b, [(GZ, 9.0), (GZ, 5.0)], step=2.4, tag="SIMULATION", clock="T+03:30", clockLabel="SINCE LAUNCH", clockRate=1, flash=None, rings=[{"at": GZ, "km": 0.8, "color": RED, "label": "WHERE IT IS GOING", "t": 0.3, "dashed": False, "angle": 300}])
a, b = S("p09"), W("p09", "November")
RG("c1-watched", a, b, [(offp(GZ, 0, 30), 280), (offp(GZ, 0, 0), 200)], step=2.0, tag="REAL DATA", source=SRC_A2, highlight=HLPU, cities=[mk(GZ, "RZESZOW-JASIONKA", a, BLUE, "base", 8)],
   labels=[lb(offp(GZ, 0, 40), "KEPT UNDER WATCH", a + 0.3, WHITE)])
a, b = b, W("p09", "Nobody")
RG("c1-nov", a, b, [(GZ, 330), (offp(GZ, 20, 10), 250), (offp(GZ, 20, 10), 360)], step=2.6, tag="REAL DATA", source=SRC_A2, caption="November 2026.", highlight=HLPU, countryLabels=[cl("804", "UKRAINE", TEAL)],
   rings=[rg(GZ, 75, W("p09", "seventy"), YELLOW, "70 TO 80 KM FROM THE RUNWAY", True)], cities=[mk(GZ, "RUNWAY", a, BLUE, "base", 8)],
   labels=[lb(offp(GZ, -60, 90), "2 MISSILES AND A DRONE FELL", W("p09", "missiles"), RED)])
a, b = b, S("p10")
RG("c1-asked", a, b, [(offp(GZ, -400, 150), 2000), (offp(GZ, -1200, 100), 2800)], step=2.4, tag="REAL DATA", source=SRC_A2, highlight=HLEU,
   cities=[mk(WAR, "WARSAW", a, BLUE, "dot", 8), mk(BRU, "NATO, BRUSSELS", W("p09", "NATO"), BLUE, "dot", 8)],
   lines=[ln(WAR, BRU, W("p09", "asked") + 0.5, S("p10") - 0.5, BLUE, "MORE FORCES", False, 2.5)], labels=[lb([14.0, 55.5], "NOT ARTICLE 4", W("p09", "Article"), YELLOW)])
a, b = S("p10"), S("p11")
RG("c1-so", a, b, [(GZ, 330), (GZ, 200)], step=1.8, tag="SIMULATION", clock="T+03:48", clockLabel="SINCE LAUNCH", clockRate=0, highlight=HLALL, cities=[mk(GZ, None, a, RED, "target", 8)],
   labels=[lb(offp(GZ, -50, 60), "WHAT IF IT WAS NUCLEAR?", W("p10", "nuclear"), RED)])

# ================================================================== Chapter 02 [REAL HISTORY]
a = chapter("c2-card", S("p11"), 3.7, "CHAPTER 02", "How long NATO takes", "REAL HISTORY")
RHt = lambda sid, a, b, pts, step=4.0, **kw: RG(sid, a, b, pts, step, tag=kw.pop("tag", "REAL HISTORY"), **kw)
EU = ([14.0, 50.5], 2600)
b = W("p11", "Article", 2)
RHt("c2-art4", a, b, [([10.0, 50.5], 3400), ([8.0, 50.5], 2700)], source=SRC_NATO, highlight=HLEU, cities=[mk(BRU, "NATO, BRUSSELS", a + 0.2, BLUE, "dot", 8)],
    labels=[lb([14.0, 46.5], "ARTICLE 4: THE ALLIES CONSULT", W("p11", "Article"), YELLOW)])
a, b = b, W("p11", "That")
RHt("c2-art5", a, b, [([6.0, 49.5], 2500), ([0.0, 49.5], 3600), ([-20.0, 45.0], 5600)], step=4.4, source=SRC_NATO, highlight=HLEU + [hl("840", BLUE, 0.08)],
    cities=[mk(BRU, "BRUSSELS", a, BLUE, "dot", 8), mk(WASH, "WASHINGTON", a + 1.0, BLUE, "dot", 8)], labels=[lb([-8.0, 55.0], "ARTICLE 5: ATTACK ON ONE", W("p11", "attack") - 0.3, YELLOW),
    lb([-8.0, 52.5], "IS AN ATTACK ON ALL", W("p11", "all"), YELLOW), lb([-8.0, 47.5], "ACTION AS IT DEEMS NECESSARY", W("p11", "deems"), WHITE)])
a, b = b, S("p12")
RHt("c2-national", a, b, [([14.0, 51.0], 2400), ([20.0, 51.0], 1800)], source=SRC_NATO, highlight=HLEU, cities=[mk(WAR, "WARSAW", a, BLUE, "dot", 8), mk(BER, "BERLIN", a + 0.3, BLUE, "dot", 8), mk(PAR, "PARIS", a + 0.6, BLUE, "dot", 8)],
    labels=[lb([14.0, 55.0], "A NATIONAL DECISION", W("p11", "national"), YELLOW), lb([14.0, 53.5], "NOT AN AUTOMATIC WAR", W("p11", "automatic"), WHITE)])
a, b = S("p12"), W("p12", "same")
RHt("c2-sep", a, b, [(offp(GZ, -100, 120), 900), (offp(GZ, 0, 100), 600)], source=SRC_NATO, caption="September 2025.", highlight=HLPU, cities=[mk(WAR, "WARSAW", a + 0.2, BLUE, "dot", 8)],
    labels=[lb(offp(WAR, 120, -100), "POLAND ASKS FOR ARTICLE 4", W("p12", "Article"), YELLOW)])
a, b = b, W("p12", "The", 2)
RHt("c2-drones", a, b, [(offp(GZ, 0, 100), 600), (offp(GZ, 20, 140), 900)], source=SRC_NATO, highlight=HLPU + HLB,
    ships=[ship([offp(WAR, 220, 80 + 20 * i), offp(WAR, 60, 60 + 20 * i)], W("p12", "Russian"), b, "pla", AMBER, "DRONES CROSS THE BORDER" if i == 0 else None, 18, t=W("p12", "Russian")) for i in range(3)],
    labels=[lb(offp(WAR, -120, -60), "HOURS", W("p12", "Hours"), RED)])
a, b = b, S("p13")
RHt("c2-sentry", a, b, [(offp(GZ, 0, 150), 1200), (offp(GZ, 60, 100), 1800)], source="NATO; research.md A23, B2", highlight=HLPU,
    ships=[ship([offp(GZ, -400, 180), offp(GZ, 20, 120)], a + 0.3, b, "ally", BLUE, "EASTERN SENTRY", 22), ship([offp(GZ, -450, 120), offp(GZ, 80, 60)], a + 0.8, b, "ally", BLUE, None, 22)],
    labels=[lb(offp(GZ, -200, 300), "TWO DAYS LATER", W("p12", "followed"), YELLOW)])
a, b = S("p13"), W("p13", "attacks")
G2("c2-art5once", a, b, [(a, 40, -60, 190), (a + 2.8, 42, -40, 210), (b, 45, -20, 190)], tag="REAL HISTORY", source=SRC_NATO, highlight=[{"iso": "840", "color": BLUE}],
   markers=[mk(WASH, "UNITED STATES", 0.4, BLUE, "dot", 7), mk(BRU, "NATO", 1.0, BLUE, "dot", 7)], caption="Article 5: used once.")
a, b = b, W("p13", "Allies")
stamp("c2-911", a, b, "11 SEPTEMBER 2001", "The attacks on the United States", WHITE, "REAL HISTORY", source=SRC_NATO)
a, b = b, W("p13", "It", 2)
G2("c2-nextday", a, b, [(a, 45, -60, 200), (a + 2.6, 50, -20, 220), (b, 50, 0, 200)], tag="REAL HISTORY", source=SRC_NATO, highlight=[{"iso": "840", "color": BLUE}],
   markers=[mk(WASH, "WASHINGTON", 0.0, BLUE, "dot", 7), mk(BRU, "BRUSSELS", 0.4, BLUE, "dot", 7)], arcs=[{"from": BRU, "to": WASH, "t0": 0.4, "t1": round(b - a - 0.4, 2), "color": YELLOW, "width": 2.5, "loft": 0.3}], caption="Next day: it would apply if from abroad.")
a, b = b, S("p14")
stamp("c2-oct", a, b, "2 OCTOBER 2001", "Confirmed three weeks later", AMBER, "REAL HISTORY", source=SRC_NATO)
a, b = S("p14"), W("p14", "Our")
stamp("c2-hdw", a, b, "HOURS · DAYS · WEEKS", "Article 4, a mission, Article 5", YELLOW, "REAL HISTORY", source=SRC_NATO)
a, b = b, S("p15")
T0 = a + 0.2
RG("c2-four", a, b, [(offp(GZ, -80, 150), 700), (offp(GZ, 0, 60), 450)], step=1.8, tag="SIMULATION", **CD(a, b, 0, FL_S), highlight=HLALL,
   ships=[FLY(a, b, T0, b - 0.2, "OUR MISSILE: 4 MINUTES", 26)], cities=[mk(GZ, None, a, RED, "target", 8)])

# ================================================================== Chapter 03 [SIMULATION, with REAL DATA paragraphs]
a = chapter("c3-card", S("p15"), 3.7, "CHAPTER 03", "The trigger", "SIMULATION")
b = W("p15", "We")
RG("c3-crisis", a, b, [([24.0, 52.0], 1700), ([24.0, 52.0], 1300)], step=2.4, tag="SIMULATION", highlight=HLEU, legend=LEG, labels=[lb([22.0, 55.0], "A CRISIS HAS BEEN BUILDING", a + 0.1, YELLOW), lb([22.0, 54.2], "THE CAUSE IS LEFT OPEN", W("p15", "cause"), WHITE)])
a, b = b, W("p15", "An")
RG("c3-launch", a, b, [(offp(LAU, -40, -60), 800), (offp(LAU, -80, -100), 520)], step=2.4, tag="SIMULATION", highlight=HLALL, cities=[mk(LAU, "LAUNCH SITE (SIMULATED)", a + 0.2, AMBER, "base", 8), mk(GZ, "RZESZOW", a + 0.8, RED, "target", 8)],
   labels=[lb(offp(LAU, 80, 90), "ONE LAUNCH, FROM BELARUS", W("p15", "launch") - 0.2, RED)])
a, b = b, W("p15", "Rzeszow")
RG("c3-range", a, b, [(offp(GZ, 0, 100), 1100), (offp(GZ, 100, 150), 1500)], step=2.6, tag="SIMULATION", highlight=HLALL, cities=[mk(LAU, None, a, AMBER, "base", 8), mk(GZ, None, a, RED, "target", 8)],
   rings=[rg(LAU, 400, a + 0.2, AMBER, "ISKANDER-M: 400 KM", True), rg(LAU, 500, a + 1.6, AMBER, "500 KM", True)])
a, b = b, W("p15", "The", 3)
RG("c3-294", a, b, [(offp(GZ, 100, 150), 700), (offp(GZ, 100, 130), 560)], step=2.4, tag="SIMULATION", highlight=HLALL, cities=[mk(LAU, "LAUNCH POINT", a, AMBER, "base", 8), mk(GZ, "RZESZOW", a, RED, "target", 8)],
   lines=[ln(LAU, GZ, a + 0.2, a + 2.4, RED, "ABOUT 294 KM", False, 3)])
a, b = b, S("p16")
RG("c3-choice", a, b, [(offp(LAU, -50, -60), 640), (offp(LAU, -100, -100), 900)], step=2.0, tag="SIMULATION", highlight=HLALL, cities=[mk(LAU, "OUR CHOICE OF SITE", a + 0.1, AMBER, "base", 8)],
   labels=[lb(offp(LAU, 40, 100), "A SIMULATION CHOICE", W("p15", "simulation", 2), YELLOW)])
# p16 real data
a, b = S("p16"), W("p16", "moved")
RG("c3-putin", a, b, [([30.0, 54.5], 2000), ([26.0, 53.5], 1500)], step=2.6, tag="REAL DATA", source="Putin, March 2023; Bulletin of the Atomic Scientists (research.md A16)", highlight=HLB + HLR,
   cities=[mk(MOSC, "MOSCOW", a + 0.2, AMBER, "dot", 8), mk(MINSK, "MINSK", a + 0.7, AMBER, "dot", 8)], labels=[lb([32.0, 51.0], "PUTIN, 2023", W("p16", "Putin"), WHITE)])
a, b = b, W("p16", "The")
RG("c3-moved", a, b, [(MINSK, 1000), (offp(LAU, 120, 20), 700)], step=2.6, tag="REAL DATA", source="Putin, March 2023; Bulletin of the Atomic Scientists (research.md A16)", highlight=HLB,
   ships=[ship([MOSC, offp(LAU, 60, 20)], a, b, "pla", AMBER, "ISKANDER LAUNCHERS", 22)], cities=[mk(LAU, None, a, AMBER, "base", 8)], labels=[lb([27.5, 51.0], "MOVED TO BELARUS", W("p16", "Belarus"), AMBER)])
a, b = b, S("p17")
RG("c3-tel", a, b, [(LAU, 260), (offp(LAU, 10, 0), 190)], step=2.6, tag="REAL DATA", source="CSIS Missile Threat; research.md A10", highlight=HLB, cities=[mk(LAU, "ROAD-MOBILE LAUNCHER", a + 0.2, AMBER, "base", 8)],
   labels=[lb(offp(LAU, 30, 30), "EIGHT WHEELS, TWO MISSILES", W("p16", "carries"), AMBER)])
a, b = S("p17"), S("p18")
CT("c3-aim", a, b, "rzeszow-jasionka", GZ, [(GZ, 0.2), (GZ, 0.14), (GZ, 0.1)], step=4.0, tag="REAL DATA", source="CSIS Missile Threat; Wikipedia, 9K720 Iskander (research.md A11)", caption="Illustrative circles, not to scale.",
   zones=[zn(circ(GZ, 0.03, 36), W("p17", "tens"), YELLOW, None, 0.12, False, 2.4, False), zn(circ(GZ, 0.006, 36), W("p17", "metres"), RED, None, 0.35, False, 2.4, True)],
   labels=[fl(GZ, 0.0, 0.3, 0.14, "AIM IS GOOD", a + 0.3, WHITE), fl(GZ, 0.0, -0.1, 0.14, "A FEW METRES", W("p17", "metres"), RED), fl(GZ, 0.0, -0.3, 0.14, "A FEW TENS OF METRES", W("p17", "tens"), YELLOW)])
# p18 flight and interception
a, b = S("p18"), W("p18", "and", 2)
T0 = a + 0.3
RG("c3-low", a, b, [(offp(GZ, 100, 150), 700), (offp(GZ, 80, 120), 560)], step=2.4, tag="REAL DATA", source="CSIS Missile Threat; research.md A10", highlight=HLALL, **MC(a, b, 0, 100)(a, b),
   ships=[FLY(a, b, T0, b + 6, "LOW AND FLAT", 26)], cities=[mk(GZ, None, a, RED, "target", 8)])
a, b = b, W("p18", "Ukraine's")
RG("c3-steer", a, b, [(offp(GZ, 20, 30), 420), (offp(GZ, 0, 0), 280)], step=2.4, tag="REAL DATA", source="CSIS Missile Threat; research.md A10", highlight=HLALL, **MC(a, b, 130, 200)(a, b),
   ships=[FLY(a, b, T0, S("p18") + 7.5, "STEERS NEAR THE END", 26)], cities=[mk(GZ, None, a, RED, "target", 8)], labels=[lb(offp(GZ, -60, -50), "HARD TO STOP", W("p18", "hard"), YELLOW)])
a, b = b, W("p18", "six")
RG("c3-ukr", a, b, [([31.0, 49.0], 1700), ([31.0, 49.0], 1400)], step=2.4, tag="REAL DATA", source=SRC_A14, highlight=HLU, countryLabels=[cl("804", "UKRAINE", TEAL)], labels=[lb([31.0, 52.0], "UKRAINE'S AIR DEFENCES", a + 0.3, TEAL)])
a, b = b, W("p18", "by") + 0.3
num("c3-6to37", a, b, "6 TO 37%", "of Iskanders intercepted in a month", "2025, one newspaper's count", TEAL, "REAL DATA", source=SRC_A14)
a, b = b, W("p18", "RUSI")
RG("c3-news", a, b, [([31.0, 49.0], 1500), ([34.0, 49.0], 1900)], step=2.4, tag="REAL DATA", source=SRC_A14, highlight=HLU, labels=[lb([31.0, 52.5], "ONE NEWSPAPER'S COUNT", a + 0.2, WHITE)])
a, b = b, W("p18", "up")
num("c3-quarter", a, b, "ABOUT 25%", "of Iskanders and Kinzhals together", "RUSI", TEAL, "REAL DATA", source=SRC_A14)
a, b = b, S("p19")
RG("c3-oct", a, b, [([31.0, 49.0], 1900), ([33.0, 50.0], 1500)], step=2.4, tag="REAL DATA", source=SRC_A14, highlight=HLU, labels=[lb([31.0, 52.5], "UP TO OCTOBER 2025", a + 0.2, WHITE)])
# p19 nuclear option
a, b = S("p19"), W("p19", "Russia")
RG("c3-dual", a, b, [(offp(LAU, -40, -80), 900), (offp(GZ, 80, 130), 800)], step=2.6, tag="SIMULATION", highlight=HLALL, cities=[mk(LAU, None, a, AMBER, "base", 8), mk(GZ, None, a, RED, "target", 8)],
   labels=[lb(offp(LAU, 100, 20), "DUAL-CAPABLE", W("p19", "dual-capable"), YELLOW), lb(offp(LAU, 100, -40), "CAN CARRY A NUCLEAR WARHEAD", W("p19", "nuclear"), RED)])
a, b = b, W("p19", "One")
RG("c3-noyield", a, b, [(offp(GZ, 80, 130), 800), (offp(GZ, 80, 130), 620)], step=2.0, tag="SIMULATION", highlight=HLALL, labels=[lb(offp(GZ, 80, 200), "RUSSIA PUBLISHES NO YIELD", a + 0.2, YELLOW)])
a, b = b, W("p19", "at", 2)
add(id="c3-bars", type="bars", start=round(a, 3), end=round(b, 3), tag="SIMULATION", title="Yield: an estimate and our choice", sub="Kilotons; Iskander-M nuclear warhead", source="Open-source estimate 5 to 50 kt (research.md A12); our choice is a simulation choice",
    bars=[{"label": "LOW ESTIMATE", "value": 5, "display": "5 KT", "color": AMBER}, {"label": "OUR CHOICE", "value": 10, "display": "10 KT", "color": RED}, {"label": "HIGH ESTIMATE", "value": 50, "display": "50 KT", "color": AMBER}])
a, b = b, W("p19", "That")
RG("c3-mated", a, b, [(offp(LAU, 0, 0), 500), (offp(LAU, -20, -30), 360)], step=2.2, tag="SIMULATION", highlight=HLALL, cities=[mk(LAU, "WARHEAD MATED AND ISSUED", a + 0.2, RED, "base", 8)], labels=[lb(offp(LAU, 70, 60), "OUR ASSUMPTION", W("p19", "assume"), YELLOW)])
a, b = b, S("p20")
RG("c3-ours", a, b, [(offp(LAU, -20, -30), 360), (offp(LAU, 60, -60), 800)], step=2.0, tag="SIMULATION", highlight=HLALL, labels=[lb(offp(LAU, 120, 100), "OUR CHOICE", a + 0.2, YELLOW), lb(offp(LAU, 120, 60), "NOT A CLAIM ABOUT RUSSIA", W("p19", "claim"), WHITE)])
# p20 drills and doctrine (real data)
SRC_DR = "Moscow Times, 18 May 2026; Defence24 (research.md A22, A19)"
a, b = S("p20"), W("p20", "including")
RG("c3-drill", a, b, [([27.0, 53.5], 1700), ([26.0, 53.0], 1200)], step=2.6, tag="REAL DATA", source=SRC_DR, highlight=HLB + HLR, countryLabels=[cl("112", "BELARUS", AMBER), cl("643", "RUSSIA", AMBER)],
   cities=[mk(MINSK, "MINSK", a + 0.4, AMBER, "dot", 8)], labels=[lb([22.0, 56.5], "ISKANDER DRILLS, MAY 2026", W("p20", "drills"), WHITE)])
a, b = b, W("p20", "Moscow's")
RG("c3-unplanned", a, b, [(offp(LAU, 100, 60), 600), (offp(LAU, 60, 40), 900)], step=2.2, tag="REAL DATA", source=SRC_DR, highlight=HLB,
   ships=[ship([offp(LAU, 100 - 60 * i, 20 + 30 * i), offp(LAU, 120 - 60 * i, 25 + 30 * i)], a + 0.3 * i, b, "pla", AMBER, "UNPLANNED SITE" if i == 0 else None, 20, t=a + 0.4 + 0.5 * i) for i in range(3)],
   labels=[lb(offp(LAU, -10, -110), "LAUNCHES FROM UNPLANNED SITES", W("p20", "unplanned"), YELLOW)])
a, b = b, W("p20", "Analysts")
RG("c3-doctrine", a, b, [(offp(MOSC, 0, 0), 2400), (offp(MOSC, -300, -150), 3400)], step=3.0, tag="REAL DATA", source=SRC_DR, highlight=HLR + HLB, countryLabels=[cl("643", "RUSSIA", AMBER)],
   cities=[mk(MOSC, "MOSCOW", a + 0.2, AMBER, "dot", 8)], labels=[lb([37.0, 61.0], "DOCTRINE REWRITTEN, 2024", W("p20", "rewritten"), WHITE), lb([37.0, 59.5], "LOWERS THE BAR FOR NUCLEAR USE", W("p20", "lowers"), RED)])
a, b = b, S("p21")
RG("c3-analysts", a, b, [([24.0, 52.0], 2000), ([20.0, 51.0], 2800)], step=2.4, tag="REAL DATA", source=SRC_DR, highlight=HLEU, labels=[lb([22.0, 55.5], "ANALYSTS DISAGREE", a + 0.3, YELLOW), lb([22.0, 54.5], "HOW SERIOUSLY TO READ IT", W("p20", "seriously"), WHITE)])
a, b = S("p21"), W("p21", "The", 2)
CTt("c3-pat", a, b, [(GZ, 12), (GZ, 8)], step=2.4, tag="SIMULATION", labels=[fl(GZ, 0.0, 0.3, 10, "PATRIOT BATTERY FAILS", W("p21", "fails") - 1.2, RED), fl(GZ, 0.0, -0.3, 10, "OUR ASSUMPTION", W("p21", "also"), YELLOW)])
a, b = b, S("p22")
T0 = a + 0.2
RG("c3-arrive", a, b, [(offp(GZ, 80, 110), 800), (offp(GZ, 50, 90), 520)], step=2.0, tag="SIMULATION", **CD(a, b, 0, FL_S), highlight=HLALL, ships=[FLY(a, b, T0, b - 0.2, "ARRIVES IN ABOUT 4 MINUTES", 26)], cities=[mk(GZ, None, a, RED, "target", 8)])

# ================================================================== Chapter 04 [SIMULATION]
a = chapter("c4-card", S("p22"), 3.7, "CHAPTER 04", "The first sixty minutes", "SIMULATION")
L0, L1 = a, S("p23")
ck22 = MC(L0, L1, 0, FL_S)
b = W("p22", "as")
RG("c4-zero", a, b, [(offp(GZ, 80, 120), 700), (offp(GZ, 60, 100), 560)], step=2.0, tag="SIMULATION", **ck22(a, b, "MINUTE ZERO: 03:12"), highlight=HLALL, ships=[FLY(a, b, L0, L1, "MINUTE ZERO: LAUNCH", 26)], cities=[mk(LAU, None, a, AMBER, "base", 8), mk(GZ, None, a, RED, "target", 8)])
a, b = b, W("p22", "An")
RG("c4-oc", a, b, [(offp(GZ, -20, 100), 700), (offp(WAR, 100, -90), 560)], step=2.8, tag="SIMULATION", **ck22(a, b, "MINUTE ZERO: 03:12"), highlight=HLALL, ships=[FLY(a, b, L0, L1, None, 26)],
   cities=[mk(WAR, "OPERATIONAL COMMAND", a + 0.2, BLUE, "dot", 8), mk(GZ, None, a, RED, "target", 8)], labels=[lb(offp(WAR, 200, -200), "TRACKED 11 THREATS IN NOVEMBER", W("p22", "eleven"), WHITE)])
a, b = b, W("p22", "Inside")
RG("c4-alert", a, b, [(GZ, 330), (GZ, 230)], step=2.4, tag="SIMULATION", **ck22(a, b, "MINUTE ZERO: 03:12"), highlight=HLALL, ships=[FLY(a, b, L0, L1, None, 26)],
   rings=[rg(GZ, 70, a + 0.4, YELLOW, "AIR-RAID ALERT: PODKARPACKIE", True)], cities=[mk(GZ, None, a, RED, "target", 8)])
a, b = b, W("p22", "launcher")
RG("c4-inside", a, b, [(offp(GZ, 80, 120), 700), (offp(GZ, 60, 100), 520)], step=2.0, tag="SIMULATION", **ck22(a, b, "INSIDE 4 MINUTES"), highlight=HLALL, ships=[FLY(a, b, L0, L1, None, 26)],
   labels=[lb(offp(GZ, -120, 120), "INSIDE FOUR MINUTES", a + 0.2, YELLOW)], cities=[mk(GZ, None, a, RED, "target", 8)])
a, b = b, S("p23")
RG("c4-nodecision", a, b, [(offp(GZ, 50, 80), 520), (offp(GZ, 20, 30), 330), (offp(WAR, 120, -100), 600)], step=2.6, tag="SIMULATION", **ck22(a, b, "INSIDE 4 MINUTES"), highlight=HLALL, ships=[FLY(a, b, L0, L1, None, 26)],
   cities=[mk(GZ, "BATTERY", a, BLUE, "base", 8), mk(WAR, "NO TIME TO WAKE A MINISTER", W("p22", "wake"), BLUE, "dot", 8)], labels=[lb(offp(GZ, -80, 70), "NO DECISION CAN MATTER", a + 0.3, RED)])
# p23
a, b = S("p23"), W("p23", "bursts")
RG("c4-min4", a, b, [(offp(GZ, 20, 30), 330), (GZ, 200)], step=1.2, tag="SIMULATION", clock="T+03:48", clockLabel="MINUTE FOUR", clockRate=1, highlight=HLALL, ships=[ship([lerp(LAU, GZ, 0.9), lerp(LAU, GZ, 0.99)], a, b, "pla", RED, "MINUTE FOUR", 26, t=a)],
   cities=[mk(GZ, "RZESZOW-JASIONKA", a, RED, "target", 8)])
a, b = b, W("p23", "The", 3)
CTt("c4-burst", a, b, [(GZ, 7.0), (GZ, 3.0)], step=1.5, flash=a + 0.1, tag="SIMULATION", clock="T+04:00", clockLabel="THE BURST", clockRate=1, labels=[fl(GZ, 0.0, 0.3, 5, "10 KT, ABOVE THE AIRFIELD", a + 0.8, WHITE)])
a, b = b, W("p23", "The", 4)
CTt("c4-gone", a, b, [(GZ, 3.0), (GZ, 6.0)], step=1.6, tag="SIMULATION", clock="T+04:10", clockLabel="THE BURST", clockRate=1, rings=[rk("fire", 0.4), rk("p20", 0.8)], labels=[fl(GZ, 0.0, 0.3, 4, "NO LONGER AN AIRPORT", a + 0.6, RED)])
a, b = b, S("p24")
RG("c4-over", a, b, [(GZ, 260), (offp(GZ, 40, 20), 380)], step=2.4, tag="SIMULATION", clock="T+04:20", clockLabel="THE BURST", clockRate=1, highlight=HLALL, cities=[mk(GZ, "RZESZOW-JASIONKA", a, RED, "target", 8)],
   rings=[rg(GZ, 4, a + 0.3, RED, None, False)], labels=[lb(offp(GZ, -70, 60), "THE 4 MINUTES ARE OVER", W("p23", "ended") - 1.5, YELLOW)])
# p24 minutes four to fifteen
ck24 = MC(S("p24"), S("p25"), 4 * 60, 15 * 60)
a, b = S("p24"), W("p24", "A")
RG("c4-confused", a, b, [(GZ, 280), (offp(GZ, -30, 30), 400)], step=2.6, tag="SIMULATION", **ck24(a, b, "MINUTES 4 TO 15"), highlight=HLALL, cities=[mk(GZ, None, a, RED, "target", 8)],
   labels=[lb(offp(GZ, 70, 60), "MINUTES 4 TO 15", a + 0.2, YELLOW), lb(offp(GZ, 70, 30), "REPORTS ARE CONFUSED", W("p24", "confused"), WHITE)])
a, b = b, W("p24", "In")
RG("c4-calls", a, b, [(offp(GZ, -30, 60), 600), (offp(WAR, 60, -80), 560)], step=2.8, tag="SIMULATION", **ck24(a, b, "MINUTES 4 TO 15"), highlight=HLALL, cities=[mk(GZ, None, a, RED, "target", 8), mk(WAR, "WARSAW", a + 0.4, BLUE, "dot", 8)],
   labels=[lb(offp(GZ, 80, 80), "A BLAST AT A MILITARY AIRPORT", W("p24", "blast"), RED), lb(offp(GZ, 80, 50), "A RADIATION READING", W("p24", "radiation"), YELLOW), lb(offp(GZ, 80, 20), "A DOZEN PHONE CALLS", W("p24", "dozen"), WHITE)])
a, b = b, W("p24", "In", 2)
RG("c4-unsure", a, b, [(offp(GZ, 20, 40), 400), (offp(GZ, 20, 20), 280)], step=2.8, tag="SIMULATION", **ck24(a, b, "MINUTES 4 TO 15"), highlight=HLALL, cities=[mk(GZ, None, a, RED, "target", 8)],
   labels=[lb(offp(GZ, 60, 70), "NOBODY IS SURE YET", W("p24", "nobody"), YELLOW), lb(offp(GZ, 60, 40), "WHAT KIND OF WEAPON", W("p24", "kind"), WHITE)])
a, b = b, W("p24", "Within")
RG("c4-przew", a, b, [(PRZ, 450), (offp(PRZ, -60, 0), 320)], step=2.4, tag="REAL HISTORY", source="Al Jazeera, 16 November 2022; Ukrainska Pravda, 28 September 2023 (research.md B1)", highlight=HLPU, caption="November 2022.",
   cities=[mk(PRZ, "PRZEWODOW", a + 0.2, WHITE, "target", 8)], countryLabels=[cl("804", "UKRAINE", TEAL)], labels=[lb(offp(PRZ, -90, 70), "A MISSILE KILLED TWO MEN", W("p24", "killed"), RED)]  )
a, b = b, W("p24", "but")
RG("c4-przew2", a, b, [(offp(PRZ, -40, 0), 320), (offp(PRZ, 20, 10), 460)], step=2.6, tag="REAL HISTORY", source="Al Jazeera, 16 November 2022 (research.md B1)", highlight=HLPU, cities=[mk(PRZ, "PRZEWODOW", a, WHITE, "target", 8)], countryLabels=[cl("804", "UKRAINE", TEAL)],
   labels=[lb(offp(PRZ, -90, 70), "WITHIN A DAY: WARSAW AND NATO", a + 0.2, WHITE), lb(offp(PRZ, -90, 40), "MOST LIKELY UKRAINIAN", W("p24", "likely"), YELLOW)])
a, b = b, W("p24", "Here")
num("c4-ten", a, b, "10 MONTHS", "for the final finding", "Przewodow, 2022 to 2023", WHITE, "REAL HISTORY", source="Ukrainska Pravda, 28 September 2023 (research.md B1)")
a, b = b, S("p25")
RG("c4-art4", a, b, [(offp(WAR, -500, -50), 2400), (offp(BRU, 900, 0), 2600)], step=2.8, tag="SIMULATION", **ck24(a, b, "MINUTE 15"), highlight=HLEU, cities=[mk(WAR, "WARSAW", a, BLUE, "dot", 8), mk(BRU, "NATO, BRUSSELS", a + 0.6, BLUE, "dot", 8)],
   lines=[ln(WAR, BRU, a + 0.6, a + 3.4, BLUE, "ARTICLE 4 REQUEST", False, 3)])
# p25 minutes fifteen to forty
ck25 = MC(S("p25"), S("p26"), 15 * 60, 40 * 60)
a, b = S("p25"), W("p25", "Eastern")
RG("c4-nac", a, b, [(offp(BRU, 500, 0), 1500), (offp(BRU, 100, 0), 900), (offp(BRU, 60, 0), 650)], step=3.0, tag="SIMULATION", **ck25(a, b, "MINUTES 15 TO 40"), highlight=HLEU, cities=[mk(BRU, "NORTH ATLANTIC COUNCIL", a + 1.0, BLUE, "base", 8)],
   labels=[lb(offp(BRU, 20, 110), "MEETS WHEN ANY MEMBER ASKS", W("p25", "meets"), WHITE)])
a, b = b, W("p25", "Its")
RG("c4-sentry", a, b, [(offp(GZ, -200, 250), 1500), (offp(GZ, 0, 180), 1100)], step=3.0, tag="SIMULATION", **ck25(a, b, "MINUTES 15 TO 40"), highlight=HLPU,
   ships=[ship([offp(GZ, -500, 280), offp(GZ, 20, 150)], a + 0.4, b, "ally", BLUE, "EASTERN SENTRY", 22), ship([offp(GZ, -520, 220), offp(GZ, 60, 100)], a + 1.0, b, "ally", BLUE, None, 22)],
   labels=[lb(offp(GZ, 150, 330), "THE FIRST TOOL TO REACH FOR", W("p25", "first", 2), YELLOW)])
a, b = b, W("p25", "In", 2)
RG("c4-highest", a, b, [(offp(GZ, 0, 180), 1100), (offp(GZ, 40, 140), 800)], step=2.0, tag="SIMULATION", **ck25(a, b, "MINUTES 15 TO 40"), highlight=HLPU, cities=[mk(GZ, None, a, RED, "target", 8)],
   ships=[ship([offp(GZ, -100, 180), offp(GZ, 20, 80)], a, b, "ally", BLUE, "AIRCRAFT: HIGHEST ALERT", 22)])
a, b = b, W("p25", "Here")
RG("c4-hours", a, b, [(offp(BRU, 700, 100), 2200), (offp(BRU, 500, 100), 1600)], step=2.0, tag="REAL HISTORY", source=SRC_NATO, highlight=HLEU, caption="September 2025.", cities=[mk(BRU, "BRUSSELS", a, BLUE, "dot", 8)],
   labels=[lb(offp(BRU, 700, 500), "2025: THE MEETING TOOK HOURS", W("p25", "hours"), YELLOW)])
a, b = b, S("p26")
RG("c4-night", a, b, [(offp(BRU, 60, 0), 650), (BRU, 800), (offp(BRU, 200, -20), 1100)], step=2.6, tag="SIMULATION", **ck25(a, b, "MINUTES 15 TO 40"), highlight=HLEU, cities=[mk(BRU, "BRUSSELS, 03:40", a, BLUE, "base", 8)],
   labels=[lb(offp(BRU, 20, 120), "THE MIDDLE OF THE NIGHT", W("p25", "middle"), WHITE), lb(offp(BRU, 20, 90), "FIRST FACTS STILL ARRIVING", W("p25", "facts"), YELLOW)])
# p26 minute forty onward
ck26 = MC(S("p26"), S("p27"), 40 * 60, 58 * 60)
a, b = S("p26"), W("p26", "staff")
RG("c4-ministers", a, b, [(offp(BRU, 500, -100), 2400), (offp(BRU, 700, -50), 3000)], step=3.0, tag="SIMULATION", **ck26(a, b, "MINUTE 40 ONWARD"), highlight=HLEU,
   cities=[mk(BRU, "BRUSSELS", a, BLUE, "base", 8), mk(WAR, "WARSAW", a + 0.4, BLUE, "dot", 8), mk(BER, "BERLIN", a + 0.7, BLUE, "dot", 8), mk(PAR, "PARIS", a + 1.0, BLUE, "dot", 8)],
   lines=[ln(WAR, BRU, W("p26", "dial"), b, BLUE, "MINISTERS DIAL IN", True, 2.5), ln(BER, BRU, W("p26", "dial"), b, BLUE, None, True, 2.5), ln(PAR, BRU, W("p26", "dial"), b, BLUE, None, True, 2.5)])
a, b = b, W("p26", "Poland")
CTt("c4-maps", a, b, [(GZ, 12), (GZ, 8)], step=2.2, tag="SIMULATION", **ck26(a, b, "MINUTE 40 ONWARD"), labels=[fl(GZ, 0.0, 0.3, 10, "STAFF PULL UP MAPS OF THE HUB", a + 0.3, WHITE)])
a, b = b, W("p26", "Other")
RG("c4-poland", a, b, [(offp(GZ, 0, 100), 900), (offp(GZ, 40, 120), 1200)], step=3.0, tag="SIMULATION", **ck26(a, b, "MINUTE 40 ONWARD"), highlight=HLPU, cities=[mk(GZ, None, a, RED, "target", 8)],
   ships=[ship([offp(GZ, -350, 250), offp(GZ, 20, 100)], a + 1.5, b, "ally", BLUE, "ALLIED AIRCRAFT", 22)], labels=[lb(offp(GZ, 200, 260), "POLAND WANTS AIRCRAFT", W("p26", "aircraft"), BLUE), lb(offp(GZ, 200, 220), "AND A NAME FOR THIS", W("p26", "decision"), YELLOW)])
a, b = b, W("p26", "In", 2)
RG("c4-capitals", a, b, [(offp(BRU, 700, 0), 2600), (offp(BRU, 900, 0), 3200)], step=3.0, tag="SIMULATION", **ck26(a, b, "MINUTE 40 ONWARD"), highlight=HLEU,
   cities=[mk(BER, "BERLIN", a, BLUE, "dot", 8), mk(PAR, "PARIS", a, BLUE, "dot", 8), mk(LON, "LONDON", a + 0.2, BLUE, "dot", 8)],
   labels=[lb([14.0, 57.0], "WHAT WAS THE WEAPON?", W("p26", "weapon"), YELLOW), lb([14.0, 55.5], "WHO GAVE THE ORDER?", W("p26", "who"), RED)])
a, b = b, S("p27")
RG("c4-unsettled", a, b, [(offp(GZ, -200, 250), 1500), (offp(GZ, 0, 100), 900)], step=2.0, tag="SIMULATION", **ck26(a, b, "MINUTE 40 ONWARD"), highlight=HLPU, cities=[mk(GZ, None, a, RED, "target", 8)],
   labels=[lb(offp(GZ, -80, 220), "NONE OF THAT IS SETTLED", a + 0.3, YELLOW)])
# p27 minute sixty
a, b = S("p27"), W("p27", "In")
stamp("c4-60", a, b, "MINUTE 60", "The window closes", RED, "SIMULATION", clock="T+60:00", clockLabel="SINCE LAUNCH")
a, b = b, W("p27", "The", 2)
RG("c4-no5", a, b, [(offp(BRU, 700, 100), 2200), (offp(BRU, 500, 100), 2900)], step=2.2, tag="SIMULATION", clock="T+60:00", clockLabel="SINCE LAUNCH", clockRate=0, highlight=HLEU,
   cities=[mk(BRU, "BRUSSELS", a, BLUE, "dot", 8), mk(WAR, "WARSAW", a, BLUE, "dot", 8)], labels=[lb([14.0, 56.5], "NO ONE HAS INVOKED ARTICLE 5", W("p27", "invoked"), RED)])
a, b = b, W("p27", "weeks")
RG("c4-record1", a, b, [(offp(BRU, 600, 0), 2800), (offp(BRU, 900, 0), 2400)], step=2.4, tag="REAL HISTORY", source=SRC_NATO, highlight=HLEU,
   cities=[mk(BRU, "BRUSSELS", a, BLUE, "dot", 8)], labels=[lb([14.0, 57.5], "HOURS FOR ARTICLE 4", W("p27", "hours"), YELLOW), lb([14.0, 56.0], "DAYS FOR A MISSION", W("p27", "days"), YELLOW)])
a, b = b, S("p28")
RG("c4-record2", a, b, [(offp(BRU, 900, 0), 2400), (offp(BRU, 700, 0), 3000)], step=2.4, tag="REAL HISTORY", source=SRC_NATO, highlight=HLEU,
   labels=[lb([14.0, 57.5], "WEEKS FOR ARTICLE 5", a + 0.2, YELLOW), lb([14.0, 56.0], "NO PRECEDENT: A NUCLEAR BURST", W("p27", "precedent"), RED)])
# p28 the answer
a, b = S("p28"), W("p28", "In")
RG("c4-answer", a, b, [(offp(GZ, -300, 300), 2200), (offp(GZ, -100, 200), 1500)], step=2.2, tag="SIMULATION", clock="T+60:00", clockLabel="SINCE LAUNCH", clockRate=0, highlight=HLALL, cities=[mk(GZ, None, a, RED, "target", 8)],
   labels=[lb(offp(GZ, -250, 420), "THE ANSWER TO OUR QUESTION", a + 0.3, YELLOW)])
a, b = b, W("p28", "The", 4)
RG("c4-hour", a, b, [(offp(BRU, 700, 100), 2400), (offp(BRU, 500, 100), 1800)], step=2.6, tag="SIMULATION", clock="T+60:00", clockLabel="SINCE LAUNCH", clockRate=0, highlight=HLEU, cities=[mk(BRU, "BRUSSELS", a, BLUE, "dot", 8)],
   labels=[lb([14.0, 56.5], "ENOUGH TO CONSULT", W("p28", "consult"), TEAL), lb([14.0, 55.0], "NOT ENOUGH TO DECIDE", W("p28", "not"), RED)])
a, b = b, S("p29")
CTt("c4-crew", a, b, [(GZ, 12), (GZ, 6)], step=3.0, tag="SIMULATION", clock="T+03:48", clockLabel="THE ONLY WINDOW", clockRate=0, labels=[fl(GZ, 0.0, 0.3, 9, "ONLY THE BATTERY CREW CAN ACT", W("p28", "battery"), BLUE)])

# ================================================================== Chapter 05 [SIMULATION]: ring by ring (city file detail about 12 km)
a = chapter("c5-card", S("p29"), 3.7, "CHAPTER 05", "One warhead, ring by ring", "SIMULATION")
b = W("p29", "We")
OPEN("c5-weapon", a, b, 14.0, 9.0, step=2.6, clock="T+04:00", clockLabel="THE BURST", clockRate=1, labels=[fl(GZ, 0.0, 0.3, 11, "10 KT OVER THE AIRFIELD", W("p29", "high"), WHITE)])
a, b = b, W("p29", "from", 2)
OPEN("c5-measure", a, b, 9.0, 5.0, step=2.4, clock="T+04:05", clockLabel="THE BURST", clockRate=1, labels=[fl(GZ, 0.0, 0.3, 7, "WE MEASURE IN RINGS", a + 0.3, WHITE)])
a, b = b, S("p30")
OPEN("c5-engine", a, b, 5.0, 2.4, step=2.4, clock="T+04:10", clockLabel="THE BURST", clockRate=1, labels=[fl(GZ, 0.0, 0.3, 4, "EVERY NUMBER FROM THE ENGINE", W("p29", "engine", 2) - 0.2, YELLOW)])
a, b = S("p30"), W("p30", "Inside")
OPEN("c5-fire", a, b, 2.4, 0.9, step=3.0, rings=[rk("fire", W("p30", "fireball"))], clock="T+04:15", clockLabel="THE BURST", clockRate=1, labels=[fl(GZ, 0.2, 0.2, 1.3, "FIREBALL: 150 M RADIUS", W("p30", "hundred"), WHITE)])
a, b = b, S("p31")
OPEN("c5-vap", a, b, 0.9, 1.5, step=2.4, rings=[rk("fire", a - 1)], clock="T+04:20", clockLabel="THE BURST", clockRate=1, labels=[fl(GZ, 0.2, 0.25, 1.2, "EVERYTHING INSIDE VAPORISED", a + 0.2, ORANGE)])
a, b = S("p31"), W("p31", "Nothing")
OPEN("c5-20", a, b, 1.2, 1.9, step=3.0, rings=[rk("fire", a - 1), rk("p20", W("p31", "twenty"))], clock="T+04:25", clockLabel="THE BURST", clockRate=1, labels=[fl(GZ, 0.3, 0.3, 1.6, "20 PSI: 300 M", W("p31", "twenty"), ORANGE)])
a, b = b, S("p32")
OPEN("c5-survives", a, b, 1.9, 1.5, step=3.0, rings=[rk("fire", a - 1), rk("p20", a - 1)], clock="T+04:30", clockLabel="THE BURST", clockRate=1, labels=[fl(GZ, 0.3, 0.3, 1.8, "NOTHING BUILT SURVIVES", a + 0.2, RED)])
a, b = S("p32"), W("p32", "Out")
OPEN("c5-wider", a, b, 1.6, 3.4, step=2.8, rings=[rk("fire", a - 1), rk("p20", a - 1)], clock="T+04:35", clockLabel="THE BURST", clockRate=1, labels=[fl(GZ, 0.3, 0.3, 2.6, "BLAST TURNS TO WIND", a + 0.3, WHITE)])
a, b = b, W("p32", "That")
OPEN("c5-5", a, b, 3.4, 4.6, step=2.4, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", W("p32", "five"))], clock="T+04:40", clockLabel="THE BURST", clockRate=1, labels=[fl(GZ, 0.3, 0.35, 4.0, "5 PSI: 1.5 KM", W("p32", "kilometres"), RED), fl(GZ, -0.3, -0.35, 4.0, "MOST BUILDINGS FLATTENED", W("p32", "badly"), YELLOW)])
a, b = b, W("p32", "airfield")
OPEN("c5-area", a, b, 4.6, 6.0, step=2.4, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1)], clock="T+04:45", clockLabel="THE BURST", clockRate=1,
     zones=[zn(circ_gz(FX["psi5_km"]), a + 0.3, RED, None, 0.22, False, 2.4, True)], labels=[fl(GZ, 0.3, -0.35, 5.0, "ABOUT 6.7 KM² INSIDE", W("p32", "six"), RED)])
a, b = b, S("p33")
OPEN("c5-airfield", a, b, 6.0, 4.2, step=2.2, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1)], clock="T+04:50", clockLabel="THE BURST", clockRate=1,
     zones=[zn(circ_gz(FX["psi5_km"]), 0.1, RED, None, 0.22, False, 2.4, True)], labels=[fl(GZ, 0.0, 0.3, 5.0, "AIRFIELD, TERMINAL, APRON", W("p32", "airfield"), WHITE)])
a, b = S("p33"), W("p33", "Anyone")
OPEN("c5-burns", a, b, 4.8, 6.0, step=2.4, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", W("p33", "burns"))], clock="T+04:55", clockLabel="THE BURST", clockRate=1, labels=[fl(GZ, 0.3, 0.3, 5.4, "BURNS: ABOUT 1.6 KM", W("p33", "kilometres"), AMBER)])
a, b = b, W("p33", "kind")
OPEN("c5-outdoors", a, b, 6.0, 4.8, step=2.2, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", a - 1)], clock="T+05:00", clockLabel="THE BURST", clockRate=1, labels=[fl(GZ, 0.3, 0.3, 5.0, "OUTDOORS, IN LINE OF SIGHT", W("p33", "outdoors"), YELLOW)])
a, b = b, S("p34")
OPEN("c5-skin", a, b, 4.8, 7.0, step=2.2, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", a - 1)], clock="T+05:05", clockLabel="THE BURST", clockRate=1, labels=[fl(GZ, 0.3, 0.3, 5.5, "THIRD-DEGREE BURNS", a + 0.3, AMBER)])
a, b = S("p34"), W("p34", "That")
OPEN("c5-4km", a, b, 7.0, 10.0, step=2.0, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", a - 1), rk("p1", W("p34", "windows"))], clock="T+05:10", clockLabel="THE BURST", clockRate=1, labels=[fl(GZ, 0.3, 0.35, 9.0, "1 PSI: WINDOWS, 3.9 KM", W("p34", "shatter"), TEAL)])
a, b = b, W("p34", "It")
OPEN("c5-villages", a, b, 10.0, 12.0, step=2.0, rings=ring_all(a - 1), clock="T+05:15", clockLabel="THE BURST", clockRate=1, labels=[fl(GZ, 0.3, -0.35, 11.0, "VILLAGES NEAREST THE AIRPORT", W("p34", "villages"), YELLOW)])
a, b = b, W("p34", "We")
CTt("c5-rzeszow", a, b, [(offp(GZ, 0, -3.0), 22), (offp(GZ, 0, -3.5), 26)], step=2.6, rings=ring_all(a - 1), clock="T+05:20", clockLabel="THE BURST", clockRate=1,
    cities=[mk(RZ, "RZESZOW CENTRE: 8 KM", a + 0.3, BLUE, "dot", 8)], labels=[fl(GZ, 0.0, 0.3, 22, "STOPS SHORT OF THE CITY", W("p34", "short"), WHITE)])
a, b = b, S("p35")
CTt("c5-toll", a, b, [(offp(GZ, 0, -3.5), 26), (offp(GZ, 0, -3.0), 20), (offp(GZ, 0, -3.5), 24)], step=3.0, rings=ring_all(a - 1), clock="T+05:25", clockLabel="THE BURST", clockRate=1,
    labels=[fl(GZ, -0.32, 0.4, 22, "NO PUBLISHED DEATH TOLL", W("p34", "toll"), RED)])

# ================================================================== Chapter 06 [SIMULATION]: the day after
a = chapter("c6-card", S("p35"), 3.7, "CHAPTER 06", "The day after", "SIMULATION")
DA = {"clock": "DAY 01", "clockLabel": "THE DAY AFTER", "clockRate": 0}
b = W("p35", "The", 6)
CTt("c6-airport", a, b, [(GZ, 10), (GZ, 6)], step=2.2, **DA, rings=[rk("fire", 0.2), rk("p20", 0.2)], labels=[fl(GZ, 0.0, 0.3, 8, "FIRST CHANGE: THE AIRPORT", a + 0.1, WHITE), fl(GZ, 0.0, -0.3, 8, "THE RUNWAY IS OUT", W("p35", "runway"), RED)])
a, b = b, W("p35", "Aid")
RG("c6-jets", a, b, [(offp(GZ, -100, 60), 420), (offp(GZ, -60, 20), 300)], step=2.2, tag="SIMULATION", **DA, highlight=HLPU, cities=[mk(GZ, "RZESZOW-JASIONKA", a, RED, "target", 8)],
   ships=[ship([offp(GZ, -230, 80 + 25 * i), offp(GZ, -90, 30 + 10 * i)], a + 0.1 + 0.3 * i, b, "cargo", WHITE, "JETS WILL NOT LAND" if i == 0 else None, 20, t=a + 0.1 + 0.3 * i) for i in range(3)])
a, b = b, S("p36")
RG("c6-reroute", a, b, [(offp(GZ, 60, -20), 520), (offp(GZ, 100, -40), 780)], step=2.4, tag="SIMULATION", **DA, highlight=HLPU, countryLabels=[cl("804", "UKRAINE", TEAL)],
   ships=[ship([offp(WAR, 40, -250), offp(GZ, 30, -30), BORDER], a, b, "cargo", WHITE, "ROADS AND RAIL: SLOWER", 20, t=a + 0.1)], cities=[mk(GZ, None, a, RED, "target", 8)], labels=[lb(offp(GZ, 80, 130), "AID FOR UKRAINE REROUTES", W("p35", "reroutes"), YELLOW)])
a, b = S("p36"), W("p36", "In")
RG("c6-sky0", a, b, [(offp(GZ, -50, 150), 1300), (offp(GZ, -50, 150), 1000)], step=2.4, tag="SIMULATION", **DA, highlight=HLPU, cities=[mk(GZ, None, a, RED, "target", 8)],
   labels=[lb(offp(GZ, -130, 330), "THE SECOND CHANGE: THE SKY", a + 0.3, YELLOW)])
a, b = b, W("p36", "In", 2)
RG("c6-sky", a, b, [(offp(GZ, -50, 150), 1000), (offp(GZ, -40, 100), 700), (offp(GZ, -50, 150), 900)], step=3.0, tag="REAL HISTORY", source="Wikipedia, 2025 Russian drone incursion into Poland (research.md A29)", highlight=HLPU, caption="September 2025: airspace closed.",
   cities=[mk(GZ, "RZESZOW", W("p36", "Rzeszow"), BLUE, "dot", 8), mk(WAR, "WARSAW", W("p36", "Warsaw"), BLUE, "dot", 8), mk(LUB, "LUBLIN", W("p36", "Lublin"), BLUE, "dot", 8)],
   zones=[zn(circ(GZ, 40), W("p36", "Rzeszow"), AMBER, None, 0.14), zn(circ(WAR, 40), W("p36", "Warsaw"), AMBER, None, 0.14), zn(circ(LUB, 40), W("p36", "Lublin"), AMBER, None, 0.14)],
   )
a, b = b, S("p37")
RG("c6-civil", a, b, [(offp(GZ, 100, 200), 1800), (offp(GZ, 200, 250), 2600)], step=3.0, tag="SIMULATION", **DA, highlight=HLEU, legend=LEG,
   zones=[zn(circ(GZ, 280), a + 0.4, RED, "AIRSPACE CLOSES MORE", 0.10, True)], ships=[ship([offp(GZ, -500, 300), offp(GZ, -300, 100)], a, b, "cargo", WHITE, None, 20, t=a + 0.1), ship([offp(GZ, 500, 200), offp(GZ, 300, 50)], a, b, "cargo", WHITE, "CIVIL FLIGHTS REROUTED", 20, t=a + 0.2)],
   cities=[mk(GZ, None, a, RED, "target", 8)])
a, b = S("p37"), W("p37", "A", 2)
RG("c6-cloud", a, b, [(offp(GZ, 20, 20), 340), (offp(GZ, 20, 20), 240)], step=2.0, tag="SIMULATION", **DA, highlight=HLPU, cities=[mk(GZ, "RZESZOW-JASIONKA", a, RED, "target", 8)],
   labels=[lb(offp(GZ, 70, 60), "THIRD CHANGE: A CLOUD", a + 0.3, YELLOW)])
a, b = b, W("p37", "drifts")
RG("c6-little", a, b, [(offp(GZ, 20, 20), 240), (offp(GZ, 40, 10), 330)], step=2.4, tag="SIMULATION", **DA, highlight=HLPU, cities=[mk(GZ, None, a, RED, "target", 8)],
   labels=[lb(offp(GZ, -50, 80), "LITTLE LOCAL FALLOUT", W("p37", "little"), WHITE), lb(offp(GZ, -50, 50), "WESTERLY WIND (ASSUMED)", W("p37", "westerly"), YELLOW)])
a, b = b, W("p37", "arrow")
RG("c6-drift", a, b, [(offp(GZ, 60, 10), 360), (offp(GZ, 100, 10), 520)], step=2.4, tag="SIMULATION", **DA, highlight=HLPU, countryLabels=[cl("804", "UKRAINE", TEAL)], cities=[mk(GZ, None, a, RED, "target", 8)],
   plume={"at": GZ, "bearing": 90, "lengthKm": 130, "widthKm": 25, "t0": a + 0.2, "t1": b - 0.2, "color": YELLOW, "label": "ASSUMED DRIFT"},
   labels=[lb(offp(GZ, 110, 90), "SOUTH-EAST POLAND", W("p37", "south-east"), WHITE)])
a, b = b, S("p38")
RG("c6-assumption", a, b, [(offp(GZ, 100, 10), 520), (offp(GZ, 130, 20), 640)], step=2.0, tag="SIMULATION", **DA, highlight=HLPU, countryLabels=[cl("804", "UKRAINE", TEAL)], cities=[mk(GZ, None, a, RED, "target", 8)],
   plume={"at": GZ, "bearing": 90, "lengthKm": 130, "widthKm": 25, "t0": 0.0, "t1": b - a - 0.2, "color": YELLOW, "label": "ASSUMED DRIFT"}, labels=[lb(offp(GZ, 90, 120), "THE ARROW IS AN ASSUMPTION", a + 0.3, YELLOW)])
a, b = S("p38"), W("p38", "It")
RG("c6-ready", a, b, [(offp(GZ, -50, 120), 1100), (offp(GZ, -100, 150), 1500)], step=3.0, tag="SIMULATION", **DA, highlight=HLPU, countryLabels=CPL,
   labels=[lb(offp(GZ, -80, 330), "FOURTH CHANGE: READINESS", a + 0.2, YELLOW), lb(offp(GZ, -80, 290), "NOT A NUCLEAR-SHARING HOST", W("p38", "nuclear-sharing"), WHITE)])
a, b = b, W("p38", "about")
RG("c6-spends", a, b, [(offp(GZ, -200, 200), 1500), (offp(GZ, -800, 100), 3200)], step=3.0, tag="REAL DATA", source="NATO defence expenditure report, 2025 (research.md A24)", highlight=HLEU, countryLabels=CPL,
   labels=[lb(offp(GZ, -300, 450), "MOST OF ANY ALLY ON DEFENCE", W("p38", "spends"), WHITE)])
a, b = b, W("p38", "Its", 2)
num("c6-43", a, b, "4.3%", "of GDP on defence, 2025", "highest in NATO", BLUE, "REAL DATA", countTo=4.3, decimals=1, suffix="%", source="NATO defence expenditure report, 2025 (research.md A24)")
a, b = b, S("p39")
RG("c6-alert", a, b, [(offp(GZ, -100, 150), 1300), (offp(GZ, 0, 150), 900), (offp(GZ, 60, 100), 1100)], step=2.6, tag="SIMULATION", **DA, highlight=HLPU,
   ships=[ship([offp(GZ, -450, 250), offp(GZ, 40, 150)], a + 0.3, b, "ally", BLUE, "EASTERN SENTRY AIRCRAFT", 22), ship([offp(GZ, -480, 180), offp(GZ, 80, 90)], a + 0.8, b, "ally", BLUE, None, 22)],
   labels=[lb(offp(GZ, -150, 330), "FORCES AT HIGH ALERT", W("p38", "high"), YELLOW)])
a, b = S("p39"), W("p39", "The", 4)
RG("c6-open", a, b, [(offp(BRU, 800, 100), 2800), (offp(BRU, 500, 100), 2000)], step=2.2, tag="SIMULATION", **DA, highlight=HLEU, cities=[mk(BRU, "BRUSSELS", a, BLUE, "dot", 8)],
   labels=[lb([14.0, 56.5], "THE OPEN ITEM", a + 0.2, YELLOW), lb([14.0, 55.0], "60 MINUTES COULD NOT ANSWER", W("p39", "could"), WHITE)])
a, b = b, W("p39", "Article")
RG("c6-met", a, b, [(offp(BRU, 500, 100), 2000), (offp(BRU, 700, 100), 2600)], step=2.4, tag="SIMULATION", **DA, highlight=HLEU, cities=[mk(BRU, "COUNCIL HAS MET", a + 0.2, BLUE, "base", 8), mk(WAR, "POLAND HAS SAID WHAT IT SAW", W("p39", "Poland"), BLUE, "dot", 8)])
a, b = b, W("p39", "The", 5)
RG("c6-articles", a, b, [(offp(BRU, 700, 100), 2600), (offp(BRU, 500, 80), 1900), (offp(BRU, 900, 100), 3000)], step=3.0, tag="SIMULATION", **DA, highlight=HLEU,
   cities=[mk(BRU, None, a, BLUE, "dot", 8), mk(WAR, None, a, BLUE, "dot", 8)], labels=[lb([14.0, 57.0], "ARTICLE 4: UNDER WAY", W("p39", "Article"), TEAL), lb([14.0, 55.5], "ARTICLE 5: EACH ALLY DECIDES", W("p39", "Article", 2), YELLOW)])
a, b = b, S("p40")
CTt("c6-cold", a, b, [(GZ, 6), (GZ, 10), (GZ, 14)], step=3.2, **DA, rings=ring_all(0.2), labels=[fl(GZ, 0.0, 0.3, 10, "THE RUNWAY COLD", W("p39", "runway"), WHITE), fl(GZ, 0.0, -0.3, 12, "ALLIES STILL TALKING", W("p39", "allies"), YELLOW)])

# ------------------------------------------------------------------ End slate
add(id="end", type="endslate", start=round(S("p40"), 3), end=END, tag="", title="Next scenario", line="Poseidon, the nuclear torpedo, and what its wave does to a US port.")

# ------------------------------------------------------------------ real place labels on thin region maps
PLACES = [("AMSTERDAM", [4.9, 52.37], BLUE), ("PARIS", PAR, BLUE), ("BERLIN", BER, BLUE), ("LONDON", LON, BLUE), ("PRZEMYSL", [22.77, 49.78], BLUE), ("ZAMOSC", [23.25, 50.72], BLUE), ("TARNOW", [21.0, 50.01], BLUE), ("KIELCE", [20.63, 50.87], BLUE), ("WARSAW", WAR, BLUE), ("LUBLIN", LUB, BLUE), ("LVIV", LVIV, TEAL), ("BREST", BREST, AMBER), ("KRAKOW", [19.94, 50.06], BLUE), ("MINSK", MINSK, AMBER), ("RZESZOW", RZ, BLUE)]


def inside(c, key):
    w = key["widthKm"]
    dx = (c[0] - key["center"][0]) * 111.32 * math.cos(math.radians(key["center"][1]))
    dy = (c[1] - key["center"][1]) * KMY
    return abs(dx) < w * 0.42 and abs(dy) < w * 0.56 * 0.40


for s in shots:
    if s["type"] != "region" or s["tag"] == "REAL HISTORY" and s["id"].startswith("c4-przew"):
        continue
    ks = s.get("camera") or []
    if not ks or max(k["widthKm"] for k in ks) > 1500:
        continue
    have = [m.get("label", "") for m in s.get("cities", [])] + [m.get("label", "") for m in s.get("markers", [])]
    pts = [m["at"] for m in s.get("cities", [])]
    added = 0
    for name, c, col in PLACES:
        if added >= 4 or any(name in h for h in have):
            continue
        if not all(inside(c, k) for k in ks):
            continue
        wmin = min(k["widthKm"] for k in ks)
        if any(abs((c[0] - q[0]) * 70) + abs((c[1] - q[1]) * 111) < wmin * 0.12 for q in pts):
            continue
        s.setdefault("cities", []).append(mk(c, name, 0.4 + 0.4 * added, col, "dot", 6))
        pts.append(c)
        added += 1

# ------------------------------------------------------------------ audio plan and output
b0 = max(0.0, round(min(FLT - 0.3, W("p02", "simulation") - 0.3), 2))
flash_ts = [s["start"] + s["flashT"] + 0.1 for s in shots if s.get("flashT") is not None] + [s["start"] + s["burst"]["t"] + 0.1 for s in shots if "burst" in s and s["burst"]["t"] >= 0]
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
    print(f"{s['id']:14} {s['type']:9} {s['start']:7.1f} {s['end']:7.1f} {dur:5.1f}{flag}")
    prev = s["end"]
print(len(shots), "shots,", episode["durationSeconds"], "s")
