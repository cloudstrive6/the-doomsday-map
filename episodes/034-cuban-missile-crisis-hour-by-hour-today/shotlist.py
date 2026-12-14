"""Director pass for episode 034: the Cuban missile crisis, then the same standoff with today's missiles. Payoff first (flash over Washington on "bursts", about 4 s, under the banner).
Actors: United States blue, the island site amber, red for strikes and SIMULATION.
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


def rk(key, t, F=None):
    F = F or FX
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

MUTED = "#8FA0B5"
CTX = []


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


DROPPED = []
CAP = 1.7


def drop_offframe(lim=0.72):
    """034 rule: never print a place label (or a legend row) whose point is outside the frame at any camera key."""
    for sh in shots:
        if sh["type"] != "region":
            continue
        keys = sh.get("camera") or [dict(sh["view"])]

        def need(p, k):
            x, y = kmxy(k["center"], p)
            w = k["widthKm"]
            return max(abs(x) / (lim * w / 2), abs(y) / (lim * 0.5625 * w / 2))

        def live(t):
            """keys from the one active when the item arrives (shot-local seconds) to the end"""
            i = max([j for j, k in enumerate(keys) if k.get("t", 0) <= (t or 0) + 0.01] or [0])
            return keys[i:]

        def inside(p, t=0):
            return all(need(p, k) <= 1.0 for k in live(t))
        items = [(c["at"], c.get("t", 0)) for c in sh.get("cities", []) if c.get("label")]
        if sh.get("legend") and any("SITE" in r["text"] for r in sh["legend"]):
            items.append((SITE, 0))
        fix = [(p, t) for p, t in items if not inside(p, t) and max(need(p, k) for k in live(t)) <= CAP]
        for k in keys:
            f = max([1.0] + [need(p, k) for p, t in fix if k in live(t)])
            k["widthKm"] = round(k["widthKm"] * f * 1.03, 1)
        sh["view"]["widthKm"] = keys[0]["widthKm"]
        keep = []
        for c in sh.get("cities", []):
            if c.get("label") and not inside(c["at"], c.get("t", 0)):
                DROPPED.append((sh["id"], c["label"]))
                continue
            keep.append(c)
        if "cities" in sh:
            sh["cities"] = keep
        if sh.get("legend") and not inside(SITE, 0):
            sh["legend"] = [r for r in sh["legend"] if "SITE" not in r["text"]]
            if not sh["legend"]:
                del sh["legend"]


def tline(sid, a, b, title, sub, segs, hl_=None, cur=None, total=6.5, tag="SIMULATION", **kw):
    d = dict(id=sid, type="timeline", start=round(a, 3), end=round(b, 3), tag=tag, title=title, sub=sub, total=total, unit="min", segments=segs, **kw)
    if hl_:
        d["highlight"] = hl_
    if cur is not None:
        d["cursorTo"] = cur
    add(**d)

# ------------------------------------------------------------------ merge short neighbours into longer keyed shots (after 90 s)

# ------------------------------------------------------------------ constants
SITE, CARR, SUB, MONT = [-83.05, 22.7], [-83.0, 24.3], [-62.0, 36.5], [-111.19, 47.5]
ST = {s["id"]: s for s in sc["strikes"]}
GZ = [ST["cuba-washington"]["target_lon"], ST["cuba-washington"]["target_lat"]]
NORF = [ST["sub-norfolk"]["target_lon"], ST["sub-norfolk"]["target_lat"]]
FXW, FXN, FXS = ST["cuba-washington"]["effects"], ST["sub-norfolk"]["effects"], ST["us-cuba-nuclear"]["effects"]
FX = FXW
CITY = "washington"
HAV, MIA, KEYW, GITMO, NYC = [-82.37, 23.14], [-80.19, 25.76], [-81.78, 24.56], [-75.15, 19.9], [-74.0, 40.7]
RICH, CHARL, JAX, NOLA, ATLA, TAMP = [-77.43, 37.54], [-79.93, 32.78], [-81.66, 30.33], [-90.07, 29.95], [-84.39, 33.75], [-82.46, 27.95]
PINAR, SANT, MOSC, BALT, PHIL = [-83.7, 22.42], [-75.83, 20.02], [37.6, 55.75], [-76.61, 39.29], [-75.17, 39.95]
HLI = [hl("840", BLUE, 0.07), hl("192", AMBER, 0.12)]
HLW = HLI + [hl("484", WHITE, 0.03)]
CLN = [cl("840", "UNITED STATES", BLUE), cl("192", "CUBA", AMBER)]
LEG = [{"text": "UNITED STATES", "color": BLUE}, {"text": "MISSILE SITE (SIMULATED)", "color": AMBER}]
CTX = [("HAVANA", HAV), ("MIAMI", MIA), ("KEY WEST", KEYW), ("NORFOLK", NORF), ("RICHMOND", RICH), ("NEW YORK", NYC), ("CHARLESTON", CHARL),
       ("JACKSONVILLE", JAX), ("NEW ORLEANS", NOLA), ("ATLANTA", ATLA), ("TAMPA", TAMP), ("WASHINGTON", GZ), ("SANTIAGO", SANT)]
SRC_B2 = "History.state.gov; Arms Control Association"
SRC_B3 = "History.state.gov; CFR"
SRC_B6 = "History.state.gov; Atomic Heritage Foundation"
SRC_A14 = "Wikipedia; Portland State course page"
SRC_A19 = "Arms Control Association, 2002"
SRC_A23 = "CFR; Harvard Gazette, 2007"
SRC_A24 = "Arms Control Association; PBS"
SRC_A8 = "SIPRI Yearbook 2026, 2026-06-08"
SRC_A25 = "Arms Control Today, 2020; Nature Food, 2022"
FIX1962 = lambda d: FIX(d, "REAL EVENT")
FLT = round(W("p01", "bursts") + 0.05, 2)
S2, S3, S4, S5 = S("p02"), S("p03"), S("p04"), S("p05")
WASH_S = 522.0  # story seconds from launch to the Washington burst (8.7 min)


def rkx(key, t, F):
    return rk(key, t, F)


def RSx(upto, a, F):
    order = ["fire", "p20", "p5", "b", "p1"]
    return [rk(k, a - 1, F) for k in order[:order.index(upto) + 1]]


# story clock for the minute-by-minute chapter: T+0 at the Cuba launch
LTc = W("p19", "leaves")
DN = W("p21", "bursts")
DW = W("p22", "burst")
L12 = W("p24", "leaves")
L30 = W("p25", "lands")
ANCH = [(LTc, 0.0), (DN, 438.0), (DW, 522.0), (L12, 720.0), (L30, 1800.0)]


def story(t):
    if t <= ANCH[0][0]:
        return 0.0
    for (t0, s0), (t1, s1) in zip(ANCH, ANCH[1:]):
        if t <= t1:
            return s0 + (s1 - s0) * (t - t0) / (t1 - t0)
    return 1800.0 + (t - L30)


def ckp(a, b, label="SINCE MINUTE ZERO"):
    s0 = story(a)
    return {"clock": "T+" + mmss(s0), "clockLabel": label, "clockRate": round((story(b) - s0) / (b - a), 2)}


def mfl(a, b, p, q, s0, dur, label=None, size=26, color=RED, kind="pla"):
    """a missile flying p->q from story s0 for dur story seconds; the part inside [a, b]"""
    fa, fb = (story(a) - s0) / dur, (story(b) - s0) / dur
    if fb <= 0 or fa >= 1:
        return []
    fa, fb = max(0.0, fa), min(1.0, fb)
    if fb - fa < 0.002:
        fa = max(0.0, fb - 0.01)
    return [ship([lerp(p, q, fa), lerp(p, q, fb)], a, b, kind, color, label, size, t=a + 0.02)]


def M1(a, b, label="MISSILE", size=26):
    return mfl(a, b, SITE, GZ, 0.0, 522.0, label, size)


def M2(a, b, label=None, size=24):
    return mfl(a, b, SUB, NORF, 0.0, 438.0, label, size)


def M3(a, b, label="REPLY", size=26):
    return mfl(a, b, MONT, SITE, 720.0, 1080.0, label, size)


def CKW(a):
    return {"clock": "T+" + mmss(WASH_S + (a - FLT)), "clockLabel": "SINCE LAUNCH", "clockRate": 1}


def CK5(a):
    return {"clock": "T+" + mmss(WASH_S + 20 + (a - S("p28"))), "clockLabel": "SINCE LAUNCH", "clockRate": 1}


def nuke(a, b, sid, city, gz, pts, F, flash=None, rings_to=None, **kw):
    pass


# ================================================================== Cold open [SIMULATION]
a, b = 0.0, FLT
RG("open-run", a, b, [([-80.0, 29.4], 4400), ([-79.6, 29.8], 4200)], step=2.0, highlight=HLI, countryLabels=[cl("840", "UNITED STATES", BLUE), cl("192", "CUBA", AMBER)], **cd(a, b, 0, FLT, WASH_S, "SINCE LAUNCH"),
   ships=[fly(a, b, SITE, GZ, 0.0, FLT, "MISSILE", 26, RED, "pla")],
   cities=[mk(SITE, "MISSILE SITE (SIM)", 0.0, AMBER, "base", 8), mk(GZ, "THE WHITE HOUSE", 0.0, RED, "target", 8), mk(NORF, "NORFOLK", 1.6, WHITE, "dot", 6)],
   labels=[lb([-88.0, 31.0], "1,890 KM TO THE TARGET", 0.6, WHITE)])
a, b = FLT, S2
CT("open-flash", a, b, CITY, GZ, [(offp(GZ, 0, -1.0), 30), (offp(GZ, 0, -1.0), 22), (offp(GZ, 0, -1.0), 28)], step=2.0, flash=a + 0.1, **CKW(a),
   rings=[rk("fire", a + 0.3), rk("p20", a + 0.9), rk("p5", a + 1.6)], labels=[lb(offp(GZ, -5, 3), "THE WHITE HOUSE", a + 0.4, WHITE)])
a, b = S2, S3
CT("open-notreal", a, b, CITY, GZ, [(offp(GZ, 0, -1.5), 24), (offp(GZ, 0, -1.5), 32), (offp(GZ, 0, -1.5), 40)], step=2.6, **CKW(a),
   rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a + 1.6), rk("p1", a + 3.2)],
   labels=[lb(offp(GZ, -9, 3), "IT HAS NOT HAPPENED", W("p02", "not"), YELLOW), lb(offp(GZ, 11, -6), "SIMULATION", W("p02", "simulation"), RED)])
a, b = S3, W("p03", "three")
RG("open-nine", a, b, [([-80.0, 23.5], 2400), ([-80.0, 24.5], 2200)], step=2.4, highlight=HLI, countryLabels=[cl("192", "CUBA", AMBER)], **CKD(a, 522, "BEFORE THE FLASH", 100),
   ships=[fly(a, b, SITE, GZ, a, a + 3.8, None, 26, RED, "pla")], lines=[ln(SITE, GZ, a + 0.3, a + 1.6, RED, "9 MINUTES", True, 3)],
   cities=[mk(SITE, "MISSILE SITE, WESTERN CUBA", a, AMBER, "base", 8)])
a, b = b, W("p03", "between")
RG("open-strike", a, b, [(offp(CARR, 0, -60), 520), (offp(CARR, 0, -90), 380)], step=2.4, highlight=HLI, **FIX("00:20", "THREE HOURS BEFORE"),
   ships=[fly(a, b, CARR, SITE, a + 0.3, a + 4.0, "CARRIER AIRCRAFT", 24, BLUE, "pla"), ship([CARR, CARR], a, b, "us", BLUE, "CARRIER GROUP (SIM)", 24, t=a, wake=False)],
   cities=[mk(SITE, "MISSILE SITE AREA", a, AMBER, "base", 8), mk(HAV, "HAVANA", a, WHITE, "dot", 6), mk(KEYW, "KEY WEST", a + 0.3, WHITE, "dot", 6)],
   labels=[lb(offp(CARR, -90, 60), "STRIKE ON THE ISLAND", a + 0.5, BLUE)])
a, b = b, S4
CT("open-capital", a, b, CITY, GZ, [(offp(GZ, 0, -1.0), 40), (offp(GZ, 0, -1.0), 22)], step=2.4, **FIX("03:20", "MINUTE ZERO"),
   rings=[rk("p5", a - 1), rk("p1", a - 1)], labels=[lb(offp(GZ, -8, 6), "NOBODY HAD A DAY", W("p03", "nobody"), YELLOW)])
a, b = S4, W("p04", "how")
RG("open-1962", a, b, [([-80.0, 30.0], 2800), ([-79.0, 29.5], 2300)], step=2.4, highlight=HLI, countryLabels=CLN, **FIX("OCT 1962", "THE SAME DISTANCE"),
   lines=[ln(SITE, GZ, a + 0.3, a + 1.6, WHITE, "1,890 KM", True, 3)], cities=[mk(SITE, "WESTERN CUBA", a, AMBER, "base", 8), mk(GZ, "WASHINGTON", a, BLUE, "target", 8)],
   labels=[lb([-70.0, 27.0], "1962: 13 DAYS", W("p04", "thirteen"), YELLOW), lb([-88.0, 33.0], "THE SAME DISTANCE", a + 0.6, WHITE), lb([-70.0, 24.0], "TIME TO DECIDE", W("p04", "gave"), AMBER)])
a, b = b, S5
RG("open-q", a, b, [([-79.0, 29.5], 2300), ([-78.5, 31.5], 1800)], step=2.4, highlight=HLI, **FIX("T+08:42", "THIS SIMULATION"),
   lines=[ln(SITE, GZ, a - 1, a - 0.9, RED, None, False, 4)], cities=[mk(SITE, "WESTERN CUBA", a, AMBER, "base", 8), mk(GZ, "WASHINGTON", a, RED, "target", 8)],
   labels=[lb([-70.5, 27.5], "13 DAYS BECAME 9 MINUTES?", a + 0.3, YELLOW)])

# ================================================================== Chapter 01 [REAL DATA]
a = chapter("c1-card", S5, 3.7, "CHAPTER 01", "Nine hundred and twenty-eight photographs", "REAL DATA")
b = W("p05", "one")
CT("c1-wash", a, b, CITY, GZ, [(offp(GZ, 0, -0.5), 24), (offp(GZ, 0, -0.3), 12)], step=2.4, tag="REAL DATA", source=SRC_B2, **FIX1962("15 OCT 1962"),
   labels=[lb(offp(GZ, -3.5, 2.2), "WASHINGTON: ANALYSTS", a + 0.3, BLUE), lb(offp(GZ, 3.0, -2.2), "928 PHOTOGRAPHS", W("p05", "nine"), YELLOW)])
a, b = b, W("p05", "they")
RG("c1-u2", a, b, [([-81.0, 24.5], 700), ([-82.5, 23.0], 450)], step=2.4, tag="REAL DATA", source=SRC_B2, highlight=HLI, **FIX1962("14 OCT 1962"),
   ships=[ship([[-80.6, 25.6], SITE, [-84.0, 22.3]], a, b, "pla", WHITE, "U-2", 24, t=a)], cities=[mk(SITE, "WESTERN CUBA", a, AMBER, "base", 8), mk(HAV, "HAVANA", a, WHITE, "dot", 7)],
   labels=[lb([-86.5, 25.0], "ONE U-2, THE DAY BEFORE", W("p05", "u-2"), YELLOW)])
a, b = b, W("p05", "the", 3)
RG("c1-sites", a, b, [(offp(SITE, 0, 0), 420), (offp(SITE, 0, 0), 260)], step=2.4, tag="REAL DATA", source=SRC_B2, highlight=HLI, **FIX1962("14 OCT 1962"),
   cities=[mk(SITE, "MISSILE SITES", a + 0.2, RED, "target", 9), mk(PINAR, "PINAR DEL RIO", a, WHITE, "dot", 7), mk(HAV, "HAVANA", a, WHITE, "dot", 7)],
   labels=[lb(offp(SITE, -90, 60), "UNDER CONSTRUCTION", W("p05", "under"), YELLOW)])
a, b = b, S("p06")
CT("c1-told", a, b, CITY, GZ, [(offp(GZ, 0, -0.5), 14), (offp(GZ, 0, -0.2), 7)], step=2.4, tag="REAL DATA", source=SRC_B2, **FIX1962("16 OCT 1962"),
   labels=[lb(offp(GZ, -2.0, 1.4), "KENNEDY IS TOLD", W("p05", "kennedy"), BLUE)])
a, b = S("p06"), W("p06", "in", 2)
CT("c1-keep", a, b, CITY, GZ, [(offp(GZ, 0, -1.0), 30), (offp(GZ, 0, -1.0), 22)], step=2.4, tag="REAL DATA", **FIX1962("16 OCT 1962"),
   rings=[rg(GZ, FXW["fireball_km"], a + 0.4, WHITE, None, True), rg(GZ, FXW["psi5_km"], a + 1.0, RED, None, True)], labels=[lb(offp(GZ, -7, 5), "THE FLASH FROM SECOND ONE", a + 0.3, RED)])
a, b = b, S("p07")
RG("c1-photo", a, b, [(offp(SITE, 0, 0), 460), (offp(SITE, 30, 20), 320)], step=2.4, tag="REAL DATA", source=SRC_B2, highlight=HLI, **FIX1962("16 OCT 1962"),
   cities=[mk(SITE, "A PHOTOGRAPH", a, AMBER, "target", 8), mk(HAV, "HAVANA", a, WHITE, "dot", 7)], labels=[lb(offp(SITE, -100, 60), "A PHOTOGRAPH GIVES YOU DAYS", W("p06", "photograph", 2), YELLOW)])
a, b = S("p07"), W("p07", "from")
RG("c1-r12", a, b, [([-79.5, 26.5], 3600), ([-78.5, 29.0], 3300)], step=2.4, tag="REAL DATA", source=SRC_A14 if False else "Atomic Heritage Foundation; ACA", highlight=HLI, **FIX1962("OCT 1962"),
   rings=[rg(SITE, 2000, W("p07", "reach"), AMBER, "R-12 REACH: ABOUT 2,000 KM", True)], cities=[mk(SITE, "MISSILE SITES", a, AMBER, "base", 8), mk(GZ, "WASHINGTON", a, BLUE, "target", 8)])
a, b = b, W("p07", "inside")
RG("c1-dist", a, b, [([-80.0, 30.0], 2800), ([-79.0, 31.0], 2300)], step=2.4, tag="REAL DATA", source="Great-circle distance, our calculation", highlight=HLI, **FIX1962("OCT 1962"),
   rings=[rg(SITE, 2000, a - 1, AMBER, None, True)], lines=[ln(SITE, GZ, a + 0.3, a + 2.0, WHITE, "ABOUT 1,890 KM", True, 3)], cities=[mk(SITE, "MISSILE SITES", a, AMBER, "base", 8), mk(GZ, "WASHINGTON", a, BLUE, "target", 8)])
a, b = b, S("p08")
RG("c1-inside", a, b, [(offp(GZ, -400, -300), 1500), (offp(GZ, -50, -20), 520)], step=2.2, tag="REAL DATA", source="Atomic Heritage Foundation; ACA", highlight=HLI, **FIX1962("OCT 1962"),
   rings=[rg(SITE, 2000, a - 1, AMBER, None, True)], cities=[mk(GZ, "WASHINGTON: INSIDE THE RANGE", a, BLUE, "target", 9)], labels=[lb(offp(GZ, -250, 130), "BY A NARROW MARGIN", a + 0.4, YELLOW)])
a, b = S("p08"), W("p08", "about", 2)
RG("c1-160", a, b, [([-79.0, 22.0], 1500), ([-80.0, 22.0], 1100)], step=2.4, tag="REAL DATA", source="ACA; National Security Archive", highlight=HLI, **FIX1962("OCT 1962"),
   cities=[mk(HAV, "HAVANA", a, WHITE, "dot", 7), mk(SANT, "SANTIAGO", a, WHITE, "dot", 7)], labels=[lb([-80.0, 23.6], "WHAT WASHINGTON DOES NOT KNOW", a + 0.3, YELLOW), lb([-79.0, 21.0], "ABOUT 160 WARHEADS", W("p08", "hundred"), RED)])
a, b = b, S("p09")
RG("c1-100", a, b, [([-79.0, 22.0], 1100), ([-79.5, 22.0], 900)], step=2.4, tag="REAL DATA", source="ACA; National Security Archive", highlight=HLI, **FIX1962("OCT 1962"),
   cities=[mk(HAV, "HAVANA", a, WHITE, "dot", 7), mk(SANT, "SANTIAGO", a, WHITE, "dot", 7)], labels=[lb([-79.0, 20.8], "ABOUT 100 SHORT-RANGE", a + 0.3, AMBER), lb([-82.0, 23.9], "ON THE ISLAND", a + 0.1, WHITE)])
a, b = S("p09"), W("p09", "how")
RG("c1-where", a, b, [([-80.0, 27.0], 2400), ([-80.0, 28.0], 2000)], step=2.4, tag="REAL DATA", highlight=HLI, **FIX1962("OCT 1962"),
   cities=[mk(SITE, "MISSILE SITES", a, AMBER, "base", 8), mk(GZ, "WASHINGTON", a, BLUE, "target", 8)], labels=[lb([-72.0, 24.0], "WASHINGTON KNOWS WHERE", a + 0.3, WHITE)])
a, b = b, S("p10")
RG("c1-how", a, b, [([-80.0, 28.0], 2000), ([-79.0, 29.5], 2600)], step=2.4, tag="REAL DATA", highlight=HLI, **FIX1962("OCT 1962"),
   lines=[ln(SITE, GZ, a + 0.2, a + 1.8, RED, "HOW LONG TO ANSWER?", True, 3)], cities=[mk(SITE, "MISSILE SITES", a, AMBER, "base", 8), mk(GZ, "WASHINGTON", a, BLUE, "target", 8)])

# ================================================================== Chapter 02 [REAL HISTORY]
a = chapter("c2-card", S("p10"), 3.7, "CHAPTER 02", "Thirteen days", "REAL HISTORY")
b = W("p10", "naval")
CT("c2-tv", a, b, CITY, GZ, [(offp(GZ, 0, -0.5), 22), (offp(GZ, 0, -0.2), 12)], step=2.4, tag="REAL HISTORY", source=SRC_B3, **FIX1962("22 OCT 1962"),
   labels=[lb(offp(GZ, -3.0, 2.0), "KENNEDY ON TELEVISION", W("p10", "television"), BLUE)])
a, b = b, W("p10", "missile")
RG("c2-quar", a, b, [([-72.0, 24.0], 2600), ([-74.0, 24.0], 2200)], step=2.4, tag="REAL HISTORY", source=SRC_B3, highlight=HLI, **FIX1962("22 OCT 1962"),
   rings=[rg([-79.0, 21.8], 900, a + 0.3, BLUE, "NAVAL QUARANTINE (APPROX.)", False)], cities=[mk(HAV, "CUBA", a, AMBER, "dot", 8), mk(KEYW, "KEY WEST", a, WHITE, "dot", 6)])
a, b = b, W("p10", "soviet")
RG("c2-attack", a, b, [([-80.0, 29.0], 2500), ([-79.5, 30.0], 2200)], step=2.4, tag="REAL HISTORY", source=SRC_B3, highlight=HLI, **FIX1962("22 OCT 1962"),
   lines=[ln(SITE, GZ, a + 0.2, a + 1.6, RED, "A LAUNCH = AN ATTACK ON THE US", True, 3)], cities=[mk(HAV, "CUBA", a, AMBER, "dot", 8), mk(GZ, "WASHINGTON", a, BLUE, "target", 8)])
a, b = b, W("p10", "a", 3)
RG("c2-ships", a, b, [([-69.0, 24.0], 2300), ([-72.0, 23.5], 1700)], step=2.2, tag="REAL HISTORY", source=SRC_B3, highlight=HLI, **FIX1962("24 OCT 1962"),
   rings=[rg([-79.0, 21.8], 900, a - 1, BLUE, "THE LINE", False)],
   ships=[ship([[-58.0, 24.5], [-67.0, 23.0]], a, b, "cargo", AMBER, "SOVIET SHIPS", 22, t=a), ship([[-57.0, 22.5], [-66.5, 21.7]], a, b, "cargo", AMBER, None, 22, t=a)],
   labels=[lb([-69.0, 28.2], "THEY STOP SHORT", W("p10", "stop"), YELLOW)])
a, b = b, S("p11")
RG("c2-clock", a, b, [([-68.0, 23.0], 1800), ([-66.0, 22.5], 1300)], step=2.2, tag="REAL HISTORY", source=SRC_B3, highlight=HLI, **FIX1962("24 OCT 1962"),
   rings=[rg([-79.0, 21.8], 900, a - 1, BLUE, None, False)], ships=[ship([[-64.0, 23.0], [-66.5, 22.6]], a, b, "cargo", AMBER, "A SHIP AT SEA", 22, t=a)],
   labels=[lb([-72.0, 27.0], "A CLOCK YOU CAN WATCH", W("p10", "clock"), YELLOW)])
a, b = S("p11"), W("p11", "shot")
RG("c2-sat", a, b, [([-80.0, 23.5], 1400), ([-82.0, 22.5], 900)], step=2.4, tag="REAL HISTORY", source=SRC_B6, highlight=HLI, **FIX1962("27 OCT 1962"),
   cities=[mk(HAV, "HAVANA", a, WHITE, "dot", 7), mk(SANT, "SANTIAGO", a, WHITE, "dot", 7)], labels=[lb([-77.0, 25.6], "SATURDAY 27 OCTOBER", a + 0.3, YELLOW)])
a, b = b, W("p11", "that")
RG("c2-u2", a, b, [([-79.5, 22.5], 1100), ([-79.0, 22.0], 800)], step=2.4, tag="REAL HISTORY", source=SRC_B6, highlight=HLI, **FIX1962("27 OCT 1962"),
   ships=[ship([[-82.0, 25.2], [-79.0, 22.0]], a, a + 3.0, "pla", WHITE, "US U-2", 24, t=a)], markers=[], cities=[mk([-79.0, 22.0], "U-2 SHOT DOWN", a + 3.0, RED, "target", 9)],
   labels=[lb([-75.0, 25.0], "THE ONLY US MILITARY DEATH", W("p11", "only"), RED)])
a, b = b, W("p11", "another")
RG("c2-b59", a, b, [([-66.0, 26.0], 2200), ([-68.0, 25.5], 1700)], step=2.4, tag="REAL HISTORY", source="National Security Archive; AHF", highlight=HLI, **FIX1962("27 OCT 1962"),
   rings=[rg([-79.0, 21.8], 900, a - 1, BLUE, None, False)], ships=[ship([[-62.0, 26.5], [-66.0, 25.8]], a, b, "us", AMBER, "SOVIET SUBMARINE B-59", 24, t=a, wake=False)],
   labels=[lb([-71.0, 29.5], "THAT NIGHT", a + 0.3, WHITE), lb([-61.0, 22.5], "NUCLEAR TORPEDO READIED", W("p11", "torpedo"), RED)])
a, b = b, W("p11", "in")
RG("c2-down", a, b, [([-67.0, 25.5], 1500), ([-68.0, 25.5], 1100)], step=2.4, tag="REAL HISTORY", source="National Security Archive; AHF", highlight=HLI, **FIX1962("27 OCT 1962"),
   ships=[ship([[-66.0, 25.8], [-67.0, 25.6]], a, b, "us", AMBER, "B-59 SURFACES", 24, t=a, wake=False)], labels=[lb([-63.0, 28.8], "ANOTHER OFFICER TALKS HIM DOWN", a + 0.3, YELLOW)])
a, b = b, S("p12")
RG("c2-talked", a, b, [([-70.0, 30.0], 2800), ([-72.0, 31.0], 2200)], step=2.4, tag="REAL HISTORY", source="National Security Archive; AHF", highlight=HLI, **FIX1962("27 OCT 1962"),
   cities=[mk(GZ, "WASHINGTON", a, BLUE, "dot", 7)], labels=[lb([-66.0, 24.0], "PEOPLE WHO COULD BE TALKED TO", a + 0.3, YELLOW)])
a, b = S("p12"), W("p12", "kennedy")
RG("c2-out", a, b, [([-78.0, 29.0], 2600), ([-79.0, 27.0], 1800)], step=2.4, tag="REAL HISTORY", source=SRC_B6 if False else "History.state.gov; ACA", highlight=HLI, **FIX1962("28 OCT 1962"),
   cities=[mk(SITE, "MISSILE SITES", a, AMBER, "base", 8), mk(GZ, "WASHINGTON", a, BLUE, "dot", 7)], labels=[lb([-71.0, 24.0], "28 OCT: MISSILES COME OUT", W("p12", "announces"), YELLOW)])
a, b = b, S("p13")
add(id="c2-odds", type="bars", start=round(a, 3), end=round(b, 3), tag="REAL HISTORY", title="KENNEDY'S ODDS OF WAR", sub="somewhere between", source=SRC_A23,
    bars=[{"label": "ONE IN THREE", "value": 33, "display": "1 IN 3", "color": AMBER}, {"label": "EVEN", "value": 50, "display": "1 IN 2", "color": RED}])
a, b = S("p13"), W("p13", "as")
RG("c2-held", a, b, [([-60.0, 40.0], 6200), ([-55.0, 42.0], 5400)], step=2.4, tag="REAL HISTORY", source=SRC_A14, highlight=HLI, **FIX1962("1962"),
   cities=[mk(GZ, "WASHINGTON", a, BLUE, "target", 8), mk(MOSC, "MOSCOW", a + 0.3, AMBER, "target", 8)], labels=[lb([-100.0, 50.0], "AMERICA HELD ROUGHLY 20X", W("p13", "roughly"), BLUE)])
a, b = b, W("p13", "that")
add(id="c2-20x", type="bars", start=round(a, 3), end=round(b, 3), tag="REAL HISTORY", title="STRATEGIC WARHEADS, 1962", sub="roughly twenty to one", source=SRC_A14,
    bars=[{"label": "UNITED STATES", "value": 20, "display": "ROUGHLY 20X", "color": BLUE}, {"label": "SOVIET UNION", "value": 1, "display": "1X", "color": AMBER}])
a, b = b, W("p13", "so")
RG("c2-gone", a, b, [([-60.0, 40.0], 5200), ([-50.0, 40.0], 4800)], step=2.6, tag="REAL HISTORY", source=SRC_A14, highlight=HLI, **FIX1962("1962"),
   labels=[lb([-100.0, 44.0], "THAT LEAD IS GONE", a + 0.3, RED)], cities=[mk(GZ, "WASHINGTON", a, BLUE, "dot", 7)])
a, b = b, S("p14")
RG("c2-days", a, b, [([-78.0, 30.0], 2800), ([-79.0, 29.0], 2400)], step=2.6, tag="REAL HISTORY", highlight=HLI, **FIX1962("1962"),
   lines=[ln(SITE, GZ, a + 0.2, a + 1.8, RED, "SO ARE THE DAYS", True, 3)], cities=[mk(SITE, "WESTERN CUBA", a, AMBER, "base", 8), mk(GZ, "WASHINGTON", a, BLUE, "dot", 7)])

# ================================================================== Chapter 03 [SIMULATION]
a = chapter("c3-card", S("p14"), 3.7, "CHAPTER 03", "Day thirteen", "SIMULATION")
b = W("p14", "no")
RG("c3-island", a, b, [([-80.0, 24.5], 1800), ([-82.0, 23.5], 1100), ([-83.0, 23.0], 800)], step=2.4, highlight=HLI, legend=LEG, **DAY(1),
   cities=[mk(SITE, "MISSILE SITES (SIM)", a + 0.3, AMBER, "base", 8), mk(HAV, "HAVANA", a, WHITE, "dot", 7)], labels=[lb([-77.0, 26.4], "MEDIUM-RANGE MISSILES", W("p14", "medium-range"), AMBER)])
a, b = b, W("p14", "yields")
RG("c3-sea", a, b, [([-80.0, 24.5], 1500), ([-79.0, 24.0], 2100)], step=2.4, highlight=HLI, legend=LEG, **DAY(5),
   ships=[ship([[-72.0, 27.0], [-76.0, 24.0]], a, b, "us", BLUE, "US NAVY", 24, t=a), ship([[-73.0, 21.0], [-77.0, 22.0]], a, b, "us", BLUE, None, 24, t=a)], rings=[rg([-79.0, 21.8], 900, a - 1, BLUE, "AT SEA", False)],
   labels=[lb([-84.0, 27.5], "NO STATE NAMED", a + 0.3, YELLOW)])
a, b = b, S("p15")
RG("c3-choice", a, b, [([-80.0, 27.0], 2600), ([-79.0, 28.0], 2000)], step=2.4, highlight=HLI, legend=LEG, **DAY(5),
   cities=[mk(SITE, "MISSILE SITES (SIM)", a, AMBER, "base", 8), mk(GZ, "WASHINGTON", a, BLUE, "target", 8)], labels=[lb([-71.0, 25.0], "YIELDS: OUR CHOICE", a + 0.3, YELLOW)])
a, b = S("p15"), W("p15", "in")
RG("c3-d13", a, b, [([-80.0, 24.5], 1700), ([-82.0, 24.0], 1200)], step=2.4, highlight=HLI, legend=LEG, **DAY(13),
   cities=[mk(SITE, "MISSILE SITES (SIM)", a, AMBER, "base", 8), mk(HAV, "HAVANA", a, WHITE, "dot", 7)], labels=[lb([-77.0, 26.6], "BLACK SATURDAY: TALKS FAIL", a + 0.2, RED)])
a, b = b, W("p15", "simulation")
RG("c3-sweeney", a, b, [([-81.0, 24.0], 1200), ([-81.0, 24.0], 1500)], step=2.4, tag="REAL HISTORY", source=SRC_A19, highlight=HLI, **FIX1962("1962 PLAN"),
   cities=[mk(SITE, "MISSILE SITES", a, AMBER, "base", 8), mk(HAV, "HAVANA", a, WHITE, "dot", 7)], labels=[lb([-77.0, 26.4], "1962 PLAN: 1,080 SORTIES", W("p15", "one"), YELLOW), lb([-85.0, 21.2], "FIRST DAY OF A STRIKE", W("p15", "first"), WHITE)])
a, b = b, W("p15", "carrier")
RG("c3-summary", a, b, [([-81.0, 24.0], 1300), ([-83.0, 24.0], 800)], step=2.4, highlight=HLI, legend=LEG, **DAY(13),
   cities=[mk(SITE, "MISSILE SITES (SIM)", a, AMBER, "base", 8)], labels=[lb([-78.0, 26.0], "OURS: ONE SUMMARY STRIKE", a + 0.3, YELLOW)])
a, b = b, S("p16")
RG("c3-carrier", a, b, [([-83.0, 24.0], 600), ([-83.0, 23.5], 480)], step=2.4, highlight=HLI, legend=LEG, **FIX("00:20", "SIM TIME, WASHINGTON"),
   ships=[ship([CARR, CARR], a, b, "us", BLUE, "CARRIER GROUP (SIM)", 24, t=a, wake=False)], cities=[mk(SITE, "MISSILE SITE AREA", a, AMBER, "target", 9), mk(KEYW, "KEY WEST", a, WHITE, "dot", 7)],
   labels=[lb([-80.6, 22.9], "FLORIDA STRAITS", a + 0.3, WHITE), lb([-85.6, 25.3], "AIRCRAFT LAUNCH 00:20", a + 3.2, BLUE)])
a, b = S("p16"), W("p16", "twelve")
RG("c3-178", a, b, [([-83.0, 23.5], 560), ([-83.0, 23.5], 420)], step=2.4, highlight=HLI, legend=LEG, **FIX("00:20", "SIM TIME, WASHINGTON"),
   ships=[ship([CARR, CARR], a, b, "us", BLUE, "CARRIER GROUP (SIM)", 24, t=a, wake=False)], lines=[ln(CARR, SITE, a + 0.3, a + 2.0, BLUE, "178 KM", True, 3)],
   cities=[mk(SITE, "MISSILE SITE AREA", a, AMBER, "target", 9)])
a, b = b, W("p16", "the", 2)
RG("c3-12", a, b, [([-83.0, 23.5], 520), ([-83.0, 23.2], 360)], step=2.4, highlight=HLI, legend=LEG, **FIX("00:20", "AIRBORNE"),
   ships=[fly(a, b, CARR, SITE, a, b + 0.5, "12 MIN IN THE AIR", 24, BLUE, "pla")], cities=[mk(SITE, "MISSILE SITE AREA", a, AMBER, "target", 9)])
a, b = b, S("p17")
RG("c3-lands", a, b, [([-83.0, 23.2], 380), ([-83.0, 22.9], 240)], step=2.4, highlight=HLI, legend=LEG, **FIX("00:32", "STRIKE LANDS"),
   cities=[mk(SITE, "MISSILE SITE AREA", a, AMBER, "target", 9)], labels=[lb([-81.7, 22.7], "STRIKE LANDS 00:32", a + 0.3, BLUE), lb([-84.5, 22.3], "LAUNCH 00:20", a + 0.1, WHITE)])
a, b = S("p17"), W("p17", "three")
RG("c3-left", a, b, [([-83.0, 22.8], 420), ([-82.0, 22.8], 700)], step=2.4, highlight=HLI, legend=LEG, **FIX("00:32", "SIM TIME, WASHINGTON"),
   cities=[mk(SITE, "MISSILE SITE AREA", a, AMBER, "target", 9), mk(HAV, "HAVANA", a, WHITE, "dot", 7)], labels=[lb([-80.0, 21.2], "NOT EVERYTHING IS GONE", a + 0.3, YELLOW)])
a, b = b, W("p17", "two")
RG("c3-hours", a, b, [([-82.0, 22.8], 700), ([-82.0, 22.8], 900)], step=2.4, highlight=HLI, legend=LEG, **FIX("03:20", "MINUTE ZERO"),
   cities=[mk(SITE, "MISSILE SITE AREA", a, AMBER, "target", 9), mk(HAV, "HAVANA", a, WHITE, "dot", 7)], labels=[lb([-78.0, 21.0], "NOBODY KNOWS WHAT IS LEFT", a + 0.1, WHITE), lb([-85.5, 24.3], "THREE HOURS LATER", W("p17", "three"), YELLOW)])
a, b = b, W("p17", "where")
RG("c3-two", a, b, [([-72.0, 30.5], 3400), ([-72.0, 31.0], 3000)], step=2.4, highlight=HLI, legend=LEG, **FIX("03:20", "MINUTE ZERO"),
   ships=[fly(a, b, SITE, GZ, a, a + 6, "LAUNCH 1", 26, RED, "pla"), fly(a, b, SUB, NORF, a + 0.3, a + 6, "LAUNCH 2", 24, RED, "pla")],
   cities=[mk(SITE, "MISSILE SITE AREA", a, AMBER, "base", 8), mk(SUB, "SUBMARINE (SIM)", a, AMBER, "sub", 8), mk(GZ, "WASHINGTON", a, BLUE, "target", 8), mk(NORF, "NORFOLK", a, BLUE, "target", 8)],
   labels=[lb([-72.0, 21.0], "TWO LAUNCHES AT ONCE", W("p17", "launches"), RED)])
a, b = b, S("p18")
RG("c3-who", a, b, [([-72.0, 31.0], 3000), ([-75.0, 33.0], 2300)], step=2.4, highlight=HLI, legend=LEG, **FIX("03:20", "MINUTE ZERO"),
   cities=[mk(SITE, "MISSILE SITE AREA", a, AMBER, "base", 8), mk(SUB, "SUBMARINE (SIM)", a, AMBER, "sub", 8), mk(GZ, "WASHINGTON", a, BLUE, "target", 8), mk(NORF, "NORFOLK", a, BLUE, "target", 8)],
   labels=[lb([-68.0, 26.5], "WHO SEES THEM FIRST?", a + 0.3, YELLOW)])

# ================================================================== Chapter 04 [SIMULATION]
a = chapter("c4-card", S("p18"), 3.7, "CHAPTER 04", "Minute by minute", "SIMULATION")
b = S("p19")
RG("c4-zero", a, b, [([-78.0, 30.0], 2800), ([-79.0, 29.0], 2400)], step=2.4, highlight=HLI, legend=LEG, **ckp(a, b),
   cities=[mk(SITE, "MISSILE SITE AREA", a, AMBER, "base", 8), mk(GZ, "WASHINGTON", a, BLUE, "dot", 7)], labels=[lb([-71.0, 27.0], "03:20 AM, WASHINGTON TIME", a + 0.2, YELLOW)])
a, b = S("p19"), W("p19", "aimed")
RG("c4-launch1", a, b, [(offp(SITE, 120, 120), 900), (offp(SITE, 220, 280), 1100)], step=2.4, highlight=HLI, legend=LEG, **ckp(a, b),
   ships=M1(a, b), cities=[mk(SITE, "MISSILE SITE AREA", a, AMBER, "base", 9), mk(HAV, "HAVANA", a, WHITE, "dot", 7)], labels=[lb(offp(SITE, -190, 10), "ONE MISSILE LEAVES", W("p19", "one"), RED)])
a, b = b, W("p19", "second")
RG("c4-wash1", a, b, [([-80.0, 30.0], 2600), ([-79.0, 31.0], 2200)], step=2.4, highlight=HLI, legend=LEG, **ckp(a, b),
   ships=M1(a, b), lines=[ln(SITE, GZ, a + 0.2, a + 1.8, RED, "1,889 KM", True, 3)], cities=[mk(SITE, "MISSILE SITE AREA", a, AMBER, "base", 8), mk(GZ, "THE WHITE HOUSE", a, BLUE, "target", 9)])
a, b = b, W("p19", "aimed", 2)
RG("c4-sub", a, b, [([-69.0, 36.5], 1900), ([-68.0, 36.5], 1700)], step=2.4, highlight=HLI, legend=LEG, **ckp(a, b),
   ships=M2(a, b, "SUBMARINE MISSILE") + M1(a, b, None), cities=[mk(SUB, "SUBMARINE (SIM)", a, AMBER, "sub", 9), mk(NORF, "NORFOLK", a, BLUE, "target", 8)], labels=[lb([-61.0, 31.5], "WESTERN ATLANTIC", a + 0.3, WHITE)])
a, b = b, S("p20")
RG("c4-norf", a, b, [([-69.0, 36.7], 1900), ([-69.0, 36.7], 1600)], step=2.4, highlight=HLI, legend=LEG, **ckp(a, b),
   ships=M2(a, b, "SUBMARINE MISSILE") + M1(a, b, None), lines=[ln(SUB, NORF, a + 0.2, a + 1.8, RED, "1,275 KM", True, 3)], cities=[mk(SUB, "SUBMARINE (SIM)", a, AMBER, "sub", 8), mk(NORF, "NAVAL STATION NORFOLK", a, BLUE, "target", 9)], labels=[lb([-65.0, 34.0], "OPEN ATLANTIC", a + 3.6, WHITE)])
a, b = S("p20"), W("p20", "a", 2)
RG("c4-u2", a, b, [([-83.0, 23.5], 500), ([-82.5, 23.3], 380)], step=2.4, highlight=HLI, legend=LEG, **ckp(a, b),
   ships=M1(a, b, None) , cities=[mk(SITE, "EVERY SITE: PHOTOGRAPHED", a + 0.3, AMBER, "base", 8), mk(HAV, "HAVANA", a, WHITE, "dot", 7)], labels=[lb([-85.0, 24.4], "1962: SHIPS TOOK DAYS", W("p20", "ships"), YELLOW)])
a, b = b, W("p20", "now")
RG("c4-nosite", a, b, [([-64.0, 36.0], 1500), ([-66.0, 36.0], 1100)], step=2.4, highlight=HLI, legend=LEG, **ckp(a, b),
   ships=M2(a, b, "SUBMARINE MISSILE"), cities=[mk(SUB, "SUBMARINE: NO SITE", a, AMBER, "sub", 9), mk(NORF, "NORFOLK", a, BLUE, "target", 8)], labels=[lb([-62.0, 33.0], "NOTHING TO PHOTOGRAPH", W("p20", "no"), YELLOW)])
a, b = b, S("p21")
RG("c4-cross", a, b, [([-75.0, 33.0], 2800), ([-77.0, 36.0], 1500)], step=2.4, highlight=HLI, legend=LEG, **ckp(a, b),
   ships=M1(a, b, "TO WASHINGTON") + M2(a, b, "TO NORFOLK"), cities=[mk(GZ, "WASHINGTON", a, BLUE, "target", 8), mk(NORF, "NORFOLK", a, BLUE, "target", 8)], labels=[lb([-68.0, 27.5], "7 MIN / ALMOST 9 MIN", W("p20", "seven"), YELLOW)])
a, b = S("p21"), DN
RG("c4-n7", a, b, [([-76.0, 36.0], 1100), ([-76.0, 37.0], 500)], step=2.4, highlight=HLI, legend=LEG, **ckp(a, b),
   ships=M2(a, b, "WARHEAD") + M1(a, b, None), cities=[mk(NORF, "NAVAL STATION NORFOLK", a, BLUE, "target", 9), mk(RICH, "RICHMOND", a, WHITE, "dot", 7)], labels=[lb([-79.0, 38.5], "MINUTE 7: 03:27", a + 0.2, YELLOW)])
a, b = DN, S("p22")
CT("c4-nflash", a, b, "norfolk", NORF, [(offp(NORF, 0, -1.0), 30), (offp(NORF, 0, -1.0), 22), (offp(NORF, 0, -1.0), 28)], step=2.0, flash=a + 0.1, **ckp(a, b),
   rings=[rk("fire", a + 0.3, FXN), rk("p20", a + 0.9, FXN), rk("p5", a + 1.6, FXN)], labels=[lb(offp(NORF, -5, 3), "100 KT AIR BURST", a + 0.4, RED)])
a, b = S("p22"), DW
RG("c4-w9", a, b, [(offp(GZ, -60, -40), 520), (offp(GZ, -10, -5), 220)], step=2.2, highlight=HLI, legend=LEG, **ckp(a, b),
   ships=M1(a, b, "WARHEAD"), cities=[mk(GZ, "THE WHITE HOUSE", a, BLUE, "target", 9)], labels=[lb(offp(GZ, 60, 40), "MINUTE 9: 03:29", a + 0.2, YELLOW)])
a, b = DW, W("p22", "this")
CT("c4-wflash", a, b, CITY, GZ, [(offp(GZ, 0, -1.0), 30), (offp(GZ, 0, -1.0), 22), (offp(GZ, 0, -1.0), 28)], step=2.0, flash=a + 0.1, **ckp(a, b),
   rings=[rk("fire", a + 0.3), rk("p20", a + 0.9), rk("p5", a + 1.6)], labels=[lb(offp(GZ, -5, 3), "300 KT AIR BURST", a + 0.4, RED)])
a, b = b, S("p23")
CT("c4-first", a, b, CITY, GZ, [(offp(GZ, 0, -1.5), 26), (offp(GZ, 0, -1.5), 36)], step=2.4, **ckp(a, b),
   rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1)], labels=[lb(offp(GZ, 9, -5), "THE FLASH FROM SECOND ONE", a + 0.3, YELLOW)])
a, b = S("p23"), W("p23", "the", 2)
RG("c4-nobody", a, b, [([-77.0, 35.0], 1300), ([-75.0, 34.0], 1900)], step=2.4, highlight=HLI, legend=LEG, **ckp(a, b),
   cities=[mk(GZ, "WASHINGTON", a, RED, "target", 8), mk(NORF, "NORFOLK", a, RED, "target", 8)], labels=[lb([-73.0, 31.5], "NOBODY STOPS IT", a + 0.3, RED)])
a, b = b, S("p24")
RG("c4-choices", a, b, [([-80.0, 31.0], 2800), ([-82.0, 30.0], 3400)], step=2.4, highlight=HLI, legend=LEG, **ckp(a, b),
   cities=[mk(SITE, "MISSILE SITE AREA", a, AMBER, "base", 8), mk(GZ, "WASHINGTON", a, RED, "target", 8)], labels=[lb([-72.0, 24.0], "CHOICES ARE MADE BEFORE LAUNCH", a + 0.3, YELLOW)])
a, b = S("p24"), L12
RG("c4-m12", a, b, [([-97.0, 35.0], 4600), ([-97.0, 35.0], 4000)], step=2.4, highlight=HLI, legend=LEG, **ckp(a, b),
   cities=[mk(MONT, "MINUTEMAN WING (SIM)", a, BLUE, "base", 9), mk(SITE, "MISSILE SITE AREA", a, AMBER, "target", 8)], labels=[lb([-100.0, 28.0], "MINUTE 12: 03:32", a + 0.3, YELLOW)])
a, b = L12, W("p24", "aimed")
RG("c4-reply", a, b, [([-97.0, 35.0], 4000), ([-95.0, 33.0], 3700)], step=2.4, highlight=HLI, legend=LEG, **ckp(a, b),
   ships=M3(a, b, "AMERICAN REPLY"), lines=[ln(MONT, SITE, a + 0.2, a + 1.6, BLUE, "3,722 KM", True, 3)], cities=[mk(MONT, "MINUTEMAN WING (SIM)", a, BLUE, "base", 9), mk(SITE, "MISSILE SITE AREA", a, AMBER, "target", 8)])
a, b = b, S("p25")
bm = W("p24", "survives")
RG("c4-order", a, bm, [([-83.0, 29.5], 4400), ([-85.0, 30.5], 4600)], step=3.0, highlight=HLI, countryLabels=[cl("840", "UNITED STATES", BLUE)], legend=LEG, **ckp(a, bm),
   ships=M3(a, bm, "AMERICAN REPLY"), cities=[mk(GZ, "WASHINGTON", a, RED, "target", 8), mk(SITE, "MISSILE SITE AREA", a, AMBER, "target", 8), mk(HAV, "HAVANA", a, WHITE, "dot", 7)],
   labels=[lb([-77.0, 34.5], "WHO GAVE THE ORDER?", W("p24", "who"), YELLOW)])
a = bm
RG("c4-order2", a, b, [([-85.0, 30.5], 4600), ([-88.0, 31.5], 4800)], step=3.0, highlight=HLI, countryLabels=[cl("840", "UNITED STATES", BLUE)], legend=LEG, **ckp(a, b),
   ships=M3(a, b, "AMERICAN REPLY"), cities=[mk(GZ, "WASHINGTON", a, RED, "target", 8), mk(SITE, "MISSILE SITE AREA", a, AMBER, "target", 8), mk(HAV, "HAVANA", a, WHITE, "dot", 7)],
   labels=[lb([-75.0, 36.5], "ANYONE LEFT TO GIVE ANOTHER?", a + 0.2, WHITE)])
a, b = S("p25"), W("p25", "aimed")
RG("c4-18", a, b, [([-96.0, 34.5], 4000), ([-93.0, 32.0], 3200)], step=2.4, highlight=HLI, legend=LEG, **ckp(a, b),
   ships=M3(a, b, "REPLY"), cities=[mk(MONT, "MINUTEMAN WING (SIM)", a, BLUE, "base", 8), mk(SITE, "MISSILE SITE AREA", a, AMBER, "target", 8)], labels=[lb([-102.0, 29.0], "18 MIN IN FLIGHT", W("p25", "eighteen"), YELLOW)])
a, b = b, L30
RG("c4-same", a, b, [([-88.0, 28.5], 2000), ([-84.0, 24.5], 700)], step=2.4, highlight=HLI, legend=LEG, **ckp(a, b),
   ships=M3(a, b, "REPLY"), cities=[mk(SITE, "SAME SITE AS THE 00:32 STRIKE", a, AMBER, "target", 9), mk(HAV, "HAVANA", a, WHITE, "dot", 7)])
a, b = L30, W("p26", "thirteen")
RG("c4-impact", a, b, [([-83.0, 23.0], 420), ([-83.0, 23.0], 560)], step=2.4, highlight=HLI, legend=LEG, **ckp(a, b),
   burst={"at": SITE, "t": a + 0.1, "km": 0.75}, cities=[mk(SITE, "MISSILE SITE AREA", a, AMBER, "target", 9)], labels=[lb([-81.4, 22.2], "MINUTE 30: 03:50", a + 0.4, RED)])
a, b = b, W("p26", "the", 4)
RG("c4-13", a, b, [([-78.0, 30.0], 3400), ([-79.0, 29.0], 3000)], step=2.6, highlight=HLI, legend=LEG, **ckp(a, b),
   cities=[mk(SITE, "MISSILE SITE AREA", a, AMBER, "base", 8), mk(GZ, "WASHINGTON", a, BLUE, "dot", 7)], labels=[lb([-70.0, 27.0], "1962: 13 DAYS", a + 0.2, WHITE), lb([-70.0, 24.5], "NOW: 9 MINUTES", W("p26", "nine"), RED)])
a, b = b, S("p27")
tline("c4-12", a, b, "FIRST WARNING TO AMERICAN REPLY", "twelve minutes, no pause for talking", [{"from": 0, "to": 12, "label": "12 MIN", "color": RED}], {"from": 0, "to": 12, "label": "THE GAP"}, 12, total=12)
a, b = S("p27"), S("p28")
CT("c4-city", a, b, CITY, GZ, [(offp(GZ, 0, -1.0), 60), (offp(GZ, 0, -0.5), 24)], step=2.4, **ckp(a, b),
   rings=[rk("p5", a - 1), rk("p1", a - 1)], labels=[lb(offp(GZ, -12, 8), "WHAT DOES ONE WARHEAD DO?", a + 0.3, YELLOW)])

# ================================================================== Chapter 05 [SIMULATION]
a = chapter("c5-card", S("p28"), 3.7, "CHAPTER 05", "One warhead, ring by ring", "SIMULATION")
b = W("p28", "engine")
CT("c5-300", a, b, CITY, GZ, [(offp(GZ, 0, -1.0), 36), (offp(GZ, 0, -1.0), 20)], step=2.4, **CK5(a),
   labels=[lb(offp(GZ, -5, 3), "300 KT AIR BURST", W("p28", "three"), RED)])
a, b = b, S("p29")
CT("c5-dist", a, b, CITY, GZ, [(offp(GZ, 0, -1.0), 20), (offp(GZ, 0, -1.0), 14)], step=2.4, **CK5(a),
   labels=[lb(offp(GZ, -3, 2), "DISTANCES, NOT DEATHS", a + 0.3, YELLOW)])
a, b = S("p29"), W("p29", "metres")
CT("c5-fire", a, b, CITY, GZ, [(GZ, 3.2), (GZ, 2.0)], step=2.4, **CK5(a), rings=[rk("fire", W("p29", "reaches"))],
   labels=[lb(offp(GZ, 0.7, 0.45), "FIREBALL: 600 M", W("p29", "six"), WHITE)])
a, b = b, S("p30")
CT("c5-centre", a, b, CITY, GZ, [(GZ, 2.0), (GZ, 3.0)], step=2.4, **CK5(a), rings=[rk("fire", a - 1)],
   labels=[lb(offp(GZ, 0.5, 0.3), "NOTHING AT THE CENTRE SURVIVES", a + 0.3, YELLOW)])
a, b = S("p30"), W("p30", "out")
CT("c5-psi", a, b, CITY, GZ, [(GZ, 3.0), (GZ, 3.4)], step=2.4, **CK5(a), rings=[rk("fire", a - 1)],
   labels=[lb(offp(GZ, 0.8, 0.5), "OVERPRESSURE: BLAST PUSH", a + 0.3, YELLOW)])
a, b = b, W("p30", "heavily")
CT("c5-20", a, b, CITY, GZ, [(GZ, 3.4), (GZ, 3.8)], step=2.4, **CK5(a), rings=[rk("fire", a - 1), rk("p20", W("p30", "nine"))],
   labels=[lb(offp(GZ, 0.8, 0.5), "20 PSI: 900 M", W("p30", "nine"), ORANGE)])
a, b = b, S("p31")
CT("c5-concrete", a, b, CITY, GZ, [(GZ, 3.8), (GZ, 5.4)], step=2.4, **CK5(a), rings=[rk("fire", a - 1), rk("p20", a - 1)],
   labels=[lb(offp(GZ, 1.0, 0.7), "CONCRETE BADLY DAMAGED", a + 0.3, ORANGE)])
a, b = S("p31"), W("p31", "that")
CT("c5-5", a, b, CITY, GZ, [(GZ, 6.0), (GZ, 12.0)], step=2.4, **CK5(a), rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", W("p31", "four"))],
   labels=[lb(offp(GZ, 2.0, 1.4), "5 PSI: 4.5 KM", W("p31", "four"), RED), lb(offp(GZ, -2.2, -1.6), "HOUSES COLLAPSE", W("p31", "houses"), RED)])
a, b = b, S("p32")
CT("c5-65", a, b, CITY, GZ, [(GZ, 12.0), (GZ, 14.0)], step=2.4, **CK5(a), rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1)],
   labels=[lb(offp(GZ, 3.0, 2.2), "ABOUT 65 SQ KM", W("p31", "sixty-five"), RED)])
a, b = S("p32"), W("p32", "the")
CT("c5-burn", a, b, CITY, GZ, [(GZ, 14.0), (GZ, 18.0)], step=2.4, **CK5(a), rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", W("p32", "six"))],
   labels=[lb(offp(GZ, 4.0, 3.0), "BURNS: 6.5 KM", W("p32", "six"), AMBER)])
a, b = b, S("p33")
CT("c5-skin", a, b, CITY, GZ, [(GZ, 18.0), (GZ, 24.0)], step=2.4, **CK5(a), rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", a - 1)],
   labels=[lb(offp(GZ, 4.5, 3.3), "THIRD-DEGREE BURNS, BARE SKIN", a + 0.2, AMBER)])
a, b = S("p33"), W("p33", "windows")
CT("c5-1", a, b, CITY, GZ, [(GZ, 24.0), (GZ, 32.0)], step=2.4, **CK5(a), rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", a - 1), rk("p1", W("p33", "twelve"))],
   labels=[lb(offp(GZ, 6.0, 4.2), "1 PSI: 12 KM", W("p33", "twelve"), TEAL)])
a, b = b, S("p34")
CT("c5-glass", a, b, CITY, GZ, [(GZ, 32.0), (GZ, 44.0)], step=2.4, **CK5(a), rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", a - 1), rk("p1", a - 1)],
   labels=[lb(offp(GZ, -9.0, -4.0), "VIRGINIA", W("p33", "virginia"), WHITE), lb(offp(GZ, 9.0, 4.0), "MARYLAND", W("p33", "maryland"), WHITE), lb(offp(GZ, 0.0, 9.0), "WINDOWS BREAK ACROSS THE CITY", a + 0.2, TEAL)])
a, b = S("p34"), W("p34", "because")
CT("c5-reach", a, b, CITY, GZ, [(GZ, 24.0), (GZ, 20.0)], step=2.4, **CK5(a), rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", a - 1), rk("p1", a - 1)],
   labels=[lb(offp(GZ, 6.0, 4.2), "FLASH: 6.5 KM", W("p34", "six"), AMBER), lb(offp(GZ, -3.4, -2.4), "BLAST: 4.5 KM", W("p34", "four"), RED)])
a, b = b, S("p35")
CT("c5-fallout", a, b, CITY, GZ, [(GZ, 20.0), (GZ, 30.0)], step=2.4, **CK5(a), rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", a - 1), rk("p1", a - 1)],
   labels=[lb(offp(GZ, 5.0, 4.0), "LITTLE LOCAL FALLOUT", a + 0.3, YELLOW)])
a, b = S("p35"), W("p35", "fireball")
CT("c5-nor", a, b, "norfolk", NORF, [(offp(NORF, 0, -1.0), 36), (offp(NORF, 0, -1.0), 22)], step=2.4, **CK5(a),
   labels=[lb(offp(NORF, -5, 3), "NORFOLK: 100 KT AIR BURST", a + 0.3, RED)])
a, b = b, W("p35", "house-collapsing")
CT("c5-nfire", a, b, "norfolk", NORF, [(NORF, 3.0), (NORF, 2.4)], step=2.4, **CK5(a), rings=[rk("fire", W("p35", "four"), FXN)],
   labels=[lb(offp(NORF, 0.6, 0.4), "FIREBALL: 400 M", W("p35", "four"), WHITE)])
a, b = b, W("p35", "burns")
CT("c5-n5", a, b, "norfolk", NORF, [(NORF, 8.0), (NORF, 12.0)], step=2.4, **CK5(a), rings=[rk("fire", a - 1, FXN), rk("p5", W("p35", "thirty-one"), FXN)],
   labels=[lb(offp(NORF, 1.6, 1.2), "31 SQ KM: HALF OF WASHINGTON'S", W("p35", "thirty-one"), RED)])
a, b = b, W("p35", "windows")
CT("c5-nburn", a, b, "norfolk", NORF, [(NORF, 12.0), (NORF, 16.0)], step=2.4, **CK5(a), rings=[rk("fire", a - 1, FXN), rk("p5", a - 1, FXN), rk("b", W("p35", "burns"), FXN)],
   labels=[lb(offp(NORF, 2.4, 1.8), "BURNS: 4 KM", W("p35", "burns"), AMBER)])
a, b = b, S("p36")
CT("c5-nwin", a, b, "norfolk", NORF, [(NORF, 16.0), (NORF, 26.0)], step=2.4, **CK5(a), rings=[rk("fire", a - 1, FXN), rk("p5", a - 1, FXN), rk("b", a - 1, FXN), rk("p1", W("p35", "eight"), FXN)],
   labels=[lb(offp(NORF, 3.6, 2.6), "WINDOWS: 8.5 KM", W("p35", "eight"), TEAL)])
a, b = S("p36"), W("p36", "what")
RG("c5-map", a, b, [([-78.0, 36.0], 1100), ([-77.0, 37.5], 1500)], step=2.2, highlight=HLI, legend=LEG, **ckp(a, b),
   cities=[mk(GZ, "WASHINGTON: 300 KT", a, RED, "target", 8), mk(NORF, "NORFOLK: 100 KT", a, RED, "target", 8)], labels=[lb([-72.5, 34.5], "THE FIRST NINE MINUTES", a + 0.3, YELLOW)])
a, b = b, S("p37")
RG("c5-next", a, b, [([-80.0, 31.0], 3200), ([-82.0, 28.0], 2800)], step=2.4, highlight=HLI, legend=LEG, **ckp(a, b),
   cities=[mk(GZ, "WASHINGTON", a, RED, "target", 8), mk(NORF, "NORFOLK", a, RED, "target", 8), mk(SITE, "MISSILE SITE AREA", a, AMBER, "target", 8)], labels=[lb([-72.0, 27.0], "THE NEXT MORNING?", a + 0.3, YELLOW)])

# ================================================================== Chapter 06 [SIMULATION]
CS = "cuba-site-sim"
a = chapter("c6-card", S("p37"), 3.7, "CHAPTER 06", "The day after", "SIMULATION")
b = W("p37", "at", 2)
RG("c6-west", a, b, [([-83.0, 23.5], 900), ([-83.0, 23.0], 500)], step=2.4, highlight=HLI, legend=LEG, **FIX("DAY AFTER", "SIMULATED"),
   cities=[mk(SITE, "MISSILE SITE AREA", a, AMBER, "target", 9), mk(HAV, "HAVANA", a, WHITE, "dot", 7)], labels=[lb([-80.0, 21.8], "THE LAST CHANGE IS IN THE WEST", a + 0.2, YELLOW)])
a, b = b, W("p37", "fireball")
CT("c6-ground", a, b, CS, SITE, [(SITE, 30.0), (SITE, 20.0)], step=2.4, **FIX("MINUTE 30", "03:50"), rings=[],
   labels=[lb(offp(SITE, -4.5, 3.0), "GROUND BURST", W("p37", "ground"), RED)])
a, b = b, W("p37", "house-collapsing")
CT("c6-fire", a, b, CS, SITE, [(SITE, 4.0), (SITE, 3.0)], step=2.4, **FIX("MINUTE 30", "03:50"), rings=[rk("fire", W("p37", "reaches"), FXS)],
   labels=[lb(offp(SITE, 0.8, 0.5), "FIREBALL: ABOUT 750 M", W("p37", "seven"), WHITE)])
a, b = b, W("p37", "windows")
CT("c6-5", a, b, CS, SITE, [(SITE, 8.0), (SITE, 12.0)], step=2.4, **FIX("MINUTE 30", "03:50"), rings=[rk("fire", a - 1, FXS), rk("p5", W("p37", "three"), FXS)],
   labels=[lb(offp(SITE, 2.0, 1.4), "5 PSI: 3.6 KM", W("p37", "three"), RED)])
a, b = b, W("p37", "a", 2)
CT("c6-1", a, b, CS, SITE, [(SITE, 12.0), (SITE, 26.0)], step=2.4, **FIX("MINUTE 30", "03:50"), rings=[rk("fire", a - 1, FXS), rk("p5", a - 1, FXS), rk("p1", W("p37", "almost"), FXS)],
   labels=[lb(offp(SITE, 4.5, 3.2), "WINDOWS: ALMOST 10 KM", W("p37", "almost"), TEAL)])
a, b = b, W("p37", "so")
CT("c6-soil", a, b, CS, SITE, [(SITE, 26.0), (SITE, 20.0)], step=2.4, **FIX("MINUTE 30", "03:50"), rings=[rk("fire", a - 1, FXS), rk("p5", a - 1, FXS), rk("p1", a - 1, FXS)],
   labels=[lb(offp(SITE, -5.0, 3.5), "A GROUND BURST LIFTS SOIL", W("p37", "soil"), ORANGE)])
a, b = b, W("p37", "of")
CT("c6-heavy", a, b, CS, SITE, [(SITE, 20.0), (SITE, 32.0)], step=2.4, **FIX("MINUTE 30", "03:50"), rings=[rk("fire", a - 1, FXS), rk("p5", a - 1, FXS), rk("p1", a - 1, FXS)],
   labels=[lb(offp(SITE, 5.0, 3.5), "HEAVY LOCAL FALLOUT", W("p37", "heavy"), RED)])
a, b = b, S("p38")
RG("c6-only", a, b, [([-80.0, 30.0], 3000), ([-79.0, 31.0], 2600)], step=2.4, highlight=HLI, legend=LEG, **FIX("DAY AFTER", "SIMULATED"),
   cities=[mk(SITE, "HEAVY FALLOUT", a, RED, "target", 9), mk(GZ, "LITTLE FALLOUT", a, AMBER, "target", 8), mk(NORF, "LITTLE FALLOUT", a, AMBER, "target", 8)], labels=[lb([-70.0, 25.5], "ONE OF THREE BURSTS", W("p37", "only"), YELLOW)])
a, b = S("p38"), W("p38", "after")
RG("c6-strike", a, b, [([-83.0, 24.0], 1000), ([-83.0, 23.5], 600)], step=2.4, highlight=HLI, legend=LEG, **FIX("00:32", "SIM TIME, WASHINGTON"),
   cities=[mk(SITE, "MISSILE SITE AREA", a, AMBER, "target", 9), mk(CARR, "CARRIER GROUP (SIM)", a, BLUE, "base", 8)], labels=[lb([-79.4, 22.0], "00:32: NO NUCLEAR WEAPON", a + 0.3, BLUE)])
a, b = b, S("p39")
RG("c6-every", a, b, [([-80.0, 30.5], 3200), ([-79.0, 31.5], 2800)], step=2.4, highlight=HLI, legend=LEG, **FIX("03:20", "AFTER MINUTE ZERO"),
   cities=[mk(SITE, "NUCLEAR: MIN 30", a, RED, "target", 8), mk(GZ, "NUCLEAR: MIN 9", a + 0.3, RED, "target", 8), mk(NORF, "NUCLEAR: MIN 7", a + 0.6, RED, "target", 8)], labels=[lb([-71.0, 26.5], "EVERY IMPACT IS NUCLEAR", W("p38", "every") if False else a + 0.5, YELLOW)])
a, b = S("p39"), W("p39", "that")
RG("c6-wind", a, b, [([-84.0, 24.0], 900), ([-86.0, 24.5], 1300)], step=2.4, highlight=HLW, legend=LEG, **FIX("DAY AFTER", "SIMULATED"),
   plume={"at": SITE, "bearing": 247, "lengthKm": 450, "widthKm": 70, "t0": a + 2.0, "t1": a + 8.5, "color": ORANGE, "label": "PLUME"},
   cities=[mk(SITE, "MISSILE SITE AREA", a, AMBER, "target", 9)], labels=[lb([-80.0, 26.8], "TRADE WIND FROM THE ENE", W("p39", "trade"), YELLOW)])
a, b = b, W("p39", "away")
RG("c6-gulf", a, b, [([-87.0, 24.0], 1500), ([-88.0, 23.5], 1100)], step=2.4, highlight=HLW, legend=LEG, **FIX("DAY AFTER", "SIMULATED"),
   plume={"at": SITE, "bearing": 247, "lengthKm": 450, "widthKm": 70, "t0": a - 3.0, "t1": a + 6.0, "color": ORANGE, "label": "PLUME"},
   cities=[mk(SITE, "MISSILE SITE AREA", a, AMBER, "target", 9)], labels=[lb([-89.5, 26.5], "GULF OF MEXICO", W("p39", "gulf"), WHITE)])
a, b = b, W("p39", "assumed")
RG("c6-florida", a, b, [([-84.0, 25.5], 1400), ([-82.0, 26.5], 1200)], step=2.4, highlight=HLW, legend=LEG, **FIX("DAY AFTER", "SIMULATED"),
   plume={"at": SITE, "bearing": 247, "lengthKm": 450, "widthKm": 70, "t0": a - 3.0, "t1": a + 6.0, "color": ORANGE},
   cities=[mk(SITE, "MISSILE SITE AREA", a, AMBER, "target", 8), mk(MIA, "MIAMI", a, WHITE, "dot", 7), mk(KEYW, "KEY WEST", a, WHITE, "dot", 7)], labels=[lb([-81.0, 28.0], "AWAY FROM FLORIDA", W("p39", "florida"), TEAL)])
a, b = b, S("p40")
RG("c6-assume", a, b, [([-83.0, 24.0], 1500), ([-83.0, 24.0], 1900)], step=2.4, highlight=HLW, legend=LEG, **FIX("DAY AFTER", "SIMULATED"),
   plume={"at": SITE, "bearing": 247, "lengthKm": 450, "widthKm": 70, "t0": a - 3.0, "t1": a - 2.0, "color": ORANGE},
   cities=[mk(SITE, "MISSILE SITE AREA", a, AMBER, "target", 8)], labels=[lb([-79.0, 27.5], "ASSUMED WIND, NOT A FORECAST", a + 0.3, YELLOW)])
a, b = S("p40"), W("p40", "whatever")
CT("c6-capital", a, b, CITY, GZ, [(GZ, 24.0), (GZ, 14.0)], step=2.4, **FIX("DAY AFTER", "SIMULATED"), rings=[rk("p5", a - 1), rk("p1", a - 1)],
   labels=[lb(offp(GZ, -4.0, 3.0), "CAPITAL: INSIDE 5 PSI", W("p40", "capital"), RED)])
a, b = b, W("p40", "norfolk's")
CT("c6-gov", a, b, CITY, GZ, [(GZ, 14.0), (GZ, 26.0)], step=2.4, **FIX("DAY AFTER", "SIMULATED"), rings=[rk("p5", a - 1), rk("p1", a - 1)],
   labels=[lb(offp(GZ, -5.0, 3.5), "GOVERNMENT MUST RELOCATE", a + 0.3, YELLOW)])
a, b = b, W("p40", "the", 6)
CT("c6-norfolk", a, b, "norfolk", NORF, [(NORF, 22.0), (NORF, 14.0)], step=2.4, **FIX("DAY AFTER", "SIMULATED"), rings=[rk("p5", a - 1, FXN), rk("p1", a - 1, FXN)],
   labels=[lb(offp(NORF, -3.5, 2.5), "NORFOLK NAVAL STATION: SAME", a + 0.3, YELLOW)])
a, b = b, S("p41")
RG("c6-300", a, b, [([-79.0, 30.0], 3000), ([-79.0, 30.0], 3400)], step=2.4, highlight=HLI, legend=LEG, **FIX("DAY AFTER", "SIMULATED"),
   cities=[mk(GZ, "300 KT", a, RED, "target", 8), mk(SITE, "300 KT", a, RED, "target", 8)], labels=[lb([-71.0, 26.0], "BOTH 300 KT: OUR CHOICE", W("p40", "both"), YELLOW)])
a, b = S("p41"), W("p41", "hotline")
RG("c6-phone", a, b, [([-20.0, 50.0], 11800), ([-20.0, 50.0], 11000)], step=2.6, tag="REAL HISTORY", source=SRC_A24, **FIX("JUN 1963", "REAL EVENT"),
   lines=[ln(GZ, MOSC, a + 0.6, a + 3.0, WHITE, "THE LINK", True, 3)], ships=[fly(a, b, GZ, MOSC, a + 0.6, a + 4.6, "MESSAGE", 22, WHITE, "pla")],
   cities=[mk(GZ, "WASHINGTON", a, BLUE, "dot", 8), mk(MOSC, "MOSCOW", a, AMBER, "dot", 8), mk([-0.13, 51.5], "LONDON", a, WHITE, "dot", 7), mk([2.35, 48.86], "PARIS", a, WHITE, "dot", 7), mk([13.4, 52.5], "BERLIN", a, WHITE, "dot", 7), mk(NYC, "NEW YORK", a, WHITE, "dot", 7)],
   labels=[lb([-25.0, 62.0], "THE ANSWER IS A TELEPHONE", W("p41", "telephone"), YELLOW)])
a, b = b, W("p41", "in", 2)
RG("c6-hot", a, b, [([-20.0, 50.0], 11000), ([-20.0, 50.0], 11600)], step=2.6, tag="REAL HISTORY", source=SRC_A24, **FIX("JUN 1963", "REAL EVENT"),
   lines=[ln(GZ, MOSC, a - 1, a - 0.9, WHITE, "SIGNED JUNE 1963", True, 3)], ships=[fly(a, b, MOSC, GZ, a, b, "HOURS TO MINUTES", 22, WHITE, "pla")], cities=[mk(GZ, "WASHINGTON", a, BLUE, "dot", 8), mk(MOSC, "MOSCOW", a, AMBER, "dot", 8), mk([6.14, 46.2], "GENEVA: SIGNED", a + 0.3, YELLOW, "target", 8), mk([-0.13, 51.5], "LONDON", a, WHITE, "dot", 7), mk(NYC, "NEW YORK", a, WHITE, "dot", 7)], labels=[lb([-25.0, 60.0], "HOURS TO MINUTES", W("p41", "hours"), YELLOW)])
a, b = b, W("p41", "even")
CT("c6-line", a, b, CITY, GZ, [(GZ, 16.0), (GZ, 26.0)], step=2.4, **FIX("DAY AFTER", "SIMULATED"), rings=[rk("p5", a - 1), rk("p1", a - 1)],
   labels=[lb(offp(GZ, -4.5, 3.5), "THE LINE EXISTS", W("p41", "line"), YELLOW)])
a, b = b, S("p42")
RG("c6-nine", a, b, [([-79.0, 30.0], 2800), ([-79.0, 30.0], 3200)], step=2.4, highlight=HLI, legend=LEG, **FIX("T+08:42", "FIRST BURST: MIN 7"),
   cities=[mk(GZ, "WASHINGTON", a, RED, "target", 8), mk(SITE, "MISSILE SITE AREA", a, AMBER, "base", 8)], labels=[lb([-71.0, 27.0], "MINUTES ARE LONGER THAN 9", a + 0.3, YELLOW)])
a, b = S("p42"), W("p42", "this")
RG("c6-sipri", a, b, [([-20.0, 46.0], 11800), ([-20.0, 46.0], 11000)], step=2.6, tag="REAL DATA", source=SRC_A8, **FIX("2026", "REAL DATA"),
   rings=[rg(GZ, 900, W("p42", "twenty-one"), BLUE, None, False), rg(MOSC, 900, W("p42", "twenty-one") + 0.3, AMBER, None, False)],
   cities=[mk(GZ, "WASHINGTON", a, BLUE, "target", 8), mk(MOSC, "MOSCOW", a, AMBER, "target", 8), mk([-0.13, 51.5], "LONDON", a, WHITE, "dot", 7), mk([2.35, 48.86], "PARIS", a, WHITE, "dot", 7), mk(NYC, "NEW YORK", a, WHITE, "dot", 7)],
   labels=[lb([-100.0, 54.0], "ABOUT 2,100 TO 2,200 WARHEADS", W("p42", "twenty-one"), RED), lb([-100.0, 47.0], "ON HIGH ALERT (SIPRI)", W("p42", "high"), YELLOW), lb([-30.0, 28.0], "NEARLY ALL: US OR RUSSIAN", W("p42", "according"), WHITE)])
a, b = b, W("p42", "it", 2)
RG("c6-three", a, b, [([-79.0, 30.0], 3000), ([-79.0, 30.0], 2400)], step=2.4, highlight=HLI, legend=LEG, **FIX("DAY AFTER", "SIMULATED"),
   cities=[mk(SITE, "BURST 3", a + 0.3, RED, "target", 8), mk(GZ, "BURST 2", a + 0.6, RED, "target", 8), mk(NORF, "BURST 1", a + 0.9, RED, "target", 8)], labels=[lb([-71.0, 26.0], "THIS SIMULATION USES 3", a + 0.3, YELLOW)])
a, b = b, S("p43")
RG("c6-stops", a, b, [([-79.0, 30.0], 2400), ([-79.0, 33.0], 1700)], step=2.4, highlight=HLI, legend=LEG, **FIX("DAY AFTER", "SIMULATED"),
   cities=[mk(GZ, "WASHINGTON", a, RED, "target", 8), mk(NORF, "NORFOLK", a, RED, "target", 8), mk(SITE, "MISSILE SITE AREA", a, RED, "target", 8)], labels=[lb([-71.0, 28.0], "FIRST HOUR, NEXT MORNING", W("p42", "first"), YELLOW), lb([-71.0, 25.0], "NOT A FULL EXCHANGE", W("p42", "full"), WHITE)])
a, b = S("p43"), W("p43", "nature")
KAL = [20.5, 54.7]
EUC = [([8.0, 51.0], 4600), ([10.0, 51.0], 3800)]
EUCI = [mk(KAL, "KALININGRAD: FIRST SHOT", a, RED, "target", 8), mk([2.35, 48.86], "PARIS", a, WHITE, "dot", 7), mk([-0.13, 51.5], "LONDON", a, WHITE, "dot", 7), mk([13.4, 52.5], "BERLIN", a, WHITE, "dot", 7), mk([21.0, 52.2], "WARSAW", a, WHITE, "dot", 7)]
RG("c6-princeton", a, b, EUC, step=2.6, tag="REAL DATA", source="Arms Control Today, 2020", **FIX("2020", "PRINCETON MODEL"),
   rings=[rg(KAL, 300, W("p43", "hundreds"), RED, "NATO BASES TARGETED", True), rg(KAL, 700, W("p43", "weapons"), RED, None, True)], cities=EUCI,
   labels=[lb([-4.0, 58.0], "PRINCETON 2020: NOT A FORECAST", W("p43", "princeton"), YELLOW), lb([-4.0, 45.5], "HUNDREDS OF WEAPONS", W("p43", "hundreds"), RED), lb([-4.0, 42.5], "90M+ DEAD OR INJURED, HOURS", W("p43", "war"), WHITE)])
a, b = b, W("p43", "neither")
RG("c6-soot", a, b, [([-30.0, 46.0], 9600), ([-30.0, 46.0], 10400)], step=2.6, tag="REAL DATA", source="Nature Food, 2022", **FIX("2022", "NATURE FOOD"),
   plume={"at": KAL, "bearing": 270, "lengthKm": 5000, "widthKm": 1500, "t0": a + 0.3, "t1": a + 3.4, "color": MUTED, "label": "SOOT (STUDY MODEL)"},
   cities=[mk(GZ, "WASHINGTON", a, BLUE, "dot", 8), mk(MOSC, "MOSCOW", a, AMBER, "dot", 7), mk([2.35, 48.86], "PARIS", a, WHITE, "dot", 7)],
   labels=[lb([-100.0, 58.0], "NATURE FOOD 2022: SOOT", W("p43", "soot"), YELLOW), lb([-100.0, 51.0], "ONE MODELLING STUDY", a + 1.5, WHITE)])
a, b = b, S("p44")
RG("c6-neither", a, b, [([-79.0, 30.0], 2800), ([-79.0, 30.0], 2200)], step=2.4, highlight=HLI, legend=LEG, **FIX("DAY AFTER", "SIMULATED"),
   cities=[mk(GZ, "WASHINGTON", a, RED, "target", 8), mk(SITE, "MISSILE SITE AREA", a, RED, "target", 8)], labels=[lb([-71.0, 27.0], "NEITHER IS THIS SCENARIO", a + 0.3, YELLOW)])
a, b = S("p44"), W("p44", "nothing")
CT("c6-open", a, b, CITY, GZ, [(GZ, 18.0), (GZ, 30.0)], step=2.4, **FIX("DAY AFTER", "SIMULATED"), rings=[rk("p5", a - 1), rk("p1", a - 1)],
   labels=[lb(offp(GZ, -5.0, 3.5), "THE PHONE LINE IS OPEN", a + 0.3, YELLOW), lb(offp(GZ, 5.0, -3.5), "BUILT IN 1963", W("p44", "nineteen"), WHITE)])
a, b = b, S("p45")
RG("c6-end", a, b, [([-79.0, 33.0], 2600), ([-78.0, 36.0], 1500)], step=2.4, highlight=HLI, legend=LEG, **FIX("DAY AFTER", "SIMULATED"),
   cities=[mk(GZ, "WASHINGTON", a, RED, "target", 8), mk(NORF, "NORFOLK", a, RED, "target", 8)], labels=[lb([-72.0, 31.0], "HAS ANYONE PICKED IT UP?", a + 0.3, YELLOW)])

# ------------------------------------------------------------------ end slate
add(id="end", type="endslate", start=round(S("p45"), 3), end=END, tag="", title="Next scenario", line="The Castle Bravo test, and what the same yield does on a modern map.")


LIM = 9.0
LISTS = ("labels", "cities", "rings", "zones", "lines", "ships", "markers")


def _sig(it):
    return json.dumps({k: v for k, v in it.items() if k not in ("t", "t0", "t1", "sunkAt", "angle")}, sort_keys=True)


def can_merge(x, y):
    if x["type"] not in ("region", "city") or y["type"] != x["type"] or x["tag"] != y["tag"] or abs(x["end"] - y["start"]) > 0.01:
        return False
    if x["type"] == "city" and x.get("city") != y.get("city"):
        return False
    if y.get("flashT") is not None or "burst" in y or "burst" in x and False:
        return False
    if str(x.get("clock", "")).startswith("T+") and str(y.get("clock", "")).startswith("T+") and x.get("clockLabel") == y.get("clockLabel") and x.get("clockRate") and y.get("clockRate"):
        pass
    else:
      for f in ("clock", "clockLabel", "clockRate"):
        if x.get(f) != y.get(f) and not (f == "clock" and x.get("clockLabel") == y.get("clockLabel") and (x.get("clockRate") == y.get("clockRate") == 1 or not x.get("clockRate") and not y.get("clockRate"))):
          return False
    if x.get("source") != y.get("source") and len((x.get("source") or "") + (y.get("source") or "")) > 70:
        return False
    return True


def merge2(x, y):
    d = round(y["start"] - x["start"], 3)
    ka = [k for k in x["camera"] if k["t"] < d - 0.01]
    kb = [dict(k, t=round(k["t"] + d, 2)) for k in y["camera"]]
    x["camera"] = ka + kb
    for key in LISTS:
        have = {_sig(i) for i in x.get(key, [])}
        for it in y.get(key, []):
            if _sig(it) in have:
                continue
            it = json.loads(json.dumps(it))
            if key == "lines":
                for f in ("t0", "t1"):
                    it[f] = round(it.get(f, 0) + d, 2)
            elif key == "ships":
                it["t"] = round(it.get("t", 0) + d, 2)
                it["t0"] = round(it.get("t0", 0) + d, 2)
                it["t1"] = round(it.get("t1", 0) + d, 2)
                if "sunkAt" in it:
                    it["sunkAt"] = round(it["sunkAt"] + d, 2)
            else:
                it["t"] = round(it.get("t", 0) + d + (0.05 if "t" not in it else 0), 2) if key != "zones" or True else it.get("t")
            x.setdefault(key, []).append(it)
    for key in ("highlight", "legend", "countryLabels"):
        have = {json.dumps(i, sort_keys=True) for i in x.get(key, [])}
        for it in y.get(key, []):
            if json.dumps(it, sort_keys=True) not in have:
                x.setdefault(key, []).append(it)
    if "plume" in y and "plume" not in x:
        x["plume"] = dict(y["plume"], t0=round(y["plume"]["t0"] + d, 2), t1=round(y["plume"]["t1"] + d, 2))
    if y.get("caption") and not x.get("caption"):
        x["caption"] = y["caption"]
    if y.get("source") and y.get("source") != x.get("source"):
        x["source"] = (x["source"] + "; " + y["source"]) if x.get("source") else y["source"]
    if str(x.get("clock", "")).startswith("T+") and x.get("clockRate") and y.get("clockRate") and x.get("clockRate") != y.get("clockRate"):
        def _sec(c):
            m, sec = c[2:].split(":")
            return int(m) * 60 + int(sec)
        dy = y["end"] - y["start"]
        endst = _sec(y["clock"]) + y["clockRate"] * dy
        x["clockRate"] = round((endst - _sec(x["clock"])) / (d + dy), 2)
    x["end"] = y["end"]
    x["id"] = x["id"] + "+" + y["id"].split("-", 1)[-1]
    return x


def merge_pass():
    out = []
    for sh in shots:
        if out and sh["start"] > 89.0 and out[-1]["end"] - out[-1]["start"] + sh["end"] - sh["start"] <= LIM and can_merge(out[-1], sh) and out[-1]["start"] > 89.0:
            merge2(out[-1], sh)
        else:
            out.append(sh)
    shots[:] = out


merge_pass()
add_context()
clamp_labels()
drop_offframe()
b0 = max(0.0, round(min(FLT - 0.3, W("p02", "simulation") - 0.3), 2))
flash_ts = [s["start"] + s["flashT"] + 0.1 for s in shots if s.get("flashT") is not None] + [s["burst"]["t"] + s["start"] + 0.1 for s in shots if "burst" in s and s["burst"]["t"] >= 0]
booms = sorted(round(t, 2) for t in flash_ts)
episode = {"slug": EP.name, "fps": 60, "width": 1920, "height": 1080, "durationSeconds": END,
           "banner": {"start": b0, "end": round(b0 + 3.0, 2)},
           "musicPlan": [
               {"src": "bed_tense.mp3", "from": 0, "to": S("p05") + 1, "loop": [3, 92], "gain_db": -14},
               {"src": "bed.mp3", "from": S("p05") - 1, "to": S("p14") + 1, "loop": [2, 174], "gain_db": -17},
               {"src": "bed_tense.mp3", "from": S("p14") - 1, "to": END, "loop": [3, 92], "gain_db": -14},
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
print("dropped:", DROPPED)
