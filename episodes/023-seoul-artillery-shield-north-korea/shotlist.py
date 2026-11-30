"""Director pass for episode 023: builds episode.json from narration/timing.json, words.json and scenario.computed.json.
Run from the studio root:  python -m studio shotlist 023-seoul-artillery-shield-north-korea
Payoff first: the 10 kt air burst over Yongsan at 4.8 s (flash on "nuclear", under the banner), then the missile run-up,
the real data (Sondok launches, the guns, the DMZ), real history (Yeonpyeong 2010, 2015, 1994, the 2022 law), the 40-minute
artillery crisis, the one missile, the rings, and the day after.
Actors: North Korea amber, South Korea teal, US and allies blue, red only for strikes and SIMULATION.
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
FX = ST["kn23-seoul"]["effects"]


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
SEOUL = [ST["kn23-seoul"]["target_lon"], ST["kn23-seoul"]["target_lat"]]       # Yongsan, ground zero
SONDOK = [ST["kn23-seoul"]["launch_lon"], ST["kn23-seoul"]["launch_lat"]]       # simulated launch area after the real Sondok
PYG, WONSAN, PANM, YEON = [125.75, 39.02], [127.45, 39.17], [126.68, 37.96], [125.70, 37.67]
YONGBYON, SEONGJU, OSAN, BUSAN = [125.75, 39.80], [128.17, 35.93], [127.03, 37.09], [129.07, 35.18]
WASH = [-77.04, 38.9]
MID = [127.15, 38.55]
NSEOUL = [127.03, 37.69]
DMZ = [[126.45, 37.75], PANM, [126.95, 38.15], [127.25, 38.32], [127.8, 38.35], [128.37, 38.6]]   # approximate line
GUNS = [[126.55, 38.03], [126.85, 38.08], [127.15, 38.05]]                                         # approximate belt
HL = [hl("408", AMBER, 0.10), hl("410", TEAL, 0.10)]
HL_NK = [hl("408", AMBER, 0.12)]
LEG = [{"text": "NORTH KOREA", "color": AMBER}, {"text": "SOUTH KOREA", "color": TEAL}]
SRC_A = "Anderson and Press, TNSR, 2025"
SRC_L = "NK News, 2026-11-04; Arms Control Association, 2026-10"
SRC_W = "Wikipedia, Korean DMZ; CRS IF13246"
SRC_Y = "Wikipedia and PBS NewsHour on the Yeonpyeong bombardment"


def RD(sid, a, b, pts, step=4.6, **kw):
    kw.setdefault("tag", "REAL DATA")
    kw.setdefault("highlight", HL)
    RG(sid, a, b, pts, step, **kw)


def SM(sid, a, b, pts, step=4.6, **kw):
    kw.setdefault("highlight", HL)
    RG(sid, a, b, pts, step, **kw)


def TC(a, b, s0, s1, label="SINCE FIRST SHELL"):
    """ticking clock T+MM:SS from s0 to s1 story seconds across [a, b]"""
    return {"clock": f"T+{int(s0) // 60:02d}:{int(s0) % 60:02d}", "clockLabel": label, "clockRate": round((s1 - s0) / (b - a), 2)}


def fire(a, b, t0, t1, src, dst=SEOUL, color=RED, n=3, label=None):
    return [ln(src[i % len(src)], offp(dst, (i - 1) * 3, 3 * (i % 2)), t0 + 0.15 * i, t1, color, label if i == 0 else None, False, 3) for i in range(n)]


def gunmk(t, label="GUNS (APPROX.)"):
    return [mk(GUNS[0], label, t, AMBER, "base", 8), mk(GUNS[1], None, t + 0.15, AMBER, "base", 8), mk(GUNS[2], None, t + 0.3, AMBER, "base", 8)]


def ring_all(t):
    return [rk("fire", t), rk("p20", t), rk("p5", t), rk("b", t), rk("p1", t)]


# ================================================================== Cold open [SIMULATION]
FL = round(W("p01", "nuclear") + 0.05, 2)          # the flash lands on "nuclear weapon"
a, b = 0.0, FL
SM("open-run", a, b, [(MID, 760), (offp(SEOUL, 0, 45), 330)], step=2.4, clock="T-03:30", clockLabel="UNTIL THE BURST", clockRate=round(210 / FL, 1),
   ships=[fly(a, b, SONDOK, SEOUL, a, b, "KN-23 CLASS MISSILE", 26)], cities=[mk(SEOUL, "YONGSAN, SEOUL", 0.3, TEAL, "target", 8)],
   labels=[lb(offp(SONDOK, -60, 40), "SONDOK, NORTH KOREA", 0.6, AMBER), lb(offp(SEOUL, -90, -35), "SOUTH KOREA", 1.6, TEAL)])
a, b = FL, W("p02", "built")
CT("open-flash", a, b, "seoul", SEOUL, [(SEOUL, 12.0), (SEOUL, 22.0)], rings=[rk("fire", a + 0.9), rk("p5", a + 2.0)], flash=a + 0.1, clock="T+00:00", clockLabel="THE BURST", clockRate=1,
   labels=[lb(offp(SEOUL, -5.0, 3.2), "10 KT AIR BURST (SIMULATED)", a + 0.7, WHITE), lb(offp(SEOUL, 2.5, -3.0), "YONGSAN, SEOUL", a + 1.7, YELLOW)])
a, b = b, S("p03")
SM("open-notreal", a, b, [(SEOUL, 260), (offp(SEOUL, 0, 90), 800)], clock="T+00:05", clockLabel="THE BURST", clockRate=1, burst={"at": SEOUL, "t": a - 6.0, "km": 10, "fade": 9},
   cities=[mk(SEOUL, "SEOUL", a + 0.3, TEAL, "dot", 8)], labels=[fl(offp(SEOUL, 0, 90), -0.28, 0.3, 700, "IT HAS NOT HAPPENED", W("p02", "not"), YELLOW)])
a, b = S("p03"), W("p03", "leaves")
SM("open-before", a, b, [(offp(SONDOK, 0, -60), 650), (SONDOK, 420)], clock="T-03:30", clockLabel="BEFORE THE BURST", clockRate=0, caption="Three and a half minutes earlier.",
   cities=[mk(SONDOK, "SONDOK AREA (SIMULATED)", a + 0.8, AMBER, "base", 8)], labels=[lb(offp(SONDOK, 40, 90), "SOUTH HAMGYONG", a + 1.5, AMBER)])
a, b = b, W("p03", "Forty")
SM("open-flight", a, b, [(offp(SEOUL, 0, 150), 700), (offp(SEOUL, 0, 90), 520), (offp(SEOUL, 0, 30), 300)], step=3.0, clock="T-03:30", clockLabel="BEFORE THE BURST", clockRate=round(210 / (b - a), 1),
   ships=[fly(a, b, SONDOK, SEOUL, a, b - 0.3, "ONE MISSILE", 26)], lines=[ln(SONDOK, SEOUL, a, a + 1.0, AMBER, "ABOUT 250 KM", True, 2)], cities=[mk(SEOUL, "SEOUL", a + 0.3, TEAL, "target", 8)])
a, b = b, S("p04")
SM("open-guns", a, b, [(offp(SEOUL, 0, 55), 300), (offp(SEOUL, 0, 40), 200), (offp(SEOUL, 0, 22), 140)], step=2.8, clock="T-43:30", clockLabel="BEFORE THE BURST", clockRate=1,
   cities=gunmk(W("p03", "guns")), lines=fire(a, b, W("p03", "opened"), b, GUNS, offp(SEOUL, 0, 12), RED, 3), labels=[lb(offp(SEOUL, -30, 40), "01:30: GUNS OPEN FIRE", a + 0.1, RED), lb(offp(SEOUL, 30, -10), "NOBODY WAS WARNED", W("p03", "nobody"), YELLOW)])
a, b = S("p04"), S("p05")
CT("open-stop", a, b, "seoul", SEOUL, [(SEOUL, 34.0), (SEOUL, 20.0), (SEOUL, 14.0)], rings=[rk("fire", a + 0.4), rk("p5", a + 1.5), rk("p1", a + 3.0)], clock="T+00:00", clockLabel="THE BURST", clockRate=0,
   labels=[lb(offp(SEOUL, -8.5, 5.0), "A WAR OF SHELLS", W("p04", "war"), WHITE), lb(offp(SEOUL, 5.5, -4.5), "COULD ANYONE HAVE STOPPED IT?", W("p04", "could"), YELLOW)])

# ================================================================== Chapter 01 [REAL DATA]
a = chapter("c1-card", S("p05"), 3.7, "CHAPTER 01", "The city inside the range", "REAL DATA")
b = W("p05", "north-east")
RD("c1-launch", a, b, [(offp(SONDOK, 0, -140), 800), (SONDOK, 460)], source=SRC_L, caption="4 November 2026.",
   ships=[ship([SONDOK, offp(SONDOK, 330, -70 - 30 * i)], a + 1.0 + 0.4 * i, a + 5.5, "pla", AMBER, "SEVERAL MISSILES" if i == 0 else None, 22, t=a + 1.0 + 0.4 * i) for i in range(3)],
   labels=[lb(offp(SONDOK, -40, 70), "SONDOK", W("p05", "Sondok"), AMBER), lb(offp(SONDOK, -60, -60), "SOUTH HAMGYONG", W("p05", "Hamgyong"), AMBER)])
a, b = b, W("p05", "Joint")
RD("c1-pyongyang", a, b, [(offp(PYG, 50, 60), 560), (offp(PYG, 70, 70), 420)], source=SRC_L, lines=[ln(SONDOK, PYG, a, a + 1.0, AMBER, "ABOUT 170 KM", True, 3)],
   cities=[mk(SONDOK, "SONDOK", a, AMBER, "base", 8), mk(PYG, "PYONGYANG", W("p05", "Pyongyang"), AMBER, "dot", 8)])
a, b = b, S("p06")
RD("c1-jcs", a, b, [(offp(MID, 0, 30), 900), (offp(MID, 0, 20), 640)], source=SRC_L, clock="09:52", clockLabel="FIRST LAUNCH REPORTED", clockRate=0,
   cities=[mk([126.98, 37.57], "SOUTH KOREA'S JOINT CHIEFS", a + 0.2, TEAL, "dot", 8)], ships=[ship([SONDOK, offp(SONDOK, 330, -90)], a + 0.8, b - 0.3, "pla", AMBER, "FIRST LAUNCH", 24)])
a, b = b, W("p06", "The")
RD("c1-sondok", a, b, [(offp(SONDOK, 0, -80), 600), (SONDOK, 330)], source=SRC_L, cities=[mk(SONDOK, "SONDOK", a + 0.2, AMBER, "target", 8)],
   labels=[lb(offp(SONDOK, 55, 40), "OUR LAUNCH AREA FOR ONE MISSILE", W("p06", "uses"), YELLOW)])
a, b = b, S("p07")
RD("c1-real", a, b, [(SONDOK, 360), (offp(SONDOK, 0, -20), 240)], source=SRC_L, cities=[mk(SONDOK, "SONDOK", a, AMBER, "target", 8)],
   labels=[lb(offp(SONDOK, -45, 30), "THE PLACE IS REAL", a + 0.1, WHITE), lb(offp(SONDOK, 35, -22), "THE SHOT IS NOT", W("p06", "shot"), YELLOW)])
a, b = S("p07"), W("p07", "flew")
RD("c1-oct", a, b, [(offp(WONSAN, -80, 0), 800), (WONSAN, 520)], source=SRC_L, caption="29 October 2026.", cities=[mk(WONSAN, "WONSAN", W("p07", "Wonsan"), AMBER, "target", 8)],
   labels=[lb(offp(WONSAN, 60, 90), "ABOUT 10 SHORT-RANGE MISSILES", W("p07", "about"), YELLOW)])
a, b = b, W("p07", "NK")
RD("c1-sea", a, b, [(offp(WONSAN, 120, 0), 700), (offp(WONSAN, 220, 20), 800)], source=SRC_L,
   ships=[ship([WONSAN, offp(WONSAN, 330 + 20 * i, 25 * (i - 2))], a + 0.2 * i, b - 0.3, "pla", AMBER, "MISSILES" if i == 0 else None, 20, t=a + 0.2 * i) for i in range(6)],
   labels=[lb(offp(WONSAN, 190, -70), "SEA OF JAPAN", W("p07", "Sea"), WHITE)])
a, b = b, S("p08")
RD("c1-four", a, b, [(offp(WONSAN, 60, 20), 900), (offp(WONSAN, 100, 30), 700)], source=SRC_L,
   ships=[ship([WONSAN, offp(WONSAN, 300, 15 * i)], W("p07", "four") + 0.5 * i, b - 0.2, "pla", AMBER, None, 20) for i in range(4)],
   labels=[lb(offp(WONSAN, 120, 100), "FOUR LAUNCH EVENTS", W("p07", "four"), YELLOW), lb(offp(WONSAN, 130, -90), "IN ONE WEEK (NK NEWS)", W("p07", "week"), WHITE)])
a, b = S("p08"), W("p08", "guided")
RD("c1-sep", a, b, [(offp(MID, 0, 40), 950), (offp(MID, 0, 20), 700)], source="Herald Corp, 2026-09-24", caption="22 September 2026.",
   labels=[lb(offp(MID, 80, 150), "NORTH KOREA TESTS A", a + 0.3, AMBER), lb(offp(MID, 80, 110), "240 MM GUIDED ROCKET", W("p08", "upgraded"), YELLOW)])
a, b = b, W("p08", "which")
RD("c1-range", a, b, [(offp(SEOUL, 0, 60), 300), (offp(SEOUL, 0, 20), 440)], source="Herald Corp, 2026-09-24", cities=[mk(SEOUL, "SEOUL", a, TEAL, "dot", 8)],
   lines=[ln([126.9, 38.2], [126.9, 37.2], W("p08", "claims"), W("p08", "claims") + 2.4, AMBER, "CLAIMED RANGE: 115 KM", True, 4)])
a, b = b, S("p09")
RD("c1-claim", a, b, [(offp(SEOUL, 0, 20), 440), (offp(SEOUL, 0, 0), 340), (offp(SEOUL, 0, 40), 600)], source="Herald Corp, 2026-09-24", cities=[mk(SEOUL, "SEOUL", a, TEAL, "dot", 8)],
   lines=[ln([126.9, 38.2], [126.9, 37.2], a, a + 0.1, AMBER, None, True, 4)],
   labels=[lb(offp(SEOUL, 20, -25), "IT WOULD REACH PAST SEOUL", W("p08", "past"), YELLOW), lb(offp(SEOUL, -40, 70), "NORTH KOREA'S CLAIM: NOT VERIFIED", W("p08", "claim"), WHITE)])
a, b = S("p09"), W("p09", "Seoul's")
RD("c1-250", a, b, [(MID, 700), (offp(MID, 0, -10), 600)], source=SRC_A, ships=[fly(a, b, SONDOK, SEOUL, a + 0.4, b - 0.4, None, 24, AMBER)],
   lines=[ln(SONDOK, SEOUL, a + 0.3, a + 1.3, AMBER, "ABOUT 250 KM", True, 3)], cities=[mk(SEOUL, "SEOUL", a + 0.2, TEAL, "target", 8), mk(SONDOK, "SONDOK", a, AMBER, "base", 8)],
   labels=[lb(offp(MID, 100, -30), "A MISSILE NEEDS ABOUT 250 KM", W("p09", "about"), YELLOW)])
a, b = b, S("p10")
RD("c1-30km", a, b, [(offp(SEOUL, 0, 25), 200), (offp(SEOUL, 0, 30), 160), (offp(SEOUL, 0, 24), 190)], step=4.7, source=SRC_A,
   lines=[ln(NSEOUL, offp(NSEOUL, 0, 30), W("p09", "thirty"), W("p09", "thirty") + 1.5, AMBER, "ABOUT 30 KM", False, 4), ln(SEOUL, PANM, W("p09", "Central") + 0.3, W("p09", "Central") + 1.8, YELLOW, "ABOUT 50 KM", False, 4)],
   cities=[mk(NSEOUL, "NORTHERN SEOUL", W("p09", "northern"), TEAL, "dot", 8), mk(PANM, "PANMUNJOM", W("p09", "Panmunjom"), AMBER, "target", 8), mk([126.978, 37.567], "CENTRAL SEOUL", W("p09", "Central"), TEAL, "dot", 8)])
a, b = S("p10"), W("p10", "created")
RD("c1-dmz", a, b, [(offp(PANM, 60, 40), 360), (offp(PANM, 80, 30), 300)], source=SRC_W, legend=LEG,
   lines=[ln(DMZ[i], DMZ[i + 1], a + 0.3 + 0.35 * i, a + 0.9 + 0.35 * i, YELLOW, "THE DMZ" if i == 1 else None, False, 5) for i in range(len(DMZ) - 1)],
   labels=[lb(offp(PANM, 70, -40), "BETWEEN THEM: 4 KM WIDE", W("p10", "four"), WHITE)])
a, b = b, W("p11", "North") if False else S("p11")
RD("c1-armistice", a, b, [(offp(PANM, 140, 20), 450), (offp(PANM, 90, 10), 330)], source=SRC_W, legend=LEG, highlight=HL,
   lines=[ln(DMZ[i], DMZ[i + 1], a, a + 0.1, YELLOW, None, False, 5) for i in range(len(DMZ) - 1)],
   labels=[lb(offp(PANM, 130, 70), "ARMISTICE, JULY 1953", W("p10", "armistice"), WHITE), lb(offp(PANM, 140, -60), "NO PEACE TREATY EVER FOLLOWED", W("p10", "No"), YELLOW)])
a, b = S("p11"), W("p11", "long-range")
RD("c1-guns", a, b, [(offp(SEOUL, 0, 50), 230), (offp(SEOUL, 0, 55), 170)], source=SRC_A, legend=LEG, cities=gunmk(W("p11", "guns")) + [mk(SEOUL, "SEOUL", a + 0.2, TEAL, "dot", 8)],
   lines=[ln(DMZ[i], DMZ[i + 1], a, a + 0.1, YELLOW, None, False, 4) for i in range(len(DMZ) - 1)],
   labels=[lb(offp(SEOUL, -30, 95), "NORTH OF THE LINE: THE GUNS", a + 0.2, AMBER), lb(offp(SEOUL, 40, 90), "ONE STUDY'S COUNT", W("p11", "study"), WHITE)])
a, b = b, W("p11", "in")
RD("c1-count", a, b, [(offp(SEOUL, 0, 55), 170), (offp(SEOUL, 10, 60), 240), (offp(SEOUL, 0, 50), 200)], step=4.2, source=SRC_A, legend=LEG, cities=gunmk(a - 1) + [mk(SEOUL, "SEOUL", a, TEAL, "dot", 8)],
   labels=[lb(offp(SEOUL, -45, 78), "162 GUNS, 170 MM", W("p11", "sixty-two"), AMBER), lb(offp(SEOUL, 45, 70), "162 ROCKET LAUNCHERS, 240 MM", W("p11", "sixty-two", 2), AMBER), lb(offp(SEOUL, 0, 25), "AVAILABLE AGAINST SEOUL", W("p11", "against"), YELLOW)])
a, b = b, S("p12")
sh = [offp(SEOUL, -30 + 12 * i, 40 + 6 * (i % 3)) for i in range(9)]
RD("c1-shelters", a, b, [(offp(SEOUL, 0, 40), 240), (offp(SEOUL, 0, 25), 200), (offp(SEOUL, 0, 35), 330)], step=4.8, source=SRC_A, legend=LEG, cities=[mk(sh[i], "171 HARDENED SHELTERS" if i == 0 else None, W("p11", "shelters") + 0.12 * i, AMBER, "dot", 7) for i in range(9)] + [mk(SEOUL, "SEOUL", a, TEAL, "dot", 8)],
   rings=[rg(SEOUL, 60, W("p11", "within"), AMBER, "WITHIN 60 KM OF THE CITY", True)],
   lines=[ln(GUNS[1], offp(GUNS[1], 0, -40), W("p11", "shell"), W("p11", "shell") + 1.6, RED, "SHELL: UP TO ABOUT 40 KM", False, 4)])
a, b = S("p12"), W("p12", "packed")
CT("c1-people", a, b, "seoul", SEOUL, [(offp(SEOUL, 0, 5), 50.0), (offp(SEOUL, 0, 3), 32.0)], tag="REAL DATA", source="Wikipedia, Seoul; Seoul Metropolitan Government",
   labels=[lb(offp(SEOUL, -12, 12), "ABOUT 9.5 MILLION PEOPLE", W("p12", "nine"), YELLOW)])
a, b = b, S("p13")
CT("c1-density", a, b, "seoul", SEOUL, [(offp(SEOUL, -6, 0), 24.0), (offp(SEOUL, 4, -3), 18.0)], tag="REAL DATA", source="Wikipedia, Seoul; Seoul Metropolitan Government",
   labels=[lb(offp(SEOUL, -6, 7), "16,000 PEOPLE PER KM²", W("p12", "sixteen"), YELLOW), lb(offp(SEOUL, 5, -5), "605 KM² OF CITY", a + 0.2, WHITE)])
a, b = S("p13"), S("p14")
RD("c1-shield", a, b, [(offp(SEOUL, 0, 70), 420), (offp(SEOUL, 0, 80), 560), (offp(SEOUL, 0, 90), 800)], step=3.4, legend=LEG, source=SRC_A, cities=gunmk(a + 0.2) + [mk(SEOUL, "SEOUL", a, TEAL, "dot", 8)],
   rings=[rg(SEOUL, 60, a + 0.3, AMBER, "THE SHIELD", True)], ships=[fly(a, b, SONDOK, SEOUL, W("p13", "reach") + 0.3, b - 0.3, None, 24, RED)],
   labels=[lb(offp(SEOUL, 80, 150), "IF THE SHIELD BEGAN TO FAIL...", W("p13", "if"), WHITE), lb(offp(SONDOK, 40, 0), "WHAT WOULD NORTH KOREA REACH FOR?", W("p13", "reach"), YELLOW)])

# ================================================================== Chapter 02 [REAL HISTORY]
a = chapter("c2-card", S("p14"), 3.7, "CHAPTER 02", "How fast it has gone wrong before", "REAL HISTORY")
b = W("p14", "South")
RH = lambda *x, **k: RD(*x, **{"tag": "REAL HISTORY", **k})
RH("c2-yeon", a, b, [(offp(YEON, 70, 20), 330), (YEON, 240)], source=SRC_Y, caption="23 November 2010.", cities=[mk(YEON, "YEONPYEONG ISLAND", W("p14", "Yeonpyeong"), TEAL, "target", 8)],
   rings=[rg(YEON, 8, W("p14", "two"), RED, "WAVE ONE", False), rg(YEON, 16, W("p14", "waves") + 0.5, RED, "WAVE TWO", False)], labels=[lb(offp(YEON, -70, 40), "NORTH KOREA SHELLS THE ISLAND", W("p14", "shelled"), AMBER)])
a, b = b, W("p14", "Four")
RH("c2-return", a, b, [(offp(YEON, 30, 10), 230), (offp(YEON, -10, 20), 300), (offp(YEON, -30, 15), 220)], step=4.7, source=SRC_Y,
   cities=[mk(YEON, "YEONPYEONG", a, TEAL, "dot", 8), mk([125.42, 37.85], "NORTH KOREAN COAST (APPROX.)", a + 0.2, AMBER, "dot", 8)],
   lines=[ln(YEON, [125.42, 37.85], W("p14", "answered"), W("p14", "answered") + 1.4, TEAL, None, False, 3), ln(YEON, [125.5, 37.95], W("p14", "general"), W("p14", "general") + 1.4, YELLOW, None, True, 3)],
   labels=[lb(offp(YEON, 60, 50), "FIRST RETURN FIRE: GENERAL AREAS", W("p14", "general"), YELLOW), lb(offp(YEON, 55, -35), "ABOUT 13 MIN TO HIT THE LAUNCHER", W("p14", "thirteen"), WHITE)])
a, b = b, S("p16")
RH("c2-died", a, b, [(offp(YEON, 20, 20), 280), (offp(SEOUL, -50, 60), 420)], step=4.5, source=SRC_Y, legend=LEG,
   labels=[lb(offp(YEON, -60, -30), "FOUR PEOPLE DIED", a + 0.1, RED), lb(offp(SEOUL, 20, 75), "EXTRA FIRE: LITTLE HELP EARLY", W("p15", "little"), YELLOW)], cities=gunmk(W("p15", "extra")))
a, b = S("p16"), W("p16", "and")
RH("c2-mines15", a, b, [(offp(PANM, 40, 0), 280), (offp(PANM, 30, 0), 200), (offp(PANM, 40, 10), 340)], step=4.3, source="CFR, 2015-08-24", legend=LEG,
   lines=[ln(DMZ[i], DMZ[i + 1], a, a + 0.1, YELLOW, None, False, 4) for i in range(len(DMZ) - 1)], cities=[mk(offp(PANM, 25, -5), "MINES, AUGUST 2015", W("p16", "mines"), RED, "target", 8)],
   labels=[lb(offp(PANM, 50, 50), "TWO SOUTH KOREAN SOLDIERS HURT", W("p16", "injured"), WHITE), lb(offp(PANM, 60, -35), "WITHIN 3 WEEKS: FIRE TRADED", W("p16", "Within"), YELLOW)])
a, b = b, W("p16", "Marathon")
RH("c2-ultimatum", a, b, [(offp(PANM, 10, 60), 700), (offp(PANM, 0, 30), 420)], source="CFR, 2015-08-24", legend=LEG, clock="17:00", clockLabel="NORTH'S ULTIMATUM: OR ALL-OUT WAR", clockRate=0,
   lines=[ln(offp(GUNS[1], 0, 10), offp(SEOUL, 0, 12), a + 0.2, a + 1.6, RED, None, False, 3), ln(offp(SEOUL, 10, 12), offp(GUNS[1], 10, 0), a + 0.8, a + 2.1, TEAL, None, False, 3)],
   labels=[lb(offp(PANM, 90, 90), "ULTIMATUM: 17:00 OR ALL-OUT WAR", W("p16", "ultimatum"), RED)])
a, b = b, S("p17")
RH("c2-talks", a, b, [(offp(PANM, 0, 5), 200), (offp(PANM, 10, 0), 160), (offp(PANM, -10, 0), 220)], step=3.7, source="CFR, 2015-08-24", cities=[mk(PANM, "PANMUNJOM", a + 0.2, WHITE, "target", 8)],
   labels=[lb(offp(PANM, 30, 30), "MARATHON TALKS", W("p16", "talks"), YELLOW), lb(offp(PANM, 40, -25), "ENDED 25 AUGUST", W("p16", "twenty-fifth"), WHITE), lb(offp(PANM, -40, 45), "NORTH EXPRESSES REGRET", W("p16", "expressing"), TEAL)])
a, b = S("p17"), W("p17", "Last")
RH("c2-mines26", a, b, [(offp(PANM, 40, 0), 320), (offp(PANM, 50, 10), 240), (offp(PANM, 30, 5), 380)], step=3.6, source="Al Jazeera, 2026-10-29; Korea Herald, 2026-10-23", legend=LEG,
   lines=[ln(DMZ[i], DMZ[i + 1], a, a + 0.1, YELLOW, None, False, 4) for i in range(len(DMZ) - 1)],
   cities=[mk(offp(PANM, 25, -5), "21 SEPTEMBER 2026", W("p17", "twenty-first"), RED, "target", 8)],
   labels=[lb(offp(PANM, 60, 45), "THAT WAS A MINE BLAST", W("p17", "mine"), WHITE), lb(offp(PANM, 70, -40), "THREE SOLDIERS INJURED", W("p17", "injured"), WHITE)])
a, b = b, S("p18")
RH("c2-offer", a, b, [(offp(MID, 0, -40), 560), (offp(MID, 0, -20), 460), (offp(MID, 20, 0), 620)], step=4.2, source="Al Jazeera, 2026-10-29; Korea Herald, 2026-10-23", legend=LEG,
   lines=[ln([126.98, 37.57], PYG, W("p17", "offered"), W("p17", "offered") + 2.2, TEAL, "SEOUL'S OFFER: 23 OCT", False, 4)],
   cities=[mk([126.98, 37.57], "SEOUL", a, TEAL, "dot", 8), mk(PYG, "PYONGYANG", W("p17", "answered"), AMBER, "dot", 8)],
   labels=[lb(offp(PYG, 95, -30), "LAST TIME, THE TALKS HELD", a + 0.2, WHITE), lb(offp(PYG, 100, 40), "NO ANSWER THE YEAR BEFORE", W("p17", "had"), YELLOW)])
a, b = S("p18"), W("p18", "Seoul")
RH("c2-1994", a, b, [(offp(PANM, 40, 0), 280), (offp(PANM, 20, 0), 200)], source="Wikipedia, 1994 North Korean nuclear crisis", cities=[mk(PANM, "PANMUNJOM, 1994", W("p18", "Panmunjom"), WHITE, "target", 8)],
   labels=[lb(offp(PANM, 45, 40), "1994: A NORTH KOREAN NEGOTIATOR", W("p18", "ninety-four"), AMBER)])
a, b = b, W("p18", "Jimmy")
RH("c2-flames", a, b, [(offp(SEOUL, 0, 20), 190), (offp(SEOUL, 0, 15), 160), (offp(SEOUL, 0, 20), 210)], step=3.2, source="Wikipedia, 1994 North Korean nuclear crisis", legend=LEG,
   zones=[zn(circ([126.978, 37.567], 12), W("p18", "sea"), ORANGE, "A SEA OF FLAMES", 0.28, True, 2.4, True)], cities=[mk([126.978, 37.567], "SEOUL", a, TEAL, "dot", 8)],
   labels=[lb(offp(SEOUL, 28, 38), "THE THREAT: SEOUL IN FLAMES", a + 0.2, ORANGE), lb(offp(SEOUL, -30, -25), "US WEIGHED STRIKING YONGBYON", W("p18", "weighed"), BLUE)])
a, b = b, S("p19")
RH("c2-carter", a, b, [(offp(YONGBYON, 30, -60), 520), (offp(PYG, 20, 20), 330), (offp(PYG, 0, 0), 450)], step=3.3, source="Wikipedia, 1994 North Korean nuclear crisis",
   cities=[mk(YONGBYON, "YONGBYON", a + 0.2, AMBER, "target", 8), mk(PYG, "PYONGYANG", W("p18", "Carter's"), AMBER, "dot", 8)],
   labels=[lb(offp(PYG, 80, 40), "CARTER'S VISIT HELPED CALL IT OFF", W("p18", "visit"), BLUE), lb(offp(PYG, -60, -50), "TALKS HELD THEN TOO", W("p18", "Talks"), TEAL)])
a, b = S("p19"), W("p19", "judges")
RH("c2-law", a, b, [(offp(PYG, 40, -20), 600), (offp(PYG, 0, 0), 420)], source="Arms Control Association, 2022-10", cities=[mk(PYG, "PYONGYANG", a + 0.1, AMBER, "target", 8)],
   labels=[lb(offp(PYG, 90, 80), "SEPTEMBER 2022: A NEW LAW", a + 0.2, AMBER), lb(offp(PYG, 90, -80), "NUCLEAR USE ALLOWED", W("p19", "allows"), RED)])
a, b = b, S("p20")
RH("c2-auto", a, b, [(offp(PYG, 20, -10), 360), (offp(PYG, 40, -40), 520), (offp(PYG, 60, -60), 700)], step=4.7, source="Arms Control Association, 2022-10", legend=LEG,
   rings=[rg(PYG, 15, W("p19", "automatically"), RED, "IF COMMAND IS ATTACKED", False)], cities=[mk(PYG, "COMMAND", a, AMBER, "target", 8)],
   labels=[lb(offp(PYG, 80, 60), "IF A FATAL ATTACK IS IMMINENT", W("p19", "imminent"), YELLOW), lb(offp(PYG, 100, -70), "A STRIKE IS AUTOMATIC", W("p19", "automatically"), RED)])
a, b = S("p20"), S("p21")
RH("c2-rule", a, b, [(offp(PYG, 50, -20), 700), (offp(MID, 0, 0), 900)], source="Arms Control Association, 2022-10", legend=LEG,
   labels=[lb(offp(PYG, 100, 90), "THE RULE ALREADY EXISTS", a + 0.2, WHITE), lb(offp(PYG, 100, 40), "WHAT WOULD PYONGYANG BELIEVE?", W("p20", "question"), YELLOW), lb(offp(PYG, 100, -10), "AND WHEN?", W("p20", "when"), RED)],
   cities=[mk(PYG, "PYONGYANG", a, AMBER, "dot", 8), mk([126.98, 37.57], "SEOUL", a + 0.3, TEAL, "dot", 8)])

# ================================================================== Chapter 03 [SIMULATION]
a = chapter("c3-card", S("p21"), 3.7, "CHAPTER 03", "The trigger", "SIMULATION")
b = S("p22")
SM("c3-nohotline", a, b, [(offp(MID, 0, 0), 820), (offp(MID, 0, -20), 560)], legend=LEG, **DAY(0), cities=[mk(PYG, "PYONGYANG", a, AMBER, "dot", 8), mk([126.98, 37.57], "SEOUL", a, TEAL, "dot", 8)],
   lines=[ln([126.98, 37.57], PYG, a + 0.2, a + 1.4, RED, "NO HOTLINE ANSWERS", True, 4)], labels=[lb(offp(MID, 100, -50), "THE MINE BLAST DOES NOT END LIKE 2015", a + 0.1, YELLOW), lb(offp(MID, 100, 80), "NO TALKS BEGIN", W("p21", "talks"), RED)])
a, b = b, S("p23")
SM("c3-days", a, b, [(offp(PANM, 40, 0), 420), (offp(PANM, 20, 0), 300), (offp(PANM, 60, -20), 520)], step=3.4, legend=LEG, **DAY(1),
   lines=[ln(DMZ[i], DMZ[i + 1], a, a + 0.1, YELLOW, None, False, 4) for i in range(len(DMZ) - 1)],
   ships=[ship([SONDOK, offp(SONDOK, 330, -90)], W("p22", "missiles") - 0.5, b - 0.3, "pla", AMBER, "MORE MISSILES", 22), ship([WONSAN, offp(WONSAN, 330, -40)], W("p22", "missiles") - 0.3, b - 0.3, "pla", AMBER, None, 22)],
   labels=[lb(offp(PANM, 60, 40), "DAY ONE: A CLASH ALONG THE LINE", a + 0.1, RED), lb(offp(PANM, 80, -35), "DAY TWO: MORE FIRE", W("p22", "More"), RED)])
a, b = S("p23"), W("p23", "We")
SM("c3-fire", a, b, [(offp(SEOUL, 0, 60), 520), (offp(SEOUL, 0, 50), 260), (offp(SEOUL, 0, 30), 380)], step=3.0, legend=LEG, clock="01:30", clockLabel="DAY 03, SEOUL TIME", clockRate=0,
   cities=gunmk(W("p23", "opens")) + [mk([126.978, 37.567], "SEOUL", a + 0.2, TEAL, "target", 8)], lines=fire(a, b, W("p23", "opens"), b, GUNS, [126.978, 37.567], RED, 3, "ARTILLERY ON THE CAPITAL"),
   labels=[lb(offp(SEOUL, -60, 80), "DAY THREE, 01:30", a + 0.1, WHITE), lb(offp(SEOUL, 70, 25), "NORTH KOREA OPENS FIRE", W("p23", "opens"), RED)])
a, b = b, S("p25")
SM("c3-choice", a, b, [(offp(SEOUL, 0, 35), 200), (offp(SEOUL, 0, 22), 150), (offp(SEOUL, 0, 15), 120)], step=3.4, legend=LEG, clock="01:30", clockLabel="DAY 03, SEOUL TIME", clockRate=1,
   cities=gunmk(a) + [mk(NSEOUL, "NORTHERN DISTRICTS", W("p24", "northern"), TEAL, "dot", 8)], lines=fire(a, b, a, b, GUNS, NSEOUL, RED, 3),
   labels=[lb(offp(SEOUL, -25, 50), "WE CHOOSE THAT. NO SOURCE SAYS IT WILL", W("p23", "choose"), YELLOW), lb(offp(SEOUL, 28, 12), "INSIDE THE RANGE", W("p24", "inside"), RED), lb(offp(SEOUL, 28, -3), "NO WARNING TIME AT ALL", W("p24", "warning"), WHITE)])
a, b = b, S("p26")
SM("c3-hour", a, b, [(offp(SEOUL, 0, 50), 420), (offp(SEOUL, 0, 25), 260), (SEOUL, 150)], step=1.7, legend=LEG, clock="T-60:00", clockLabel="TO ANSWER", clockRate=round(3600 / (b - a), 0),
   cities=gunmk(a + 0.3, "GUNS (APPROX.)") + [mk([126.978, 37.567], "SEOUL", a, TEAL, "target", 8)], lines=fire(a, b, a + 0.5, b, GUNS, [126.978, 37.567], RED, 3), zones=[zn(circ([126.978, 37.567], 15), a + 0.2, RED, "UNDER FIRE", 0.18, True, 2.4, True)],
   labels=[lb(offp(SEOUL, 20, 10), "A QUESTION TO ANSWER WITHIN THE HOUR", W("p25", "question"), YELLOW)])

# ================================================================== Chapter 04 [SIMULATION]
CS = [126.978, 37.567]
a = chapter("c4-card", S("p26"), 3.7, "CHAPTER 04", "Forty minutes", "SIMULATION")
b = W("p26", "rocket")
SM("c4-m0", a, b, [(offp(SEOUL, 0, 45), 300), (offp(SEOUL, 0, 38), 220)], step=3.2, legend=LEG, **TC(a, b, 0, 300),
   cities=gunmk(a + 0.2), lines=fire(a, b, a + 0.6, b, GUNS, CS, RED, 3),
   labels=[lb(offp(SEOUL, -40, 80), "MINUTE 0: THE SHELTERS OPEN", a + 0.3, WHITE), lb(offp(SEOUL, 30, 80), "KOKSAN GUNS: 2 ROUNDS / 5 MIN", W("p26", "Koksan"), RED)])
a, b = b, S("p27")
SM("c4-m0b", a, b, [(offp(SEOUL, 0, 60), 450), (offp(SEOUL, 20, 40), 300), (offp(SEOUL, 0, 52), 340)], step=3.0, legend=LEG, **TC(a, b, 300, 590),
   cities=gunmk(a - 1, "ROCKET LAUNCHERS (APPROX.)") + [mk([127.35, 38.1], "KOKSAN", a + 0.2, AMBER, "base", 8)],
   lines=[ln([127.35, 38.1], offp(CS, 6, 4), a + 0.3, b, ORANGE, "SALVOS IN 1 TO 2 MIN", False, 3)] + fire(a, b, a + 0.8, b, GUNS, CS, RED, 3),
   labels=[lb(offp(SEOUL, -40, 80), "ROCKET SALVOS EVERY 1 TO 2 MIN", a + 0.4, ORANGE)])
a, b = b, W("p27", "with")
SM("c4-m10", a, b, [(offp(SEOUL, 0, 30), 260), (offp(SEOUL, 0, 40), 200), (offp(SEOUL, 0, 50), 280)], step=3.3, legend=LEG, **TC(a, b, 600, 700),
   cities=gunmk(a - 1) + [mk(offp(CS, 0, -20), "ALLIED COUNTER-BATTERY", W("p27", "allied"), TEAL, "base", 8)],
   lines=[ln(offp(CS, -5, -18), GUNS[i], W("p27", "counter-battery") + 0.2 * i, W("p27", "counter-battery") + 1.8, TEAL, None, False, 3) for i in range(3)],
   labels=[lb(offp(SEOUL, -45, 95), "MINUTE 10", a + 0.2, WHITE), lb(offp(SEOUL, 50, 75), "ONE MODEL: COUNTER-FIRE BEGINS", W("p27", "model"), YELLOW)])
a, b = b, S("p28")
SM("c4-m10b", a, b, [(offp(SEOUL, 0, 55), 220), (offp(SEOUL, 10, 62), 160), (offp(SEOUL, 0, 52), 260)], step=4.3, legend=LEG, **TC(a, b, 700, 900),
   cities=[mk(offp(GUNS[i], 5 * i - 5, 4 * i - 4), "SHELTER DISABLED: ABOUT 2 IN 3" if i == 0 else None, W("p27", "two") + 0.3 * i, TEAL, "target", 8) for i in range(3)] + [mk(offp(GUNS[2], 30, -10), None, a, AMBER, "base", 8)],
   labels=[lb(offp(SEOUL, -40, 100), "GUIDED ROCKETS HIT SHELTERS", W("p27", "guided"), TEAL), lb(offp(SEOUL, 50, 90), "RADAR FINDS HALF THE MOBILE GUNS", W("p27", "radar"), YELLOW)])
a, b = S("p28"), W("p28", "In")
SM("c4-m20", a, b, [(offp(SEOUL, 0, 40), 300), (offp(SEOUL, 0, 30), 220)], step=4.2, legend=LEG, **TC(a, b, 1200, 1260),
   cities=gunmk(a - 1), lines=fire(a, b, a + 0.3, b, GUNS, CS, RED, 3), labels=[lb(offp(SEOUL, -30, 70), "MINUTE 20", a + 0.2, WHITE), lb(offp(SEOUL, 30, 70), "THE SHELTERS STILL FIRE", W("p28", "still"), RED)])
a, b = b, W("p28", "our")
RH("c4-2010", a, b, [(offp(YEON, 50, 10), 360), (offp(YEON, 20, 10), 250)], step=3.6, source=SRC_Y, tag="REAL HISTORY",
   cities=[mk(YEON, "YEONPYEONG, 2010", a + 0.2, TEAL, "dot", 8)],
   labels=[lb(offp(YEON, 80, 60), "THE REAL RECORD OF 2010", a + 0.2, WHITE), lb(offp(YEON, 90, -50), "FIRST RETURN FIRE LANDED LATE", W("p28", "late"), YELLOW), lb(offp(YEON, -40, -60), "AND IN THE WRONG PLACE", W("p28", "wrong"), RED)])
a, b = b, S("p29")
SM("c4-slow", a, b, [(offp(SEOUL, 0, 45), 240), (offp(SEOUL, 0, 52), 330)], step=4.6, legend=LEG, **TC(a, b, 1500, 2200),
   cities=gunmk(a - 1), lines=fire(a, b, a + 0.2, b, GUNS, CS, RED, 3), labels=[lb(offp(SEOUL, 0, 85), "IN OUR SIMULATION: SILENCED TOO SLOWLY", W("p28", "silenced"), YELLOW)])
a, b = S("p29"), W("p29", "leaders")
SM("c4-m40", a, b, [(offp(SEOUL, 0, 50), 400), (offp(MID, 0, 0), 800)], step=3.7, legend=LEG, **TC(a, b, 2400, 2430),
   cities=gunmk(a - 1) + [mk(PYG, "PYONGYANG", W("p29", "Pyongyang") - 1.5, AMBER, "dot", 8)], lines=fire(a, b, a + 0.2, b, GUNS, CS, RED, 3),
   labels=[lb(offp(SEOUL, 0, 105), "MINUTE 40: WE ASSUME THE ARTILLERY FAILS", a + 0.3, WHITE), lb(offp(MID, 100, 80), "ONE STUDY: IF IT COLLAPSES", W("p29", "collapses"), YELLOW)])
a, b = b, S("p30")
SM("c4-judge", a, b, [(offp(PYG, 40, -30), 520), (offp(PYG, 20, 0), 330), (offp(PYG, 0, 0), 450)], step=4.8, legend=LEG, **TC(a, b, 2430, 2500),
   cities=[mk(PYG, "PYONGYANG", a, AMBER, "target", 8)], rings=[rg(PYG, 18, W("p29", "judge"), RED, "COMMAND UNDER THREAT", False)],
   labels=[lb(offp(PYG, 100, 60), "PRESSURE TO USE NUCLEAR WEAPONS", W("p29", "pressure"), RED), lb(offp(PYG, 100, -60), "IN OUR SIMULATION: THEY JUDGE THE THREAT", W("p29", "judge"), YELLOW)])
a, b = S("p30"), W("p30", "It")
SM("c4-launch", a, b, [(offp(SONDOK, 0, -60), 560), (SONDOK, 330), (offp(SONDOK, 0, -40), 480)], step=4.2, clock="02:10", clockLabel="DAY 03, SEOUL TIME", clockRate=0,
   cities=[mk(SONDOK, "SONDOK AREA", W("p30", "Sondok"), AMBER, "target", 8)], rings=[rg(SONDOK, 18, W("p30", "leaves"), RED, None, False)],
   ships=[fly(a, b, SONDOK, offp(SONDOK, 30, -200), W("p30", "leaves"), b + 6, None, 24, RED)],
   labels=[lb(offp(SONDOK, -90, 80), "02:10 IN THE MORNING", a + 0.1, WHITE), lb(offp(SONDOK, 90, 30), "ONE MISSILE LEAVES", W("p30", "leaves"), RED), lb(offp(SONDOK, 90, -45), "ONE, NOT A SALVO", W("p30", "salvo"), YELLOW)])
a, b = b, W("p30", "of")
SM("c4-kn23", a, b, [(offp(SONDOK, 0, -80), 560), (offp(SONDOK, 0, -150), 800)], step=4.4, clock="02:10", clockLabel="DAY 03, SEOUL TIME", clockRate=0,
   ships=[fly(a, b, SONDOK, SEOUL, a - 1.0, a + 18, "KN-23 CLASS MISSILE", 26, RED)],
   labels=[lb(offp(SONDOK, 100, 30), "KN-23 CLASS MISSILE", W("p30", "KN-23"), AMBER), lb(offp(SONDOK, 100, -60), "HWASAN-31 CLASS WARHEAD", W("p30", "Hwasan-31"), RED)])
a, b = b, S("p31")
SM("c4-10kt", a, b, [(offp(SONDOK, 0, -150), 800), (offp(MID, 0, -20), 900)], step=3.0, clock="02:10", clockLabel="DAY 03, SEOUL TIME", clockRate=0,
   ships=[fly(a, b, SONDOK, SEOUL, a - 4.0, a + 14, None, 26, RED)], cities=[mk(SEOUL, "SEOUL", a, TEAL, "dot", 8)],
   labels=[lb(offp(MID, 100, 90), "10 KILOTONS", W("p30", "ten"), RED), lb(offp(MID, 100, 50), "SOUTH KOREA'S MILITARY ESTIMATE", W("p30", "South"), YELLOW)])
a, b = S("p31"), W("p31", "In")
SM("c4-unconf", a, b, [(offp(SONDOK, 0, -60), 460), (offp(SONDOK, 0, -20), 340)], step=3.3, clock="02:10", clockLabel="DAY 03, SEOUL TIME", clockRate=0,
   cities=[mk(SONDOK, "SONDOK AREA", a, AMBER, "target", 8)], labels=[lb(offp(SONDOK, 60, 40), "NO OUTSIDE CONFIRMATION", W("p31", "Nobody"), YELLOW), lb(offp(SONDOK, 70, -30), "WARHEAD ON A MISSILE: UNCONFIRMED", W("p31", "fitted"), WHITE)])
a, b = b, S("p32")
SM("c4-itis", a, b, [(offp(SONDOK, 0, -20), 340), (offp(SONDOK, 0, -60), 520)], step=3.0, clock="02:10", clockLabel="DAY 03, SEOUL TIME", clockRate=0,
   cities=[mk(SONDOK, "SONDOK AREA", a, AMBER, "target", 8)], rings=[rg(SONDOK, 12, a + 0.3, RED, None, False)], labels=[lb(offp(SONDOK, 70, 30), "IN OUR SIMULATION: IT HAS", a + 0.2, RED)])
a, b = S("p32"), W("p32", "We")
CT("c4-yongsan", a, b, "seoul", SEOUL, [(offp(SEOUL, 0, 6), 46.0), (SEOUL, 24.0)], step=3.0, clock="02:10", clockLabel="DAY 03, SEOUL TIME", clockRate=0,
   labels=[lb(offp(SEOUL, -6, 5), "YONGSAN: THE TARGET", W("p32", "Yongsan"), RED), lb(offp(SEOUL, 5, -4), "HAN RIVER", W("p32", "Han"), BLUE)])
a, b = b, S("p33")
CT("c4-chosen", a, b, "seoul", SEOUL, [(SEOUL, 24.0), (offp(SEOUL, -3, 2), 40.0), (offp(SEOUL, 0, 0), 56.0)], step=3.2, clock="02:10", clockLabel="DAY 03, SEOUL TIME", clockRate=0,
   labels=[lb(offp(SEOUL, -8, 6), "CHOSEN: DENSE AND CENTRAL", W("p32", "dense"), YELLOW), lb(offp(SEOUL, 8, -7), "NOT A PREDICTION", W("p32", "not"), WHITE)])
a, b = S("p33"), W("p33", "No")
T0 = a + 0.2
SM("c4-flight", a, b, [(offp(MID, 0, 10), 780), (offp(MID, 0, -10), 600), (offp(SEOUL, 0, 60), 420)], step=3.0, legend=LEG, **cd(a, b, T0, b - 0.3, 210),
   ships=[fly(a, b, SONDOK, SEOUL, T0, b - 0.3, "KN-23 CLASS, 10 KT", 26)], lines=[ln(SONDOK, SEOUL, a, a + 0.8, AMBER, "ABOUT 250 KM", True, 2)], cities=[mk(SEOUL, "SEOUL", a, TEAL, "target", 8)],
   labels=[lb(offp(MID, 100, 110), "ENGINE: ABOUT 3.5 MINUTES", W("p33", "flight"), YELLOW)])
a, b = b, W("p34", "a")
SM("c4-noflight", a, b, [(offp(SEOUL, 0, 5), 180), (offp(SEOUL, 10, -20), 320), (offp(SEOUL, 0, -30), 440)], step=3.9, legend=LEG, clock="T+03:30", clockLabel="SINCE LAUNCH", clockRate=0,
   cities=[mk(SEOUL, "YONGSAN", a, RED, "target", 8)], labels=[lb(offp(SEOUL, -60, 40), "NO PUBLISHED FLIGHT TIME", W("p33", "published"), WHITE), lb(offp(SEOUL, 60, 30), "COULD ANYTHING SHOOT IT DOWN?", W("p34", "Could"), YELLOW)])
a, b = b, W("p34", "But")
SM("c4-layers", a, b, [(offp(SEOUL, 0, -50), 520), (offp(SEOUL, 20, -170), 700), (offp(SEOUL, 20, -250), 700)], step=3.7, legend=LEG,
   cities=[mk(SEONGJU, "THAAD, SEONGJU", W("p34", "THAAD"), BLUE, "base", 8), mk(offp(CS, -15, -22), "PATRIOTS (AREA)", W("p34", "Patriots"), BLUE, "base", 8), mk(offp(CS, 18, -12), "M-SAM-II (AREA)", W("p34", "M-SAM-II"), BLUE, "base", 8), mk(SEOUL, "SEOUL", a, TEAL, "dot", 8)],
   labels=[lb(offp(SEOUL, -80, -30), "LAYERS EXIST", W("p34", "Layers"), WHITE)])
a, b = b, W("p34", "and", 2)
SM("c4-thaad", a, b, [(offp(OSAN, 20, -40), 700), (offp(OSAN, 10, -60), 560)], step=3.1, legend=LEG,
   cities=[mk(SEONGJU, "THAAD, SEONGJU", a, BLUE, "base", 8), mk(OSAN, "OSAN", a + 0.4, BLUE, "dot", 8)],
   lines=[ln(SEONGJU, OSAN, W("p34", "moved"), W("p34", "moved") + 1.6, YELLOW, "MOVED, MARCH", True, 4)], labels=[lb(offp(OSAN, 120, -60), "SIX THAAD LAUNCHERS MOVED", W("p34", "six"), YELLOW)])
a, b = b, W("p35", "No")
SM("c4-lowfly", a, b, [(offp(MID, 0, -30), 760), (offp(SEOUL, 0, 50), 440), (offp(SEOUL, 0, 15), 220)], step=3.3, legend=LEG, **cd(a, b, a + 0.2, b - 0.3, 210),
   ships=[fly(a, b, SONDOK, SEOUL, a + 0.2, b - 0.3, "KN-23 CLASS", 26)], cities=[mk(SEOUL, "SEOUL", a, TEAL, "target", 8)],
   labels=[lb(offp(MID, 100, 90), "THE KN-23 FLIES LOW", W("p34", "flies"), AMBER), lb(offp(MID, 100, 40), "THEN PULLS UP NEAR THE END", W("p34", "pulls"), RED), lb(offp(SEOUL, 60, -30), "INTERCEPTION FAILS: OUR CHOICE", W("p35", "interception"), YELLOW)])
a, b = b, S("p36")
SM("c4-norate", a, b, [(offp(SEOUL, 0, 5), 160), (offp(SEOUL, 0, 0), 260)], step=3.2, legend=LEG, clock="T+03:30", clockLabel="SINCE LAUNCH", clockRate=0,
   cities=[mk(SEOUL, "YONGSAN", a, RED, "target", 8)], labels=[lb(offp(SEOUL, -45, 40), "NO INTERCEPT RATE PUBLISHED", W("p35", "intercept"), WHITE), lb(offp(SEOUL, 45, -30), "NOT A CLAIM ABOUT REAL LIFE", W("p35", "life") - 1.0, YELLOW)])
a, b = S("p36"), W("p36", "The")
G2("c4-washington", a, b, [(a, 38, 150, 360), (a + 4.0, 40, 180, 300), (b, 38, -110, 260)], tag="SIMULATION", clock="02:13", clockLabel="DAY 03, SEOUL TIME", clockRate=0,
   markers=[mk([127.0, 37.5], "SEOUL", 0.2, TEAL, "dot", 7), mk(WASH, "WASHINGTON", W("p36", "Washington") - a, BLUE, "dot", 7)],
   arcs=[{"from": WASH, "to": [127.0, 37.5], "t0": round(W("p36", "reply") - a, 2), "t1": round(b - a - 0.2, 2), "color": BLUE, "width": 3, "loft": 0.3}], caption="A President has minutes.")
a, b = b, S("p38")
SM("c4-stops", a, b, [(offp(SEOUL, 0, 110), 380), (offp(SEOUL, 0, 50), 240), (offp(SEOUL, 0, 15), 170)], step=2.6, legend=LEG, clock="T+03:26", clockLabel="SINCE LAUNCH", clockRate=1,
   ships=[fly(a, b, offp(SEOUL, 0, 120), SEOUL, a, b - 0.15, None, 26, RED)], cities=[mk(SEOUL, "YONGSAN", a, TEAL, "target", 8)],
   labels=[lb(offp(SEOUL, -45, 75), "THE SIMULATION STOPS AT THE DECISION", W("p36", "stops"), YELLOW), lb(offp(SEOUL, 45, 25), "02:13 AND 30 SECONDS", W("p37", "thirteen,"), RED)])

# ================================================================== Chapter 05 [SIMULATION]
a, b = S("p38"), W("p38", "fireball")
CT("c5-burst", a, b, "seoul", SEOUL, [(SEOUL, 10.0), (SEOUL, 7.0)], rings=[rk("fire", a + 0.9)], flash=a + 0.1, clock="T+03:30", clockLabel="SINCE LAUNCH", clockRate=1,
   labels=[lb(offp(SEOUL, -3.0, 2.0), "AIR BURST ABOVE YONGSAN", a + 0.8, WHITE)])
a, b = b, S("p39")
CT("c5-fire", a, b, "seoul", SEOUL, [(SEOUL, 3.2), (SEOUL, 2.0)], rings=[rk("fire", a - 1)], clock="T+03:33", clockLabel="SINCE LAUNCH", clockRate=1,
   labels=[lb(offp(SEOUL, -0.9, 0.6), "FIREBALL: ABOUT 150 M ACROSS", W("p38", "hundred"), WHITE)])
a, b = b, S("p40")
CT("c5-20psi", a, b, "seoul", SEOUL, [(SEOUL, 3.6), (SEOUL, 2.4)], rings=[rk("fire", a - 1), rk("p20", W("p39", "twenty"))], clock="T+03:38", clockLabel="SINCE LAUNCH", clockRate=1,
   labels=[lb(offp(SEOUL, 0.9, 0.7), "20 PSI AT 300 M", W("p39", "three"), ORANGE)])
a, b = b, W("p40", "Most")
CT("c5-5psi", a, b, "seoul", SEOUL, [(SEOUL, 6.0), (SEOUL, 4.2)], rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", W("p40", "five"))], clock="T+03:44", clockLabel="SINCE LAUNCH", clockRate=1,
   labels=[lb(offp(SEOUL, -1.8, 1.4), "5 PSI AT 1.5 KM", W("p40", "five"), RED)])
a, b = b, S("p41")
CT("c5-area", a, b, "seoul", SEOUL, [(SEOUL, 4.6), (SEOUL, 6.5), (SEOUL, 7.5)], step=4.5, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1)], clock="T+03:50", clockLabel="SINCE LAUNCH", clockRate=1,
   zones=[zn(circ(SEOUL, FX["psi5_km"]), W("p40", "The"), RED, None, 0.22, False, 2.4, True)],
   labels=[lb(offp(SEOUL, -2.0, 1.6), "BUILDINGS COLLAPSE OR ARE GUTTED", W("p40", "collapse"), YELLOW), lb(offp(SEOUL, 1.8, -1.6), "AREA INSIDE: 6.7 KM²", W("p40", "six"), RED)])
a, b = b, S("p42")
CT("c5-burns", a, b, "seoul", SEOUL, [(SEOUL, 7.0), (SEOUL, 5.0)], rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", W("p41", "one"))], clock="T+04:05", clockLabel="SINCE LAUNCH", clockRate=1,
   labels=[lb(offp(SEOUL, 1.8, 1.8), "THIRD-DEGREE BURNS: 1.6 KM", W("p41", "heat"), AMBER)])
a, b = b, S("p43")
CT("c5-1psi", a, b, "seoul", SEOUL, [(SEOUL, 9.0), (SEOUL, 14.0), (SEOUL, 11.0)], step=4.6, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", a - 1), rk("p1", W("p42", "one"))], clock="T+04:10", clockLabel="SINCE LAUNCH", clockRate=1,
   labels=[lb(offp(SEOUL, 3.5, 2.8), "1 PSI AT 4 KM", W("p42", "one"), TEAL), lb(offp(SEOUL, -4.0, -3.0), "WINDOWS BREAK, THE GLASS FLIES", W("p42", "Windows"), WHITE)])
a, b = b, W("p43", "engine")
CT("c5-air", a, b, "seoul", SEOUL, [(SEOUL, 12.0), (SEOUL, 20.0)], step=4.6, rings=ring_all(a - 1), clock="T+04:20", clockLabel="SINCE LAUNCH", clockRate=1,
   labels=[lb(offp(SEOUL, -3.0, -5.2), "AIR BURST: LIFTS LITTLE EARTH", W("p43", "lifts"), WHITE)])
a, b = b, S("p44")
CT("c5-nofall", a, b, "seoul", SEOUL, [(SEOUL, 24.0), (SEOUL, 40.0)], step=2.9, rings=ring_all(a - 1), clock="T+04:25", clockLabel="SINCE LAUNCH", clockRate=1,
   labels=[lb(offp(SEOUL, 0, 4.7), "SEOUL", a + 0.2, WHITE), lb(offp(SEOUL, 0, -4.9), "LITTLE LOCAL FALLOUT", W("p43", "little", 2), YELLOW), lb(offp(SEOUL, 9, -7), "WE GIVE NO DEATH TOLL", W("p43", "death"), WHITE)])

# ================================================================== Chapter 06 [SIMULATION]
a = chapter("c6-card", S("p44"), 3.7, "CHAPTER 06", "The day after", "SIMULATION")
b = W("p44", "We")
CT("c6-ring", a, b, "seoul", SEOUL, [(SEOUL, 14.0), (SEOUL, 9.0), (SEOUL, 6.0)], step=4.6, clock="DAY 03", clockLabel="THE DAY AFTER", clockRate=0, rings=[rk("p5", a - 1)],
   zones=[zn(circ(SEOUL, FX["psi5_km"]), a, RED, None, 0.3, False, 3, True)],
   labels=[lb(offp(SEOUL, -4, 3), "WHAT REMAINS IS A RING", W("p44", "ring"), WHITE), lb(offp(SEOUL, 3.5, -3), "WRECKED AND BURNING: 6.7 KM²", W("p44", "six"), RED)])
a, b = b, S("p45")
CT("c6-name", a, b, "seoul", SEOUL, [(SEOUL, 9.0), (SEOUL, 15.0), (SEOUL, 20.0)], step=4.4, rings=ring_all(a - 1), clock="DAY 03", clockLabel="THE DAY AFTER", clockRate=0,
   labels=[lb(offp(SEOUL, -5.5, 4.5), "WE NAME THE RINGS, NOTHING MORE", W("p44", "name"), WHITE), lb(offp(SEOUL, 5.5, -4.5), "THE ENGINE MODELS BLAST AND HEAT", W("p44", "models"), YELLOW), lb(offp(SEOUL, -6.0, -4.5), "NOT WHAT FAILS INSIDE THEM", W("p44", "fails"), WHITE)])
a, b = b, W("p45", "It")
SM("c6-plume", a, b, [(offp(SEOUL, 20, 0), 170), (offp(SEOUL, 25, 0), 240)], step=3.4, clock="DAY 03", clockLabel="THE DAY AFTER", clockRate=0,
   plume={"at": SEOUL, "bearing": 90, "lengthKm": 30, "widthKm": 6, "t0": W("p45", "plume"), "t1": b + 5, "color": ORANGE, "label": "THIN PLUME"},
   zones=[zn(circ(SEOUL, FX["psi5_km"]), a, RED, None, 0.3, False, 3, True)],
   labels=[lb(offp(SEOUL, -30, 20), "A LIGHT WESTERLY: OUR CHOICE", W("p45", "westerly"), YELLOW), lb(offp(SEOUL, -30, -10), "NOT A FORECAST", W("p45", "forecast") - 0.5, WHITE)])
a, b = b, S("p46")
SM("c6-lean", a, b, [(offp(SEOUL, 25, 0), 240), (offp(SEOUL, 30, 0), 170)], step=4.3, clock="DAY 03", clockLabel="THE DAY AFTER", clockRate=0,
   plume={"at": SEOUL, "bearing": 90, "lengthKm": 30, "widthKm": 6, "t0": 0.0, "t1": a, "color": ORANGE, "label": "THIN PLUME"},
   cities=[mk([127.03, 37.50], "GANGNAM", W("p45", "Gangnam"), TEAL, "dot", 8), mk([127.35, 37.45], "GYEONGGI", W("p45", "Gyeonggi"), TEAL, "dot", 8)], labels=[lb(offp(SEOUL, 25, 25), "LEANS EAST", a + 0.2, YELLOW)])
a, b = b, W("p46", "same")
SM("c6-guns", a, b, [(offp(SEOUL, 0, 50), 240), (offp(SEOUL, 0, 55), 180)], step=3.4, legend=LEG, clock="DAY 03", clockLabel="THE DAY AFTER", clockRate=0,
   cities=gunmk(a + 0.4) + [mk(CS, "SEOUL", a, TEAL, "dot", 8)], labels=[lb(offp(SEOUL, -40, 95), "THE GUNS HAVE NOT MOVED", W("p46", "guns"), RED)])
a, b = b, S("p47")
SM("c6-shelters", a, b, [(offp(SEOUL, 0, 50), 180), (offp(SEOUL, 0, 35), 260), (offp(SEOUL, 0, 40), 220)], step=3.0, legend=LEG, clock="DAY 03", clockLabel="THE DAY AFTER", clockRate=0,
   cities=gunmk(a - 1) + [mk(CS, "SEOUL", a, TEAL, "dot", 8)], lines=fire(a, b, W("p46", "point"), b, GUNS, CS, RED, 3),
   labels=[lb(offp(SEOUL, -35, 80), "THE SAME SHELTERS STILL POINT AT SEOUL", W("p46", "shelters"), RED), lb(offp(SEOUL, 40, 40), "30 TO 50 KM FROM THE LINE", W("p46", "thirty"), YELLOW)])
a, b = S("p47"), W("p47", "traffic")
CT("c6-people", a, b, "seoul", SEOUL, [(offp(SEOUL, 0, 4), 50.0), (offp(SEOUL, 0, 2), 30.0)], clock="DAY 03", clockLabel="THE DAY AFTER", clockRate=0, rings=ring_all(a - 1),
   labels=[lb(offp(SEOUL, -10, 12), "ABOUT 9.5 MILLION LIVE IN SEOUL", W("p47", "nine"), WHITE), lb(offp(SEOUL, 8, -8), "PANIC: NOT MODELLED", W("p47", "panic"), YELLOW)])
a, b = b, S("p48")
CT("c6-roads", a, b, "seoul", SEOUL, [(offp(SEOUL, 0, 2), 30.0), (offp(SEOUL, 0, 0), 50.0)], clock="DAY 03", clockLabel="THE DAY AFTER", clockRate=0, rings=ring_all(a - 1),
   labels=[lb(offp(SEOUL, -8, 9), "TRAFFIC ON THE ROADS: NOT MODELLED", a + 0.2, YELLOW), lb(offp(SEOUL, 8, -8), "WE DO NOT SAY HOW MANY LEAVE", W("p47", "say"), WHITE)])
a, b = S("p48"), W("p48", "study")
SM("c6-choice", a, b, [(offp(MID, 0, -20), 760), (offp(SEOUL, 0, 40), 330), (offp(SEOUL, 0, 45), 260)], step=3.9, legend=LEG, clock="DAY 03", clockLabel="THE DAY AFTER", clockRate=0,
   cities=gunmk(W("p48", "shells") - 1) + [mk(CS, "SEOUL", a, TEAL, "dot", 8), mk(WASH if False else offp(CS, 0, -120), "ALLIANCE", W("p48", "alliance"), BLUE, "base", 8)], lines=fire(a, b, W("p48", "shells"), b, GUNS, CS, RED, 3),
   labels=[lb(offp(SEOUL, -60, 90), "A CHOICE WITH NO CLEAN ANSWER", W("p48", "choice"), WHITE), lb(offp(SEOUL, 60, 60), "REPLY WHILE THE SHELLS STILL FALL?", W("p48", "reply"), YELLOW)])
a, b = b, S("p49")
SM("c6-pressure", a, b, [(offp(PYG, 50, -30), 600), (offp(PYG, 30, 0), 360), (offp(PYG, 20, 0), 470)], step=4.0, legend=LEG, clock="DAY 03", clockLabel="THE DAY AFTER", clockRate=0,
   cities=[mk(PYG, "PYONGYANG", a, AMBER, "target", 8)], rings=[rg(PYG, 20, W("p48", "pressure"), RED, None, False)],
   labels=[lb(offp(PYG, 110, 70), "ONE STUDY: IF THE GUNS FAIL", W("p48", "guns"), YELLOW), lb(offp(PYG, 110, -70), "PRESSURE TO USE NUCLEAR WEAPONS", W("p48", "pressure"), RED)])
a, b = S("p49"), S("p50")
SM("c6-notmodelled", a, b, [(offp(MID, 0, -20), 1900), (offp(MID, 100, 100), 2500), (offp(MID, 0, 0), 3000)], step=4.6, clock="DAY 03", clockLabel="THE DAY AFTER", clockRate=0, highlight=[hl("408", AMBER, 0.1), hl("410", TEAL, 0.1), hl("156", WHITE, 0.05), hl("643", WHITE, 0.05), hl("392", WHITE, 0.05)],
   labels=[lb(offp(MID, 0, 10), "EMP: NOT MODELLED", W("p49", "electromagnetic"), YELLOW), lb([116.0, 41.0], "CHINA?", W("p49", "China"), WHITE), lb([134.0, 47.0], "RUSSIA?", W("p49", "Russia"), WHITE), lb([137.5, 36.0], "JAPAN?", W("p49", "Japan"), WHITE), lb(offp(MID, 0, -250), "NOT IN OUR NUMBERS", W("p49", "answers"), RED)])
a, b = S("p50"), S("p51")
SM("c6-still", a, b, [(offp(SEOUL, 0, 0), 120), (offp(SEOUL, 0, 40), 230), (offp(SEOUL, 0, 70), 330)], step=3.5, legend=LEG, clock="DAY 03", clockLabel="THE DAY AFTER", clockRate=0,
   zones=[zn(circ(SEOUL, FX["psi5_km"]), a, RED, None, 0.3, False, 3, True)], cities=gunmk(W("p50", "Further")) + [mk(CS, "SEOUL", a + 0.3, TEAL, "dot", 8)],
   lines=fire(a, b, W("p50", "guns"), b, GUNS, offp(CS, 0, 8), RED, 3),
   labels=[lb(offp(SEOUL, -25, 15), "BEYOND THE RINGS, SEOUL IS STILL THERE", W("p50", "Seoul"), TEAL), lb(offp(SEOUL, 20, 100), "FURTHER NORTH: THE GUNS ARE STILL LOADED", W("p50", "Further"), RED)])

# ------------------------------------------------------------------ End slate
add(id="end", type="endslate", start=round(S("p51"), 3), end=END, tag="", title="Next scenario", line="The first fifteen minutes after a nuclear warning: what a city does and does not have time to do.")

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
