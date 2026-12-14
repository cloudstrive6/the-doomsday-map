"""Director pass for episode 032: the time-to-impact atlas. Payoff first (flash over Washington at 2 s under the banner).
Actors: United States and NATO blue, Russia and China amber, red for strikes and SIMULATION.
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
        if sh["type"] != "region":
            continue
        keys = sh.get("camera") or [{"center": sh["view"]["center"], "widthKm": sh["view"]["widthKm"]}]
        have = [list(c["at"]) for c in sh.get("cities", [])] + [list(l["at"]) for l in sh.get("labels", [])]
        n = len(sh.get("cities", [])) + len(sh.get("labels", []))
        if n >= minimum:
            continue
        w0 = min(k["widthKm"] for k in keys)
        added = []
        for name, p in CTX:
            if len(added) >= minimum - n:
                break
            ok = True
            for k in keys:
                x, y = kmxy(k["center"], p)
                w = k["widthKm"]
                if abs(x) > 0.30 * w or abs(y) > 0.30 * 0.56 * w:
                    ok = False
                    break
            if not ok:
                continue
            for q in have + [a_[1] for a_ in added]:
                dx, dy = kmxy(p, q)
                if abs(dx) < 0.17 * w0 and abs(dy) < 0.11 * w0:
                    ok = False
                    break
            if ok:
                added.append((name, p))
        for name, p in added:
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


def tline(sid, a, b, title, sub, segs, hl_=None, cur=None, total=6.5, tag="SIMULATION", **kw):
    d = dict(id=sid, type="timeline", start=round(a, 3), end=round(b, 3), tag=tag, title=title, sub=sub, total=total, unit="min", segments=segs, **kw)
    if hl_:
        d["highlight"] = hl_
    if cur is not None:
        d["cursorTo"] = cur
    add(**d)



# ---- camera fitting: azimuthal equidistant, the same projection the engine uses
EKM = 6371.0088


def _proj(c, w, p):
    D = math.pi / 180
    sc = 1920.0 / (w / EKM)
    l, f, l0, f0 = p[0] * D, p[1] * D, c[0] * D, c[1] * D
    cc = max(-1.0, min(1.0, math.sin(f0) * math.sin(f) + math.cos(f0) * math.cos(f) * math.cos(l - l0)))
    cg = math.acos(cc)
    k = 1.0 if cg < 1e-9 else cg / math.sin(cg)
    x = k * math.cos(f) * math.sin(l - l0)
    y = k * (math.cos(f0) * math.sin(f) - math.sin(f0) * math.cos(f) * math.cos(l - l0))
    return 960 + sc * x, 540 - sc * y


def FIT(*pts, padx=330, pady=190, drift=1.16, shift=(0, 0)):
    """(centre, widthKm) that keeps every point inside the frame with room for labels (padx, pady px) and the camera drift"""
    pts = [list(q) for q in pts]
    c = [sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts)]
    w = 3000.0
    for _ in range(14):
        xy = [_proj(c, w, q) for q in pts]
        bx = (min(q[0] for q in xy) + max(q[0] for q in xy)) / 2 - 960
        by = (min(q[1] for q in xy) + max(q[1] for q in xy)) / 2 - 540
        kmpp = w / 1920.0
        c = [c[0] + bx * kmpp / (111.2 * max(0.2, math.cos(math.radians(c[1])))) * 0.9, max(-80, min(80, c[1] - by * kmpp / 111.2 * 0.9))]
        ex = max(abs(q[0] - 960) for q in xy)
        ey = max(abs(q[1] - 540) for q in xy)
        w = max(w * max(ex / max(80, 960 - padx), ey / max(80, 540 - pady)), 150.0)
    w = round(w * drift, 0)
    cc = offp(c, shift[0] * w, shift[1] * w * 0.56)
    return ([round(cc[0], 3), round(cc[1], 3)], w)

# ------------------------------------------------------------------ constants
ST = {s["id"]: s for s in sc["strikes"]}
HERO = ST["hero-df41-washington"]
GZ = [HERO["target_lon"], HERO["target_lat"]]
FX = HERO["effects"]
CITY = "washington"
JIL, BEL, BAR, WYO, UZH = [105.7, 39.8], [30.3, 53.9], [35.0, 72.0], [-104.867, 41.145], [89.83, 55.31]
OTT, LON, PAR, BER, WAR = [-75.697, 45.421], [-0.128, 51.507], [2.352, 48.857], [13.405, 52.52], [21.012, 52.23]
ROM, BRU, VIL, MOS, CAN, BEI = [12.496, 41.903], [4.352, 50.85], [25.28, 54.687], [37.618, 55.751], [149.129, -35.281], [116.4, 39.9]
VAN, KWA, DNI, NORAD, AND = [-120.6, 34.74], [167.73, 8.72], [35.05, 48.46], [-104.85, 38.74], [16.0, 69.3]
CUBA, MIA, NYC, BALT, ANNA, NORF, RICH = [-83.05, 22.7], [-80.19, 25.76], [-74.0, 40.7], [-76.61, 39.29], [-76.49, 38.98], [-76.29, 36.85], [-77.43, 37.54]
HAV = [-82.37, 23.14]
KALIN, MUNICH, WARM = [20.5, 54.7], [11.58, 48.14], [-75.0, 39.0]
MUTED = "#8FA0B5"
ISO = {"US": "840", "RU": "643", "CN": "156", "BY": "112", "UK": "826", "CA": "124", "AU": "036", "MN": "496", "NO": "578", "PL": "616", "UA": "804", "CU": "192"}
HLUS = [hl("840", BLUE, 0.09)]
HLRU = [hl("643", AMBER, 0.09), hl("112", AMBER, 0.12)]
HLCN = [hl("156", AMBER, 0.09)]
FLT_FLASH = 2.2           # the payoff: flash on Washington at 2.2 s, under the banner
WASH_S = round(HERO["flight_min"] * 60)   # story seconds from launch to the burst (33 min 18 s)


def mmss(s):
    s = int(round(abs(s)))
    return f"{s // 60:02d}:{s % 60:02d}"


def FIX(clock, label):
    return {"clock": clock, "clockLabel": label, "clockRate": 0}


def CKW(a):
    """ticking clock on the hero shots: T+33:18 at the flash"""
    return {"clock": "T+" + mmss(WASH_S + (a - FLT_FLASH)), "clockLabel": "SINCE LAUNCH", "clockRate": 1}


def ramp(a, b, s0, s1, label="SINCE MINUTE ZERO"):
    """a flight clock that reads s0 story seconds at a and s1 at b"""
    return {"clock": "T+" + mmss(s0), "clockLabel": label, "clockRate": round((s1 - s0) / (b - a), 2)}


def pxkm(w):
    return 1920.0 / w


def pt(at, text, t, w, side="E", color=WHITE, kind="dot", size=7, mt=None, off=0.0):
    """a marker with its label placed beside it (side E, W, N, S): the label is a statement label, offset so it sits
    next to the marker and never on top of it; w = the tightest camera width (km) of the shot"""
    lw = len(text) * 15.9 + 28
    X, Y = {"E": (lw / 2 + 24, 0), "W": (-(lw / 2 + 24), 0), "N": (0, -48), "S": (0, 48)}[side]
    k = pxkm(w)
    at2 = offp(at, X / k, (26 - Y) / k + off)
    m = mk(at, None, mt if mt is not None else t, color, kind, size)
    return m, lb(at2, text, t, color)


def PTS(w, specs):
    c, l = [], []
    for sp in specs:
        m, lab = pt(sp[0], sp[1], sp[2], w, *sp[3:])
        c.append(m)
        l.append(lab)
    return c, l


def salvo(launch, land, rows, size=22, color=RED):
    """ships from each site to its target, all launched at `launch`; the longest flight lands at `land`"""
    k = (land - launch) / max(r[2] for r in rows)
    return [ship([r[0], r[1]], launch, launch + r[2] * k, "pla", color, None, size, t=launch + 0.02, wake=True) for r in rows], k


def sclk(a, k, label="SINCE MINUTE ZERO", start=0.0):
    rate = 60.0 / k
    return {"clock": "T+" + mmss(start * 60 + 0), "clockLabel": label, "clockRate": round(rate, 2)}


def GL(sid, a, b, keys, tag="SIMULATION", **kw):
    """globe shot: keys are (abs time, lat, lon, scale/1.75); arcs and markers carry absolute times"""
    ks = [(0 if i == 0 else round(t - a, 2), la, lo, s) for i, (t, la, lo, s) in enumerate(keys)]
    for ar in kw.get("arcs", []):
        ar["t0"] = round(ar["t0"] - a, 2)
        ar["t1"] = round(max(ar["t0"] + 0.2, ar["t1"] - a), 2)
    for m in kw.get("markers", []):
        if "t" in m:
            m["t"] = None if m["t"] <= a + 0.01 else round(m["t"] - a, 2)
            if m["t"] is None:
                del m["t"]
    add(id=sid, type="globe", start=round(a, 3), end=round(b, 3), tag=tag, sun=SUN,
        camera=[{"t": t, "lat": la, "lon": lo, "scale": round(s * 1.75)} for t, la, lo, s in ks], **kw)


def arc(p, q, t0, t1, color=RED, width=2.5, loft=0.3):
    return {"from": p, "to": q, "t0": t0, "t1": t1, "color": color, "width": width, "loft": loft}


def rk(key, t, F=None):
    F = F or FX
    d = {"fire": {"km": F["fireball_km"], "label": "FIREBALL", "color": WHITE}, "p20": {"km": F["psi20_km"], "label": "20 PSI", "color": ORANGE},
         "p5": {"km": F["psi5_km"], "label": "5 PSI", "color": RED}, "b": {"km": F["thermal3_km"], "label": "BURNS", "color": AMBER},
         "p1": {"km": F["psi1_km"], "label": "1 PSI", "color": TEAL}}[key]
    d = dict(d)
    d["t"] = t
    d["angle"] = {"fire": 300, "p20": 20, "p5": 80, "b": 150, "p1": 200}[key]
    return d


def CN(sid, a, b, pts_, **kw):
    ks = keys_of(a, b, ZP(a, b, pts_, kw.pop("step", 4.4)))
    kw = fixt(a, b, kw)
    rs = [dict(r) for r in kw.pop("rings", [])]
    for r in rs:
        if r["t"] <= a + 0.01:
            r["t"] = -1.0   # already drawn on the first frame
        else:
            r["t"] = tl(a, r["t"])
        r.setdefault("angle", 225)
    flash = kw.pop("flash", None)
    d = dict(id=sid, type="city", start=round(a, 3), end=round(b, 3), tag=kw.pop("tag", "SIMULATION"), city=CITY, view={"center": ks[0]["center"], "widthKm": ks[0]["widthKm"]}, gz=GZ, camera=ks, rings=rs, **kw)
    if flash is not None:
        d["flashT"] = tl(a, flash)
    add(**d)


def RG(sid, a, b, pts_, step=4.4, **kw):
    R(sid, a, b, ZP(a, b, pts_, step), **kw)


def tline(sid, a, b, title, sub, segs, hl_=None, cur=None, total=10, tag="REAL HISTORY", **kw):
    d = dict(id=sid, type="timeline", start=round(a, 3), end=round(b, 3), tag=tag, title=title, sub=sub, total=total, unit="min", segments=segs, **kw)
    if hl_:
        d["highlight"] = hl_
    if cur is not None:
        d["cursorTo"] = cur
    add(**d)


def chapter(sid, a, dur, kicker, title, tag):
    add(id=sid, type="chapter", start=round(a, 3), end=round(a + dur, 3), tag=tag, kicker=kicker, title=title)
    return round(a + dur, 3)


def stamp(sid, a, b, text, line, color=WHITE, tag="REAL DATA", **kw):
    add(id=sid, type="stamp", start=round(a, 3), end=round(b, 3), tag=tag, text=text, line=line, color=color, **kw)


SRC_A6 = "Air & Space Forces Magazine, 2026-05-20"
SRC_A7 = "US Air Force; National Security Archive"
SRC_B1 = "National Security Archive"
SRC_B2 = "CFR; Arms Control Association"
SRC_B3 = "National Security Archive; UCS"
SRC_B6 = "Arms Control Association; Wikipedia"
SRC_MS = "CSIS Missile Threat; US Navy; AFGSC"
SRC_A2 = "SIPRI Yearbook 2026, 2026-06-08"
SRC_A23 = "Arms Control Association, 2024"
SRC_A1 = "Arms Control Association, 2026"

CTX = [("NEW YORK", NYC), ("BOSTON", [-71.06, 42.36]), ("CHICAGO", [-87.63, 41.88]), ("ATLANTA", [-84.39, 33.75]), ("MIAMI", MIA), ("DENVER", [-104.99, 39.74]), ("DALLAS", [-96.8, 32.78]),
       ("LOS ANGELES", [-118.24, 34.05]), ("SEATTLE", [-122.33, 47.61]), ("TORONTO", [-79.38, 43.65]), ("OTTAWA", OTT), ("LONDON", LON), ("PARIS", PAR), ("BERLIN", BER), ("MADRID", [-3.7, 40.42]),
       ("ROME", ROM), ("VIENNA", [16.37, 48.21]), ("WARSAW", WAR), ("KYIV", [30.52, 50.45]), ("MINSK", [27.57, 53.9]), ("STOCKHOLM", [18.07, 59.33]), ("OSLO", [10.75, 59.91]), ("HELSINKI", [24.94, 60.17]),
       ("ISTANBUL", [28.98, 41.01]), ("MOSCOW", MOS), ("ULAANBAATAR", [106.9, 47.9]), ("BEIJING", BEI), ("TOKYO", [139.7, 35.7]), ("HONOLULU", [-157.86, 21.31]), ("ST PETERSBURG", [30.3, 59.9]),
       ("COLORADO SPRINGS", [-104.82, 38.83]), ("ALBUQUERQUE", [-106.65, 35.08]), ("KANSAS CITY", [-94.58, 39.1]), ("RICHMOND", RICH), ("PHILADELPHIA", [-75.17, 39.95]), ("BALTIMORE", BALT)]

# ================================================================== Cold open [SIMULATION]
P1, P2, P3, P4, P5, P6 = S("p01"), S("p02"), S("p03"), S("p04"), S("p05"), S("p06")
a, b = 0.0, FLT_FLASH
c_, l_ = PTS(380, [(GZ, "WASHINGTON", 0.0, "E", RED, "target", 8), (BALT, "BALTIMORE", 0.0, "E", WHITE, "dot", 6), (ANNA, "ANNAPOLIS", 0.3, "E", WHITE, "dot", 6)])
RG("open-run", a, b, [(offp(GZ, 0, 50), 400), (offp(GZ, 0, 10), 300)], step=1.1, highlight=HLUS, **FIX("02:33", "WASHINGTON, LOCAL"),
   ships=[fly(a, b, offp(GZ, -35, 215), GZ, 0.05, b - 0.05, None, 28, RED, "pla")], cities=c_, labels=l_)
a, b = b, 6.1
CN("open-flash", a, b, [(offp(GZ, 0, -1.0), 30), (offp(GZ, 0, -1.0), 22)], step=2.0, flash=a + 0.1, **CKW(a),
   rings=[rk("fire", a + 0.3), rk("p20", a + 0.9), rk("p5", a + 1.6)],
   labels=[lb(offp(GZ, -7, 4.5), "GOVERNMENT DISTRICT", a + 0.4, WHITE), lb(offp(GZ, 6.5, -4.5), "ONE WARHEAD", a + 1.4, RED)])
a, b = b, 9.9
c_, l_ = PTS(900, [(GZ, "WASHINGTON", 6.1, "E", RED, "target", 8), (NORF, "NORFOLK", 7.6, "E", WHITE, "dot", 6), (NYC, "NEW YORK", 8.4, "E", WHITE, "dot", 7)])
RG("open-coast", a, b, [FIT(GZ, NORF, padx=260, pady=240), FIT(GZ, NYC, NORF, drift=1.1, pady=240)], step=1.9, highlight=HLUS, countryLabels=[cl("840", "UNITED STATES", BLUE)], cities=c_, labels=l_, **CKW(a))
a, b = b, P2
GL("open-globe", a, b, [(a, 42, -70, 330), (a + 1.8, 52, 20, 310), (b, 46, 85, 300)], arcs=[arc(JIL, GZ, a + 0.2, b - 0.1, RED, 3, 0.35)],
   markers=[mk(JIL, "INNER MONGOLIA", a + 0.4, AMBER, "base", 8), mk(GZ, "WASHINGTON", a, RED, "target", 8)], **CKW(a))
a, b = P2, P3
CN("open-bursts", a, b, [(offp(GZ, 0, -0.4), 6), (offp(GZ, 0, -0.8), 16)], step=2.2, **CKW(a),
   rings=[rk("fire", W("p02", "bursts")), rk("p20", W("p02", "government")), rk("p5", W("p02", "district"))],
   labels=[lb(offp(GZ, -2.2, 1.7), "02:33 IN THE MORNING", W("p02", "two") + 0.1, WHITE), lb(offp(GZ, 3.0, -1.6), "ONE WARHEAD", W("p02", "warhead"), RED), lb(offp(GZ, -6.5, 4.5), "GOVERNMENT DISTRICT", W("p02", "government"), WHITE)])
a, b = P3, P4
RG("open-notreal", a, b, [([-92.0, 40.0], 5200), ([-86.0, 40.5], 6400)], step=2.8, highlight=HLUS, countryLabels=[cl("840", "UNITED STATES", BLUE)], **CKW(a),
   cities=[mk(GZ, "WASHINGTON", a, RED, "target", 8)],
   labels=[lb([-103.0, 33.0], "SIMULATION", W("p03", "simulation"), RED), lb([-103.0, 30.0], "BUILT FROM PUBLISHED NUMBERS", W("p03", "built"), WHITE), lb([-101.0, 46.5], "IT HAS NOT HAPPENED", W("p03", "not"), YELLOW)])
a, b = P4, P5
RG("open-launch", a, b, [([104.0, 42.0], 2600), ([106.0, 40.5], 1500)], step=3.0, highlight=HLCN, countryLabels=[cl("156", "CHINA", AMBER), cl("496", "MONGOLIA", MUTED)], **FIX("T+00:00", "LAUNCH DETECTED"),
   ships=[ship([JIL, offp(JIL, 60, 520)], W("p04", "launch"), b, "pla", RED, None, 26, t=W("p04", "launch"))],
   cities=[mk(JIL, "JILANTAI SILO FIELD (SIM)", a, AMBER, "base", 8)],
   labels=[lb([104.0, 45.0], "INNER MONGOLIA", W("p04", "inner"), AMBER), lb([100.0, 36.5], "33 MINUTES EARLIER", W("p04", "thirty-three"), YELLOW)])
a, b = P5, P5 + 5.7
GL("open-polar", a, b, [(a, 55, 110, 330), (a + 2.8, 74, 40, 300), (b, 70, -40, 290)], arcs=[arc(JIL, GZ, a + 0.2, b - 0.2, RED, 3, 0.35)],
   markers=[mk(JIL, "JILANTAI", a, AMBER, "base", 8), mk(GZ, "WASHINGTON", a + 2.5, RED, "target", 8)], **ramp(a, b, 0, 1440))
a, b = b, b + 4.3
RG("open-approach", a, b, [FIT([-112.0, 71.0], GZ, drift=1.3), FIT(lerp([-112.0, 71.0], GZ, 0.5), GZ, drift=1.1)], step=2.2, highlight=HLUS, countryLabels=[cl("840", "UNITED STATES", BLUE)], **ramp(a, b, 1440, 1850),
   ships=[ship([[-112.0, 71.0], GZ], a, b, "pla", RED, "WARHEAD", 26, t=a)],
   cities=[mk(GZ, "WASHINGTON", a, RED, "target", 8)], labels=[lb([-100.0, 36.0], "THE CITY IS ASLEEP", W("p05", "asleep"), WHITE)])
a, b = b, P6
CN("open-minutes", a, b, [(offp(GZ, 0, -1.0), 34), (offp(GZ, 0, -0.6), 16)], step=2.4, **ramp(a, b, 1850, 1998), rings=[rk("p5", a - 1), rk("p1", a - 1)],
   labels=[lb(offp(GZ, -8, 6), "HOW MANY OF THE 33 MINUTES?", W("p05", "how"), YELLOW), lb(offp(GZ, 8, -5.5), "ALMOST NO TIME TO DECIDE", W("p05", "almost"), WHITE)])

# ================================================================== Chapter 01 [REAL DATA]
a = chapter("c1-card", P6, 3.7, "CHAPTER 01", "The midnight test", "REAL DATA")
b = W("p06", "leaves") - 0.3
c_, l_ = PTS(560, [(VAN, "VANDENBERG SPACE FORCE BASE", a + 0.2, "E", AMBER, "base", 8), ([-119.7, 34.42], "SANTA BARBARA", a + 0.4, "E", WHITE, "dot", 6)])
RG("c1-vand", a, b, [(offp(VAN, 40, 20), 600), (offp(VAN, 10, 10), 380)], step=2.2, tag="REAL DATA", source=SRC_A6, highlight=HLUS, **FIX("00:01", "PACIFIC TIME"),
   cities=c_, labels=l_ + [lb(offp(VAN, -75, 55), "20 MAY 2026", W("p06", "twentieth"), YELLOW), lb(offp(VAN, -85, -50), "UNARMED MINUTEMAN III", W("p06", "unarmed"), WHITE)])
a, b = b, S("p07")
PAC = [-155.0, 22.0]
KWU = [-192.27, 8.72]   # Kwajalein, unwrapped so a straight path crosses the Pacific, not Eurasia
RG("c1-leaves", a, b, [FIT(VAN, lerp(VAN, KWU, 0.35), padx=380, pady=260, drift=1.3), FIT(VAN, lerp(VAN, KWU, 0.6), padx=380, pady=260, drift=1.1)], step=2.2, tag="REAL DATA", source=SRC_A6, highlight=HLUS, **ramp(a, b, 0, 300, "SINCE LAUNCH"),
   ships=[ship([VAN, lerp(VAN, KWU, 0.3)], a, b, "pla", RED, "MINUTEMAN III TEST", 26, t=a)], cities=[mk(VAN, "VANDENBERG", a, AMBER, "base", 8)])
a, b = b, W("p07", "about")
RG("c1-4200", a, b, [FIT(VAN, KWA, padx=300, drift=1.3), FIT(VAN, KWA, padx=300, drift=1.12)], step=2.4, tag="REAL DATA", source=SRC_A6, highlight=HLUS, **FIX("00:01", "PACIFIC TIME"),
   lines=[ln(VAN, KWA, a + 0.4, a + 3.0, WHITE, "ABOUT 4,200 MILES", True, 3)],
   cities=[mk(VAN, "VANDENBERG", a, AMBER, "base", 8), mk(KWA, "KWAJALEIN ATOLL", W("p07", "kwajalein"), AMBER, "base", 8)])
a, b = b, S("p08")
mid = (a + b) / 2 - 0.6
fl = b - 0.4
fr = lambda t: (t - a) / (fl - a)
RG("c1-half", a, mid, [FIT(VAN, KWA, padx=300, drift=1.3), FIT(VAN, KWA, padx=300, drift=1.12)], step=2.4, tag="REAL DATA", source=SRC_A7, highlight=HLUS, **ramp(a, mid, 0, 1800 * fr(mid), "TYPICAL TEST FLIGHT"),
   ships=[ship([VAN, lerp(VAN, KWU, fr(mid))], a, mid, "pla", RED, None, 26, t=a)], cities=[mk(VAN, "VANDENBERG", a, AMBER, "base", 8), mk(KWA, "KWAJALEIN ATOLL", a, AMBER, "base", 8)])
a2 = mid
RG("c1-half2", a2, b, [FIT(VAN, KWA, padx=300, drift=1.05), FIT(VAN, KWA, padx=300, drift=1.25)], step=2.4, tag="REAL DATA", source=SRC_A7, highlight=HLUS, **ramp(a2, b, 1800 * fr(mid), 1800, "TYPICAL TEST FLIGHT"),
   ships=[ship([lerp(VAN, KWU, fr(mid)), KWU], a2, b - 0.4, "pla", RED, None, 26, t=a2)], cities=[mk(VAN, "VANDENBERG", a2, AMBER, "base", 8), mk(KWA, "KWAJALEIN ATOLL", a2, AMBER, "base", 8)],
   labels=[lb([-150.0, 33.0], "ABOUT HALF AN HOUR", W("p07", "half"), YELLOW)])
a, b = S("p08"), W("p08", "back")
GL("c1-rule", a, b, [(a, 20, -170, 340), (b, 22, -150, 360)], tag="REAL DATA", source=SRC_A7, arcs=[arc(VAN, KWA, a + 0.3, a + 3.5, RED, 3, 0.25)],
   markers=[mk(VAN, "VANDENBERG", a, AMBER, "base", 8), mk(KWA, "KWAJALEIN", a + 0.5, AMBER, "base", 8)], caption="About half an hour is the rule of thumb between continents.")
a, b = b, S("p09")
GL("c1-cold", a, b, [(a, 42, -70, 330), (a + 3.0, 62, -10, 300), (b, 52, 40, 320)], arcs=[arc(JIL, GZ, a + 0.2, a + 3.2, RED, 3, 0.35)],
   markers=[mk(JIL, "JILANTAI", a, AMBER, "base", 8), mk(GZ, "WASHINGTON", a + 0.2, RED, "target", 8)], **FIX("T+33:18", "THE COLD OPEN"), caption="Thirty-three minutes: the rule of thumb, with a capital at the end.")
a, b = S("p09"), S("p10")
c_, l_ = PTS(2800, [(BEL, "ORESHNIK SITE (SIM)", a, "N", AMBER, "base", 8), (BER, "BERLIN", W("p09", "starts"), "S", WHITE, "dot", 7), (WAR, "WARSAW", W("p09", "starts") + 0.3, "S", WHITE, "dot", 7)])
RG("c1-closer", a, b, [([22.0, 53.0], 3200), ([20.0, 52.0], 2400)], step=2.8, highlight=HLRU + [hl("276", BLUE, 0.05), hl("616", BLUE, 0.05)], **FIX("T+00:00", "THE MISSILE STARTS CLOSER"),
   ships=[fly(a, b, BEL, BER, a + 0.5, a + 3.6, None, 24, RED, "pla")], cities=c_, labels=l_ + [lb([22.0, 56.2], "WHAT DOES THE CLOCK LOOK LIKE?", W("p09", "clock"), YELLOW)])

# ================================================================== Chapter 02 [REAL HISTORY]
S10, S11, S12, S13, S14, S15 = S("p10"), S("p11"), S("p12"), S("p13"), S("p14"), S("p15")
a = chapter("c2-card", S10, 3.7, "CHAPTER 02", "How warning shrank", "REAL HISTORY")
b = W("p10", "counted")
RG("c2-bomber", a, b, [FIT(MOS, GZ, drift=1.3), FIT(MOS, GZ, drift=1.12)], step=2.4, tag="REAL HISTORY", source=SRC_B1, highlight=HLUS + [hl("643", AMBER, 0.08)], **FIX("BOMBER AGE", "REAL HISTORY"),
   ships=[ship([MOS, GZ], a, b + 2.0, "pla", AMBER, "BOMBERS", 24, t=a)], cities=[mk(MOS, "MOSCOW", a, AMBER, "dot", 7), mk(GZ, "WASHINGTON", a, BLUE, "dot", 7)],
   labels=[lb([-30.0, 66.0], "BOMBER AGE: HOURS", a, YELLOW), lb([-50.0, 44.0], "BY 1961: A LETTER", W("p10", "letter"), WHITE)])
a, b = b, S11
RG("c2-1961", a, b, [FIT([-40.0, 70.0], GZ, drift=1.3), FIT(lerp([-40.0, 70.0], GZ, 0.6), GZ, drift=1.1)], step=2.4, tag="REAL HISTORY", source=SRC_B1, highlight=HLUS, **FIX("1961", "BMEWS ERA"),
   ships=[ship([[-40.0, 70.0], GZ], a, b, "pla", RED, "MISSILE", 24, t=a)], cities=[mk(GZ, "WASHINGTON", a, BLUE, "target", 8)],
   labels=[lb([-85.0, 52.0], "ABOUT 15 MINUTES", W("p10", "fifteen"), YELLOW), lb([-85.0, 48.5], "TACTICAL WARNING", W("p10", "tactical"), WHITE)])
KEYW, CUB_N = [-81.78, 24.56], [-82.4, 23.1]
a, b = S11, W("p11", "they")
c_, l_ = PTS(1400, [(KEYW, "KEY WEST", a, "N", BLUE, "dot", 7), (CUBA, "MISSILE SITES, CUBA", W("p11", "soviet"), "S", AMBER, "base", 8)])
RG("c2-cuba", a, b, [([-82.0, 24.5], 1200), ([-82.0, 24.0], 1700)], step=2.4, tag="REAL HISTORY", source=SRC_B2, highlight=HLUS + [hl("192", AMBER, 0.14)], **FIX("16 OCT 1962", "REAL EVENT"),
   lines=[ln(KEYW, HAV, W("p11", "ninety") - 0.3, W("p11", "ninety") + 1.8, WHITE, "ABOUT 90 MILES", True, 3)], cities=c_, labels=l_)
a, b = b, S12
RG("c2-ten", a, b, [FIT(CUBA, GZ, drift=1.3), FIT(CUBA, GZ, drift=1.1)], step=2.4, tag="REAL HISTORY", source=SRC_B2, highlight=HLUS + [hl("192", AMBER, 0.14)], **FIX("1962", "WARNING CUT"),
   ships=[ship([CUBA, GZ], a, a + 4.0, "pla", RED, "MISSILE FROM CUBA", 24, t=a)], cities=[mk(CUBA, "CUBA", a, AMBER, "base", 8), mk(GZ, "WASHINGTON", a, BLUE, "target", 8)],
   labels=[lb([-90.0, 27.5], "UNDER 10 MINUTES OF WARNING", W("p11", "under"), YELLOW)])
a, b = S12, W("p12", "national")
RG("c2-norad", a, b, [(offp(NORAD, 60, 120), 1800), (offp(NORAD, 30, 100), 1300)], step=2.4, tag="REAL HISTORY", source=SRC_B3, highlight=HLUS, **FIX("NOV 1979", "REAL EVENT"),
   cities=[mk(NORAD, "NORAD, COLORADO", a, BLUE, "base", 8), mk([-104.99, 39.74], "DENVER", a + 0.3, WHITE, "dot", 6), mk([-111.89, 40.76], "SALT LAKE CITY", a + 0.3, WHITE, "dot", 6), mk([-104.82, 41.14], "CHEYENNE", a + 0.3, WHITE, "dot", 6)],
   labels=[lb(offp(NORAD, 130, -60), "A COMPUTER SHOWS AN ATTACK", W("p12", "computer"), RED), lb(offp(NORAD, 130, -95), "IT IS NOT REAL", W("p12", "not"), YELLOW)])
a, b = b, W("p12", "third")
c_, l_ = PTS(3300, [(NORAD, "NORAD", a, "W", BLUE, "base", 8), (GZ, "WASHINGTON", a, "E", BLUE, "dot", 7)])
RG("c2-adviser", a, b, [FIT(NORAD, GZ, drift=1.3), FIT(NORAD, GZ, drift=1.12)], step=2.4, tag="REAL HISTORY", source=SRC_B3, highlight=HLUS, **FIX("3 A.M.", "NOV 1979"),
   lines=[ln(NORAD, GZ, a + 0.3, a + 2.6, WHITE, None, True, 3)], cities=c_,
   labels=l_ + [lb([-95.0, 34.0], "THE ADVISER: 3 TO 7 MINUTES", W("p12", "estimated"), YELLOW)])
a, b = b, S13
RG("c2-third", a, b, [FIT(NORAD, GZ, drift=1.5), FIT(NORAD, GZ, drift=1.25)], step=2.4, tag="REAL HISTORY", source=SRC_B3, highlight=HLUS, **FIX("3 A.M.", "NOV 1979"),
   lines=[ln(NORAD, GZ, a - 1, a - 0.9, WHITE, None, True, 3)], cities=c_ if False else [mk(NORAD, "NORAD", a, BLUE, "base", 8), mk(GZ, "WASHINGTON", a, BLUE, "dot", 7)],
   labels=[lb([-98.0, 33.0], "A THIRD CALL", W("p12", "third"), WHITE), lb([-98.0, 29.5], "NO OTHER SYSTEM SEES A LAUNCH", W("p12", "no"), YELLOW), lb([-82.0, 42.5], "IT ENDS", W("p12", "ends"), TEAL)])
a, b = S13, W("p13", "the")
RG("c2-rocket", a, b, [([22.0, 71.0], 1700), ([26.0, 72.0], 1300)], step=2.3, tag="REAL HISTORY", source=SRC_B6, highlight=[hl("578", BLUE, 0.07), hl("643", AMBER, 0.08)], **FIX("JAN 1995", "REAL EVENT"),
   ships=[ship([AND, [28.0, 75.0]], a + 0.6, b + 1.5, "pla", WHITE, "NORWEGIAN SCIENCE ROCKET", 22, t=a + 0.6)], cities=[mk(AND, "ANDOYA, NORWAY", a, BLUE, "base", 8)],
   labels=[lb([36.0, 69.8], "LOOKS LIKE A TRIDENT", W("p13", "trident"), RED)])
a, b = b, W("p13", "about")
RG("c2-briefcase", a, b, [FIT(MOS, [30.3, 59.9], padx=420, drift=1.5), FIT(MOS, [30.3, 59.9], padx=420, drift=1.25)], step=2.2, tag="REAL HISTORY", source=SRC_B6, highlight=[hl("643", AMBER, 0.10)], **FIX("JAN 1995", "REAL EVENT"),
   cities=[mk(MOS, "MOSCOW", a, AMBER, "base", 8), mk([30.3, 59.9], "ST PETERSBURG", a, WHITE, "dot", 6)],
   labels=[lb(offp(MOS, -190, 70), "THE NUCLEAR BRIEFCASE", W("p13", "briefcase"), RED), lb(offp(MOS, 150, -90), "BROUGHT TO THE PRESIDENT", W("p13", "brought"), WHITE)])
a, b = b, S14
tline("c2-eight", a, b, "1995 ROCKET SCARE: MINUTES USED", "about eight of the roughly ten available", [{"from": 0, "to": 8, "label": "ABOUT 8 USED", "color": AMBER}, {"from": 8, "to": 10, "label": "ABOUT 2 LEFT", "color": MUTED}],
      {"from": 0, "to": 8, "label": "BRIEFCASE TO STAND-DOWN"}, 8, total=10, source=SRC_B6)
a, b = S14, S15
RG("c2-next", a, b, [([22.0, 53.0], 3600), ([18.0, 52.0], 2500), ([20.0, 52.5], 3000)], step=3.0, highlight=HLRU + [hl("616", BLUE, 0.06), hl("276", BLUE, 0.06)], **FIX("T+00:00", "MINUTE ZERO"),
   ships=[ship([BEL, WAR], W("p14", "so"), b, "pla", RED, None, 24, t=W("p14", "so"))],
   cities=[mk(BEL, "ORESHNIK SITE (SIM)", a, AMBER, "base", 8), mk(WAR, "WARSAW", W("p14", "capital"), WHITE, "target", 8)],
   labels=[lb([14.0, 57.0], "DISTANCE SETS THE CLOCK", W("p14", "distance"), YELLOW)])

# ================================================================== Chapter 03 [SIMULATION]
S16, S17, S18, S19, S20 = S("p16"), S("p17"), S("p18"), S("p19"), S("p20")
a = chapter("c3-card", S15, 3.7, "CHAPTER 03", "The trigger", "SIMULATION")
b = S16
RG("c3-jilantai", a, b, [FIT(JIL, offp(JIL, -420, 300), offp(JIL, -420, -330), offp(JIL, 330, 22), padx=250, drift=1.1), FIT(JIL, offp(JIL, -420, 300), offp(JIL, -420, -330), offp(JIL, 330, 22), padx=250, drift=1.0)], step=2.4, highlight=HLCN, countryLabels=[cl("156", "CHINA", AMBER)], **FIX("T+00:00", "MINUTE ZERO"),
   cities=[mk(JIL, None, a, AMBER, "base", 8)],
   labels=[lb(offp(JIL, 330, 22), "JILANTAI SILO FIELD", W("p15", "jilantai"), AMBER), lb(offp(JIL, -420, 300), "INNER MONGOLIA", W("p15", "inner"), AMBER), lb(offp(JIL, -420, -330), "ONE MISSILE: DF-41", W("p15", "df-41"), RED)])
a, b = S16, W("p16", "cause") - 0.2
RG("c3-choice", a, b, [(JIL, 3200), (JIL, 2600)], step=2.6, highlight=HLCN + [hl("496", MUTED, 0.05)], countryLabels=[cl("156", "CHINA", AMBER), cl("496", "MONGOLIA", MUTED)], **FIX("T+00:00", "MINUTE ZERO"),
   cities=[mk(JIL, "LAUNCH POINT: OUR CHOICE", a, AMBER, "base", 8), mk([106.9, 47.9], "ULAANBAATAR", a + 0.4, WHITE, "dot", 6), mk([103.8, 36.06], "LANZHOU", a + 1.2, WHITE, "dot", 6), mk([108.9, 34.3], "XI'AN", a + 2.0, WHITE, "dot", 6)],
   labels=[lb(offp(JIL, -260, 120), "ONE WARHEAD: 300 KT", W("p16", "single"), RED), lb(offp(JIL, -260, -140), "TOP OF THE PUBLISHED RANGE", W("p16", "top"), WHITE)])
a, b = b, S17
RG("c3-cause", a, b, [([100.0, 45.0], 5200), ([90.0, 48.0], 7200)], step=2.6, highlight=HLCN + [hl("643", AMBER, 0.05)], countryLabels=[cl("156", "CHINA", AMBER), cl("643", "RUSSIA", AMBER)], **FIX("T+00:00", "MINUTE ZERO"),
   cities=[mk(JIL, "JILANTAI", a, AMBER, "base", 8)],
   labels=[lb([90.0, 32.0], "CAUSE: NOT MODELLED", W("p16", "cause"), YELLOW), lb([120.0, 28.0], "NO GOVERNMENT IS BLAMED", W("p16", "blames"), WHITE)])
a, b = S17, W("p17", "how")
GL("c3-zero", a, b, [(a, 52, 110, 330), (b, 45, 60, 300)], markers=[mk(JIL, "JILANTAI", a, AMBER, "base", 8)], **FIX("T+00:00", "MINUTE ZERO"),
   arcs=[arc(JIL, LON, a + 2.5, a + 5.5, RED, 2.5, 0.35)], caption="Minute zero: one launch, the same kind each time.")
a, b = b, S18
GL("c3-capitals", a, b, [(a, 52, 40, 300), (a + 2.5, 50, -30, 290), (b, 45, -75, 300)], markers=[mk(JIL, "JILANTAI", a, AMBER, "base", 8), mk(LON, "LONDON", W("p17", "capitals"), WHITE, "dot", 7), mk(OTT, "OTTAWA", W("p17", "capitals") + 0.4, WHITE, "dot", 7), mk(GZ, "WASHINGTON", W("p17", "capitals") + 0.8, WHITE, "dot", 7)],
   arcs=[arc(JIL, LON, a, a + 1.5, RED, 2.5, 0.35), arc(JIL, OTT, a + 1.0, a + 2.8, RED, 2.5, 0.35), arc(JIL, GZ, a + 2.0, a + 4.2, RED, 2.5, 0.35)], **FIX("T+00:00", "MINUTE ZERO"))
a, b = S18, W("p18", "it") + 0.4
RG("c3-fit", a, b, [FIT(JIL, LON, drift=1.3), FIT(JIL, LON, drift=1.12)], step=2.6, highlight=HLCN + HLRU + [hl("826", BLUE, 0.1)], **FIX("ESTIMATE", "NOT A TRAJECTORY"),
   lines=[ln(JIL, LON, a + 0.4, a + 3.6, RED, None, True, 3)], cities=[mk(JIL, "JILANTAI", a, AMBER, "base", 8), mk(LON, "LONDON", a, BLUE, "dot", 7)],
   labels=[lb([50.0, 62.0], "NO TRAJECTORY IS FLOWN", W("p18", "trajectory"), YELLOW)])
a, b = b, W("p18", "it", 2) + 0.3 if False else W("p18", "never") - 0.3
RG("c3-class", a, b, [FIT(LON, JIL, UZH, BEL, drift=1.3), FIT(LON, JIL, UZH, BEL, drift=1.1)], step=2.6, highlight=HLCN + HLRU + [hl("826", BLUE, 0.1)], **FIX("ESTIMATE", "FITTED BY MISSILE CLASS"),
   lines=[ln(JIL, LON, a - 1, a - 0.9, RED, None, True, 3), ln(UZH, LON, a + 0.3, a + 1.8, RED, None, True, 3), ln(BEL, LON, a + 0.9, a + 2.0, RED, None, True, 3)],
   cities=[mk(JIL, "DF-41", a, AMBER, "base", 8), mk(UZH, "SARMAT", a + 0.3, AMBER, "base", 8), mk(BEL, "ORESHNIK", a + 0.9, AMBER, "base", 8), mk(LON, "LONDON", a, BLUE, "dot", 7)],
   labels=[lb([65.0, 28.0], "ANCHORED TO PUBLISHED RANGES", W("p18", "anchored"), WHITE)])
a, b = b, S19
c_, l_ = PTS(7400, [(BEL, "ORESHNIK SITE (SIM)", a, "N", AMBER, "base", 8), (LON, "LONDON", a + 0.2, "W", WHITE, "dot", 7), (ROM, "ROME", a + 0.4, "S", WHITE, "dot", 7)])
RG("c3-range", a, b, [([16.0, 52.0], 8800), ([18.0, 52.0], 8200)], step=2.6, highlight=HLRU + [hl("826", BLUE, 0.08), hl("380", BLUE, 0.08)], **FIX("ESTIMATE", "RANGE CAP"),
   rings=[rg(BEL, 3500, a + 0.3, RED, "THE RANGE WE CHOSE", True)], cities=c_, labels=l_ + [lb(offp(BEL, -1500, 1500), "NUMBERS ARE ESTIMATES", W("p18", "estimates"), YELLOW)])
a, b = S19, S20
GL("c3-five", a, b, [(a, 58, 60, 330), (a + 3.4, 60, 10, 300), (a + 6.0, 48, -80, 330), (b, 40, -100, 340)],
   markers=[mk(BEL, "ORESHNIK", a + 1.2, AMBER, "base", 8), mk(UZH, "SARMAT", a + 1.9, AMBER, "base", 8), mk(JIL, "DF-41", a + 2.5, AMBER, "base", 8), mk(BAR, "TRIDENT", a + 3.2, BLUE, "sub", 8), mk(WYO, "MINUTEMAN III", a + 5.4, BLUE, "base", 8)], **FIX("T+00:00", "MINUTE ZERO"), caption="Five missiles. What can each one reach?")

# ================================================================== Chapter 04 [REAL DATA]
S21, S22, S23, S24, S25, S26, S27 = S("p21"), S("p22"), S("p23"), S("p24"), S("p25"), S("p26"), S("p27")
a = chapter("c4-card", S20, 3.7, "CHAPTER 04", "The five missiles", "REAL DATA")
b = S21
GL("c4-mm", a, b, [(a, 38, -100, 330), (a + 3.0, 45, -20, 300), (b, 48, 30, 300)], tag="REAL DATA", source=SRC_MS,
   arcs=[arc(WYO, LON, a + 1.2, a + 4.8, BLUE, 3, 0.35)], markers=[mk(WYO, "MINUTEMAN III", a, BLUE, "base", 8), mk(LON, "LONDON", a + 1.2, WHITE, "dot", 7)], caption="Range: more than 9,700 km.")
a, b = b, W("p21", "a", 2) - 0.1 if False else W("p21", "submarine", 1) + 3.0
b = S22 - 6.0
GL("c4-trident", a, b, [(a, 70, 30, 320), (b, 60, -10, 300)], tag="REAL DATA", source=SRC_MS, markers=[mk(BAR, "TRIDENT II D5", a + 0.3, BLUE, "sub", 8), mk(MOS, "MOSCOW", a + 3.0, AMBER, "dot", 7)],
   arcs=[arc(BAR, MOS, a + 2.0, a + 4.5, BLUE, 3, 0.2)], caption="Submarine-launched. Navy-listed range: about 7,400 km.")
a, b = b, S22
RG("c4-sub-close", a, b, [FIT(BAR, MOS, drift=1.3), FIT(BAR, MOS, drift=1.12)], step=3.0, tag="REAL DATA", source=SRC_MS, highlight=[hl("643", AMBER, 0.09), hl("578", BLUE, 0.06)],
   lines=[ln(BAR, MOS, a + 0.5, a + 3.0, BLUE, None, True, 3)], cities=[mk(BAR, "SUBMARINE IN THE BARENTS SEA", a, BLUE, "sub", 8), mk(MOS, "MOSCOW", a + 0.3, AMBER, "dot", 7)],
   labels=[lb([48.0, 68.5], "CLOSER THAN ANY SILO", W("p21", "closer"), YELLOW)], **FIX("T+00:00", "NOT TO SCALE") if False else {})
a, b = S22, W("p22", "western") - 0.2
RG("c4-sarmat", a, b, [([86.0, 58.0], 3200), ([90.0, 56.0], 1800)], step=2.8, tag="REAL DATA", source="CSIS; Al Jazeera, 2026-05-13", highlight=[hl("643", AMBER, 0.09)],
   cities=[mk(UZH, "UZHUR, KRASNOYARSK REGION", a, AMBER, "base", 8)], labels=[lb(offp(UZH, -150, 120), "SARMAT: HEAVY MISSILE", W("p22", "sarmat"), RED)])
a, b = b, W("p22", "russia", 2) - 0.2 if False else S23 - 5.4
GL("c4-sarmat-range", a, b, [(a, 52, 100, 330), (a + 3.0, 5, 130, 290), (b, -15, 140, 290)], tag="REAL DATA", source="CSIS; Al Jazeera, 2026-05-13",
   arcs=[arc(UZH, LON, a + 0.3, a + 2.5, AMBER, 2.5, 0.35), arc(UZH, CAN, a + 1.0, a + 4.5, AMBER, 2.5, 0.35)],
   markers=[mk(UZH, "SARMAT", a, AMBER, "base", 8), mk(CAN, "CANBERRA", a + 4.0, WHITE, "dot", 7)], caption="Western estimate of range: about 18,000 km.")
a, b = b, S23
RG("c4-claim", a, b, [([60.0, 58.0], 8200), ([50.0, 60.0], 6200)], step=2.6, tag="REAL DATA", source="Fox News, 2023; Moscow Times, 2026", highlight=[hl("643", AMBER, 0.09)],
   cities=[mk(UZH, "UZHUR", a, AMBER, "base", 8), mk(MOS, "MOSCOW", a, AMBER, "dot", 7)],
   labels=[lb([75.0, 70.0], "RUSSIA SAYS: ON COMBAT DUTY", W("p22", "describes") if False else W("p22", "russia"), AMBER), lb([75.0, 65.0], "CLAIMED BEFORE", W("p22", "claimed"), WHITE), lb([75.0, 46.0], "NOT INDEPENDENTLY CONFIRMED", W("p22", "independently"), YELLOW)])
a, b = S23, S24
GL("c4-df41", a, b, [(a, 42, 100, 330), (a + 3.4, 50, 0, 300), (b, 42, -50, 300)], tag="REAL DATA", source="CSIS Missile Threat", arcs=[arc(JIL, LON, a + 1.0, a + 3.8, AMBER, 2.5, 0.35), arc(JIL, OTT, a + 2.0, a + 5.0, AMBER, 2.5, 0.35)],
   markers=[mk(JIL, "DF-41", a, AMBER, "base", 8)], caption="China's DF-41: range of 12,000 to 15,000 km.")
a, b = S24, W("p24", "announced") + 1.2
RG("c4-ore", a, b, [([30.0, 53.5], 1800), ([29.0, 53.0], 1100)], step=2.6, tag="REAL DATA", source="PBS NewsHour; Irish Times, 2025-12-30", highlight=HLRU,
   countryLabels=[cl("112", "BELARUS", AMBER)], cities=[mk(BEL, "ORESHNIK, EASTERN BELARUS", a, AMBER, "base", 8)], labels=[lb([24.5, 55.0], "INTERMEDIATE RANGE", W("p24", "intermediate-range"), WHITE)])
a, b = b, W("p24", "whether") - 0.2
RG("c4-ore-active", a, b, [([24.0, 52.5], 2800), ([20.0, 52.5], 3600)], step=2.6, tag="REAL DATA", source="PBS NewsHour; Irish Times, 2025-12-30", highlight=HLRU + [hl("616", BLUE, 0.06), hl("276", BLUE, 0.06)],
   cities=[mk(BEL, "ORESHNIK SITE", a, AMBER, "base", 8)], labels=[lb([30.0, 57.5], "ACTIVE SERVICE: 30 DEC 2025", W("p24", "thirtieth"), YELLOW)])
a, b = b, S25
RG("c4-ore-warhead", a, b, [([22.0, 52.0], 3400), ([14.0, 51.0], 2600)], step=2.6, tag="REAL DATA", source="PBS NewsHour; CSIS Missile Threat", highlight=HLRU + [hl("616", BLUE, 0.06), hl("276", BLUE, 0.06)],
   ships=[ship([BEL, BER], a + 0.2, b - 0.5, "pla", RED, None, 24, t=a + 0.2)], cities=[mk(BEL, "ORESHNIK", a, AMBER, "base", 8)],
   labels=[lb([20.0, 56.5], "NUCLEAR OR CONVENTIONAL?", W("p24", "whether"), YELLOW), lb([20.0, 48.0], "UNKNOWN BEFORE IMPACT", W("p24", "before"), WHITE)])
a, b = S25, S25 + 5.9
add(id="c4-sipri", type="number", start=round(a, 3), end=round(b, 3), tag="REAL DATA", value="2,100 TO 2,200", label="WARHEADS ON BALLISTIC MISSILES IN HIGH ALERT", sub="SIPRI Yearbook 2026", color=AMBER, source=SRC_A2)
a, b = b, S26
GL("c4-force", a, b, [(a, 50, 90, 330), (a + 3.0, 45, 20, 320), (a + 6.0, 40, -70, 330), (b, 38, -100, 340)], tag="REAL DATA", source=SRC_A2,
   markers=[mk(UZH, "RUSSIA", a, AMBER, "base", 8), mk(JIL, None, a + 0.4, AMBER, "base", 8), mk(WYO, "UNITED STATES", a + 6.0, BLUE, "base", 8)], caption="The scale of the force behind this clock.")
a, b = S26, W("p26", "names")
RG("c4-doctrine", a, b, [([48.0, 56.5], 3400), ([43.0, 55.8], 2500)], step=2.8, tag="REAL DATA", source=SRC_A23, highlight=[hl("643", AMBER, 0.10)], **FIX("NOV 2024", "RUSSIAN DOCTRINE"),
   cities=[mk(MOS, "MOSCOW", a, AMBER, "base", 8), mk([49.1, 55.8], "KAZAN", a, WHITE, "dot", 6), mk([44.0, 56.3], "NIZHNY NOVGOROD", a, WHITE, "dot", 6)], labels=[lb([50.0, 60.0], "TWO MORE REAL FACTS", W("p26", "real"), YELLOW), lb([60.0, 51.0], "DOCTRINE, NOVEMBER 2024", W("p26", "november"), WHITE)])
a, b = b, W("p26", "and")
RG("c4-trigger", a, b, [([50.0, 54.0], 4600), ([42.0, 54.0], 3000)], step=2.8, tag="REAL DATA", source=SRC_A23, highlight=[hl("643", AMBER, 0.10)], **FIX("NOV 2024", "RUSSIAN DOCTRINE"),
   ships=[ship([[75.0, 66.0], MOS], a, b - 0.5, "pla", RED, "MISSILE WARNING", 24, t=a + 0.2)], cities=[mk(MOS, "MOSCOW", a, AMBER, "base", 8)],
   labels=[lb([62.0, 49.0], "WARNING DATA IS THE TRIGGER", W("p26", "reliable"), YELLOW)])
a, b = b, W("p26", "expired")
stamp("c4-start", a, b, "FEB 2026", "NEW START EXPIRED", AMBER, "REAL DATA", source=SRC_A1)
a, b = b, S27
RG("c4-nocap", a, b, [FIT(GZ, MOS, drift=1.3), FIT(GZ, MOS, drift=1.1)], step=2.8, tag="REAL DATA", source=SRC_A1, highlight=HLUS + [hl("643", AMBER, 0.09)], legend=[{"text": "UNITED STATES", "color": BLUE}, {"text": "RUSSIA", "color": AMBER}],
   cities=[mk(GZ, "WASHINGTON", a, BLUE, "dot", 7), mk(MOS, "MOSCOW", a, AMBER, "dot", 7)], labels=[lb([-30.0, 66.0], "NO LEGALLY BINDING CAP", W("p26", "binding"), YELLOW)], **FIX("FEB 2026", "NEW START EXPIRED"))

# ================================================================== Chapter 05 [SIMULATION]
S28, S29, S30, S31, S32, S33, S34, S35, S36, S37, S38, S39, S40 = [S(f"p{n}") for n in range(28, 41)]
a = chapter("c5-card", S27, 3.7, "CHAPTER 05", "Minute by minute", "SIMULATION")
b = S28
GL("c5-all", a, b, [(a, 45, 60, 400), (a + 4.0, 52, 0, 330), (a + 6.2, 45, -70, 330), (b, 40, -100, 340)], **FIX("T+00:00", "EVERY ROW LAUNCHES HERE"),
   arcs=[arc(BEL, BER, W("p27", "launches"), W("p27", "launches") + 2.0, RED, 2.5, 0.2), arc(BAR, MOS, W("p27", "launches") + 0.2, W("p27", "launches") + 2.2, RED, 2.5, 0.2), arc(UZH, LON, W("p27", "launches") + 0.4, W("p27", "launches") + 3.8, RED, 2.5, 0.3),
         arc(JIL, GZ, W("p27", "minute"), W("p27", "minute") + 4.5, RED, 2.5, 0.35), arc(WYO, LON, W("p27", "zero"), W("p27", "zero") + 4.0, RED, 2.5, 0.3)],
   markers=[mk(BEL, "ORESHNIK", a, AMBER, "base", 7), mk(UZH, "SARMAT", a, AMBER, "base", 7), mk(JIL, "DF-41", a, AMBER, "base", 7), mk(WYO, "MINUTEMAN III", a, BLUE, "base", 7), mk(BAR, "TRIDENT", a, BLUE, "sub", 7)], caption="Every row launches at minute zero. Flight time only.")

# Oreshnik rows from Belarus
a, b = S28, W("p28", "vilnius") - 0.2
RG("m-belarus", a, b, [([30.0, 54.5], 3000), ([29.0, 54.0], 1500)], step=2.6, highlight=HLRU, countryLabels=[cl("112", "BELARUS", AMBER)], **FIX("T+00:00", "MINUTE ZERO"),
   cities=[mk(BEL, "ORESHNIK SITE (SIM)", W("p28", "oreshnik"), AMBER, "base", 8)], labels=[lb([24.0, 56.5], "EASTERN BELARUS", W("p28", "eastern"), YELLOW)])
a, b = b, W("p28", "brussels") - 0.4
W6 = 2300
sh_, k_ = salvo(a, a + 4.2, [(BEL, VIL, 6.0), (BEL, WAR, 6.0), (BEL, BER, 6.4)])
c_, l_ = PTS(W6, [(VIL, "VILNIUS: 6 MIN", W("p28", "vilnius"), "N", WHITE, "target", 7), (WAR, "WARSAW: 6 MIN", W("p28", "warsaw"), "W", WHITE, "target", 7), (BER, "BERLIN: 6 MIN", W("p28", "berlin"), "S", WHITE, "target", 7)])
RG("m-six", a, b, [([22.0, 53.3], 2300), ([21.0, 53.0], 2000)], step=2.8, highlight=HLRU + [hl("440", BLUE, 0.05), hl("616", BLUE, 0.05), hl("276", BLUE, 0.05)], ships=sh_, cities=c_ + [mk(BEL, None, a, AMBER, "base", 7)],
   labels=l_ + [lb([31.5, 56.3], "ENGINE FLOOR: 6 MIN", W("p28", "floor"), YELLOW)], **sclk(a, k_))
a, b = b, W("p29", "those") - 0.1 if False else S29
sh_, k_ = salvo(a, a + 4.3, [(BEL, BRU, 8.3), (BEL, ROM, 8.6), (BEL, PAR, 9.0), (BEL, LON, 9.2)])
c_, l_ = PTS(3000, [(BRU, "BRUSSELS: 8 MIN", a, "E", WHITE, "target", 7), (ROM, "ROME: 9 MIN", W("p28", "rome"), "E", WHITE, "target", 7), (PAR, "PARIS: 9 MIN", W("p28", "paris"), "W", WHITE, "target", 7), (LON, "LONDON: 9 MIN", W("p28", "london"), "N", WHITE, "target", 7)])
RG("m-nine", a, b, [FIT(BRU, ROM, PAR, LON, drift=1.6, shift=(0.0, 0.2)), FIT(BRU, ROM, PAR, LON, drift=1.4, shift=(0.0, 0.2))], step=2.8, highlight=HLRU + [hl("826", BLUE, 0.05), hl("250", BLUE, 0.05), hl("380", BLUE, 0.05), hl("056", BLUE, 0.05)], ships=sh_, cities=c_, labels=l_, **sclk(a, k_))
# p29: lower bounds, the Dnipro data point, state media claims
a, b = S29, W("p29", "oreshnik")
RG("m-lower", a, b, [([22.0, 52.0], 3600), ([18.0, 52.0], 3000)], step=2.8, highlight=HLRU + [hl("616", BLUE, 0.05), hl("276", BLUE, 0.05)], **FIX("T+00:00", "THE ENGINE'S ROWS"),
   cities=[mk(BEL, "ORESHNIK SITE (SIM)", a, AMBER, "base", 8), mk(WAR, "WARSAW", a, BLUE, "dot", 7), mk(BER, "BERLIN", a, BLUE, "dot", 7)], labels=[lb([22.0, 57.0], "THESE ARE LOWER BOUNDS", W("p29", "lower"), YELLOW)])
a, b = b, W("p29", "about")
RG("m-dnipro", a, b, [([36.0, 49.5], 1500), ([35.5, 49.0], 1000)], step=2.6, tag="REAL DATA", source="CSIS Missile Threat; Arms Control Association", highlight=[hl("804", TEAL, 0.09)], **FIX("NOV 2024", "REAL EVENT"),
   countryLabels=[cl("804", "UKRAINE", TEAL)], cities=[mk(DNI, "DNIPRO", W("p29", "dnipro"), TEAL, "target", 8)], labels=[lb(offp(DNI, 190, 150), "ONE REAL DATA POINT", W("p29", "real"), YELLOW)])
a, b = b, W("p29", "more")
RG("m-dnipro2", a, b, [([38.0, 49.0], 1300), ([40.0, 48.5], 1700)], step=2.6, tag="REAL DATA", source="CSIS Missile Threat; Arms Control Association", highlight=[hl("804", TEAL, 0.09)], **FIX("NOV 2024", "REAL EVENT"),
   cities=[mk(DNI, "DNIPRO", a, TEAL, "target", 8)], labels=[lb(offp(DNI, 170, 120), "ABOUT 800 KM", W("p29", "eight"), WHITE), lb(offp(DNI, 360, 40), "ABOUT 15 MIN, REPORTEDLY", W("p29", "reportedly"), YELLOW)])
a, b = b, W("p29", "russian")
RG("m-lofted", a, b, [([36.0, 49.0], 1800), ([34.0, 52.0], 3400)], step=2.6, tag="REAL DATA", source="CSIS Missile Threat; Arms Control Association", highlight=[hl("804", TEAL, 0.09), hl("643", AMBER, 0.06)], **FIX("NOV 2024", "REAL EVENT"),
   cities=[mk(DNI, "DNIPRO", a, TEAL, "target", 8)], labels=[lb([29.0, 53.5], "OVER 2X THE ENGINE'S FIT", W("p29", "twice"), RED), lb([29.0, 51.7], "A LOFTED PATH?", W("p29", "lofted"), YELLOW)])
a, b = b, S30
RG("m-claims", a, b, [([14.0, 52.0], 3200), ([12.0, 51.0], 2600)], step=2.6, tag="REAL DATA", source="Reported claims; not measurements", highlight=[hl("643", AMBER, 0.08), hl("616", BLUE, 0.07), hl("056", BLUE, 0.07)],
   cities=[mk(WAR, "POLAND", W("p29", "poland"), BLUE, "dot", 7), mk(BRU, "BRUSSELS", W("p29", "brussels"), BLUE, "dot", 7)],
   labels=[lb([14.0, 57.0], "STATE MEDIA: CLAIMS ONLY", W("p29", "state"), YELLOW)], **FIX("CLAIMS", "RUSSIAN STATE MEDIA"))
# p30: Trident from the Barents Sea
a, b = S30, W("p30", "the", 2) if False else W("p30", "real") - 0.2
sh_, k_ = salvo(a, a + 5.2, [(BAR, MOS, 8.7)])
c_, l_ = PTS(2400, [(MOS, "MOSCOW: 9 MIN", W("p30", "moscow"), "E", WHITE, "target", 8)])
RG("m-trident", a, b, [FIT(BAR, MOS, drift=1.35), FIT(BAR, MOS, drift=1.15)], step=2.8, highlight=[hl("643", AMBER, 0.09)], ships=sh_, cities=c_ + [mk(BAR, "SUBMARINE, BARENTS SEA (SIM)", a, BLUE, "sub", 8)], labels=l_, **sclk(a, k_))
a, b = b, S31
RG("m-1995", a, b, [FIT(AND, MOS, drift=1.3), FIT(AND, MOS, drift=1.12)], step=2.6, tag="REAL HISTORY", source=SRC_B6, highlight=[hl("643", AMBER, 0.09), hl("578", BLUE, 0.06)], **FIX("JAN 1995", "REAL EVENT"),
   cities=[mk(AND, "ANDOYA", a, BLUE, "base", 7), mk(MOS, "MOSCOW", a, AMBER, "dot", 7)], labels=[lb([48.0, 70.0], "1995 SCARE: ABOUT 10 MIN", W("p30", "ten"), YELLOW)])
# p31: Minuteman III from Wyoming
def inbound(a, L0, k, rows, E):
    """ships entering a region from the edge point E, landing at L0 + minutes * k (all launched at minute zero, L0)"""
    out = []
    for t_, m_ in rows:
        t1 = L0 + m_ * k
        if t1 > a + 0.3:
            out.append(ship([E, t_], a, t1, "pla", RED, None, 24, t=a))
    return out


def tclock(a, L0, k):
    return {"clock": "T+" + mmss(max(0.0, a - L0) * 60 / k), "clockLabel": "SINCE MINUTE ZERO", "clockRate": round(60 / k, 2)}


a, b = S31, W("p31", "berlin") - 0.4
L0 = W("p31", "minuteman")
k31 = (W("p31", "twenty-seven") + 0.9 - L0) / 26.6
rows31 = [(LON, 23.3), (BER, 24.9), (WAR, 25.8), (MOS, 26.6)]
GL("m-mm", a, b, [(a, 48, -60, 300), (L0 + 1.5, 55, -40, 285), (b, 58, -20, 300)], arcs=[arc(WYO, LON, L0, L0 + 23.3 * k31, RED, 2.5, 0.3), arc(WYO, MOS, L0, L0 + 26.6 * k31, RED, 2.5, 0.3)],
   markers=[mk(WYO, "WYOMING (SIM)", a, BLUE, "base", 8), mk(LON, "LONDON: 23 MIN", W("p31", "london"), WHITE, "target", 7)], **tclock(a, L0, k31))
a, b = b, W("p31", "beijing") - 0.1
c_, l_ = PTS(4200, [(LON, "LONDON: 23 MIN", a, "W", WHITE, "target", 7), (BER, "BERLIN: 25 MIN", W("p31", "berlin"), "N", WHITE, "target", 7),
                    (WAR, "WARSAW: 26 MIN", W("p31", "warsaw"), "S", WHITE, "target", 7), (MOS, "MOSCOW: 27 MIN", W("p31", "moscow"), "S", WHITE, "target", 7)])
RG("m-mm-eu", a, b, [FIT(LON, BER, WAR, MOS, drift=1.3, padx=380), FIT(LON, BER, WAR, MOS, drift=1.1, padx=380)], step=3.0, highlight=[hl("826", BLUE, 0.07), hl("276", BLUE, 0.07), hl("616", BLUE, 0.07), hl("643", AMBER, 0.07)],
   ships=inbound(a, L0, k31, rows31, [-40.0, 45.0]), cities=c_, labels=l_, **tclock(a, L0, k31))
a, b = b, S32
GL("m-beijing", a, b, [(a, 52, -150, 300), (a + 2.5, 50, 170, 300), (b, 50, 120, 310)], arcs=[arc(WYO, BEI, a + 0.2, a + 2.0, MUTED, 2, 0.2)],
   markers=[mk(WYO, "WYOMING (SIM)", a, BLUE, "base", 8), mk(BEI, "BEIJING: OUT OF RANGE", W("p31", "beijing"), WHITE, "target", 8)], caption="Out of range: the atlas shows no time at all.", **FIX("T+00:00", "NO TIME SHOWN"))
# p32: Sarmat from Uzhur
a, b = S32, W("p32", "ottawa") - 0.3
L0 = a
k32 = 0.40
rows32 = [(UZH, LON, 18.4), (UZH, PAR, 18.6)]
sh_ = [ship([UZH, t_], a, L0 + m_ * k32, "pla", RED, None, 22, t=a + 0.02) for _, t_, m_ in rows32]
c_, l_ = PTS(7400, [(LON, "LONDON: 18 MIN", W("p32", "london"), "W", WHITE, "target", 7), (PAR, "PARIS: 19 MIN", W("p32", "paris"), "S", WHITE, "target", 7)])
RG("m-sarmat-eu", a, b, [FIT(UZH, LON, PAR, drift=1.3), FIT(UZH, LON, PAR, drift=1.12)], step=3.0, highlight=[hl("643", AMBER, 0.09), hl("826", BLUE, 0.06), hl("250", BLUE, 0.06)], ships=sh_,
   cities=c_ + [mk(UZH, "UZHUR (SARMAT)", a, AMBER, "base", 8)], labels=l_, **tclock(a, L0, k32))
a, b = b, W("p32", "canberra") - 0.3
c_, l_ = PTS(5200, [(OTT, "OTTAWA: 27 MIN", W("p32", "ottawa"), "N", WHITE, "target", 7), (GZ, "WASHINGTON: 29 MIN", W("p32", "washington"), "S", WHITE, "target", 7)])
RG("m-sarmat-na", a, b, [FIT(OTT, GZ, drift=1.4, padx=420), FIT(OTT, GZ, drift=1.2, padx=420)], step=3.0, highlight=HLUS + [hl("124", BLUE, 0.05)],
   ships=inbound(a, L0, k32, [(OTT, 26.7), (GZ, 28.6)], [-18.0, 58.0]), cities=c_, labels=l_, **tclock(a, L0, k32))
# p33: the range choice
a, b = b, W("p33", "not") - 0.2
GL("m-range", a, b, [(a, 20, 120, 320), (a + 3.0, -10, 130, 300), (b, -18, 135, 300)], arcs=[arc(UZH, CAN, a, a + 3.5, RED, 2.5, 0.35)],
   markers=[mk(UZH, "UZHUR", a, AMBER, "base", 8), mk(CAN, "CANBERRA: 34 MIN", a + 0.1, WHITE, "target", 8)], caption="Western estimate of range: 18,000 km.", **tclock(a, L0, k32))
a, b = b, S34
GL("m-longest", a, b, [(a, 5, 150, 320), (a + 3.4, -25, 145, 380), (b, -35, 149, 430)], arcs=[arc(UZH, CAN, a - 4, a - 3.5, RED, 2.5, 0.35)],
   markers=[mk(CAN, "CANBERRA: 34 MIN", a, RED, "target", 9)], caption="Not the far larger figure Russia claims. The longest row on the atlas.", **FIX("T+34:00", "SINCE MINUTE ZERO"))
# p34: DF-41 rows
a, b = S34, W("p34", "ottawa") - 0.5
L0 = a
k34 = (W("p34", "thirty-three") + 0.9 - L0) / 33.3
GL("m-df41", a, b, [(a, 50, 90, 300), (a + 2.0, 62, 30, 285), (b, 60, -5, 300)], arcs=[arc(JIL, LON, L0, L0 + 23.7 * k34, RED, 2.5, 0.35)],
   markers=[mk(JIL, "JILANTAI", a, AMBER, "base", 8), mk(LON, "LONDON: 24 MIN", W("p34", "london"), WHITE, "target", 7)], **tclock(a, L0, k34))
a, b = b, W("p34", "that") - 0.3
c_, l_ = PTS(5200, [(OTT, "OTTAWA: 31 MIN", W("p34", "ottawa"), "N", WHITE, "target", 7), (GZ, "WASHINGTON: 33 MIN", W("p34", "washington"), "S", RED, "target", 8)])
RG("m-df41-na", a, b, [FIT(OTT, GZ, drift=1.4, padx=420), FIT(OTT, GZ, drift=1.2, padx=420)], step=3.0, highlight=HLUS + [hl("124", BLUE, 0.05)],
   ships=inbound(a, L0, k34, [(OTT, 31.4), (GZ, 33.3)], [-18.0, 62.0]), cities=c_, labels=l_, **tclock(a, L0, k34))
a, b = b, S35
RG("m-hero", a, b, [FIT(GZ, NYC, drift=1.5), FIT(GZ, NYC, drift=1.25)], step=1.5, highlight=HLUS, countryLabels=[], **FIX("T+33:18", "THE HERO ROW"),
   cities=[mk(GZ, "WASHINGTON: 33 MIN", a, RED, "target", 9), mk(NYC, "NEW YORK", a, WHITE, "dot", 6)], labels=[lb(offp(GZ, 150, 190), "OUR HERO ROW", W("p34", "hero"), YELLOW)])
# p35: the spread
a, b = S35, W("p35", "closer") - 0.4
add(id="m-bars", type="bars", start=round(a, 3), end=round(b, 3), tag="SIMULATION", title="FLIGHT TIME, MINUTES (ENGINE ESTIMATES)", sub="one launch row each, all from minute zero",
    bars=[{"label": "ORESHNIK, VILNIUS", "value": 6, "display": "ABOUT 6", "color": AMBER}, {"label": "TRIDENT, MOSCOW", "value": 9, "display": "ABOUT 9", "color": BLUE}, {"label": "SARMAT, LONDON", "value": 18, "display": "ABOUT 18", "color": AMBER},
          {"label": "MINUTEMAN, LONDON", "value": 23, "display": "ABOUT 23", "color": BLUE}, {"label": "DF-41, WASHINGTON", "value": 33, "display": "ABOUT 33", "color": RED}, {"label": "SARMAT, CANBERRA", "value": 34, "display": "ABOUT 34", "color": AMBER}])
a, b = b, S36
RG("m-order", a, b, [FIT(LON, JIL, UZH, BEL, drift=1.3), FIT(LON, JIL, UZH, BEL, drift=1.12)], step=2.8, highlight=[hl("826", BLUE, 0.1), hl("643", AMBER, 0.06), hl("156", AMBER, 0.06)], **FIX("T+00:00", "SAME TARGET, LONDON"),
   lines=[ln(BEL, LON, a + 0.3, a + 1.6, RED, None, False, 3), ln(UZH, LON, a + 1.2, a + 2.8, RED, None, False, 3), ln(JIL, LON, a + 2.4, a + 4.2, RED, None, False, 3)],
   cities=[mk(LON, "LONDON", a, BLUE, "target", 8), mk(BEL, "ORESHNIK: 9 MIN", W("p35", "closer"), AMBER, "base", 8), mk(UZH, "SARMAT: 18 MIN", W("p35", "closer") + 0.8, AMBER, "base", 8), mk(JIL, "DF-41: 24 MIN", W("p35", "closer") + 1.6, AMBER, "base", 8)],
   labels=[lb([20.0, 33.0], "DISTANCE DECIDES MOST OF IT", W("p35", "distance"), YELLOW)])
# p36: Washington, minute zero
a, b = S36, W("p36", "the", 1) - 0.1
RG("m-sensor", a, b, [FIT(NORAD, GZ, drift=1.5), FIT(NORAD, GZ, drift=1.25)], step=2.8, highlight=HLUS, **FIX("T+00:00", "MINUTE ZERO"),
   cities=[mk(GZ, "WASHINGTON", W("p36", "washington"), BLUE, "target", 8), mk(NORAD, "SENSOR", W("p36", "sensor"), RED, "base", 8)], lines=[ln(NORAD, GZ, W("p36", "reports"), W("p36", "reports") + 1.4, RED, None, True, 3)],
   labels=[lb([-100.0, 33.0], "A LAUNCH IS REPORTED", W("p36", "launch"), RED)])
a, b = b, W("p36", "one") - 0.2
RG("m-1979", a, b, [([-79.0, 38.8], 1300), ([-77.0, 39.0], 700)], step=2.6, highlight=HLUS, **FIX("T+00:00", "MINUTE ZERO"),
   cities=[mk(GZ, "WASHINGTON", a, BLUE, "target", 8)], labels=[lb(offp(GZ, -120, 60), "1979: 3 TO 7 MIN TO DECIDE", W("p36", "three"), YELLOW)])
a, b = b, S37
RG("m-two", a, b, [([-81.0, 40.0], 2200), ([-78.0, 39.4], 1000)], step=2.4, highlight=HLUS, **FIX("T+00:00", "MINUTE ZERO"),
   cities=[mk(GZ, "WASHINGTON", a, BLUE, "target", 8)], labels=[lb(offp(GZ, -130, -90), "US LAUNCH PROCESS: ABOUT 2 MIN", W("p36", "analysis"), WHITE)])
# p37: usable time
a, b = S37, W("p37", "we")
RG("m-usable", a, b, [FIT(NORAD, GZ, drift=1.4), FIT(NORAD, GZ, drift=1.2)], step=2.8, highlight=HLUS, **FIX("T+00:00", "MINUTE ZERO"),
   cities=[mk(GZ, "WASHINGTON", a, BLUE, "target", 8), mk(NORAD, "ASSESS", W("p37", "assessing"), WHITE, "dot", 7)], lines=[ln(NORAD, GZ, W("p37", "relaying"), W("p37", "relaying") + 1.0, WHITE, "RELAY", True, 3)],
   labels=[lb([-96.0, 45.0], "FAR LESS THAN 33 MINUTES", W("p37", "far"), YELLOW)])
a, b = b, W("p37", "and", 2) - 0.1
RG("m-guide", a, b, [FIT(GZ, MOS, padx=300, drift=1.3), FIT(GZ, MOS, padx=300, drift=1.12)], step=2.8, highlight=HLUS + [hl("643", AMBER, 0.07)], **FIX("T+00:00", "MINUTE ZERO"),
   cities=[mk(GZ, "WASHINGTON", a, BLUE, "dot", 7), mk(MOS, "MOSCOW", a, AMBER, "dot", 7)],
   labels=[lb([-60.0, 33.0], "NO EXACT NUMBER", W("p37", "exact"), YELLOW), lb([-60.0, 29.0], "1979: 3 TO 7 MIN", W("p37", "seven"), WHITE)])
a, b = b, S38
RG("m-guide2", a, b, [FIT(GZ, MOS, padx=300, drift=1.18), FIT(GZ, MOS, padx=300, drift=1.4)], step=2.8, highlight=HLUS + [hl("643", AMBER, 0.07)], **FIX("T+00:00", "MINUTE ZERO"),
   cities=[mk(GZ, "WASHINGTON", a, BLUE, "dot", 7), mk(MOS, "MOSCOW", a, AMBER, "dot", 7)],
   labels=[lb([28.0, 44.5], "1995: 8 OF ROUGHLY 10", W("p37", "eight"), WHITE), lb([-45.0, 64.0], "THE ONLY GUIDE", W("p37", "only"), YELLOW)])
# p38: the top of the atlas
a, b = S38, W("p38", "a") - 0.0 if False else W("p38", "lands") - 0.3
sh_, k_ = salvo(a, a + 6.4, [(BEL, VIL, 6.0)])
c_, l_ = PTS(1800, [(VIL, "VILNIUS: 6 MIN", W("p38", "six"), "S", WHITE, "target", 8)])
RG("m-top", a, b, [([28.0, 54.6], 1500), ([27.0, 54.4], 1000)], step=2.6, highlight=HLRU + [hl("440", BLUE, 0.07)], ships=sh_, cities=c_ + [mk(BEL, "ORESHNIK SITE (SIM)", a, AMBER, "base", 8)], labels=l_ + [lb([27.5, 56.6], "THE TOP OF THE ATLAS", W("p38", "top"), YELLOW)], **sclk(a, k_))
a, b = b, S39
RG("m-inside", a, b, [([25.5, 54.7], 700), ([25.3, 54.7], 460)], step=2.6, highlight=[hl("440", BLUE, 0.07)], **FIX("T+06:00", "SINCE MINUTE ZERO"),
   cities=[mk(VIL, "VILNIUS", a, WHITE, "target", 8), mk([24.1, 56.95], "RIGA", a, MUTED, "dot", 6), mk([27.57, 53.9], "MINSK", a, MUTED, "dot", 6), mk([23.9, 54.9], "KAUNAS", a, MUTED, "dot", 6)], labels=[lb(offp(VIL, 90, 60), "INSIDE THE 1979 WINDOW", W("p38", "inside"), YELLOW), lb(offp(VIL, 90, -60), "NO TIME LEFT OVER", W("p38", "no"), RED)])
# p39: nuclear or conventional
a, b = S39, W("p39", "because") - 0.1
RG("m-defender", a, b, [([24.0, 53.0], 3000), ([21.0, 52.4], 2200)], step=2.8, highlight=HLRU + [hl("616", BLUE, 0.07)], **FIX("T+00:00", "MINUTE ZERO"),
   ships=[ship([BEL, WAR], a + 1.0, b + 2.0, "pla", RED, "ORESHNIK CLIMBING", 26, t=a + 1.0)], cities=[mk(WAR, "WARSAW", a, BLUE, "dot", 7), mk(BEL, "ORESHNIK SITE (SIM)", a, AMBER, "base", 8)],
   labels=[lb([22.0, 56.5], "A SECOND PROBLEM", W("p39", "second"), YELLOW)])
a, b = b, S40
RG("m-unknown", a, b, [([19.0, 52.0], 2400), ([14.0, 51.5], 3000)], step=2.4, highlight=HLRU + [hl("616", BLUE, 0.07), hl("276", BLUE, 0.07)], **FIX("T+00:00", "MINUTE ZERO"),
   ships=[ship([lerp(BEL, BER, 0.4), BER], a, b, "pla", RED, None, 26, t=a)], cities=[mk(BER, "BERLIN", a, BLUE, "dot", 7)],
   labels=[lb([22.0, 55.5], "NUCLEAR OR CONVENTIONAL?", W("p39", "nuclear"), YELLOW), lb([18.0, 48.5], "CANNOT BE KNOWN BEFORE IMPACT", W("p39", "cannot"), WHITE)])

# ================================================================== Chapter 06 [SIMULATION]: one warhead, ring by ring
S41, S42, S43, S44, S45, S46, S47, S48, S49, S50, S51 = [S(f"p{n}") for n in range(41, 52)]
a = chapter("c6-card", S40, 3.7, "CHAPTER 06", "One warhead, ring by ring", "SIMULATION")
FB = a
a, b = FB, S41
CN("c6-flash", a, b, [(offp(GZ, 0, -1.0), 20), (offp(GZ, 0, -1.0), 28)], step=2.6, flash=a + 0.1, **CKW(a) if False else {"clock": "T+33:18", "clockLabel": "SINCE LAUNCH", "clockRate": 1},
   rings=[rk("fire", a + 0.3), rk("p20", a + 1.0)], labels=[lb(offp(GZ, -7, 5), "300 KT AIR BURST", W("p40", "air") - 0.2, WHITE), lb(offp(GZ, 7, -5), "WE CHOSE THE YIELD", W("p40", "yield"), YELLOW)])
a, b = S41, W("p41", "every") - 0.2
CN("c6-ground", a, b, [(offp(GZ, 0, -0.3), 6), (offp(GZ, 0, -0.4), 12)], step=2.6, clock="T+33:18", clockLabel="SINCE LAUNCH", clockRate=0, rings=[rk("fire", a - 1), rk("p20", a - 1)],
   labels=[lb(offp(GZ, 0.0, 2.2), "THE POINT BELOW THE BURST", W("p41", "point"), WHITE)])
a, b = b, S42
CN("c6-rings", a, b, [(offp(GZ, 0, -0.4), 12), (offp(GZ, 0, -1.0), 20)], step=2.6, clock="T+33:18", clockLabel="SINCE LAUNCH", clockRate=0, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a + 0.3)],
   labels=[lb(offp(GZ, -6.5, 4.5), "EVERY RING STARTS HERE", W("p41", "every"), YELLOW)])
a, b = S42, W("p42", "inside") - 0.2
CN("c6-fire", a, b, [(offp(GZ, 0, -0.2), 3.0), (offp(GZ, 0, -0.2), 2.2)], step=2.6, clock="T+33:18", clockLabel="SINCE LAUNCH", clockRate=0, rings=[rk("fire", a + 0.1)],
   labels=[lb(offp(GZ, 0.9, -0.55), "ABOUT 600 M RADIUS", W("p42", "six"), WHITE)])
a, b = b, W("p42", "and", 2) if False else W("p42", "blast")
CN("c6-20psi", a, b, [(offp(GZ, 0, -0.2), 3.6), (offp(GZ, 0, -0.5), 5.0)], step=2.6, clock="T+33:18", clockLabel="SINCE LAUNCH", clockRate=0, rings=[rk("fire", a - 1), rk("p20", a + 0.2)],
   labels=[lb(offp(GZ, -1.6, 1.0), "20 PSI: ABOUT 900 M", W("p42", "nine"), ORANGE)])
a, b = b, S43
CN("c6-nothing", a, b, [(offp(GZ, 0, -0.6), 5.0), (offp(GZ, 0, -0.8), 7.5)], step=2.6, clock="T+33:18", clockLabel="SINCE LAUNCH", clockRate=0, rings=[rk("fire", a - 1), rk("p20", a - 1)],
   labels=[lb(offp(GZ, 0.0, 1.9), "ALMOST NOTHING STANDS", W("p42", "almost"), RED)])
a, b = S43, W("p43", "across") - 0.2
CN("c6-5psi", a, b, [(offp(GZ, 0, -0.8), 9), (offp(GZ, 0, -1.0), 14)], step=2.6, clock="T+33:18", clockLabel="SINCE LAUNCH", clockRate=0, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a + 0.3)],
   labels=[lb(offp(GZ, -5.5, 3.6), "5 PSI: ABOUT 4.5 KM", W("p43", "five"), RED), lb(offp(GZ, 5.0, -3.6), "HEAVY DAMAGE", W("p43", "heavy"), WHITE)])
a, b = b, S44
CN("c6-area", a, b, [(offp(GZ, 0, -1.0), 14), (offp(GZ, 0, -1.0), 18)], step=2.6, clock="T+33:18", clockLabel="SINCE LAUNCH", clockRate=0, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1)],
   labels=[lb(offp(GZ, -7.5, 4.8), "ABOUT 65 SQ KM", W("p43", "sixty-five"), YELLOW), lb(offp(GZ, 7.0, -4.8), "CENTRAL WASHINGTON", W("p43", "central"), WHITE)])
a, b = S44, W("p44", "at") - 0.1
CN("c6-burns", a, b, [(offp(GZ, 0, -1.0), 16), (offp(GZ, 0, -1.0), 22)], step=2.6, clock="T+33:18", clockLabel="SINCE LAUNCH", clockRate=0, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", a + 0.3)],
   labels=[lb(offp(GZ, -9.0, 6.2), "3RD-DEGREE BURNS: 6.5 KM", W("p44", "third-degree"), AMBER)])
a, b = b, S45
CN("c6-1psi", a, b, [(offp(GZ, 0, -1.0), 24), (offp(GZ, 0, -1.0), 32)], step=2.6, clock="T+33:18", clockLabel="SINCE LAUNCH", clockRate=0, rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", a - 1), rk("p1", a + 0.3)],
   labels=[lb(offp(GZ, -11.0, 7.5), "1 PSI: WINDOWS BREAK", W("p44", "break"), TEAL), lb(offp(GZ, 11.0, -7.5), "12 KM OUT", W("p44", "twelve"), WHITE)])
a, b = S45, W("p45", "these") - 0.1
CN("c6-model", a, b, [(offp(GZ, 0, -1.0), 30), (offp(GZ, 0, -1.0), 36)], step=2.6, clock="T+33:18", clockLabel="SINCE LAUNCH", clockRate=0, rings=[rk(k_, a - 1) for k_ in ("fire", "p20", "p5", "b", "p1")],
   labels=[lb(offp(GZ, -14.0, 9.0), "BLAST-SCALING MODEL", W("p45", "blast-scaling"), YELLOW), lb(offp(GZ, 13.0, -9.0), "CALIBRATED TO HIROSHIMA", W("p45", "calibrated"), WHITE)])
a, b = b, S46
CN("c6-estimates", a, b, [(offp(GZ, 0, 1.0), 38), (offp(GZ, 0, 1.0), 28)], step=2.6, clock="T+33:18", clockLabel="SINCE LAUNCH", clockRate=0, rings=[rk(k_, a - 1) for k_ in ("fire", "p20", "p5", "b", "p1")],
   labels=[lb(offp(GZ, -13.0, 9.0), "ESTIMATES, LABELLED SIM", W("p45", "estimates"), YELLOW), lb(offp(GZ, 12.0, -9.0), "NO DEATH TOLL COMPUTED", W("p45", "death"), WHITE)])

# ================================================================== Chapter 07 [SIMULATION]: the day after
a = chapter("c7-card", S46, 3.7, "CHAPTER 07", "The day after", "SIMULATION")
b = W("p46", "on") - 0.2 if False else W("p46", "morning", 1) - 0.1
CN("c7-question", a, b, [(offp(GZ, 0, -1.0), 24), (offp(GZ, 0, -1.0), 30)], step=2.6, **FIX("MORNING", "THE DAY AFTER"), rings=[rk("p5", a - 1), rk("p1", a - 1)],
   labels=[lb(offp(GZ, -9.0, 6.0), "HOW MANY OF THE 33 MINUTES?", a + 0.4, YELLOW)])
a, b = b, S47
CN("c7-ring", a, b, [(offp(GZ, 0, -1.0), 20), (offp(GZ, 0, -0.5), 14)], step=2.6, **FIX("MORNING", "THE DAY AFTER"), rings=[rk("p5", a - 1)],
   labels=[lb(offp(GZ, -6.5, 4.0), "RING OF HEAVY DAMAGE", W("p46", "ring"), RED), lb(offp(GZ, 6.0, -4.0), "ABOUT 9 KM ACROSS", W("p46", "nine"), WHITE)])
a, b = S47, W("p47", "with") - 0.1
RG("c7-fallout", a, b, [(offp(GZ, 20, 0), 260), (offp(GZ, 40, 0), 420)], step=2.8, highlight=HLUS, **FIX("MORNING", "THE DAY AFTER"),
   cities=[mk(GZ, "WASHINGTON", a, RED, "target", 8), mk(ANNA, "ANNAPOLIS", a, WHITE, "dot", 6)], labels=[lb(offp(GZ, -70, 50), "AIR BURST: LITTLE FALLOUT", W("p47", "burst"), YELLOW)])
a, b = b, W("p47", "no") - 0.3 if False else S47 + 13.0
RG("c7-plume", a, b, [(offp(GZ, 60, 0), 480), (offp(GZ, 110, -10), 900)], step=2.8, highlight=HLUS, **FIX("MORNING", "THE DAY AFTER"),
   plume={"at": GZ, "bearing": 90, "lengthKm": 240, "widthKm": 42, "t0": a + 0.5, "t1": a + 5.0, "color": "#C9D4E4"},
   cities=[mk(GZ, "WASHINGTON", a, RED, "target", 8)], labels=[lb(offp(GZ, 55, -25), "CHESAPEAKE BAY", W("p47", "chesapeake"), WHITE), lb(offp(GZ, 200, -20), "ATLANTIC", W("p47", "atlantic"), WHITE), lb(offp(GZ, -70, 35), "WESTERLY FLOW: OUR ASSUMPTION", W("p47", "westerly"), YELLOW), lb(offp(GZ, 90, 38), "THIN PLUME (ASSUMED)", a + 2.0, WHITE)])
a, b = b, S48
RG("c7-nofoot", a, b, [(offp(GZ, 110, -10), 900), (offp(GZ, 40, 0), 500)], step=2.8, highlight=HLUS, **FIX("MORNING", "THE DAY AFTER"),
   cities=[mk(GZ, "WASHINGTON", a, RED, "target", 8)], labels=[lb(offp(GZ, 170, 60), "NO FALLOUT FOOTPRINT CLAIMED", W("p47", "footprint"), YELLOW)])
a, b = S48, W("p48", "so")
CN("c7-windows", a, b, [(offp(GZ, 0, -1.0), 40), (offp(GZ, 0, -1.0), 30)], step=2.8, **FIX("MORNING", "THE DAY AFTER"), rings=[rk("p5", a - 1), rk("p1", a + 0.2)],
   labels=[lb(offp(GZ, -13.0, 8.0), "WINDOWS RING: 12 KM", W("p48", "windows"), TEAL)])
a, b = b, S49
RG("c7-glass", a, b, [(offp(GZ, 0, 0), 160), (offp(GZ, 0, 0), 240)], step=2.6, highlight=HLUS, **FIX("MORNING", "THE DAY AFTER"),
   rings=[rg(GZ, FX["psi5_km"], a - 1, RED, "5 PSI", False), rg(GZ, FX["psi1_km"], a - 1, TEAL, "1 PSI", False)], cities=[mk(GZ, "WASHINGTON", a, RED, "target", 8)],
   labels=[lb(offp(GZ, 0, 58), "A WIDER BAND CUT BY GLASS", W("p48", "wider"), YELLOW)])
# p49: what stops working is not computed
a, b = S49, W("p49", "because") - 0.1
CN("c7-blank", a, b, [(offp(GZ, 0, -1.0), 20), (offp(GZ, 0, -1.0), 28)], step=2.8, **FIX("MORNING", "THE DAY AFTER"), rings=[rk("p5", a - 1), rk("p1", a - 1)],
   labels=[lb(offp(GZ, -8.5, 5.0), "WHAT STOPS WORKING?", W("p49", "what"), YELLOW), lb(offp(GZ, 8.0, -5.0), "NOT COMPUTED HERE", W("p49", "computed"), WHITE)])
a, b = b, W("p49", "we") - 0.2
CN("c7-lines", a, b, [(offp(GZ, 0, -1.0), 30), (offp(GZ, 0, -1.0), 22)], step=2.8, **FIX("MORNING", "THE DAY AFTER"), rings=[rk("p5", a - 1), rk("p1", a - 1)],
   labels=[lb(offp(GZ, -8.0, 5.0), "POWER: NO PUBLISHED ROW", W("p49", "power"), WHITE), lb(offp(GZ, 8.0, 1.0), "PHONES: NO PUBLISHED ROW", W("p49", "phone"), WHITE), lb(offp(GZ, 8.0, -5.0), "HOSPITALS: NO PUBLISHED ROW", W("p49", "hospital"), WHITE)])
a, b = b, S50
RG("c7-blank2", a, b, [(offp(GZ, 20, 0), 300), (offp(GZ, 10, 0), 200)], step=2.6, highlight=HLUS, **FIX("MORNING", "THE DAY AFTER"),
   cities=[mk(GZ, "WASHINGTON", a, RED, "target", 8)], labels=[lb(offp(GZ, -60, 45), "LEFT BLANK ON PURPOSE", W("p49", "blank"), YELLOW), lb(offp(GZ, 60, -45), "NOT INVENTED", W("p49", "invent"), WHITE)])
# p50: the closing question
a, b = S50, S51
GL("c7-last", a, b, [(a, 40, -78, 420), (a + 3.0, 50, -30, 330), (b, 52, 30, 300)], arcs=[arc(JIL, GZ, a, a + 0.1, RED, 2.5, 0.35)],
   markers=[mk(GZ, "WASHINGTON: ABOUT 33 MIN", a, RED, "target", 8), mk(JIL, "JILANTAI", a, AMBER, "base", 7)], **FIX("T+33:18", "THE ENGINE'S ESTIMATE"), caption="Nobody can say how many of them anyone could use.")

# ================================================================== end slate
add(id="end", type="endslate", start=round(S("p51"), 3), end=END, tag="", title="Next scenario", line="Is it nuclear? The missiles nobody can tell apart.")

flash_ts = [s["start"] + s["flashT"] + 0.1 for s in shots if s.get("flashT") is not None] + [s["burst"]["t"] + s["start"] + 0.1 for s in shots if "burst" in s and s["burst"]["t"] >= 0]
booms = sorted(round(t, 2) for t in flash_ts)
add_context(6)
clamp_labels()

# ------------------------------------------------------------------ vertical Short overrides (shorts.json windows s1, s2, s3)
def SH(sid, **ov):
    sh = [x for x in shots if x["id"] == sid][0]
    sh["short"] = ov
    return sh

def _lbl(sh, key, fn):
    return [y for y in (fn(dict(x)) for x in sh.get(key, [])) if y]

def _pre(prefix, names):
    def f(x):
        if x.get("text") and x["text"].split(":")[0] in names:
            x["text"] = prefix + " TO " + x["text"]
        return x
    return f

_sh = [x for x in shots if x["id"] == "m-sarmat-eu"][0]
def _eu_c(x):
    if x.get("label") == "KYIV":
        return None
    if x.get("kind") == "target":
        x.pop("t", None)
    return x
def _eu_l(x):
    if x["text"].startswith("LONDON"):
        x.pop("t", None)
        x["at"] = [-9.5, 55.6]
    return _pre("SARMAT", ("LONDON", "PARIS"))(x)
SH("m-sarmat-eu", view={"center": [38.0, 55.0], "widthKm": 9200.0}, camera=None, cities=_lbl(_sh, "cities", _eu_c), labels=_lbl(_sh, "labels", _eu_l))
_sh = [x for x in shots if x["id"] == "m-sarmat-na"][0]
SH("m-sarmat-na", labels=_lbl(_sh, "labels", _pre("SARMAT", ("OTTAWA", "WASHINGTON"))))
_sh = [x for x in shots if x["id"] == "m-df41-na"][0]
SH("m-df41-na", labels=_lbl(_sh, "labels", _pre("DF-41", ("OTTAWA", "WASHINGTON"))))

_sh = [x for x in shots if x["id"] == "m-sensor"][0]
SH("m-sensor", view={"center": [-81.0, 40.0], "widthKm": 2300.0}, camera=None,
   cities=_lbl(_sh, "cities", lambda x: None if x["label"] in ("CHICAGO", "ATLANTA") else ([x.pop("t", None)] if x["label"] == "WASHINGTON" else None) and x or x),
   labels=[{"at": [-81.5, 42.4], "text": "MINUTE ZERO: LAUNCH DETECTED", "color": "#FF3B3B"}, {"at": [-95.0, 35.2], "text": "A LAUNCH IS REPORTED", "color": "#FF3B3B", "t": 3.83}])
_sh = [x for x in shots if x["id"] == "m-inside"][0]
SH("m-inside", cities=_lbl(_sh, "cities", lambda x: None if x["label"] in ("RIGA", "MINSK") else x))
_sh = [x for x in shots if x["id"] == "c6-20psi"][0]
SH("c6-20psi", labels=_lbl(_sh, "labels", lambda x: None if x["text"].startswith("20 PSI") else x))
episode = {"slug": EP.name, "fps": 60, "width": 1920, "height": 1080, "durationSeconds": END,
           "banner": {"start": 0.0, "end": 3.4},
           "musicPlan": [
               {"src": "bed_tense.mp3", "from": 0, "to": P6 + 1, "loop": [3, 92], "gain_db": -14},
               {"src": "bed.mp3", "from": P6 - 1, "to": S("p15") + 1, "loop": [2, 174], "gain_db": -17},
               {"src": "bed_tense.mp3", "from": S("p15") - 1, "to": S("p20") + 1, "loop": [3, 92], "gain_db": -14},
               {"src": "bed.mp3", "from": S("p20") - 1, "to": S("p27") + 1, "loop": [2, 174], "gain_db": -17},
               {"src": "bed_tense.mp3", "from": S("p27") - 1, "to": END, "loop": [3, 92], "gain_db": -14},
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
