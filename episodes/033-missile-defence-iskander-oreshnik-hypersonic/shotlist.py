"""Director pass for episode 033: missile defence against an Iskander, an Oreshnik and a glider. Payoff first (flash over Ramstein at 2 s under the banner).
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
FX = ST["oreshnik-ramstein"]["effects"]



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




# ------------------------------------------------------------------ constants (033)
KAL, SIA, KRI, RAM = [21.0, 54.9], [23.395, 55.894], [31.7, 53.7], [7.6, 49.437]
URAL, NORF, GRE, VAN = [59.8, 51.2], [-76.31, 36.946], [-145.7, 64.0], [-120.6, 34.74]
REDZ, DEV, KUR, DNI, LVIV = [17.1, 54.48], [24.1, 44.1], [37.8, 38.35], [35.05, 48.46], [24.03, 49.84]
KWA = [167.73, 8.72]
BERL, WARS, FRA, VIL = [13.405, 52.52], [21.012, 52.23], [8.68, 50.11], [25.28, 54.687]
GULF = [50.0, 27.0]
SRC_A18 = "RUSI, 2025-11; data compiled by P. Ivaniuk"
SRC_A12 = "CSIS; Military Times, 2026-07-30"
SRC_A1 = "Arms Control Association; MDA"
SRC_A6 = "CSIS Missile Threat; Arms Control Association"
SRC_A27 = "Congressional Research Service"
SRC_A34 = "Congressional Budget Office, 2026-05-12"
SRC_A35 = "NATO; CSIS Missile Threat"
SRC_B1 = "National Security Archive; GAO"
HLUS = [hl("840", BLUE, 0.09)]
HLRU = [hl("643", AMBER, 0.09), hl("112", AMBER, 0.12)]
HLEU = [hl("276", BLUE, 0.07), hl("616", BLUE, 0.07), hl("440", BLUE, 0.09)]
ISO_LT, ISO_DE = "440", "276"
FLT_FLASH = 2.2
EXT = timing["total_seconds"]


def CNr(sid, a, b, city, gz, pts, step=4.4, **kw):
    CT(sid, a, b, city, gz, pts, step=step, **kw)


def ring_all(a, upto="p1"):
    order = ["fire", "p20", "p5", "b", "p1"]
    return [rk(k, a - 1) for k in order[:order.index(upto) + 1]]


CTX = [("BERLIN", BERL), ("WARSAW", WARS), ("FRANKFURT", FRA), ("VILNIUS", VIL), ("MINSK", [27.57, 53.9]), ("PARIS", [2.35, 48.86]), ("PRAGUE", [14.42, 50.08]),
       ("KYIV", [30.52, 50.45]), ("RIGA", [24.1, 56.95]), ("MOSCOW", [37.62, 55.75]), ("WASHINGTON", [-77.04, 38.9]), ("NEW YORK", [-74.0, 40.7]), ("RICHMOND", [-77.43, 37.54])]
P = {k: S(k) for k in U}

# ================================================================== Cold open [SIMULATION]
a, b = 0.0, FLT_FLASH
RG("open-run", a, b, [(offp(RAM, 230, 70), 1600), (offp(RAM, 90, 25), 900)], step=1.1, highlight=HLEU + HLRU, countryLabels=[cl(ISO_DE, "GERMANY", BLUE), cl("112", "BELARUS", AMBER)], **FIX("T+08:12", "MINUTE EIGHT"),
   ships=[fly(a, b, offp(RAM, 520, 160), RAM, 0.05, b - 0.05, None, 28, RED, "pla")], lines=[ln(offp(RAM, 520, 160), RAM, 0.0, 0.8, RED, None, True, 3)],
   cities=[mk(RAM, "RAMSTEIN AIR BASE", 0.0, RED, "target", 8)])
a, b = b, 6.2
CT("open-flash", a, b, "ramstein", RAM, [(offp(RAM, 0, -0.8), 7), (offp(RAM, 0, -1.0), 17)], step=2.0, flash=a + 0.1, **FIX("T+08:12", "MINUTE EIGHT"),
   rings=[rk("fire", a + 0.3), rk("p20", a + 0.9), rk("p5", a + 1.6)],
   labels=[fl(RAM, -0.22, 0.22, 10, "RAMSTEIN AIR BASE", a + 0.4, WHITE), fl(RAM, 0.2, -0.22, 10, "FOUR WARHEADS", W("p01", "four"), RED)])
a, b = b, S("p03") - 0.4
RG("open-eu", a, b, [(offp(RAM, 150, 180), 700), (offp(RAM, 450, 230), 1500)], step=2.6, highlight=HLEU, **FIX("T+08:12", "MINUTE EIGHT"), countryLabels=[cl(ISO_DE, "GERMANY", BLUE)],
   cities=[mk(RAM, "RAMSTEIN", 0.0, RED, "target", 8), mk(BERL, "BERLIN", a + 0.3, WHITE, "dot", 6)],
   labels=[lb(offp(RAM, -240, -150), "SIMULATION", W("p02", "simulation"), RED), lb(offp(RAM, 240, -170), "IT HAS NOT HAPPENED", W("p02", "not"), YELLOW)])
a, b = b, S("p03") + 5.8
GL("open-three", a, b, [(a, 48, 14, 300), (a + 2.8, 54, 40, 280), (b, 52, 60, 270)],
   arcs=[arc(KAL, SIA, W("p03", "three"), b - 0.1, RED, 3, 0.25), arc(KRI, RAM, W("p03", "three"), b - 0.1, RED, 3, 0.3), arc(URAL, NORF, W("p03", "three"), b - 0.1, RED, 3, 0.4)],
   markers=[mk(KAL, "KALININGRAD", W("p03", "launch"), AMBER, "base", 8), mk(KRI, "BELARUS", W("p03", "launch") + 0.3, AMBER, "base", 8), mk(URAL, "URALS", W("p03", "launch") + 0.6, AMBER, "base", 8)], **FIX("T+00:00", "MINUTE ZERO"))
a, b = b, S("p04")
RG("open-clocks", a, b, [FIT(KAL, SIA, RAM, KRI, padx=330, drift=1.3), FIT(KAL, SIA, RAM, KRI, padx=330, drift=1.12)], step=2.0, highlight=HLEU + HLRU, **FIX("T+00:00", "MINUTE ZERO"),
   ships=[fly(a, b, KAL, SIA, a, b, None, 22, RED, "pla"), fly(a, b, KRI, RAM, a, b + 4, None, 22, RED, "pla")],
   cities=[mk(KAL, "KALININGRAD", a, AMBER, "base", 8), mk(KRI, "KRICHEV", a, AMBER, "base", 8)])
a, b = S("p04"), W("p04", "question") - 0.2
RG("open-times", a, b, [FIT(KAL, SIA, RAM, KRI, padx=300, drift=1.25), FIT(KAL, SIA, RAM, KRI, padx=300, drift=1.1)], step=2.4, highlight=HLEU, **FIX("T+00:00", "MINUTE ZERO"),
   cities=[mk(SIA, "SIAULIAI", a, BLUE, "target", 8), mk(RAM, "RAMSTEIN", a, BLUE, "target", 8)],
   labels=[lb(offp(SIA, 40, 140), "ABOUT 3 MIN", W("p04", "three"), YELLOW), lb(offp(RAM, 0, -140), "ABOUT 8 MIN", W("p04", "eight"), YELLOW), lb([8.0, 56.5], "ABOUT 40 MIN: VIRGINIA", W("p04", "forty"), YELLOW)])
a, b = b, S("p05")
GL("open-question", a, b, [(a, 50, -20, 300), (a + 2.5, 52, 10, 280), (b, 50, 40, 300)], arcs=[arc(KRI, RAM, a, a + 0.1, RED, 2.5, 0.3)],
   markers=[mk(RAM, "RAMSTEIN", a, BLUE, "base", 8), mk(SIA, "SIAULIAI", a, BLUE, "base", 8)], caption="Which layer gets there in time?", **FIX("T+00:00", "MINUTE ZERO"))

# ================================================================== Chapter 01 [REAL DATA]
S5, S6, S7, S8, S9, S10, S11 = [S("p%02d" % i) for i in range(5, 12)]
GREY = MUTED
a = chapter("c1-card", S5, 3.7, "CHAPTER 01", "A test, and a war", "REAL DATA")
b = W("p05", "nothing") - 0.1
RG("c1-test", a, b, [FIT(VAN, KWA, padx=300, drift=1.3), FIT(VAN, KWA, padx=300, drift=1.1)], tag="REAL DATA", source=SRC_A1, highlight=HLUS, step=2.4, **FIX("11 DEC 2023", "PACIFIC TEST"),
   ships=[ship([offp(KWA, -60, 0), offp(KWA, -400, 60)], a, b + 1, "pla", WHITE, "TARGET FROM A C-17", 22, t=a + 0.3), ship([VAN, lerp(VAN, KWA, 0.7)], W("p05", "second"), b, "us", BLUE, "INTERCEPTOR", 22, t=W("p05", "second"))],
   cities=[mk(KWA, "KWAJALEIN", a, WHITE, "base", 8), mk(VAN, "VANDENBERG", a, BLUE, "base", 8)], labels=[lb([-150.0, 33.0], "A HIT", W("p05", "hits"), TEAL)])
a, b = b, S6
GL("c1-scripted", a, b, [(a, 25, -160, 330), (b, 28, -140, 350)], tag="REAL DATA", source=SRC_A1, markers=[mk(VAN, "VANDENBERG", a, BLUE, "base", 8), mk(KWA, "KWAJALEIN", a + 1.0, WHITE, "base", 8)],
   arcs=[arc(VAN, KWA, a + 0.2, a + 2.6, BLUE, 2.5, 0.25)], caption="A scripted test, and the last one planned.")
a, b = S6, W("p06", "forty-four") - 0.3
RG("c1-gmd", a, b, [([-125.0, 50.0], 5200), ([-122.0, 47.0], 4400)], tag="REAL DATA", source=SRC_A1, highlight=HLUS, step=2.4, **FIX("GMD", "HOMELAND SHIELD"),
   labels=[lb([-137.0, 56.0], "THE US HOMELAND SHIELD", a + 0.3, BLUE), lb([-137.0, 53.0], "LONG-RANGE ONLY", W("p06", "long-range"), YELLOW)])
a, b = b, W("p06", "twelve") - 0.5
RG("c1-gmd2", a, b, [FIT(GRE, VAN, padx=300, drift=1.3), FIT(GRE, VAN, padx=300, drift=1.1)], tag="REAL DATA", source=SRC_A1, highlight=HLUS, step=2.4, **FIX("GMD", "HOMELAND SHIELD"),
   cities=[mk(GRE, "ALASKA: 40", W("p06", "forty"), BLUE, "base", 8), mk(VAN, "CALIFORNIA: 4", W("p06", "four"), BLUE, "base", 8)], labels=[lb([-120.0, 62.0], "44 INTERCEPTORS", a + 0.3, BLUE)])
a, b = b, S7
add(id="c1-12of21", type="isotype", start=round(a, 3), end=round(b, 3), tag="REAL DATA", headline="LONG-RANGE INTERCEPT TESTS", label="HITS", total=21, filled=12, per="test", color=BLUE, cols=7, sub="about 12 hits in 21 tests", source=SRC_A1)
a, b = S7, W("p07", "not") - 0.2
GL("c1-limited", a, b, [(a, 38, 80, 300), (b, 42, 40, 310)], tag="REAL DATA", source=SRC_A1, markers=[mk([127.0, 39.0], "NORTH KOREA", a + 1.2, AMBER, "base", 8), mk([53.0, 33.0], "IRAN", a + 2.0, AMBER, "base", 8)],
   arcs=[arc([127.0, 39.0], [-100.0, 40.0], a + 1.6, a + 4.6, RED, 2.5, 0.5)], caption="Built for a limited attack.")
a, b = b, W("p07", "cannot") - 0.2
GL("c1-russia", a, b, [(a, 55, 40, 300), (b, 60, -30, 290)], tag="REAL DATA", source=SRC_A1,
   markers=[mk([60.0, 55.0], "RUSSIA", a + 0.2, AMBER, "base", 8)], arcs=[arc([60.0, 56.0], [-100.0, 40.0], a + 0.3, a + 1.2, RED, 2.5, 0.5), arc([60.0, 54.0], [-100.0, 41.0], a + 0.5, a + 1.4, RED, 2.5, 0.5), arc([62.0, 55.0], [-95.0, 40.0], a + 0.7, a + 1.6, RED, 2.5, 0.5)], caption="Not a salvo from Russia.")
a, b = b, S8
RG("c1-cannot", a, b, [FIT(KAL, SIA, RAM, KRI, padx=330, drift=1.3), FIT(KAL, SIA, RAM, KRI, padx=330, drift=1.1)], tag="REAL DATA", source=SRC_A1, highlight=HLEU + HLRU, step=2.4, **FIX("GMD", "HOMELAND SHIELD"),
   ships=[fly(a, b, KRI, RAM, a + 0.3, b + 3, None, 22, RED, "pla")], cities=[mk(RAM, "RAMSTEIN", a, BLUE, "base", 8), mk(KRI, "KRICHEV", a, AMBER, "base", 8)],
   labels=[lb(offp(RAM, 0, -150), "SHORT RANGE: OUT OF REACH", a + 0.6, RED)])
a, b = S8, W("p08", "and") - 0.2
RG("c1-layers", a, b, [FIT(KAL, SIA, RAM, KRI, padx=330, drift=1.25), FIT(KAL, SIA, RAM, KRI, padx=330, drift=1.1)], tag="REAL DATA", source=SRC_A6, highlight=HLEU, step=2.4, **FIX("LAYERS", "OTHER SHIELDS"),
   cities=[mk(RAM, "RAMSTEIN", a, BLUE, "base", 8)],
   labels=[lb([15.0, 59.5], "PATRIOT", W("p08", "patriot"), BLUE), lb([15.0, 57.4], "THAAD", W("p08", "thaad"), BLUE)])
a, b = b, W("p08", "forty") - 0.4
RG("c1-layers2", a, b, [([10.0, 56.0], 2600), ([5.0, 58.0], 3200)], tag="REAL DATA", source=SRC_A6, highlight=HLEU, step=2.4, **FIX("LAYERS", "OTHER SHIELDS"),
   cities=[mk([5.0, 58.5], None, a + 0.4, BLUE, "sub", 8)], labels=[lb([2.0, 60.5], "NAVY: STANDARD MISSILE 3", W("p08", "standard"), BLUE)])
a, b = b, S9
add(id="c1-sm3", type="isotype", start=round(a, 3), end=round(b, 3), tag="REAL DATA", headline="STANDARD MISSILE 3 TEST HITS", label="HITS", total=50, filled=40, per="try", color=BLUE, cols=10, sub="40 hits in 50 tries, by one count", source=SRC_A6)
a, b = S9, W("p09", "romania") + 1.5
RG("c1-aegis", a, b, [FIT(REDZ, DEV, padx=330, drift=1.4), FIT(REDZ, DEV, padx=330, drift=1.2)], tag="REAL DATA", source=SRC_A35, highlight=HLEU, step=2.4, **FIX("AEGIS ASHORE", "EUROPE'S SHIELD"),
   cities=[mk(DEV, "DEVESELU, ROMANIA", W("p09", "romania") - 0.2, BLUE, "base", 8), mk(REDZ, "REDZIKOWO, POLAND", W("p09", "poland") - 0.2, BLUE, "base", 8)])
a, b = b, S10
RG("c1-ramstein", a, b, [FIT(REDZ, DEV, RAM, padx=330, drift=1.3), (offp(RAM, 60, 50), 800)], tag="REAL DATA", source=SRC_A35, highlight=HLEU, step=2.4, **FIX("AEGIS ASHORE", "EUROPE'S SHIELD"),
   cities=[mk(DEV, "DEVESELU", a, BLUE, "base", 8), mk(REDZ, "REDZIKOWO", a, BLUE, "base", 8), mk(RAM, "RAMSTEIN: COMMAND", W("p09", "command"), BLUE, "base", 9)], caption="Command at Ramstein Air Base, Germany.")
a, b = S10, S11
CT("c1-name", a, b, "ramstein", RAM, [(offp(RAM, 0, 0), 14), (offp(RAM, 0, 0), 8)], step=2.6, tag="REAL DATA", source=SRC_A35,
   labels=[fl(RAM, -0.22, 0.22, 11, "RAMSTEIN AIR BASE", a + 0.3, BLUE)], clock="HOLD ON TO THIS NAME", clockRate=0)

# ================================================================== Chapter 02 [REAL HISTORY]
S12, S13, S14, S15, S16 = [S("p%d" % i) for i in range(12, 17)]
a = chapter("c2-card", S11, 3.7, "CHAPTER 02", "How close, how fast", "REAL HISTORY")
b = W("p11", "month") - 0.2
RG("c2-patriot", a, b, [([46.0, 26.5], 2400), ([47.0, 27.0], 1800)], tag="REAL HISTORY", source=SRC_B1, highlight=[hl("682", BLUE, 0.07), hl("368", AMBER, 0.07)], step=2.4, **FIX("18 JAN 1991", "GULF WAR"),
   cities=[mk([50.1, 26.3], "DHAHRAN", a, BLUE, "base", 8), mk([46.7, 24.7], "RIYADH", a, WHITE, "dot", 6)],
   labels=[lb([41.5, 29.5], "PATRIOT KILL CREDITED", W("p11", "credited"), YELLOW), lb([41.5, 27.9], "NO SCUD WAS FIRED THERE", W("p11", "no"), RED)])
a, b = b, W("p11", "so") - 0.2
RG("c2-dhahran", a, b, [([50.1, 26.3], 700), ([49.0, 26.5], 1500), ([45.0, 26.0], 2600)], tag="REAL HISTORY", source=SRC_B1, highlight=[hl("682", BLUE, 0.07)], step=2.4, **FIX("25 FEB 1991", "DHAHRAN"),
   cities=[mk([50.1, 26.3], "DHAHRAN", a, RED, "target", 8)], labels=[lb(offp([50.1, 26.3], -70, -45), "28 US SOLDIERS KILLED", W("p11", "twenty-eight"), RED), lb(offp([50.1, 26.3], -330, 190), "CLOCK DRIFT: ABOUT 100 HOURS", W("p11", "cause"), AMBER), lb(offp([50.1, 26.3], -330, 120), "THE ARMY CUT ITS OWN CLAIMS", W("p11", "army"), YELLOW)])
a, b = b, S12
RG("c2-claimed", a, b, [([45.0, 26.0], 2400), ([45.0, 26.0], 3000)], tag="REAL HISTORY", source=SRC_B1, highlight=[hl("682", BLUE, 0.07)], step=2.4, **FIX("1991", "CLAIM AND RECORD"),
   cities=[mk([50.1, 26.3], "DHAHRAN", a, BLUE, "base", 8)],
   labels=[lb([39.0, 30.0], "WHAT IT IS CLAIMED TO DO", W("p11", "claimed"), YELLOW), lb([39.0, 28.2], "WHAT IT DID", W("p11", "what", 2), WHITE)])
a, b = S12, W("p12", "that") - 0.2
RG("c2-ukraine", a, b, [([33.0, 49.0], 1800), ([33.0, 48.5], 1300)], tag="REAL HISTORY", source=SRC_A18, highlight=[hl("804", TEAL, 0.10), hl("643", AMBER, 0.07)], step=2.4, **FIX("SEP 2022 TO OCT 2025", "UKRAINE"),
   cities=[mk([30.52, 50.45], "KYIV", a, TEAL, "dot", 7), mk([30.72, 46.48], "ODESA", a, TEAL, "dot", 7)],
   labels=[lb([37.0, 52.0], "939 ISKANDERS AND KINZHALS", W("p12", "nine"), RED), lb([37.0, 50.3], "ABOUT 1 IN 4 STOPPED", W("p12", "one", 2), TEAL)])
a, b = b, S13
RG("c2-caveat", a, b, [([32.0, 49.0], 1700), ([32.0, 49.0], 1200)], tag="REAL HISTORY", source=SRC_A18, highlight=[hl("804", TEAL, 0.10)], step=2.4, **FIX("A CAVEAT", "SAME TALLY"),
   cities=[mk([30.52, 50.45], "KYIV", a, TEAL, "dot", 7)], labels=[lb([37.5, 52.5], "MISS: MAYBE NO PATRIOT THERE", W("p12", "miss"), YELLOW), lb([37.5, 46.0], "RECORD STILL UNEXPLAINED", W("p12", "unresolved"), WHITE)])
a, b = S13, W("p13", "and", 3) - 0.2
RG("c2-iran", a, b, [([48.0, 31.0], 3000), ([44.0, 32.0], 2500), ([46.0, 30.0], 3300)], tag="REAL HISTORY", source=SRC_A12, highlight=[hl("364", AMBER, 0.08), hl("376", BLUE, 0.1)], step=2.4, **FIX("2025", "TWELVE-DAY WAR"),
   cities=[mk([34.78, 32.08], "TEL AVIV", a, BLUE, "dot", 7), mk([51.39, 35.69], "TEHRAN", a, AMBER, "dot", 7)], labels=[lb([40.0, 38.0], "THE 2025 WAR WITH IRAN", a + 0.3, YELLOW), lb([40.0, 36.2], "THAAD: 100 TO 150", W("p13", "hundred"), BLUE), lb([40.0, 34.4], "IN 12 DAYS", W("p13", "twelve"), WHITE)])
a, b = b, W("p13", "defence") - 0.2
add(id="c2-bars", type="bars", start=round(a, 3), end=round(b, 3), tag="REAL HISTORY", title="INTERCEPTORS FIRED IN 12 DAYS", sub="press accounts, Iran war 2025",
    bars=[{"label": "THAAD", "value": 125, "display": "ABOUT 100 TO 150", "color": BLUE}, {"label": "STANDARD MISSILE 3", "value": 80, "display": "ABOUT 80", "color": BLUE}], source=SRC_A12)
a, b = b, S14
RG("c2-out", a, b, [([45.0, 30.0], 3200), ([30.0, 34.0], 3800)], tag="REAL HISTORY", source=SRC_A12, highlight=[hl("364", AMBER, 0.08), hl("376", BLUE, 0.1)], step=2.4, **FIX("THE STOCK PROBLEM", "REAL WAR"),
   caption="Defence works, and then you run out.")
a, b = S14, W("p14", "defence") - 0.15
RG("c2-speed", a, b, [FIT(KAL, SIA, padx=420, drift=1.3), FIT(KAL, SIA, padx=420, drift=1.1)], highlight=HLEU + HLRU, tag="REAL HISTORY", source="Scenario engine estimate", step=2.4, **ramp(a, b, 0, 186, "ISKANDER FLIGHT"),
   ships=[fly(a, b, KAL, SIA, W("p14", "kaliningrad"), b + 1, None, 24, RED, "pla")], cities=[mk(KAL, "KALININGRAD", W("p14", "kaliningrad"), AMBER, "base", 8), mk(SIA, "BASE IN LITHUANIA", W("p14", "lithuania"), BLUE, "base", 8)],
   labels=[lb(offp(KAL, 60, 90), "ABOUT 3 MINUTES", W("p14", "three"), YELLOW)])
a, b = b, S15
tline("c2-window", a, b, "THE WINDOW: ONE ISKANDER FLIGHT", "detect, decide and fire inside it", [{"from": 0, "to": 3.1, "label": "ABOUT 3.1 MIN", "color": RED}], {"from": 0, "to": 3.1, "label": "DETECT, DECIDE, FIRE"}, 3.1, total=3.1, tag="REAL HISTORY", source="Scenario engine estimate")
a, b = S15, S16
GL("c2-bridge", a, b, [(a, 48, 20, 300), (b, 45, 5, 330)], tag="REAL HISTORY", markers=[mk(RAM, "RAMSTEIN", a + 0.5, BLUE, "base", 8), mk(SIA, "SIAULIAI", a + 2.0, BLUE, "base", 8)], caption="What does a defence do in the first ten minutes?")

# ================================================================== Chapter 03 [SIMULATION]
S17, S18, S19, S20, S21, S22 = [S("p%d" % i) for i in range(17, 23)]
a = chapter("c3-card", S16, 3.7, "CHAPTER 03", "The trigger", "SIMULATION")
b = W("p16", "no") - 0.15
GL("c3-sites", a, b, [(a, 52, 38, 310), (b, 52, 30, 270)], markers=[mk(KAL, "KALININGRAD", a + 0.4, AMBER, "base", 8), mk(KRI, "KRICHEV", a + 1.5, AMBER, "base", 8), mk(URAL, "SOUTHERN URALS", a + 2.5, AMBER, "base", 8)],
   arcs=[arc(KAL, SIA, a + 0.3, a + 3.5, RED, 2.5, 0.25), arc(KRI, RAM, a + 0.3, a + 3.5, RED, 2.5, 0.3), arc(URAL, NORF, a + 0.3, a + 3.5, RED, 2.5, 0.4)], **FIX("T+00:00", "MINUTE ZERO"))
a, b = b, S17
RG("c3-simulated", a, b, [FIT(KAL, KRI, RAM, SIA, padx=330, drift=1.3), FIT(KAL, KRI, RAM, SIA, padx=330, drift=1.12)], highlight=HLEU + HLRU, step=2.4, **FIX("T+00:00", "MINUTE ZERO"),
   cities=[mk(KAL, "KALININGRAD (SIM)", a, AMBER, "base", 8), mk(KRI, "KRICHEV (SIM)", a, AMBER, "base", 8)],
   labels=[lb([8.0, 56.8], "LOCATIONS SIMULATED", a + 0.2, YELLOW), lb([8.0, 55.2], "NO LEADER, NO CAUSE, NO DATE", W("p16", "real"), WHITE)])
a, b = S17, W("p17", "ramstein") - 0.2
CT("c3-siauliai", a, b, "siauliai", SIA, [(offp(SIA, 0, 0), 14), (offp(SIA, 0, 0), 7)], step=2.6, clock="TARGET 1", clockRate=0, labels=[fl(SIA, -0.22, 0.22, 10, "SIAULIAI AIR BASE", W("p17", "siauliai"), BLUE)])
a, b = b, W("p17", "naval") - 0.2
CT("c3-ramstein", a, b, "ramstein", RAM, [(offp(RAM, 0, 0), 14), (offp(RAM, 0, 0), 7)], step=2.6, clock="TARGET 2", clockRate=0, labels=[fl(RAM, -0.22, 0.22, 10, "RAMSTEIN AIR BASE", a + 0.3, BLUE)])
a, b = b, W("p17", "ten") - 0.3
CT("c3-norfolk", a, b, "norfolk", NORF, [(offp(NORF, 0, 0), 16), (offp(NORF, 0, 0), 8)], step=2.6, clock="TARGET 3", clockRate=0, labels=[fl(NORF, -0.22, 0.22, 10, "NAVAL STATION NORFOLK", a + 0.3, BLUE)])
a, b = b, S18
RG("c3-yield", a, b, [FIT(KAL, SIA, padx=420, drift=1.4), FIT(KAL, SIA, padx=420, drift=1.2)], highlight=HLEU + HLRU, step=2.4, **FIX("T+00:00", "MINUTE ZERO"),
   cities=[mk(SIA, "SIAULIAI", a, BLUE, "target", 8)], labels=[lb(offp(SIA, -130, 150), "10 KT EACH: HALF OF NAGASAKI", a + 0.3, RED), lb(offp(SIA, -130, 110), "NO PUBLISHED YIELD", W("p17", "no"), YELLOW), lb(offp(SIA, -130, 70), "TEN KT IS OUR ASSUMPTION", W("p17", "iskander"), WHITE)])
a, b = S18, S19
RG("c3-oreshnik", a, b, [FIT(DNI, LVIV, padx=330, drift=1.4), FIT(DNI, LVIV, padx=330, drift=1.2)], tag="REAL HISTORY", source="CSIS; Wikipedia", highlight=[hl("804", TEAL, 0.10)], step=2.4, **FIX("ORESHNIK", "COMBAT USES"),
   cities=[mk(DNI, "DNIPRO: 2024", a + 0.3, TEAL, "dot", 7), mk(LVIV, "LVIV REGION: 2026", W("p18", "known"), TEAL, "dot", 7)], labels=[lb([40.0, 51.5], "NOT NUCLEAR", W("p18", "were"), YELLOW)])
a, b = S19, S19 + 5.8
add(id="c3-bars", type="bars", start=round(a, 3), end=round(b, 3), tag="SIMULATION", title="FLIGHT TIME, MINUTES", sub="the engine's estimates, all from minute zero",
    bars=[{"label": "ISKANDER, SIAULIAI", "value": 3.1, "display": "ABOUT 3", "color": RED}, {"label": "ORESHNIK, RAMSTEIN", "value": 8.2, "display": "ABOUT 8", "color": RED}, {"label": "GLIDER, NORFOLK", "value": 40.3, "display": "ABOUT 40", "color": RED}])
a, b = b, S20
RG("c3-uncertain", a, b, [FIT(KAL, SIA, RAM, KRI, padx=330, drift=1.3), FIT(KAL, SIA, RAM, KRI, padx=330, drift=1.12)], highlight=HLEU + HLRU, step=2.4, **FIX("T+00:00", "MINUTE ZERO"),
   caption="At first the defence cannot tell nuclear from conventional.", cities=[mk(RAM, "RAMSTEIN", a, BLUE, "target", 8), mk(SIA, "SIAULIAI", a + 2.0, BLUE, "target", 8)])

# ================================================================== Chapter 04 [SIMULATION]: minute by minute
S23, S24, S25, S26, S27, S28, S29, S30, S31, S32, S33, S34, S35, S36 = [S("p%d" % i) for i in range(23, 37)]
a = chapter("c4-card", S20, 3.7, "CHAPTER 04", "Minute by minute", "SIMULATION")
b = W("p21", "siauliai") - 0.1
RG("c4-iskander", a, b, [FIT(KAL, SIA, padx=420, drift=1.3), FIT(KAL, SIA, padx=420, drift=1.1)], highlight=HLEU + HLRU, step=2.4, **ramp(a, b, 0, 186),
   ships=[fly(a, b, KAL, SIA, a + 0.2, b, None, 24, RED, "pla")], cities=[mk(KAL, "KALININGRAD", a, AMBER, "base", 8), mk(SIA, "SIAULIAI", a, BLUE, "target", 8)],
   labels=[lb(offp(KAL, 150, -75), "FLAT PATH, DECOYS", W("p20", "flat"), YELLOW), lb(offp(KAL, -80, 70), "PATRIOT: 1 OR 2 WINDOWS", W("p20", "patriot"), BLUE)])
a, b = b, W("p21", "ten") - 0.1
CT("c4-siauliai", a, b, "siauliai", SIA, [(offp(SIA, 0, -0.5), 6), (offp(SIA, 0, -0.8), 14)], step=2.4, flash=a + 0.1, **FIX("T+03:06", "ISKANDER IMPACT"),
   rings=[rk("fire", a + 0.3), rk("p20", a + 0.9), rk("p5", a + 1.6)], labels=[fl(SIA, -0.22, 0.22, 8, "SIAULIAI AIR BASE", a + 0.4, WHITE), fl(SIA, 0.2, -0.22, 8, "ONE ISKANDER THROUGH", W("p21", "lets"), RED)], caption="Our simulation lets the one Iskander through.")
a, b = b, S22
RG("c4-half", a, b, [FIT(KRI, RAM, padx=330, drift=1.3), FIT(KRI, RAM, padx=330, drift=1.12)], highlight=HLEU + HLRU, step=2.4, **ramp(a, b, 186, 190),
   ships=[fly(a, b, KRI, RAM, a - 3.0, a + 30, None, 24, RED, "pla")], cities=[mk(KRI, "KRICHEV", a, AMBER, "base", 8), mk(RAM, "RAMSTEIN", a, BLUE, "base", 8)],
   labels=[lb(offp(RAM, 450, 160), "SECOND MISSILE: NOT HALFWAY", W("p21", "second"), YELLOW)])
a, b = S22, W("p22", "russia") - 0.2
RG("c4-krichev", a, b, [FIT(KRI, RAM, padx=330, drift=1.4), FIT(KRI, RAM, padx=330, drift=1.25)], highlight=HLEU + HLRU, step=2.4, **ramp(a, b, 0, 80),
   ships=[fly(a, b, KRI, RAM, a + 0.2, a + 40, None, 24, RED, "pla")], cities=[mk(KRI, "KRICHEV, BELARUS (SIM)", a, AMBER, "base", 8), mk(RAM, "RAMSTEIN", a, BLUE, "base", 8)],
   labels=[lb(offp(KRI, -200, 150), "ORESHNIK-CLASS", W("p22", "oreshnik-class"), AMBER), lb(offp(KRI, -200, 90), "SIX WARHEADS (ESTIMATE)", W("p22", "six"), YELLOW)])
a, b = b, S23
RG("c4-claim", a, b, [FIT(KRI, RAM, padx=330, drift=1.25), FIT(KRI, RAM, padx=330, drift=1.4)], highlight=HLEU + HLRU, step=2.4, **ramp(a, b, 80, 190),
   ships=[fly(a, b, KRI, RAM, a - 14.0, a + 28, None, 24, RED, "pla")], cities=[mk(KRI, "KRICHEV", a, AMBER, "base", 8), mk(RAM, "RAMSTEIN", a, BLUE, "base", 8)],
   labels=[lb(offp(KRI, -200, 150), "RUSSIA: CANNOT BE STOPPED", W("p22", "cannot"), AMBER), lb(offp(KRI, -200, 90), "NO INDEPENDENT TEST", W("p22", "independent"), WHITE)])
SEP = lerp(KRI, RAM, 0.72)
a, b = S23, W("p23", "four") - 0.1
RG("c4-flight", a, b, [FIT(KRI, RAM, padx=330, drift=1.2), FIT(KRI, RAM, padx=330, drift=1.12)], highlight=HLEU + HLRU, step=2.4, **ramp(a, b, 200, 450),
   ships=[fly(a, b, KRI, RAM, a - 12.0, a + 8.0, None, 24, RED, "pla")] + [ship([SEP, offp(RAM, 20 * i - 50, 12 * i - 30)], W("p23", "six"), b, "pla", RED, None, 18, t=W("p23", "six")) for i in range(6)],
   cities=[mk(KRI, "KRICHEV", a, AMBER, "base", 8), mk(RAM, "RAMSTEIN", a, BLUE, "target", 8), mk(REDZ, "AEGIS ASHORE, POLAND", W("p23", "aegis"), BLUE, "base", 8)],
   labels=[lb(offp(SEP, -50, 220), "8.2 MIN, 1,700 KM", W("p23", "eight"), YELLOW), lb(offp(SEP, -50, 120), "SIX WARHEADS SEPARATE", W("p23", "separate"), RED)])
a, b = b, S24
RG("c4-four", a, b, [(offp(RAM, 60, 10), 600), (offp(RAM, 10, 0), 320)], highlight=HLEU, step=2.4, **ramp(a, b, 450, 492),
   ships=[ship([lerp(SEP, RAM, 0.5), offp(RAM, 14 * i - 20, 8 * i - 10)], a, b, "pla", RED, None, 18, t=a) for i in range(4)],
   cities=[mk(RAM, "RAMSTEIN", a, BLUE, "target", 8)], labels=[lb(offp(RAM, -190, 110), "TWO STOPPED, FOUR ARRIVE", W("p23", "stops"), YELLOW), lb(offp(RAM, 190, -95), "OUR CHOICE, NOT A FORECAST", W("p23", "choice"), WHITE)])
a, b = S24, S25
RG("c4-why", a, b, [(offp(RAM, 40, 30), 700), (offp(RAM, 10, 10), 450)], highlight=HLEU, step=2.4, **FIX("T+08:00", "WHY NOT STOP MORE?"),
   cities=[mk(RAM, "RAMSTEIN", a, BLUE, "target", 8)], labels=[lb(offp(RAM, -220, 130), "ONE INTERCEPTOR PER WARHEAD", W("p24", "every"), YELLOW), lb(offp(RAM, -220, 70), "MORE WARHEADS: CHEAPER THAN DECOYS", W("p24", "several"), RED)])
a, b = S25, S26
CT("c4-ramstein", a, b, "ramstein", RAM, [(offp(RAM, 0, -0.5), 6), (offp(RAM, 0, -0.8), 14)], step=2.4, flash=a + 0.1, **FIX("T+08:12", "MINUTE EIGHT"),
   rings=[rk("fire", a + 0.3), rk("p20", a + 0.9), rk("p5", a + 1.6)], labels=[fl(RAM, -0.22, 0.22, 8, "SHIELD COMMAND", W("p25", "shield"), BLUE), fl(RAM, 0.2, -0.22, 8, "NATO'S OWN ACCOUNT", a + 2.5, WHITE)])
a, b = S26, S27
g1 = W("p26", "radars") - 0.1
g2 = W("p26", "hypersonic") - 0.1
GL("c4-glider", a, g1, [(a, 52, 52, 170), (g1, 56, 18, 170)], arcs=[arc(URAL, NORF, a + 0.3, a + 8, RED, 3, 0.5)], markers=[mk(URAL, "URALS (SIM)", a, AMBER, "base", 8)], **ramp(a, g1, 0, 300))
GL("c4-glider2", g1, g2, [(g1, 58, -5, 170), (g2, 50, -50, 175)], arcs=[arc(URAL, NORF, a + 0.3, a + 8, RED, 3, 0.5)], markers=[mk(URAL, "", a, AMBER, "base", 8), mk(NORF, "NORFOLK", g1 + 0.3, BLUE, "target", 8)], caption="Radars see a hypersonic glider late.", **ramp(g1, g2, 300, 700))
GL("c4-glider3", g2, b, [(g2, 46, -60, 185), (b, 42, -75, 200)], arcs=[arc(URAL, NORF, a + 0.3, a + 8, RED, 3, 0.5)], markers=[mk(NORF, "NORFOLK", g2, BLUE, "target", 8)], caption="A CRS report: one intercept attempt.", **ramp(g2, b, 700, 900))
a, b = S27, W("p27", "fails") - 0.2
RG("c4-alaska", a, b, [(offp(GRE, -400, -300), 3200), (offp(GRE, -200, -100), 2300)], highlight=HLUS, step=2.4, **FIX("T+25:00", "THE ONE ATTEMPT"),
   cities=[mk(GRE, "FORT GREELY, ALASKA", a, BLUE, "base", 8)], ships=[ship([GRE, offp(GRE, -300, 400)], a + 0.5, b + 1, "us", BLUE, "INTERCEPTOR", 22, t=a + 0.5)],
   labels=[lb(offp(GRE, -560, -230), "ONE ATTEMPT", W("p27", "attempt"), BLUE)])
a, b = b, W("p27", "the") if False else S27 + 9.9
GL("c4-fail", a, b, [(a, 60, -150, 165), (b, 50, -90, 180)], arcs=[arc(URAL, NORF, a - 20, b + 5, RED, 3, 0.5)], markers=[mk(GRE, "FORT GREELY", a, BLUE, "base", 8), mk(NORF, "NORFOLK", a + 0.3, BLUE, "target", 8)], **ramp(a, b, 1500, 2100), caption="A defence that fails once has no second shot.")
a, b = b, S28
GL("c4-time", a, b, [(a, 50, -90, 180), (b, 42, -70, 190)], arcs=[arc(URAL, NORF, a - 30, b + 1, RED, 3, 0.5)], markers=[mk(NORF, "NORFOLK", a, BLUE, "target", 8)],
   labels=None, **ramp(a, b, 2100, 2418), caption="Forty point three minutes: the engine's own estimate, not an Avangard test figure.")
a, b = S28, S28 + 5.6
CT("c4-norfolk", a, b, "norfolk", NORF, [(offp(NORF, 0, -0.5), 6), (offp(NORF, 0, -0.8), 14)], step=2.4, flash=a + 0.1, **FIX("T+40:18", "GLIDER IMPACT"),
   rings=[rk("fire", a + 0.3), rk("p20", a + 0.9), rk("p5", a + 1.6)], labels=[fl(NORF, -0.22, 0.22, 8, "NAVAL STATION NORFOLK", a + 0.4, WHITE), fl(NORF, 0.2, -0.22, 8, "40.3 MINUTES", a + 1.4, RED)])
a, b = b, S29
RG("c4-all", a, b, [FIT(NORF, RAM, SIA, padx=300, drift=1.3), FIT(NORF, RAM, SIA, padx=300, drift=1.12)], highlight=HLEU + HLUS, step=2.4, **FIX("T+40:18", "ALL THREE LANDED"),
   cities=[mk(SIA, "SIAULIAI: 3.1 MIN", a, RED, "target", 8), mk(RAM, "RAMSTEIN: 8.2", a + 2.0, RED, "target", 8), mk(NORF, "NORFOLK: 40.3", a + 4.0, RED, "target", 8)])

# ================================================================== Chapter 05 [SIMULATION]: ring by ring
a = chapter("c5-card", S29, 3.7, "CHAPTER 05", "One warhead, ring by ring", "SIMULATION")
b = S31
f1, f2 = W("p30", "fireball") - 0.1, W("p30", "from") - 0.1
CT("c5-fire", a, f1, "ramstein", RAM, [(offp(RAM, 0, -0.4), 6), (offp(RAM, 0, -0.3), 6.6)], step=2.6, flash=a + 0.1, **FIX("T+08:12", "ONE OF FOUR"),
   labels=[fl(RAM, -0.22, 0.22, 8, "ONE 10 KT AIRBURST", a + 0.4, WHITE)])
CT("c5-fireball", f1, f2, "ramstein", RAM, [(offp(RAM, 0, -0.2), 3.6), (offp(RAM, 0, -0.15), 2.6)], step=2.6, **FIX("T+08:12", "ONE OF FOUR"),
   rings=[dict(rk("fire", f1 + 0.1), color=ORANGE)], labels=[fl(RAM, -0.22, 0.22, 8, "ONE 10 KT AIRBURST", f1, WHITE), fl(RAM, 0.2, -0.22, 8, "FIREBALL: 150 M", W("p30", "reaches"), WHITE)])
CT("c5-gone", f2, b, "ramstein", RAM, [(offp(RAM, 0, -0.15), 2.6), (offp(RAM, 0, -0.3), 5)], step=2.6, **FIX("T+08:12", "ONE OF FOUR"),
   rings=[dict(rk("fire", f1 + 0.1), color=ORANGE)], labels=[fl(RAM, -0.22, 0.22, 8, "FIREBALL: 150 M", f2, WHITE), fl(RAM, 0.2, -0.22, 8, "EVERYTHING INSIDE: GONE", W("p30", "everything"), RED)])
a, b = S31, S32
CT("c5-20psi", a, b, "ramstein", RAM, [(offp(RAM, 0, -0.9), 12), (offp(RAM, 0, -1.0), 6), (offp(RAM, 0, -1.0), 8)], step=2.6, **FIX("T+08:12", "ONE OF FOUR"),
   rings=[rk("fire", a - 1), rk("p20", W("p31", "twenty"))], labels=[fl(RAM, -0.22, 0.22, 8, "20 PSI: 300 M", W("p31", "three"), ORANGE), fl(RAM, 0.2, -0.22, 8, "CONCRETE FAILS", W("p31", "reinforced"), WHITE)])
a, b = S32, S33
CT("c5-5psi", a, b, "ramstein", RAM, [(offp(RAM, 0, -1.0), 9), (offp(RAM, 0, -1.0), 13), (offp(RAM, 0, -1.0), 16)], step=2.6, **FIX("T+08:12", "ONE OF FOUR"),
   rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", W("p32", "five"))], labels=[fl(RAM, -0.22, 0.22, 11, "5 PSI: 1.5 KM", W("p32", "kilometres"), RED), fl(RAM, 0.2, -0.22, 14, "ABOUT 6.7 SQ KM", W("p32", "covers"), YELLOW)])
a, b = S33, S34
CT("c5-burns", a, b, "ramstein", RAM, [(offp(RAM, 0, -1.0), 10), (offp(RAM, 0, -1.0), 14), (offp(RAM, 0, -1.0), 17)], step=2.6, **FIX("T+08:12", "ONE OF FOUR"),
   rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", W("p33", "flash"))], labels=[fl(RAM, -0.22, 0.22, 12, "3RD-DEGREE BURNS: 1.6 KM", W("p33", "burns"), AMBER)])
a, b = S34, S35
CT("c5-1psi", a, b, "ramstein", RAM, [(offp(RAM, 0, -1.0), 14), (offp(RAM, 0, -1.0), 18), (offp(RAM, 0, -1.0), 22)], step=2.6, **FIX("T+08:12", "ONE OF FOUR"),
   rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", a - 1), rk("p1", W("p34", "one"))], labels=[fl(RAM, -0.22, 0.22, 16, "1 PSI: 4 KM, WINDOWS BREAK", W("p34", "windows"), TEAL)])
a, b = S35, W("p35", "no") - 0.3
CT("c5-fallout", a, b, "ramstein", RAM, [(offp(RAM, 0, -1.0), 18), (offp(RAM, 0, -1.0), 24), (offp(RAM, 0, -1.0), 20)], step=2.6, **FIX("T+08:12", "ONE OF FOUR"),
   rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("p1", a - 1)],
   labels=[fl(RAM, -0.22, 0.22, 20, "LITTLE LOCAL FALLOUT", W("p35", "little"), YELLOW), fl(RAM, 0.2, -0.22, 20, "THE DAMAGE IS THE BLAST", W("p35", "damage"), WHITE)])
a, b = b, S36
RG("c5-toll", a, b, [(offp(RAM, 40, 0), 700), (offp(RAM, 70, 0), 1100)], highlight=HLEU, step=2.4, **FIX("T+08:12", "ONE OF FOUR"),
   plume={"at": RAM, "bearing": 80, "lengthKm": 120, "widthKm": 24, "t0": a + 0.2, "t1": a + 3.0, "color": "#C9D4E4"},
   cities=[mk(RAM, "RAMSTEIN", a, RED, "target", 8)], labels=[lb(offp(RAM, -60, 45), "NO DEATH TOLL: NO STUDY", W("p35", "study"), WHITE)])

# ================================================================== Chapter 06 [SIMULATION + REAL DATA]: the day after
S37, S38, S39, S40, S41, S42, S43, S44, S45, S46 = [S("p%d" % i) for i in range(37, 47)]
a = chapter("c6-card", S36, 3.7, "CHAPTER 06", "The day after", "SIMULATION")
b = W("p36", "one", 2) - 0.2
RG("c6-list", a, b, [FIT(RAM, SIA, padx=330, drift=1.3), FIT(RAM, SIA, padx=330, drift=1.12)], highlight=HLEU, step=2.4, **FIX("MORNING", "THE DAY AFTER"),
   cities=[mk(RAM, "RAMSTEIN", a, RED, "target", 8), mk(SIA, "SIAULIAI: THROUGH", W("p36", "lithuania") - 0.5, RED, "target", 8)], labels=[lb(offp(RAM, -240, 160), "2 STOPPED OVER GERMANY", W("p36", "two"), TEAL)])
a, b = b, S37
G2("c6-through", a, b, [(a, 42, -50, 170), (b, 40, -70, 190)], markers=[mk(NORF, "NORFOLK: THROUGH", a, RED, "target", 8)], **FIX("MORNING", "THE DAY AFTER"))
a, b = S37, W("p37", "nato", 2) - 0.15
CT("c6-ram-dark", a, b, "ramstein", RAM, [(offp(RAM, 0, -0.8), 12), (offp(RAM, 0, -1.0), 20), (offp(RAM, 0, -1.0), 26)], step=2.6, **FIX("MORNING", "THE DAY AFTER"),
   rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", a + 1.0), rk("p1", a + 2.5)],
   labels=[fl(RAM, -0.22, 0.22, 16, "RAMSTEIN: DARK", a + 0.3, RED), fl(RAM, 0.2, -0.22, 16, "COMMAND SITE FOR THE SHIELD", W("p37", "command"), BLUE), fl(RAM, -0.22, -0.3, 20, "5 PSI: 1.5 KM", W("p37", "target"), RED)])
a, b = b, S38
RG("c6-sites", a, b, [FIT(KUR, REDZ, RAM, padx=330, drift=1.3), FIT(KUR, REDZ, RAM, padx=330, drift=1.12)], highlight=HLEU, step=2.4, **FIX("MORNING", "THE DAY AFTER"),
   cities=[mk(RAM, "RAMSTEIN: DARK", a, RED, "target", 9), mk(KUR, "KURECIK: RADAR", W("p37", "kurecik") - 0.2, BLUE, "base", 8), mk(DEV, "DEVESELU", W("p37", "deveselu") - 0.2, BLUE, "base", 8), mk(REDZ, "REDZIKOWO", W("p37", "redzikowo") - 0.2, BLUE, "base", 8)],
   labels=[lb([26.0, 58.0], "UNTOUCHED, BUT UNLINKED", W("p37", "untouched"), YELLOW)])
a, b = S38, W("p38", "built") - 0.2
RG("c6-greely", a, b, [(offp(GRE, -300, -200), 2200), (offp(GRE, -150, -150), 1500)], highlight=HLUS, step=2.4, **FIX("MORNING", "THE DAY AFTER"),
   cities=[mk(GRE, "FORT GREELY, ALASKA", a, BLUE, "base", 8)], labels=[lb(offp(GRE, -500, 200), "44 INTERCEPTORS IN ALL", W("p38", "forty-four"), BLUE)])
a, b = b, S39
RG("c6-one-shot", a, b, [FIT(GRE, VAN, padx=300, drift=1.3), FIT(GRE, VAN, padx=300, drift=1.12)], highlight=HLUS, step=2.4, **FIX("MORNING", "THE DAY AFTER"),
   cities=[mk(GRE, "FORT GREELY", a, BLUE, "base", 8), mk(VAN, "VANDENBERG", a, BLUE, "base", 8)], labels=[lb([-132.0, 50.0], "ONE SHOT, AT ONE GLIDER", W("p38", "counted"), YELLOW), lb([-132.0, 46.5], "THE REST: UNTOUCHED", W("p38", "rest"), TEAL), lb([-132.0, 43.0], "ONLY ONE TRY (CRS)", W("p38", "only"), WHITE)])
# real data stretch
a, b = S39, W("p39", "used") - 0.2
RG("c6-stock", a, b, [([42.0, 33.0], 2900), ([48.0, 30.0], 3000), ([44.0, 31.0], 2600)], tag="REAL DATA", source=SRC_A12, highlight=[hl("364", AMBER, 0.08), hl("376", BLUE, 0.1)], step=2.4, **FIX("2026", "BEFORE THE SIMULATION"),
   labels=[lb([37.0, 37.5], "THE STOCKROOM", W("p39", "stockroom"), YELLOW), lb([37.0, 35.7], "ALREADY THIN", W("p39", "already"), WHITE), lb([37.0, 33.9], "THE IRAN WAR, 2026", W("p39", "iran"), YELLOW)])
a, b = b, W("p39", "and") - 0.2
add(id="c6-patriot", type="isotype", start=round(a, 3), end=round(b, 3), tag="REAL DATA", headline="PATRIOT STOCK USED, IRAN WAR 2026", label="USED", total=100, filled=65, per="percent", color=BLUE, cols=20, sub="about two thirds, a CSIS estimate", source=SRC_A12)
a, b = b, S40
RG("c6-thaad", a, b, [([46.0, 30.0], 3000), ([48.0, 31.0], 3500)], tag="REAL DATA", source=SRC_A12, highlight=[hl("364", AMBER, 0.08), hl("376", BLUE, 0.1)], step=2.4, **FIX("2026", "IRAN WAR"),
   labels=[lb([37.0, 37.5], "THAAD STOCKS: DOWN A THIRD TO HALF", W("p39", "thaad"), AMBER), lb([37.0, 35.7], "PENTAGON: NOT CONFIRMED", W("p39", "pentagon"), YELLOW)])
a, b = S40, W("p40", "ground-based") - 0.2
RG("c6-shelves", a, b, [FIT(KAL, SIA, RAM, padx=330, drift=1.3), FIT(KAL, SIA, RAM, padx=330, drift=1.12)], highlight=HLEU + HLRU, step=2.4, **FIX("OUR COUNT", "SIMULATION CHOICE"),
   cities=[mk(KAL, "KALININGRAD", a, AMBER, "base", 8), mk(SIA, "SIAULIAI", a, BLUE, "target", 8)], labels=[lb(offp(SIA, 120, -190), "PATRIOT: THE ISKANDER", W("p40", "patriot"), BLUE), lb(offp(RAM, 0, -170), "SM-3: THE ORESHNIK WARHEADS", W("p40", "standard"), BLUE)])
a, b = b, S41
RG("c6-gbi", a, b, [FIT(GRE, VAN, padx=300, drift=1.3), FIT(GRE, VAN, padx=300, drift=1.12)], highlight=HLUS, step=2.4, **FIX("OUR COUNT", "SIMULATION CHOICE"),
   cities=[mk(GRE, "FORT GREELY", a, BLUE, "base", 8)], labels=[lb([-132.0, 50.0], "GROUND-BASED: THE GLIDER", a + 0.3, BLUE), lb([-132.0, 46.5], "OUR COUNT: 6 SM-3, 1 GBI", W("p40", "six"), YELLOW)], caption="A simulation choice, not a record.")
a, b = S41, S42
RG("c6-three", a, b, [([48.0, 30.0], 3000), ([44.0, 31.0], 2600)], tag="REAL DATA", source=SRC_A12, highlight=[hl("364", AMBER, 0.08), hl("376", BLUE, 0.1)], step=2.4, **FIX("2025 AND 2026", "IRAN WARS"),
   labels=[lb([36.5, 37.0], "PATRIOT", W("p41", "patriot"), BLUE), lb([36.5, 35.3], "THAAD", W("p41", "thaad"), BLUE), lb([36.5, 33.6], "STANDARD MISSILE 3", W("p41", "standard"), BLUE)])
a, b = S42, S42 + 5.9
add(id="c6-three-years", type="number", start=round(a, 3), end=round(b, 3), tag="REAL DATA", value="3 YEARS", label="AT LEAST, TO REBUILD", sub="CSIS", color=AMBER, countTo=3, suffix=" YEARS", source=SRC_A12)
a, b = b, S43
GL("c6-59b", a, b, [(a, 38, -100, 300), (b, 46, -50, 310)], tag="REAL DATA", source=SRC_A12, markers=[mk([-100.0, 40.0], "UNITED STATES", a + 0.3, BLUE, "base", 8)], caption="A Patriot missile contract worth up to about $59 billion, through fiscal 2032.")
a, b = S43, W("p43", "congressional") - 0.2
RG("c6-price", a, b, [([-30.0, 45.0], 9000), ([-60.0, 45.0], 8000), ([-60.0, 43.0], 7000)], tag="REAL DATA", source=SRC_A12, highlight=HLUS, step=2.4, **FIX("REAL FIGURES", "THE PRICE"),
   labels=[lb([-100.0, 36.0], "THE PRICE, IN REAL FIGURES", W("p43", "price"), YELLOW), lb([-100.0, 32.0], "PATRIOT: ABOUT $4 MILLION", W("p43", "four"), BLUE), lb([-100.0, 28.0], "STANDARD MISSILE 3: ABOUT $12.5 MILLION", W("p43", "twelve"), BLUE)])
a, b = b, W("p43", "trillion") - 0.4
GL("c6-golden", a, b, [(a, 38, -100, 300), (b, 45, -60, 320)], tag="REAL DATA", source=SRC_A34, markers=[mk([-100.0, 40.0], "UNITED STATES", a + 0.3, BLUE, "base", 8)], caption="The proposed Golden Dome shield, as the CBO priced one version.")
a, b = b, W("p43", "space-based") - 0.2
add(id="c6-12t", type="number", start=round(a, 3), end=round(b, 3), tag="REAL DATA", value="$1.2 TRILLION", label="CBO, ONE ILLUSTRATIVE VERSION", sub="over 20 years", color=AMBER, source=SRC_A34)
a, b = b, S44
GL("c6-nodeploy", a, b, [(a, 45, -60, 320), (b, 30, -100, 340)], tag="REAL DATA", source=SRC_A34, markers=[mk([-100.0, 40.0], "UNITED STATES", a, BLUE, "base", 8)], caption="Its space-based interceptors have never been fielded.")
a, b = S44, W("p44", "and") - 0.2
RG("c6-answer", a, b, [FIT(NORF, RAM, SIA, padx=300, drift=1.3), FIT(NORF, RAM, SIA, padx=300, drift=1.12)], highlight=HLEU + HLUS, step=2.4, **FIX("THE ANSWER", "SIMULATION"),
   cities=[mk(SIA, "SIAULIAI: THROUGH", a, RED, "target", 8), mk(RAM, "RAMSTEIN: 2 OF 6 STOPPED", W("p44", "layer"), RED, "target", 8), mk(NORF, "NORFOLK: THROUGH", W("p44", "stopped"), RED, "target", 8)])
a, b = b, S45
GL("c6-thin", a, b, [(a, 42, -40, 300), (b, 46, 10, 310)], markers=[mk(NORF, "NORFOLK", a, RED, "target", 8), mk(RAM, "RAMSTEIN", a + 0.5, RED, "target", 8), mk(SIA, "SIAULIAI", a + 1.0, RED, "target", 8)], caption="Some stopped. The stocks were already thin.", **FIX("THE ANSWER", "SIMULATION"))
a, b = S45, S46
GL("c6-last", a, b, [(a, 46, 10, 310), (b, 40, -50, 300)], markers=[mk(RAM, "RAMSTEIN", a, RED, "target", 8), mk(NORF, "NORFOLK", a + 1.5, RED, "target", 8)], caption="The shield is thinner than it looks, and the rebuild takes years.", **FIX("THE ANSWER", "SIMULATION"))

# ================================================================== end slate
add(id="end", type="endslate", start=round(S46, 3), end=END, tag="", title="Next scenario", line="The Cuban Missile Crisis, hour by hour, with today's missiles.")

flash_ts = [s["start"] + s["flashT"] + 0.1 for s in shots if s.get("flashT") is not None] + [s["burst"]["t"] + s["start"] + 0.1 for s in shots if "burst" in s and s["burst"]["t"] >= 0]
booms = sorted(round(t, 2) for t in flash_ts)
def pacify():
    """rebuild camera keys so every leg is a real move (8 percent or more of width, or 3 degrees on a globe), a key about every 4 s up to 90 s and 5 s after"""
    flip = 0
    for sh in shots:
        if sh["type"] not in ("region", "city", "globe"):
            continue
        keys = sh.get("camera")
        if not keys or len(keys) < 2:
            continue
        dur = sh["end"] - sh["start"]
        step = 3.9 if sh["start"] < 88 else 5.1
        n = max(1, math.ceil(dur / step))
        k0, k1 = keys[0], keys[-1]
        out = []
        if sh["type"] == "globe":
            dlon = k1["lon"] - k0["lon"]
            dlat = k1["lat"] - k0["lat"]
            if abs(dlon) + abs(dlat) < 3.0 * n:
                dlon = (3.4 * n) * (1 if dlon >= 0 else -1)
            for i in range(n + 1):
                f = i / n
                out.append({"t": round(dur * f, 2), "lat": round(k0["lat"] + dlat * f, 3), "lon": round(k0["lon"] + dlon * f, 3), "scale": round(k0["scale"] + (k1["scale"] - k0["scale"]) * f)})
        else:
            w0, w1 = k0["widthKm"], k1["widthKm"]
            r = (w1 / w0) ** (1.0 / n)
            small = abs(r - 1) < 0.09
            for i in range(n + 1):
                f = i / n
                w = w0 * r ** i
                c = [k0["center"][0] + (k1["center"][0] - k0["center"][0]) * f, k0["center"][1] + (k1["center"][1] - k0["center"][1]) * f]
                if small and i % 2 == 1:
                    c = offp(c, 0.07 * w, 0.0)
                out.append({"t": round(dur * f, 2), "center": [round(c[0], 4), round(c[1], 4)], "widthKm": round(max(5.0 if sh["type"] == "city" else 160.0, w), 1)})
            sh["view"] = {"center": out[0]["center"], "widthKm": out[0]["widthKm"]}
        sh["camera"] = out


pacify()
add_context(4)
clamp_labels()
b0 = round(min(FLT_FLASH - 0.3, W("p02", "simulation") - 0.3), 2)
episode = {"slug": EP.name, "fps": 60, "width": 1920, "height": 1080, "durationSeconds": END,
           "banner": {"start": b0, "end": round(b0 + 3.0, 2)},
           "musicPlan": [
               {"src": "bed_tense.mp3", "from": 0, "to": S5 + 1, "loop": [3, 92], "gain_db": -14},
               {"src": "bed.mp3", "from": S5 - 1, "to": S16 + 1, "loop": [2, 174], "gain_db": -17},
               {"src": "bed_tense.mp3", "from": S16 - 1, "to": END, "loop": [3, 92], "gain_db": -14},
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
