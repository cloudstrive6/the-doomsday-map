"""Director pass for episode 035: one Russian nuclear weapon in Ukraine and the chain of four strikes in 24 hours.
Payoff first: the flash on the Kharkiv farmland on the word nuclear (about 4 s), under the banner. Actors: Ukraine teal, Russia and Belarus amber,
NATO and the US blue, red for strikes and SIMULATION. No calendar date for the simulated chain (clocks are relative).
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


def tline(sid, a, b, title, sub, segs, hl_=None, cur=None, total=6.5, tag="SIMULATION", **kw):
    d = dict(id=sid, type="timeline", start=round(a, 3), end=round(b, 3), tag=tag, title=title, sub=sub, total=total, unit="min", segments=segs, **kw)
    if hl_:
        d["highlight"] = hl_
    if cur is not None:
        d["cursorTo"] = cur
    add(**d)

def GL(sid, a, b, keys, tag="SIMULATION", **kw):
    """globe shot: keys are (abs time, lat, lon, scale); arcs and markers carry absolute times"""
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
        camera=[{"t": t, "lat": la, "lon": lo, "scale": s} for t, la, lo, s in ks], **kw)


def lab(c, dx, dy, text, t, color=WHITE):
    return lb(offp(c, dx, dy), text, t, color)


# ------------------------------------------------------------------ places [lon, lat]
ST = {s["id"]: s for s in sc["strikes"]}
S1, S2_, S3_, S4_ = ST["step1-ru-nuclear"], ST["step2-nato-conventional"], ST["step3-ru-oreshnik"], ST["step4-nato-low-yield-sea"]
FXK, FXB = S1["effects"], S4_["effects"]
LAU = [S1["launch_lon"], S1["launch_lat"]]
TGT = [S1["target_lon"], S1["target_lat"]]
BSEA = [S2_["launch_lon"], S2_["launch_lat"]]
KURSK = [S2_["target_lon"], S2_["target_lat"]]
KRY = [S3_["launch_lon"], S3_["launch_lat"]]
RZE = [S3_["target_lon"], S3_["target_lat"]]
SUBP = [S4_["launch_lon"], S4_["launch_lat"]]
BALT = [S4_["target_lon"], S4_["target_lat"]]
KHARKIV, BELGOROD, KURSKC = [36.23, 49.99], [36.59, 50.6], [36.19, 51.73]
KYIV, MOSCOW, LVIV, DNIPRO = [30.52, 50.45], [37.62, 55.75], [24.03, 49.84], [35.05, 48.46]
MINSK, WARSAW, VILNIUS, BUCH = [27.57, 53.9], [21.01, 52.23], [25.28, 54.69], [26.1, 44.43]
TALLINN, HELSINKI, STPETE = [24.75, 59.44], [24.94, 60.17], [30.34, 59.93]
WASH, ANKARA, BRUSSELS, KUPIANSK, IZIUM = [-77.04, 38.9], [32.86, 39.93], [4.35, 50.85], [37.61, 49.71], [37.25, 49.21]
SERP, MONT = [37.41, 54.92], [-111.19, 47.5]
GZ = TGT
HLU = [hl("804", TEAL, 0.10), hl("643", AMBER, 0.09), hl("112", AMBER, 0.06)]
NATO_ISO = ["616", "642", "440", "428", "233", "246", "578", "276", "792", "203", "703", "348"]
HLN = HLU + [hl(i, BLUE, 0.08) for i in NATO_ISO]
LEG = [{"text": "RUSSIA", "color": AMBER}, {"text": "UKRAINE", "color": TEAL}, {"text": "NATO", "color": BLUE}]
LEGU = [{"text": "RUSSIA", "color": AMBER}, {"text": "UKRAINE", "color": TEAL}]
CTX = [("KYIV", KYIV), ("KHARKIV", KHARKIV), ("BELGOROD", BELGOROD), ("KURSK", KURSKC), ("DNIPRO", DNIPRO), ("MOSCOW", MOSCOW), ("LVIV", LVIV),
       ("WARSAW", WARSAW), ("MINSK", MINSK), ("VILNIUS", VILNIUS), ("TALLINN", TALLINN), ("HELSINKI", HELSINKI), ("ST PETERSBURG", STPETE), ("BUCHAREST", BUCH)]
SRC_A16 = "Al Jazeera; Arms Control Association"
SRC_A15 = "Euronews; RFE/RL"
SRC_A14 = "Al Jazeera; Euronews"
SRC_A17 = "Arms Control Association; Dawn"
SRC_A10 = "Arms Control Association; Bulletin of the Atomic Scientists"
SRC_A12 = "CSIS Missile Threat; Council on Foreign Relations"
SRC_B10 = "Arms Control Association; CRS"
SRC_B3 = "History.com; Imperial War Museums"
SRC_B5 = "Arms Control Association; news reports, 2022"
SRC_B6 = "Arms Control Association"
SRC_A27 = "Atlantic Council, 2022-05-10"
SRC_A28 = "Council on Foreign Relations, 2022-11-09"
SRC_A34 = "Arms Control Association; Kyiv Independent"
SRC_A25 = "CNAS; Council on Foreign Relations"
SRC_A26 = "CNAS (Edmonds), 2022-05-16"
SRC_A29 = "Science and Global Security, Princeton, 2019"
SRC_E = "Scenario engine: Glasstone and Dolan scaling, NUKEMAP"
FLT = round(W("p01", "nuclear") + 0.1, 2)   # the flash lands on the word "nuclear"
S2, S3, S4, S5 = S("p02"), S("p03"), S("p04"), S("p05")
F1_T0, F1_T1 = W("p18", "fires"), W("p19", "explodes")
O_T0, O_T1 = W("p03", "fires"), S4 - 1.0


def rkf(key, t, F=None):
    return rk(key, t, F or FXK)


def RGD(sid, a, b, pts, step=4.4, **kw):
    kw.setdefault("highlight", HLN)
    RG(sid, a, b, pts, step=step, **kw)


def swarm(a, b, p, q, T0, T1, n=12, size=16, color=RED):
    out = []
    for i in range(n):
        f = (i - (n - 1) / 2) / n
        p2 = [p[0] + f * 3.2 + (i % 3) * 0.15, p[1] + (i % 4) * 0.1]
        q2 = [q[0] + f * 0.5, q[1] + (i % 3) * 0.05]
        out.append(fly(a, b, p2, q2, T0, T1, "12 CRUISE MISSILES" if i == n // 2 else None, size, color, "pla"))
    return out


# ================================================================== Cold open [SIMULATION]
a, b = 0.0, FLT
RGD("open-run", a, b, [(offp(LAU, 69, -142 / 2 - 0), 520), (offp(LAU, 69, -71), 400)], step=2.0, countryLabels=[cl("643", "RUSSIA", AMBER), cl("804", "UKRAINE", TEAL)], **cd(a, b, 0, FLT, 180, "SINCE LAUNCH"),
    ships=[fly(a, b, LAU, TGT, 0.0, FLT - 0.1, "ISKANDER MISSILE", 24, RED, "pla")],
    cities=[mk(LAU, "LAUNCH, BELGOROD REGION", 0.0, AMBER, "base", 8), mk(TGT, "TARGET: KHARKIV REGION", 0.0, RED, "target", 9), mk(KHARKIV, "KHARKIV", 0.0, WHITE, "dot", 6)],
    labels=[lab(TGT, -60, 40, "MINUTE THREE", W("p01", "minute"), YELLOW)])
a, b = FLT, S2
CT("open-flash", a, b, "kharkiv-farmland", GZ, [(offp(GZ, 0, -1.0), 48), (offp(GZ, 0, -1.0), 32), (offp(GZ, 0, -1.0), 42)], step=2.0, flash=a + 0.1, **CKU(a, a, 3, "MINUTE THREE"),
   rings=[rkf("fire", a + 0.4), rkf("p20", a + 1.0), rkf("p5", a + 1.7)], labels=[lab(GZ, -10, 7, "KHARKIV REGION, UKRAINE", a, WHITE), lab(GZ, -1.5, -5.5, "LOZOVA (VILLAGE)", a + 0.3, WHITE), lab(GZ, 5.0, 2.8, "BERESTOVE (VILLAGE)", a + 0.6, WHITE), lab(GZ, 6, -4, "10 KT AIR BURST (ASSUMED)", a + 1.2, RED)])
a, b = S2, S3
CT("open-notreal", a, b, "kharkiv-farmland", GZ, [(offp(GZ, 0, -1.5), 24), (offp(GZ, 0, -1.5), 34), (offp(GZ, 0, -2.0), 44)], step=2.6, **CKU(a, a, 3, "MINUTE THREE", 1),
   rings=[rkf("fire", a - 1), rkf("p20", a - 1), rkf("p5", a - 1), rkf("p1", a + 2.4)],
   labels=[lab(GZ, 5.0, 2.8, "BERESTOVE (VILLAGE)", S2 + 0.4, WHITE), lab(GZ, 9, -5, "BUILT FROM PUBLISHED NUMBERS", W("p02", "published"), WHITE), lab(GZ, -9, -6, "IT HAS NOT HAPPENED", W("p02", "not"), YELLOW)])
a, b = S3, O_T0
RGD("open-launch", a, b, [(offp(LAU, 20, 10), 760), (offp(LAU, 15, -5), 460)], step=2.4, countryLabels=[cl("643", "RUSSIA", AMBER), cl("804", "UKRAINE", TEAL)], **FIX("T+00:00", "MINUTE ZERO"),
    cities=[mk(LAU, "ISKANDER LAUNCHER (SIM)", a + 0.2, AMBER, "base", 9), mk(KHARKIV, "KHARKIV", a, WHITE, "dot", 6)],
    labels=[lab(LAU, 80, 55, "BELGOROD REGION, RUSSIA", W("p03", "belgorod"), AMBER)])
a, b = O_T0, W("p03", "reading")
RGD("open-fire", a, b, [(offp(LAU, 35, -50), 520), (offp(TGT, -45, 40), 420), (offp(TGT, -30, 30), 380)], step=3.0, legend=LEGU, **cd(a, b, O_T0, O_T1, 180, "SINCE LAUNCH"),
    ships=[fly(a, b, LAU, TGT, O_T0, O_T1, "ONE MISSILE", 24, RED, "pla")], lines=[ln(LAU, TGT, a + 0.4, a + 1.6, WHITE, "173 KM", True, 3)],
    cities=[mk(LAU, "LAUNCHER (SIM)", a, AMBER, "base", 8), mk(TGT, "TARGET (SIM)", a, WHITE, "target", 8), mk(KHARKIV, "KHARKIV", a, WHITE, "dot", 6)],
    labels=[lab(LAU, 90, 45, "ONE ISKANDER", W("p03", "iskander"), AMBER), lab(TGT, -90, 60, "LOOKS LIKE A CONVENTIONAL ONE", W("p03", "conventionally"), YELLOW)])
a, b = b, S4
RGD("open-crews", a, b, [(offp(LAU, 69, -71), 440), (offp(LAU, 75, -75), 380)], step=3.0, legend=LEGU, **cd(a, b, O_T0, O_T1, 180, "SINCE LAUNCH"),
    ships=[fly(a, b, LAU, TGT, O_T0, O_T1, "ONE MISSILE", 24, RED, "pla")],
    cities=[mk(LAU, "LAUNCHER (SIM)", a, AMBER, "base", 8), mk(TGT, "TARGET (SIM)", a, RED, "target", 9)],
    labels=[lab(TGT, -60, 40, "IN OUR READING", W("p03", "reading"), WHITE), lab(TGT, -55, 20, "CREWS CANNOT TELL", W("p03", "crews"), YELLOW), lab(TGT, -50, 0, "WHICH WARHEAD?", W("p03", "warhead"), RED)])
a, b = S4, W("p04", "explodes")
RGD("open-sub", a, b, [([12.0, 63.5], 2600), ([18.0, 62.0], 2000)], step=2.4, legend=LEG, **cd(a, b, a, b, 450, "SINCE LAUNCH, HOUR 24"),
    ships=[fly(a, b, SUBP, BALT, a, b, "TRIDENT", 24, RED, "pla")],
    cities=[mk(SUBP, "US SUBMARINE (SIM)", a, BLUE, "sub", 9), mk(BALT, "RUSSIAN NAVAL GROUP (SIM)", a, RED, "target", 8)],
    labels=[lab([14.0, 66.0], 0, 0, "24 HOURS LATER", W("p04", "hours"), YELLOW)])
a, b = b, W("p04", "four")
CT("open-baltic", a, b, "open-baltic-sim", BALT, [(offp(BALT, 0, -0.9), 24), (offp(BALT, 0, -0.9), 16)], step=2.0, flash=a + 0.1, **CKU(a, a, 7.5, "SINCE LAUNCH"),
   rings=[rkf("fire", a + 0.4, FXB), rkf("p20", a + 1.0, FXB), rkf("p5", a + 1.7, FXB)], labels=[lab(BALT, -5, 3, "OPEN BALTIC (SIM)", a + 0.5, WHITE), lab(BALT, 5, -3, "AMERICAN, 5 KT", W("p04", "american"), BLUE)])
a, b = b, S5
RGD("open-four", a, b, [([30.0, 54.5], 2700), ([30.0, 55.0], 3100)], step=2.4, legend=LEG, **FIX("HOUR 24", "THE CHAIN"),
    cities=[mk(TGT, "1: HOUR 0, NUCLEAR", W("p04", "four"), RED, "target", 8), mk(KURSK, "2: HOUR 5", W("p04", "strikes"), BLUE, "target", 8), mk(RZE, "3: HOUR 14", W("p04", "all"), AMBER, "target", 8), mk(BALT, "4: HOUR 24, NUCLEAR", W("p04", "all") + 0.8, RED, "target", 8)],
    labels=[lab([28.0, 49.0], 0, 0, "WHERE DOES IT STOP?", W("p04", "whether"), YELLOW)])

# ================================================================== Chapter 01 [REAL DATA]
a = chapter("c1-card", S5, 3.7, "CHAPTER 01", "The missile that already flew", "REAL DATA")
b = W("p05", "about")
RGD("c1-lviv", a, b, [([24.5, 49.9], 800), ([24.3, 49.8], 520)], step=2.4, tag="REAL DATA", source=SRC_A16, countryLabels=[cl("804", "UKRAINE", TEAL), cl("616", "POLAND", BLUE)], **FIX("9 JAN 2026", "OVERNIGHT"),
    cities=[mk(LVIV, "LVIV REGION", a, WHITE, "target", 9)], labels=[lab(LVIV, -90, 60, "RUSSIA SAYS: ORESHNIK", W("p05", "oreshnik"), AMBER)])
a, b = b, S("p06")
RGD("c1-poland", a, b, [(offp(LVIV, -30, 0), 330), (offp(LVIV, -50, 10), 520)], step=2.6, tag="REAL DATA", source=SRC_A16, countryLabels=[cl("804", "UKRAINE", TEAL), cl("616", "POLAND", BLUE)], **FIX("9 JAN 2026", "OVERNIGHT"),
    rings=[rg(LVIV, 70, a + 0.2, WHITE, "70 KM FROM POLAND", True)], cities=[mk(LVIV, "LVIV", a, WHITE, "dot", 8), mk(RZE, "RZESZOW", a, WHITE, "dot", 6)],
    labels=[lab(LVIV, 80, -90, "AIR FORCE: TYPE STILL UNKNOWN", W("p05", "type"), YELLOW)])
a, b = S("p06"), W("p06", "one")
RGD("c1-belarus", a, b, [(offp(KRY, 20, 20), 900), (offp(KRY, 10, 0), 600)], step=2.6, tag="REAL DATA", source=SRC_A15, countryLabels=[cl("112", "BELARUS", AMBER)], **FIX("DEC 2025", "REPORTED ARRIVAL"),
    cities=[mk(MINSK, "MINSK", a, WHITE, "dot", 7)], labels=[lab(MINSK, 60, 90, "BELARUS'S PRESIDENT SAYS", W("p06", "president"), WHITE), lab(KRY, 40, -70, "LAUNCHERS ARRIVED, DEC 2025", W("p06", "december"), AMBER)])
a, b = b, W("p06", "though")
RGD("c1-sat", a, b, [(offp(KRY, 0, 0), 320), (offp(KRY, 0, 0), 190)], step=2.4, tag="REAL DATA", source=SRC_A15, **FIX("FEB 2026", "SATELLITE IMAGES"),
    cities=[mk(KRY, "KRYCHAU, BELARUS", a, AMBER, "target", 9)], labels=[lab(KRY, -45, 30, "ONE REPORT, FEB 2026", W("p06", "satellite"), WHITE), lab(KRY, 40, -25, "SIX PROBABLE VEHICLES", W("p06", "six"), YELLOW)])
a, b = b, W("p06", "one", 2)
RGD("c1-decoy", a, b, [(offp(KRY, 0, 0), 190), (offp(KRY, -15, 5), 300)], step=2.2, tag="REAL DATA", source=SRC_A15, **FIX("FEB 2026", "SATELLITE IMAGES"),
    cities=[mk(KRY, "KRYCHAU, BELARUS", a, AMBER, "target", 9)], labels=[lab(KRY, 35, 30, "UKRAINIAN EXPERT WARNS", W("p06", "expert"), WHITE), lab(KRY, -40, -25, "COULD BE A DECOY", W("p06", "decoy"), YELLOW)])
a, b = b, W("p06", "oreshnik", 2)
RGD("c1-political", a, b, [([26.0, 53.0], 1500), ([24.0, 52.0], 1100)], step=2.6, tag="REAL DATA", source=SRC_A15, countryLabels=[cl("112", "BELARUS", AMBER), cl("616", "POLAND", BLUE)], **FIX("2026", "ONE RESEARCHER"),
    cities=[mk(KRY, "KRYCHAU", a, AMBER, "dot", 7), mk(WARSAW, "WARSAW", a, WHITE, "dot", 7)], labels=[lab(MINSK, 0, 120, "BASING IT THERE ADDS NO REACH", W("p06", "adds"), WHITE), lab(MINSK, 0, -170, "THE CHOICE IS POLITICAL", W("p06", "political"), YELLOW)])
a, b = b, W("p06", "flies")
RGD("c1-multi", a, b, [(offp(KRY, 0, 0), 450), (offp(KRY, 0, 0), 330)], step=2.4, tag="REAL DATA", source=SRC_A14, **FIX("2026", "REAL DATA"),
    lines=[ln(KRY, offp(KRY, -90 + 30 * i, -140 + 25 * i), W("p06", "warheads"), W("p06", "warheads") + 1.0, WHITE, None, True, 2) for i in range(5)],
    cities=[mk(KRY, "KRYCHAU, BELARUS", a, AMBER, "target", 9)], labels=[lab(KRY, -60, 45, "NUCLEAR-CAPABLE", W("p06", "nuclear-capable"), YELLOW), lab(KRY, 70, 25, "MULTIPLE WARHEADS", W("p06", "multiple"), WHITE)])
a, b = b, W("p06", "russia")
RGD("c1-night", a, b, [([25.0, 51.0], 1300), ([27.0, 51.5], 950)], step=2.6, tag="REAL DATA", source=SRC_A16, countryLabels=[cl("804", "UKRAINE", TEAL), cl("112", "BELARUS", AMBER)], **FIX("9 JAN 2026", "OVERNIGHT"),
    cities=[mk(LVIV, "LVIV REGION", a, WHITE, "target", 8)], labels=[lab(KYIV, -40, 130, "AT LEAST 5X THE SPEED OF SOUND", W("p06", "five"), WHITE), lab(LVIV, 30, -90, "THAT NIGHT: NO NUCLEAR WARHEAD", W("p06", "none"), YELLOW)])
a, b = b, S("p07")
RGD("c1-dnipro", a, b, [(offp(DNIPRO, 0, 0), 700), (offp(DNIPRO, 10, 10), 420)], step=2.6, tag="REAL DATA", source=SRC_A16, countryLabels=[cl("804", "UKRAINE", TEAL)], **FIX("NOV 2024", "FIRST USE"),
    cities=[mk(DNIPRO, "DNIPRO", a + 0.2, RED, "target", 9)], labels=[lab(DNIPRO, -120, 70, "FIRED ONCE BEFORE", W("p06", "once"), WHITE), lab(DNIPRO, 90, -60, "NOVEMBER 2024", W("p06", "november"), YELLOW)])
a, b = S("p07"), W("p07", "but")
RGD("c1-flash", a, b, [(offp(LAU, 69, -71), 600), (offp(LAU, 69, -71), 440)], step=2.4, tag="REAL DATA", source=SRC_A12, countryLabels=[cl("643", "RUSSIA", AMBER)], **FIX("MINUTE THREE", "THE FLASH AGAIN"),
    cities=[mk(LAU, "ISKANDER LAUNCHER (SIM)", a, AMBER, "base", 8), mk(TGT, "THE FLASH: MINUTE THREE", a, RED, "target", 9)], labels=[lab(TGT, -50, 40, "A SMALLER MISSILE", W("p07", "smaller"), WHITE)])
a, b = b, S("p08")
RGD("c1-never", a, b, [([30.0, 49.5], 1700), ([32.0, 49.5], 1300)], step=2.6, tag="REAL DATA", source=SRC_A16, countryLabels=[cl("804", "UKRAINE", TEAL)], **FIX("2024 TO 2026", "REAL DATA"),
    cities=[mk(DNIPRO, "FLOWN BEFORE: DNIPRO", a, AMBER, "dot", 8), mk(LVIV, "FLOWN BEFORE: LVIV", a, AMBER, "dot", 8), mk(TGT, "NEVER USED: NUCLEAR", W("p07", "nobody"), RED, "target", 9)],
    labels=[lab([31.0, 47.0], 0, 0, "THE SAME LOGIC", W("p07", "same"), YELLOW)])
a, b = S("p08"), W("p08", "nuclear")
stamp("c1-doc", a, b, "NEW NUCLEAR DOCTRINE", "approved two days before the Dnipro strike", WHITE, "REAL DATA", source=SRC_A17)
a, b = b, W("p08", "the", 2)
RGD("c1-crit", a, b, [([36.0, 54.0], 2200), ([38.0, 54.5], 1700), ([40.0, 55.0], 1300)], step=3.0, tag="REAL DATA", source=SRC_A17, countryLabels=[cl("643", "RUSSIA", AMBER), cl("804", "UKRAINE", TEAL)], **FIX("NOV 2024", "NEW DOCTRINE"),
    lines=[ln([34.0, 50.0], [36.5, 53.5], W("p08", "conventional"), W("p08", "conventional") + 1.5, WHITE, "CONVENTIONAL ATTACK", True, 3)],
    cities=[mk(MOSCOW, "MOSCOW", a, AMBER, "dot", 8)], labels=[lab(MOSCOW, -400, -200, "NUCLEAR USE MAY BE CONSIDERED", W("p08", "considered"), YELLOW), lab(MOSCOW, 300, -300, "A \"CRITICAL THREAT\"", W("p08", "critical"), RED), lab(MOSCOW, 250, 250, "SOVEREIGNTY", W("p08", "sovereignty"), WHITE)])
a, b = b, W("p08", "under")
add(id="c1-old", type="text", start=round(a, 3), end=round(b, 3), tag="REAL DATA", lines=["OLD DOCTRINE", "a threat to the state's existence"], source=SRC_A17)
a, b = b, W("p08", "and")
RGD("c1-joint", a, b, [([14.0, 52.0], 3600), ([24.0, 51.0], 2800)], step=2.6, tag="REAL DATA", source=SRC_A17, countryLabels=[cl("804", "UKRAINE", TEAL), cl("643", "RUSSIA", AMBER)], **FIX("NEW TEXT", "NEW DOCTRINE"),
    lines=[ln([8.0, 51.0], [24.0, 50.0], W("p08", "backed"), W("p08", "backed") + 1.5, BLUE, "NUCLEAR POWER BEHIND IT", True, 3)],
    labels=[lab([20.0, 46.5], 0, 0, "NON-NUCLEAR STATE", W("p08", "non-nuclear"), TEAL), lab([8.0, 56.0], 0, 0, "COUNTS AS A JOINT ATTACK", W("p08", "joint"), YELLOW)])
a, b = b, S("p09")
RGD("c1-bloc", a, b, [([22.0, 55.0], 3800), ([22.0, 53.0], 3000)], step=2.6, tag="REAL DATA", source=SRC_A17, countryLabels=[cl("616", "POLAND", BLUE), cl("643", "RUSSIA", AMBER), cl("276", "GERMANY", BLUE)], **FIX("NEW TEXT", "NEW DOCTRINE"),
    lines=[ln(WARSAW, MOSCOW, W("p08", "one"), W("p08", "one") + 1.5, WHITE, "ONE MEMBER", True, 3)],
    labels=[lab([28.0, 63.0], 0, 0, "ONE MEMBER ATTACKS", W("p08", "member"), BLUE), lab([28.0, 60.0], 0, 0, "= THE WHOLE BLOC", W("p08", "whole"), YELLOW)])
a, b = S("p09"), W("p09", "russia's")
RGD("c1-howmany", a, b, [([36.0, 56.0], 4200), ([36.0, 54.0], 3000)], step=2.2, tag="REAL DATA", source=SRC_A10, countryLabels=[cl("643", "RUSSIA", AMBER)], **FIX("2026", "REAL DATA"),
    labels=[lab([60.0, 52.0], 0, 0, "HOW MANY WARHEADS?", W("p09", "warheads"), YELLOW)])
a, b = b, W("p09", "by")
num("c1-num", a, b, "1,000 TO 2,000", "RUSSIA'S NON-STRATEGIC WARHEADS", "US government estimates", WHITE, "REAL DATA", source=SRC_A10)
a, b = b, W("p09", "the", 2)
RGD("c1-range-a", a, b, [(offp(LAU, 0, 0), 700), (offp(LAU, 80, -20), 1000)], step=2.4, tag="REAL DATA", source=SRC_A12, **FIX("2026", "REAL DATA"),
    cities=[mk(LAU, "ISKANDER-M (SHORT-RANGE)", a, AMBER, "base", 8)], labels=[lab(LAU, 120, 90, "SHORT-RANGE MISSILES", W("p09", "short-range"), WHITE), lab(LAU, 130, 130, "1,000 TO 2,000: US ESTIMATES", W("p09", "government"), YELLOW)])
a, b = b, S("p10")
RGD("c1-range-b", a, b, [(offp(LAU, 50, -250), 1300), (offp(LAU, 0, -280), 1900), (offp(LAU, -60, -250), 1600)], step=3.4, tag="REAL DATA", source=SRC_A12, countryLabels=[cl("804", "UKRAINE", TEAL)], **FIX("2026", "REAL DATA"),
    rings=[rg(LAU, 500, W("p09", "five"), AMBER, "ABOUT 500 KM", True)], cities=[mk(LAU, "ISKANDER-M", a, AMBER, "base", 8)],
    labels=[lab(LAU, -420, 250, "THE CARRIER NAMED MOST OFTEN", W("p09", "carrier"), YELLOW)])
a, b = S("p10"), W("p10", "new")
GL("c1-notreaty", a, b, [(a, 52, 30, 500), (b, 52, 20, 700)], tag="REAL DATA", source=SRC_B10, highlight=[{"iso": "643", "color": AMBER}, {"iso": "840", "color": BLUE}],
   markers=[mk(MOSCOW, "RUSSIA", a, AMBER, "dot", 8), mk(WASH, "UNITED STATES", a, BLUE, "dot", 8)], **FIX("2026", "NO TREATY LIMITS"))
a, b = b, S("p11")
stamp("c1-start", a, b, "5 FEB 2026", "NEW START EXPIRED", WHITE, "REAL DATA", source=SRC_B10)
a, b = S("p11"), S("p12")
RGD("c1-close", a, b, [([22.0, 50.0], 3600), ([10.0, 52.0], 4800)], step=2.2, tag="REAL DATA", countryLabels=[cl("643", "RUSSIA", AMBER)], **FIX("2026", "REAL DATA"),
    labels=[lab([10.0, 47.0], 0, 0, "HOW CLOSE HAVE WE COME?", W("p11", "close"), YELLOW)])

# ================================================================== Chapter 02 [REAL HISTORY]
a = chapter("c2-card", S("p12"), 3.7, "CHAPTER 02", "How close, how fast", "REAL HISTORY")
b = W("p12", "by")
ALARM = [[-100.0, 45.0], [-95.0, 40.0], [-105.0, 48.0], [-90.0, 35.0], [-110.0, 42.0]]
t_l, t_f = W("p12", "launch"), W("p12", "four")
GL("c2-alarm", a, b, [(a, 48, -10, 420), (a + 3.0, 52, 15, 700), (b, 54, 33, 1100)], tag="REAL HISTORY", source=SRC_B3, highlight=[{"iso": "643", "color": AMBER}, {"iso": "840", "color": BLUE}],
   arcs=[arc(ALARM[0], MOSCOW, t_l, t_l + 2.0, WHITE, 3, 0.2)] + [arc(p, MOSCOW, t_f + 0.2 * i, t_f + 1.8 + 0.2 * i, WHITE, 2.5, 0.2) for i, p in enumerate(ALARM[1:])],
   markers=[mk(MOSCOW, "MOSCOW", a, AMBER, "dot", 8), mk([-100.0, 41.0], "REPORTED LAUNCH", t_l, WHITE, "dot", 8)], **FIX("26 SEP 1983", "REAL EVENT"))
a, b = b, W("p12", "our")
RGD("c2-petrov", a, b, [(offp(SERP, 120, 40), 700), (offp(SERP, 0, 0), 330), (offp(SERP, -60, -20), 520)], step=3.2, tag="REAL HISTORY", source=SRC_B3, countryLabels=[cl("643", "RUSSIA", AMBER)], **FIX("26 SEP 1983", "REAL EVENT"),
    cities=[mk(SERP, "SERPUKHOV-15 (EARLY WARNING)", a, AMBER, "base", 9), mk(MOSCOW, "MOSCOW", a, WHITE, "dot", 7)],
    labels=[lab(SERP, -110, 45, "DUTY OFFICER PETROV", W("p12", "petrov"), WHITE), lab(SERP, 100, -60, "A FALSE ALARM (ONE ACCOUNT)", W("p12", "false"), YELLOW), lab(SERP, -100, -80, "ACCOUNTS DIFFER ON THE REPORT", W("p12", "accounts"), WHITE)])
a, b = b, W("p12", "iskander")
GL("c2-clue", a, b, [(a, 50, -30, 520), (b, 52, 0, 780)], tag="REAL HISTORY", source=SRC_B3, highlight=[{"iso": "643", "color": AMBER}, {"iso": "840", "color": BLUE}],
   arcs=[arc(p, MOSCOW, a + 0.2 * i, a + 2.2 + 0.2 * i, WHITE, 2.5, 0.2) for i, p in enumerate(ALARM)],
   markers=[mk(MOSCOW, "MOSCOW", a, AMBER, "dot", 8), mk([-30.0, 52.0], "A FEW MISSILES: A CLUE", W("p12", "clue"), YELLOW, "dot", 8)], **FIX("26 SEP 1983", "REAL EVENT"))
a, b = b, S("p13")
RGD("c2-iskander", a, b, [(offp(LAU, 69, -71), 520), (offp(LAU, 69, -71), 400)], step=3.4, legend=LEGU, **cd(a, b, a + 0.3, b - 0.3, 180, "ISKANDER FLIGHT"),
    ships=[fly(a, b, LAU, TGT, a + 0.3, b - 0.3, "ONE MISSILE", 24, RED, "pla")], cities=[mk(LAU, "LAUNCHER (SIM)", a, AMBER, "base", 8), mk(TGT, "TARGET (SIM)", a, RED, "target", 8)],
    labels=[lab(TGT, -80, 60, "ONE MISSILE", W("p12", "one", 2), WHITE), lab(TGT, -70, 35, "THREE MINUTES", W("p12", "three"), YELLOW), lab(TGT, -90, 5, "NOTHING TO COMPARE IT WITH", W("p12", "nothing"), RED)])
a, b = S("p13"), W("p13", "putin")
stamp("c2-sep22", a, b, "21 SEP 2022", "PUTIN'S ADDRESS", WHITE, "REAL HISTORY", source=SRC_B5)
a, b = b, W("p13", "two")
RGD("c2-bluff", a, b, [([37.6, 56.0], 2000), ([37.6, 55.5], 1300)], step=2.6, tag="REAL HISTORY", source=SRC_B5, countryLabels=[cl("643", "RUSSIA", AMBER)], **FIX("21 SEP 2022", "REAL EVENT"),
    caption="\"All the means at our disposal.\" \"Not a bluff.\"", cities=[mk(MOSCOW, "MOSCOW", a, AMBER, "target", 8)],
    labels=[lab(MOSCOW, -450, 150, "ALL THE MEANS AT OUR DISPOSAL", W("p13", "means"), WHITE), lab(MOSCOW, 400, -150, "\"NOT A BLUFF\"", W("p13", "bluff"), YELLOW)])
a, b = b, S("p14")
RGD("c2-armageddon", a, b, [([-80.0, 32.0], 4800), ([-80.0, 32.0], 4000)], step=2.6, tag="REAL HISTORY", source=SRC_B5, countryLabels=[cl("840", "UNITED STATES", BLUE), cl("192", "CUBA", AMBER)], **FIX("OCT 2022", "REAL EVENT"),
    cities=[mk([-82.4, 23.1], "CUBA, OCT 1962", a, AMBER, "dot", 8), mk(WASH, "WASHINGTON", a, BLUE, "dot", 8)],
    labels=[lab([-72.0, 24.0], 0, 0, "TWO WEEKS LATER", W("p13", "weeks"), WHITE), lab([-72.0, 33.0], 0, 0, "BIDEN: \"ARMAGEDDON\"", W("p13", "armageddon"), YELLOW), lab([-90.0, 20.0], 0, 0, "NOT SINCE CUBA", W("p13", "cuban"), WHITE)])
a, b = S("p14"), W("p14", "in")
RGD("c2-chan1", a, b, [([-20.0, 48.0], 10500), ([-20.0, 48.0], 9600), ([-18.0, 49.0], 10200)], step=3.4, tag="REAL HISTORY", source=SRC_B6, **FIX("OCT 2022", "REAL EVENT"), highlight=[hl("643", AMBER, 0.08), hl("840", BLUE, 0.08)],
    lines=[ln(WASH, MOSCOW, W("p14", "calls"), W("p14", "calls") + 2.0, WHITE, "CALLS", True, 3)], cities=[mk(WASH, "WASHINGTON", a, BLUE, "target", 8), mk(MOSCOW, "MOSCOW", a, AMBER, "target", 8)],
    labels=[lab([-20.0, 58.0], 0, 0, "THE CHANNELS OPENED", W("p14", "channels"), YELLOW), lab([-50.0, 36.0], 0, 0, "DEFENSE MINISTERS", W("p14", "ministers"), WHITE), lab([0.0, 36.0], 0, 0, "AND GENERALS", W("p14", "generals"), WHITE)])
a, b = b, W("p14", "warned")
RGD("c2-ankara", a, b, [([10.0, 45.0], 6200), (ANKARA, 2400), (offp(ANKARA, 0, 250), 1500)], step=3.0, tag="REAL HISTORY", source=SRC_B6, **FIX("14 NOV 2022", "REAL EVENT"), highlight=[hl("792", WHITE, 0.08), hl("643", AMBER, 0.06)],
    cities=[mk(ANKARA, "ANKARA", a, WHITE, "target", 9)], labels=[lab(ANKARA, -400, 200, "14 NOV 2022", W("p14", "fourteenth"), YELLOW), lab(ANKARA, 350, -150, "THE HEAD OF THE CIA", W("p14", "cia"), BLUE)])
a, b = b, W("p14", "our")
RGD("c2-warned", a, b, [([35.0, 47.5], 5200), ([35.0, 47.5], 4800)], step=3.0, tag="REAL HISTORY", source=SRC_B6, **FIX("14 NOV 2022", "REAL EVENT"), highlight=[hl("792", WHITE, 0.08), hl("643", AMBER, 0.08)],
    lines=[ln(ANKARA, MOSCOW, W("p14", "warned"), W("p14", "warned") + 2.0, WHITE, "WARNED AGAINST NUCLEAR USE", True, 3)], cities=[mk(ANKARA, "ANKARA", a, WHITE, "target", 8), mk(MOSCOW, "MOSCOW", a, AMBER, "target", 8)],
    labels=[lab([38.0, 44.0], 0, 0, "RUSSIA'S INTELLIGENCE CHIEF", W("p14", "foreign"), AMBER)])
a, b = b, S("p15")
RGD("c2-hours", a, b, [([30.0, 50.5], 2400), ([32.0, 50.0], 1700)], step=3.2, legend=LEGU, **FIX("T+03:00", "FIRST STRIKE LANDED"),
    cities=[mk(TGT, "FIRST STRIKE: LANDED", a, RED, "target", 9)], labels=[lab([26.0, 47.5], 0, 0, "CHANNELS MUST WORK IN HOURS", W("p14", "hours"), YELLOW), lab([26.0, 46.0], 0, 0, "NOT WEEKS", W("p14", "weeks"), WHITE)])
a, b = S("p15"), W("p15", "from")
stamp("c2-split", a, b, "2022", "NAMED EXPERTS SPLIT", WHITE, "REAL HISTORY", source=SRC_A27)
a, b = b, W("p15", "if")
add(id="c2-odds", type="bars", start=round(a, 3), end=round(b, 3), tag="REAL HISTORY", title="RUSSIAN NUCLEAR USE: EXPERT ESTIMATES, 2022", sub="if Putin faced devastating defeat", source=SRC_A27,
    bars=[{"label": "ONE OR TWO PERCENT", "value": 2, "display": "1 TO 2%", "color": TEAL}, {"label": "MORE LIKELY THAN NOT", "value": 51, "display": "OVER 50%", "color": RED}])
a, b = b, S("p16")
RGD("c2-notfc", a, b, [([32.0, 49.0], 1900), ([33.0, 49.5], 1400)], step=2.4, legend=LEGU, **FIX("NO DATE", "SIMULATED"),
    labels=[lab([32.0, 48.5], 0, 0, "IF PUTIN FACED DEFEAT", W("p15", "putin"), WHITE), lab([32.0, 47.5], 0, 0, "A SIMULATION", W("p15", "simulation"), RED), lab([32.0, 46.8], 0, 0, "NOT A FORECAST", W("p15", "forecast"), YELLOW)])
a, b = S("p16"), S("p17")
RGD("c2-first", a, b, [([37.0, 50.5], 900), (offp(LAU, 20, -30), 520)], step=2.6, legend=LEGU, **FIX("T+00:00", "MINUTE ZERO"),
    cities=[mk(KHARKIV, "KHARKIV", a, WHITE, "dot", 7), mk(BELGOROD, "BELGOROD", a, WHITE, "dot", 7)], labels=[lab(LAU, -90, -70, "THE FIRST STRIKE: HOW?", W("p16", "first"), YELLOW)])

# ================================================================== Chapter 03 [SIMULATION]
a = chapter("c3-card", S("p17"), 3.7, "CHAPTER 03", "Minute zero", "SIMULATION")
b = S("p18")
RGD("c3-zero", a, b, [(offp(LAU, 30, 10), 620), (offp(LAU, 0, -5), 380)], step=2.6, legend=LEGU, **FIX("T+00:00", "MINUTE ZERO"),
    cities=[mk(LAU, "ISKANDER-M BRIGADE (SIM)", a, AMBER, "base", 9), mk(BELGOROD, "BELGOROD", a, WHITE, "dot", 7)],
    labels=[lab(LAU, 80, -50, "THE DATE IS INVENTED", W("p17", "invented"), YELLOW), lab(LAU, 100, -80, "NO REAL EVENT BEHIND IT", W("p17", "event"), WHITE)])
a, b = b, W("p18", "at")
RGD("c3-fires", a, b, [(offp(LAU, 20, -40), 620), (offp(TGT, -25, 30), 460)], step=3.2, legend=LEGU, **cd(a, b, F1_T0, F1_T1, 180, "SINCE LAUNCH"),
    ships=[fly(a, b, LAU, TGT, F1_T0, F1_T1, "ONE MISSILE", 24, RED, "pla")], lines=[ln(LAU, TGT, W("p18", "seventy-three"), W("p18", "seventy-three") + 1.4, WHITE, "173 KM", True, 3)],
    cities=[mk(LAU, "ISKANDER-M BRIGADE (SIM)", a, AMBER, "base", 8)], labels=[lab(LAU, 110, 60, "ONE NUCLEAR-ARMED MISSILE", W("p18", "nuclear-armed"), RED)])
a, b = b, W("p18", "both")
RGD("c3-hub", a, b, [(offp(TGT, -15, 15), 420), (offp(TGT, 0, 0), 250)], step=2.8, legend=LEGU, **cd(a, b, F1_T0, F1_T1, 180, "SINCE LAUNCH"),
    ships=[fly(a, b, LAU, TGT, F1_T0, F1_T1, "ONE MISSILE", 24, RED, "pla")],
    cities=[mk(TGT, "BRIGADE LOGISTICS HUB (SIM)", W("p18", "hub"), TEAL, "target", 9), mk(KUPIANSK, "KUPIANSK", a, WHITE, "dot", 6), mk(IZIUM, "IZIUM", a, WHITE, "dot", 6)],
    labels=[lab(TGT, 40, -30, "OPEN FARMLAND", W("p18", "farmland"), WHITE), lab(TGT, -60, 40, "EASTERN KHARKIV REGION", W("p18", "kharkiv"), YELLOW)])
a, b = b, S("p19")
RGD("c3-both", a, b, [(offp(TGT, -15, 15), 280), (offp(TGT, -45, 40), 420), (offp(TGT, -20, 20), 330)], step=3.0, legend=LEGU, source=SRC_A28, **cd(a, b, F1_T0, F1_T1, 180, "SINCE LAUNCH"),
    ships=[fly(a, b, LAU, TGT, F1_T0, F1_T1, "ONE MISSILE", 24, RED, "pla")], cities=[mk(TGT, "LOGISTICS HUB (SIM)", a, TEAL, "target", 9)],
    labels=[lab(TGT, 50, 20, "BOTH LOCATIONS: SIMULATED", W("p18", "simulated"), YELLOW), lab(TGT, 50, -10, "CFR BATTLEFIELD-WEAPON CASE", W("p18", "battlefield-weapon"), WHITE)])
a, b = S("p19"), F1_T1
RGD("c3-flight", a, b, [(offp(TGT, -20, 20), 330), (offp(TGT, -6, 6), 200)], step=2.2, legend=LEGU, **cd(a, b, F1_T0, F1_T1, 180, "SINCE LAUNCH"),
    ships=[fly(a, b, LAU, TGT, F1_T0, F1_T1, "ONE MISSILE", 24, RED, "pla")], cities=[mk(TGT, "LOGISTICS HUB (SIM)", a, TEAL, "target", 9)],
    labels=[lab(TGT, -30, 20, "FLIGHT TIME: 3 MINUTES", W("p19", "three"), YELLOW)])
a, b = b, W("p19", "no")
CT("c3-flash", a, b, "kharkiv-farmland", GZ, [(offp(GZ, 0, -1.0), 28), (offp(GZ, 0, -1.0), 18), (offp(GZ, 0, -1.0), 26)], step=2.2, flash=a + 0.1, **CKU(a, a, 3, "MINUTE THREE"),
   rings=[rkf("fire", a + 0.4), rkf("p20", a + 1.0), rkf("p5", a + 1.7)], labels=[lab(GZ, -6, 4, "ONE WARHEAD, IN THE AIR", a + 0.5, WHITE), lab(GZ, 6, -4, "10 KT: OUR ASSUMPTION", W("p19", "ten"), RED)])
a, b = b, W("p19", "nagasaki")
CT("c3-ours", a, b, "kharkiv-farmland", GZ, [(offp(GZ, 0, -1.5), 26), (offp(GZ, 0, -1.5), 40)], step=3.0, **CKU(a, a, 3, "MINUTE THREE") if False else CKU(a, a, 3.1, "MINUTE THREE"),
   rings=[rkf("fire", a - 1), rkf("p20", a - 1), rkf("p5", a - 1), rkf("p1", a + 2.0)], labels=[lab(GZ, -8, 5, "NO OFFICIAL YIELD EXISTS", W("p19", "official"), WHITE), lab(GZ, 9, -5, "THE NUMBER IS OURS", W("p19", "ours"), YELLOW)])
a, b = b, S("p20")
add(id="c3-bars", type="bars", start=round(a, 3), end=round(b, 3), tag="SIMULATION", title="YIELD: OURS VERSUS NAGASAKI", sub="kilotons", source="Scenario assumption; NUKEMAP",
    bars=[{"label": "THIS SIMULATION (ASSUMED)", "value": 10, "display": "10 KT", "color": RED}, {"label": "NAGASAKI, 1945", "value": 21, "display": "ABOUT 21 KT", "color": WHITE}])
a, b = S("p20"), W("p20", "about")
RGD("c3-ukr", a, b, [([31.0, 49.0], 1500), ([32.0, 49.0], 1100)], step=2.6, tag="REAL DATA", source=SRC_A34, countryLabels=[cl("804", "UKRAINE", TEAL)], **FIX("1991 TO 1996", "REAL DATA"),
    labels=[lab([31.0, 46.5], 0, 0, "UKRAINE: NO NUCLEAR ANSWER", W("p20", "answer"), YELLOW)])
a, b = b, W("p20", "and")
num("c3-1900", a, b, "1,900", "STRATEGIC WARHEADS GIVEN UP, 1991", "Ukraine", WHITE, "REAL DATA", source=SRC_A34)
a, b = b, S("p21")
RGD("c3-1996", a, b, [([34.0, 52.5], 2200), ([34.0, 52.5], 2900)], step=3.0, tag="REAL DATA", source=SRC_A34, countryLabels=[cl("804", "UKRAINE", TEAL), cl("643", "RUSSIA", AMBER)], **FIX("JUN 1996", "REAL EVENT"),
    ships=[fly(a, b, KYIV, MOSCOW, a + 0.3, a + 4.8, "THE LAST WARHEAD", 22, WHITE, "pla")], cities=[mk(KYIV, "KYIV", a, TEAL, "dot", 7), mk(MOSCOW, "MOSCOW", a, AMBER, "dot", 7)],
    labels=[lab([34.0, 47.0], 0, 0, "JUNE 1996", W("p20", "june"), YELLOW), lab([36.0, 58.0], 0, 0, "ANY ANSWER: SOMEWHERE ELSE", W("p20", "somewhere"), WHITE)])
a, b = S("p21"), W("p21", "president")
RGD("c3-lines", a, b, [([14.0, 52.0], 4200), ([20.0, 51.0], 3400)], step=3.0, tag="REAL DATA", source=SRC_A25, legend=LEG, **FIX("2022", "REAL DATA"),
    caption="White House, 2022: nuclear use would bring a \"decisive\" response", countryLabels=[cl("804", "UKRAINE", TEAL), cl("276", "GERMANY", BLUE)],
    labels=[lab([14.0, 60.0], 0, 0, "THE WEST'S PUBLIC LINES", W("p21", "lines"), YELLOW), lab([14.0, 57.5], 0, 0, "A \"DECISIVE\" RESPONSE", W("p21", "decisive"), WHITE)])
a, b = b, W("p21", "ukraine")
RGD("c3-biden", a, b, [([24.0, 50.5], 2500), ([22.0, 51.0], 3200)], step=3.0, tag="REAL DATA", source=SRC_A25, legend=LEG, **FIX("2022", "REAL DATA"),
    caption="President Biden, 2022: any use \"completely unacceptable\"", countryLabels=[cl("804", "UKRAINE", TEAL), cl("616", "POLAND", BLUE)],
    labels=[lab([30.0, 56.5], 0, 0, "ANY USE, ANY SCALE", W("p21", "any"), WHITE), lab([30.0, 55.0], 0, 0, "\"COMPLETELY UNACCEPTABLE\"", W("p21", "completely"), RED)])
a, b = b, W("p21", "most")
RGD("c3-nato", a, b, [([25.0, 49.5], 1500), ([27.0, 49.5], 1100)], step=2.6, tag="REAL DATA", source=SRC_A25, legend=LEG, countryLabels=[cl("804", "UKRAINE", TEAL), cl("616", "POLAND", BLUE), cl("642", "ROMANIA", BLUE)], **FIX("2022", "REAL DATA"),
    labels=[lab([32.0, 46.5], 0, 0, "NOT A NATO MEMBER", W("p21", "not"), YELLOW), lab([32.0, 45.8], 0, 0, "ARTICLE 5: NOT DIRECT", W("p21", "article"), WHITE)])
a, b = b, S("p22")
RGD("c3-tanks", a, b, [([22.0, 52.0], 3500), ([24.0, 50.0], 2600)], step=2.6, tag="REAL DATA", source=SRC_A25, legend=LEG, **FIX("2022", "REAL DATA"),
    labels=[lab([18.0, 58.0], 0, 0, "MOST THINK TANKS, 2022:", W("p21", "tanks"), WHITE), lab([18.0, 56.5], 0, 0, "DO NOT ANSWER IN KIND", W("p21", "answer"), YELLOW)])
a, b = S("p22"), S("p23")
RGD("c3-five", a, b, [([28.0, 50.0], 2600), ([28.0, 50.0], 1800)], step=2.2, legend=LEG, **FIX("HOUR 00", "FIVE HOURS TO DECIDE"),
    cities=[mk(TGT, "FIRST STRIKE", a, RED, "target", 8)], labels=[lab([20.0, 56.0], 0, 0, "WHAT DOES NATO DO?", W("p22", "nato"), YELLOW), lab([36.0, 45.5], 0, 0, "FIVE HOURS", W("p22", "five"), WHITE)])

# ================================================================== Chapter 04 [SIMULATION]
JL0, JI = W("p23", "launch"), W("p24", "answer")
O3_T0, O3_T1 = W("p25", "leaves"), W("p25", "first")
T4_0, T4_1 = W("p26", "fires"), W("p26", "explodes")
a = chapter("c4-card", S("p23"), 3.7, "CHAPTER 04", "Hour by hour", "SIMULATION")
b = W("p23", "and")
RGD("c4-opts", a, b, [([30.0, 48.0], 2400), ([32.0, 49.0], 1900)], step=2.4, legend=LEG, **FIX("HOUR 05", "SIMULATED"),
    cities=[mk(KURSK, "RUSSIAN FORCES", a, AMBER, "base", 8)], labels=[lab([30.0, 53.5], 0, 0, "PUBLISHED OPTION", W("p23", "options"), WHITE), lab([30.0, 52.2], 0, 0, "CONVENTIONAL ATTACK", W("p23", "conventional"), BLUE)])
a, b = b, W("p23", "our")
RGD("c4-cnas", a, b, [([28.0, 52.0], 2600), ([26.0, 52.5], 2000), ([30.0, 52.0], 2400)], step=3.2, legend=LEG, tag="REAL DATA", source=SRC_A26, **FIX("2022", "A CNAS ANALYST"),
    caption="CNAS, 2022: answering in kind is \"clearly unwise\"", countryLabels=[cl("804", "UKRAINE", TEAL), cl("643", "RUSSIA", AMBER)],
    labels=[lab([20.0, 58.5], 0, 0, "A CNAS ANALYST, 2022", W("p23", "cnas"), WHITE), lab([20.0, 57.2], 0, 0, "ANSWERING IN KIND", W("p23", "answering"), YELLOW), lab([20.0, 55.9], 0, 0, "\"CLEARLY UNWISE\"", W("p23", "unwise"), RED)])
a, b = b, JL0
RGD("c4-twelve", a, b, [([31.0, 47.0], 2500), ([32.0, 47.5], 2300)], step=2.6, legend=LEG, **FIX("HOUR 05", "SIMULATED"),
    cities=[mk(BSEA, "BLACK SEA (SIM)", a, BLUE, "base", 9), mk([26.0, 45.0], "ROMANIA", a, BLUE, "base", 8), mk(KURSK, "BRIGADE BASE (SIM)", a, AMBER, "target", 8)],
    labels=[lab([38.0, 44.5], 0, 0, "12 CRUISE MISSILES", W("p23", "twelve"), WHITE), lab([38.0, 43.4], 0, 0, "ASSUMED: JASSM-CLASS", W("p23", "jassm-class"), YELLOW)])
a, b = b, S("p24")
RGD("c4-launch", a, b, [([31.0, 47.0], 2700), ([32.0, 47.5], 2450), ([33.0, 48.0], 2200)], step=3.0, legend=LEG, **cd(a, b, JL0, JI, 3882, "FLIGHT, HOUR 5"),
    ships=swarm(a, b, BSEA, KURSK, JL0, JI), cities=[mk(BSEA, "BLACK SEA", a, BLUE, "base", 8), mk([26.0, 45.0], "ROMANIA", a, BLUE, "base", 8), mk(KURSK, "HOME BASE (SIM)", a, AMBER, "target", 9)],
    labels=[lab(KURSK, -300, -250, "ISKANDER BRIGADE HOME BASE", W("p23", "home"), AMBER), lab(KURSK, -300, -330, "RUSSIA'S KURSK REGION", W("p23", "kursk"), WHITE)])
a, b = b, JI
RGD("c4-km", a, b, [([34.0, 48.0], 1300), ([35.0, 49.5], 1000)], step=2.2, legend=LEG, **cd(a, b, JL0, JI, 3882, "FLIGHT, HOUR 5"),
    ships=swarm(a, b, BSEA, KURSK, JL0, JI), lines=[ln(BSEA, KURSK, W("p24", "nine"), W("p24", "nine") + 1.6, WHITE, "ABOUT 920 KM", True, 3)], cities=[mk(KURSK, "HOME BASE (SIM)", a, AMBER, "target", 9)],
    labels=[lab(BSEA, 250, -60, "65 MINUTES", W("p24", "sixty-five"), YELLOW)])
a, b = b, S("p25")
RGD("c4-hit", a, b, [(offp(KURSK, -40, -110), 560), (offp(KURSK, 0, 0), 320), (offp(KURSK, 40, 10), 440)], step=3.0, legend=LEG, **FIX("HOUR 06", "65 MINUTES AFTER LAUNCH"),
    rings=[rg(KURSK, 14, a + 0.1, RED, "12 MISSILES HIT", False)], cities=[mk(KURSK, "IRSKANDER BASE (SIM)".replace("IRSKANDER", "ISKANDER"), a, AMBER, "target", 9), mk(KURSKC, "KURSK (CITY)", a, WHITE, "dot", 7)],
    labels=[lab(KURSK, -150, 90, "THE LAUNCHING UNIT", W("p24", "launching"), WHITE), lab(KURSK, 150, 90, "NOT A CITY", W("p24", "city"), YELLOW), lab(KURSK, 150, -70, "NO NUCLEAR WEAPON USED", W("p24", "nuclear"), BLUE), lab(KURSK, -150, -70, "OUR CHOICE", W("p24", "choice"), YELLOW)])
a, b = S("p25"), O3_T0
RGD("c4-h14", a, b, [([28.0, 52.0], 2500), ([30.0, 53.0], 1900)], step=2.4, legend=LEG, **FIX("HOUR 14", "SIMULATED"),
    cities=[mk(KURSK, "HOUR 5: NATO STRIKE", a, BLUE, "target", 8)], labels=[lab([24.0, 56.5], 0, 0, "HOUR 14", W("p25", "fourteen"), YELLOW), lab([24.0, 55.3], 0, 0, "RUSSIA ANSWERS THE ANSWER", W("p25", "answers"), RED)])
a, b = b, W("p25", "aimed")
RGD("c4-krychau", a, b, [(offp(KRY, -40, -30), 900), (offp(KRY, -150, -60), 1000), (offp(KRY, -250, -100), 1150)], step=3.2, legend=LEG, **cd(a, b, O3_T0, O3_T1, 360, "SINCE LAUNCH"),
    ships=[fly(a, b, KRY, RZE, O3_T0, O3_T1, "ORESHNIK", 26, RED, "pla")], countryLabels=[cl("112", "BELARUS", AMBER)],
    cities=[mk(KRY, "KRYCHAU, BELARUS", a, AMBER, "base", 9)], labels=[lab(KRY, 120, -90, "ONE REPORT: LAUNCHER SITE", W("p25", "report"), WHITE), lab(KRY, 120, -140, "CONVENTIONAL WARHEADS", W("p25", "conventional"), YELLOW)])
a, b = b, W("p25", "seven")
RGD("c4-rzeszow", a, b, [(offp(RZE, 300, 150), 1150), (offp(RZE, 100, 50), 700), (offp(RZE, 20, 10), 520)], step=3.0, legend=LEG, **cd(a, b, O3_T0, O3_T1, 360, "SINCE LAUNCH"),
    ships=[fly(a, b, KRY, RZE, O3_T0, O3_T1, "ORESHNIK", 26, RED, "pla")], countryLabels=[cl("616", "POLAND", BLUE)],
    cities=[mk(RZE, "RZESZOW-JASIONKA AIRPORT", W("p25", "rzeszow-jasionka"), BLUE, "target", 9), mk(LVIV, "LVIV", a, WHITE, "dot", 6)], labels=[lab(RZE, -80, -70, "AID HUB FOR UKRAINE", W("p25", "aid"), YELLOW)])
a, b = b, W("p25", "this")
RGD("c4-776", a, b, [(offp(RZE, 325, 170), 1150), (offp(RZE, 325, 170), 1000)], step=2.2, legend=LEG, **cd(a, b, O3_T0, O3_T1, 360, "SINCE LAUNCH"),
    ships=[fly(a, b, KRY, RZE, O3_T0, O3_T1, "ORESHNIK", 26, RED, "pla")], lines=[ln(KRY, RZE, a + 0.1, a + 1.5, WHITE, "776 KM", True, 3)],
    cities=[mk(KRY, "KRYCHAU", a, AMBER, "base", 8), mk(RZE, "RZESZOW", a, BLUE, "target", 8)], labels=[lab(KRY, -200, -200, "6 MINUTES", W("p25", "six"), YELLOW)])
a, b = b, S("p26")
RGD("c4-nato", a, b, [(offp(RZE, 60, 30), 800), (offp(RZE, 5, 3), 420)], step=2.2, legend=LEG, **cd(a, b, O3_T0, O3_T1, 360, "SINCE LAUNCH"),
    ships=[fly(a, b, KRY, RZE, O3_T0, O3_T1, "ORESHNIK", 26, RED, "pla")], rings=[rg(RZE, 10, O3_T1, RED, "IMPACT", False)], countryLabels=[cl("616", "POLAND", BLUE)],
    cities=[mk(RZE, "RZESZOW-JASIONKA", a, BLUE, "target", 9)], labels=[lab(RZE, 60, 55, "FIRST STRIKE ON NATO SOIL", W("p25", "first"), RED)])
a, b = S("p26"), T4_0
# vertical cut (s2): open already framed on the Norwegian Sea to the Baltic, with the sub, the flight line and the naval group
SHORT_SUB = fixt(a, b, dict(
    camera=keys_of(a, b, [("s", [15.5, 64.0], 1600), ("e", [15.5, 63.6], 1400)]),
    cities=[mk(SUBP, "US SUBMARINE (SIM)", None, BLUE, "sub", 9), mk(BALT, "BALTIC TARGET", None, RED, "target", 8)],
    ships=[ship([offp(BALT, -9, 3), offp(BALT, -5, 1)], a, b, "pla", AMBER, "RUSSIAN NAVAL GROUP", 22, t=a)],
    lines=[ln(SUBP, BALT, a, a + 0.1, RED, None, True, 3)],
    labels=[lab(SUBP, 20, 140, "NORWEGIAN SEA", a, WHITE), lab(BALT, -120, 250, "HOUR 24", a, YELLOW)]))
RGD("c4-sub", a, b, [(offp(SUBP, 400, -150), 2600), (offp(SUBP, 300, -200), 1900)], step=2.8, legend=LEG, countryLabels=[cl("578", "NORWAY", BLUE)], short=SHORT_SUB, **FIX("HOUR 24", "SIMULATED"),
    cities=[mk(SUBP, "US SUBMARINE (SIM)", a + 2.2, BLUE, "sub", 9)], labels=[lab(SUBP, -250, -300, "HOUR 24", W("p26", "twenty-four"), YELLOW), lab(SUBP, 150, 150, "NORWEGIAN SEA", W("p26", "norwegian"), WHITE)])
a, b = b, W("p26", "about")
RGD("c4-trident", a, b, [([10.0, 66.0], 2400), ([16.0, 64.0], 2100), ([22.0, 62.0], 1800)], step=3.2, legend=LEG, **cd(a, b, T4_0, T4_1, 450, "SINCE LAUNCH"),
    ships=[fly(a, b, SUBP, BALT, T4_0, T4_1, "TRIDENT II", 26, RED, "pla")], cities=[mk(SUBP, "US SUBMARINE (SIM)", a, BLUE, "sub", 8)],
    labels=[lab([12.0, 59.0], 0, 0, "ONE TRIDENT MISSILE", W("p26", "trident"), WHITE), lab([12.0, 57.6], 0, 0, "ONE W76-2 WARHEAD", W("p26", "w76-2"), YELLOW)])
a, b = b, W("p26", "target")
RGD("c4-kt", a, b, [([22.0, 62.0], 1700), ([25.0, 61.0], 1300)], step=2.8, legend=LEG, **cd(a, b, T4_0, T4_1, 450, "SINCE LAUNCH"),
    ships=[fly(a, b, SUBP, BALT, T4_0, T4_1, "TRIDENT II", 26, RED, "pla")], cities=[mk(HELSINKI, "HELSINKI", a, WHITE, "dot", 6), mk(TALLINN, "TALLINN", a, WHITE, "dot", 6)],
    labels=[lab([32.0, 57.5], 0, 0, "ABOUT 5 KILOTONS", W("p26", "five"), RED), lab([32.0, 56.3], 0, 0, "ABOUT 50 BUILT (ONE ESTIMATE)", W("p26", "fifty"), WHITE)])
a, b = b, T4_1
RGD("c4-baltic", a, b, [(offp(BALT, -150, 60), 800), (offp(BALT, 10, 0), 380), (offp(BALT, 60, -10), 300)], step=3.0, legend=LEG, **cd(a, b, T4_0, T4_1, 450, "SINCE LAUNCH"),
    ships=[fly(a, b, SUBP, BALT, T4_0, T4_1, "TRIDENT II", 26, RED, "pla"), ship([offp(BALT, -6, 2), offp(BALT, -3, 1)], a, b, "pla", AMBER, "RUSSIAN NAVAL GROUP (SIM)", 22, t=a), ship([offp(BALT, 3, -2), offp(BALT, 1, -1)], a, b, "pla", AMBER, None, 20, t=a),
           ship([offp(BALT, 0, 4), offp(BALT, 0, 2)], a, b, "pla", AMBER, None, 20, t=a)],
    cities=[mk(TALLINN, "TALLINN", a, WHITE, "dot", 6), mk(HELSINKI, "HELSINKI", a, WHITE, "dot", 6)], labels=[lab(BALT, 20, -45, "OPEN BALTIC", W("p26", "baltic"), WHITE), lab(BALT, -50, -50, "7.5 MINUTES AFTER LAUNCH", W("p26", "seven"), YELLOW)])
a, b = b, S("p27")
RG("c4-flash2", a, b, [(BALT, 330), (BALT, 240), (offp(BALT, 25, -5), 280)], step=2.4, legend=LEG, **CKU(a, a, 7.5, "SINCE LAUNCH"),
   burst=dict(at=BALT, t=a + 0.1, km=6, fade=5), countryLabels=[cl("233", "ESTONIA", BLUE), cl("246", "FINLAND", BLUE)],
   cities=[mk(TALLINN, "TALLINN", a, WHITE, "dot", 6), mk(HELSINKI, "HELSINKI", a, WHITE, "dot", 6), mk(BALT, "SECOND BURST (SIM)", a + 0.3, RED, "target", 9)],
   ships=[ship([offp(BALT, -9, 3), offp(BALT, -5, 1)], a, b, "pla", AMBER, "RUSSIAN NAVAL GROUP (SIM)", 22, t=a)],
   labels=[lab(BALT, 30, 20, "THE SECOND WARHEAD", a + 0.5, WHITE), lab(BALT, 30, -20, "OPEN WATER, AWAY FROM PEOPLE", W("p26", "away") , YELLOW), lab(BALT, -60, -25, "A SIGNAL", W("p26", "signal"), RED)],
   short=dict(countryLabels=[cl("246", "FINLAND", BLUE)], labels=fixt(a, b, dict(labels=[lab(BALT, 30, 20, "THE SECOND WARHEAD", a + 0.5, WHITE), lab(BALT, 30, -20, "OPEN WATER, AWAY FROM PEOPLE", W("p26", "away"), YELLOW), lab(BALT, 60, -75, "A SIGNAL", W("p26", "signal"), RED)]))["labels"]))


def FOUR(a, upto=4):
    d = [(TGT, "1: RUSSIA, NUCLEAR", RED), (KURSK, "2: NATO, CONVENTIONAL", BLUE), (RZE, "3: RUSSIA, ON NATO SOIL", AMBER), (BALT, "4: NATO, NUCLEAR", RED)]
    return [mk(p, t, a, c, "target", 9) for p, t, c in d[:upto]]


a, b = S("p27"), W("p27", "russia", 2)
RGD("c4-shape1", a, b, [([33.0, 51.5], 1500), ([30.0, 52.5], 2100)], step=2.6, legend=LEG, **FIX("HOUR 0 TO 5", "THE LADDER"),
    cities=[mk(TGT, "1: RUSSIA, NUCLEAR", W("p27", "goes"), RED, "target", 9), mk(KURSK, "2: NATO, CONVENTIONAL", W("p27", "answers"), BLUE, "target", 9)],
    lines=[ln(TGT, KURSK, W("p27", "answers"), W("p27", "answers") + 1.2, WHITE, None, True, 3)])
a, b = b, W("p27", "four")
RGD("c4-shape2", a, b, [([28.0, 54.5], 2700), ([27.0, 55.0], 3100)], step=2.8, legend=LEG, **FIX("HOUR 5 TO 24", "THE LADDER"),
    cities=FOUR(a, 2)[:2] + [mk(RZE, "3: RUSSIA, ON NATO SOIL", W("p27", "reaches"), AMBER, "target", 9), mk(BALT, "4: NATO, NUCLEAR", W("p27", "nuclear", 2), RED, "target", 9)],
    lines=[ln(KURSK, RZE, W("p27", "reaches"), W("p27", "reaches") + 1.2, WHITE, None, True, 3), ln(RZE, BALT, W("p27", "nuclear", 2), W("p27", "nuclear", 2) + 1.2, WHITE, None, True, 3)],
    labels=[lab([34.0, 59.0], 0, 0, "THEN NUCLEAR ANSWERS NUCLEAR", W("p27", "only"), YELLOW)])
a, b = b, W("p27", "twenty-four")
RGD("c4-four", a, b, [([28.0, 54.5], 3000), ([28.0, 54.0], 2500)], step=2.2, legend=LEG, **FIX("HOUR 24", "THE LADDER"), cities=FOUR(a),
    labels=[lab([40.0, 59.5], 0, 0, "FOUR STRIKES", W("p27", "four"), WHITE), lab([40.0, 58.2], 0, 0, "TWO NUCLEAR WARHEADS", W("p27", "two"), RED)])
a, b = b, S("p28")
num("c4-24h", a, b, "24 H 07 MIN", "FIRST LAUNCH TO LAST IMPACT", "four strikes, two nuclear warheads", WHITE, "SIMULATION")
a, b = S("p28"), S("p29")
RGD("c4-big", a, b, [(offp(TGT, -60, 40), 700), (offp(TGT, -4, 3), 160)], step=2.0, legend=LEGU, **FIX("MINUTE THREE", "UP CLOSE"),
    cities=[mk(TGT, "THE FIRST BURST", a, RED, "target", 9), mk(KUPIANSK, "KUPIANSK", a, WHITE, "dot", 6)], labels=[lab(TGT, -90, 45, "HOW BIG IS ONE OF THEM?", W("p28", "big"), YELLOW)])

# ================================================================== Chapter 05 [SIMULATION]
a = chapter("c5-card", S("p29"), 3.7, "CHAPTER 05", "One warhead, ring by ring", "SIMULATION")
b = S("p30")
CT("c5-air", a, b, "kharkiv-farmland", GZ, [(offp(GZ, 0, -0.5), 6.0), (offp(GZ, 0, -0.4), 3.6)], step=2.6, **CKU(a, a, 3, "MINUTE THREE"),
   labels=[lab(GZ, -1.2, 0.8, "10 KT, BURST IN THE AIR", W("p29", "kilotons"), WHITE), lab(GZ, 1.2, -0.8, "FIREBALL STAYS OFF THE GROUND", W("p29", "ground"), YELLOW)])
a, b = b, W("p30", "inside")
CT("c5-fire", a, b, "kharkiv-farmland", GZ, [(offp(GZ, 0, -0.25), 2.8), (offp(GZ, 0, -0.2), 2.0)], step=2.4, flash=a + 0.1, **CKU(a, a, 3, "MINUTE THREE"),
   rings=[rkf("fire", W("p30", "fireball"))], labels=[lab(GZ, -0.45, 0.3, "FIREBALL: ABOUT 150 M", W("p30", "meters"), WHITE)])
a, b = b, S("p31")
CT("c5-20", a, b, "kharkiv-farmland", GZ, [(offp(GZ, 0, -0.2), 2.2), (offp(GZ, 0, -0.2), 1.6), (offp(GZ, 0, -0.3), 2.4)], step=3.0, **CKU(a, a, 3.1, "MINUTE THREE"),
   rings=[rkf("fire", a - 1), rkf("p20", W("p30", "three"))], labels=[lab(GZ, -0.6, 0.4, "20 PSI: INSIDE 300 M", W("p30", "twenty"), ORANGE), lab(GZ, 0.5, -0.4, "NOTHING BUILT SURVIVES", W("p30", "nothing"), RED)])
a, b = b, W("p31", "that")
CT("c5-5psi", a, b, "kharkiv-farmland", GZ, [(offp(GZ, 0, -0.5), 3.6), (offp(GZ, 0, -0.5), 5.0), (offp(GZ, 0, -0.6), 6.4)], step=3.0, **CKU(a, a, 3.2, "MINUTE THREE"),
   rings=[rkf("fire", a - 1), rkf("p20", a - 1), rkf("p5", W("p31", "five"))], labels=[lab(GZ, -1.6, 1.1, "5 PSI: 1.5 KM", W("p31", "five"), RED), lab(GZ, 1.8, -1.2, "MOST HOUSES COLLAPSE", W("p31", "collapse"), WHITE)])
a, b = b, W("p31", "third-degree")
CT("c5-area", a, b, "kharkiv-farmland", GZ, [(offp(GZ, 0, -0.7), 6.4), (offp(GZ, 0, -0.7), 8.2)], step=2.4, **CKU(a, a, 3.2, "MINUTE THREE"),
   rings=[rkf("fire", a - 1), rkf("p20", a - 1), rkf("p5", a - 1)], labels=[lab(GZ, -2.2, 1.3, "RING AREA: 6.7 SQ KM", W("p31", "six"), YELLOW)])
a, b = b, S("p32")
CT("c5-burns", a, b, "kharkiv-farmland", GZ, [(offp(GZ, 0, -0.8), 8.2), (offp(GZ, 0, -1.0), 11.0), (offp(GZ, 0, -1.2), 15.0)], step=3.0, **CKU(a, a, 3.4, "MINUTE THREE"),
   rings=[rkf("fire", a - 1), rkf("p20", a - 1), rkf("p5", a - 1), rkf("b", W("p31", "burns")), rkf("p1", W("p31", "windows"))],
   labels=[lab(GZ, -2.5, 1.7, "3RD-DEGREE BURNS: 1.6 KM", W("p31", "burns"), AMBER), lab(GZ, 3.2, -2.0, "WINDOWS BREAK: ALMOST 4 KM", W("p31", "windows"), TEAL)])
a, b = b, S("p33")
CT("c5-nocity", a, b, "kharkiv-farmland", GZ, [(offp(GZ, 0, -2.0), 20.0), (offp(GZ, 0, -3.0), 32.0), (offp(GZ, 0, -4.0), 44.0)], step=3.0, **CKU(a, a, 3.5, "MINUTE THREE"),
   rings=[rkf("p20", a - 1), rkf("p5", a - 1), rkf("b", a - 1), rkf("p1", a - 1)],
   labels=[lab(GZ, -9.0, 6.0, "NO CITY IN ANY RING", W("p32", "city"), YELLOW), lab(GZ, -1.5, -5.5, "LOZOVA: NEAREST VILLAGE, 5.7 KM", W("p32", "city") + 0.6, WHITE), lab(GZ, 5.0, 2.8, "BERESTOVE: VILLAGE, 5.8 KM", W("p32", "city") + 1.2, WHITE), lab(GZ, 6.0, -3.0, "NO NUCLEAR PLANT NEARBY", W("p32", "plant"), WHITE), lab(GZ, -7.0, -4.0, "OUR CHOICE", W("p32", "choice"), YELLOW)])
a, b = b, S("p34")
CT("c5-trident", a, b, "open-baltic-sim", BALT, [(offp(BALT, 0, -0.5), 3.0), (offp(BALT, 0, -0.5), 2.4), (offp(BALT, 0, -0.6), 3.4)], step=3.2, **CKU(a, a, 7.6, "SINCE LAUNCH"),
   rings=[rkf("fire", a + 0.3, FXB), rkf("p20", a + 1.2, FXB), rkf("p5", W("p33", "five-pound"), FXB)],
   labels=[lab(BALT, -0.8, 0.6, "W76-2: HALF THE SIZE", W("p33", "half"), BLUE), lab(BALT, 0.9, -0.6, "5 PSI: 1.2 KM", W("p33", "reaches"), RED), lab(BALT, -0.9, -0.7, "SHIPS INSIDE: LOST", W("p33", "ships"), YELLOW)])
a, b = b, W("p34", "because")
CT("c5-air2", a, b, "kharkiv-farmland", GZ, [(offp(GZ, 0, -1.0), 12.0), (offp(GZ, 0, -1.2), 18.0)], step=2.4, **CKU(a, a, 3.8, "MINUTE THREE"),
   rings=[rkf("fire", a - 1), rkf("p20", a - 1), rkf("p5", a - 1), rkf("p1", a - 1)], labels=[lab(GZ, -3.0, 2.0, "BOTH ARE AIRBURSTS", W("p34", "airbursts"), WHITE), lab(GZ, 3.0, -2.0, "LITTLE LOCAL FALLOUT", W("p34", "fallout"), YELLOW)])
a, b = b, W("p34", "honest")
add(id="c5-split", type="split", start=round(a, 3), end=round(b, 3), tag="SIMULATION",
    left={"title": "10 KT AIRBURST", "sub": "Kharkiv farmland: the fireball stays off the ground", "color": RED, "kind": "airburst"},
    right={"title": "5 KT AIRBURST", "sub": "Open Baltic: little local fallout", "color": BLUE, "kind": "airburst"})
a, b = b, W("p34", "which")
CT("c5-limit", a, b, "kharkiv-farmland", GZ, [(offp(GZ, 0, -2.0), 24.0), (offp(GZ, 0, -3.0), 36.0)], step=3.0, **CKU(a, a, 4.0, "MINUTE THREE"),
   rings=[rkf("p20", a - 1), rkf("p5", a - 1), rkf("b", a - 1), rkf("p1", a - 1)], labels=[lab(GZ, -7.0, 4.0, "THE MODEL MEASURES RINGS", W("p34", "measures"), WHITE), lab(GZ, 7.0, -4.0, "NOT CONSEQUENCES", W("p34", "not"), YELLOW)])
a, b = b, S("p35")
RGD("c5-after", a, b, [([31.0, 50.5], 1800), ([36.0, 51.0], 1300)], step=2.6, legend=LEG, **FIX("DAY AFTER", "SIMULATED"),
    cities=[mk(TGT, "THE FIRST BURST", a, RED, "target", 8)], labels=[lab([26.0, 47.0], 0, 0, "THE DAY AFTER", W("p34", "day"), WHITE), lab([26.0, 46.0], 0, 0, "DOES THE CHAIN STOP?", W("p34", "question"), YELLOW)])

# ================================================================== Chapter 06 [SIMULATION]
a = chapter("c6-card", S("p35"), 3.7, "CHAPTER 06", "The day after", "SIMULATION")
b = W("p35", "and")
CT("c6-east", a, b, "kharkiv-farmland", GZ, [(offp(GZ, 0, -1.5), 30), (offp(GZ, 0, -1.5), 22), (offp(GZ, 0, -2.0), 34)], step=3.0, **FIX("DAY AFTER", "SIMULATED"),
   rings=[rkf("p5", a - 1), rkf("p1", a - 1)], labels=[lab(GZ, -8.0, 5.0, "LOOK EAST", W("p35", "east"), YELLOW), lab(GZ, 7.0, -4.0, "A SMOKING FIELD (SIM)", W("p35", "smoking"), RED)])
a, b = b, W("p35", "real")
PL = {"at": TGT, "bearing": 90, "lengthKm": 90, "widthKm": 12, "color": MUTED, "label": "LIGHT PLUME (SIM)"}
RGD("c6-plume", a, b, [(offp(TGT, 40, 0), 260), (offp(TGT, 70, 0), 200), (offp(TGT, 100, 5), 280)], step=3.0, legend=LEGU, **FIX("DAY AFTER", "SIMULATED"),
    plume=dict(PL, t0=a + 0.3, t1=a + 5.2), cities=[mk(TGT, "KHARKIV FARMLAND", a, RED, "target", 9)], countryLabels=[cl("643", "RUSSIA", AMBER)],
    labels=[lab(TGT, 40, 40, "A LIGHT PLUME", W("p35", "plume"), WHITE), lab(TGT, 60, -30, "TOWARD RUSSIA", W("p35", "russia"), AMBER), lab(TGT, -40, -45, "WIND FROM THE WEST (ASSUMED)", W("p35", "wind"), YELLOW)])
a, b = b, S("p36")
RGD("c6-notfc", a, b, [(offp(TGT, 100, 5), 280), (offp(TGT, 60, 0), 420), (offp(TGT, 20, 0), 300)], step=3.0, legend=LEGU, **FIX("DAY AFTER", "SIMULATED"),
    plume=dict(PL, t0=a - 6, t1=a - 0.5), caption="A real plume depends on weather and burst height.", cities=[mk(TGT, "KHARKIV FARMLAND", a, RED, "target", 9)], countryLabels=[cl("643", "RUSSIA", AMBER)],
    labels=[lab(TGT, 50, 45, "ONE POSSIBLE DIRECTION", W("p35", "possible"), WHITE), lab(TGT, -60, -40, "NOT A FORECAST", W("p35", "forecast"), YELLOW)])
a, b = S("p36"), W("p36", "and")
RGD("c6-north", a, b, [([26.0, 59.3], 1500), ([26.0, 59.8], 900)], step=2.2, legend=LEG, countryLabels=[cl("246", "FINLAND", BLUE), cl("233", "ESTONIA", BLUE)], **FIX("DAY AFTER", "SIMULATED"),
    ships=[ship([offp(BALT, -5, 2), offp(BALT, -3, 1)], a, b, "pla", AMBER, None, 22, t=a), ship([offp(BALT, 3, -2), offp(BALT, 1, -1)], a, b, "pla", AMBER, None, 20, t=a)],
    cities=[mk(BALT, "RUSSIAN NAVAL GROUP (SIM)", W("p36", "naval"), RED, "target", 9), mk(TALLINN, "TALLINN", a, WHITE, "dot", 6), mk(HELSINKI, "HELSINKI", a, WHITE, "dot", 6)],
    labels=[lab(BALT, 60, 70, "LOOK NORTH", W("p36", "north"), YELLOW), lab(BALT, -90, -80, "OPEN BALTIC WATER", W("p36", "open"), WHITE)])
a, b = b, W("p36", "nothing")
CT("c6-ring", a, b, "open-baltic-sim", BALT, [(offp(BALT, 0, -0.8), 10), (offp(BALT, 0, -0.6), 6), (offp(BALT, 0, -0.5), 4)], step=2.8, **FIX("DAY AFTER", "SIMULATED"),
   rings=[rkf("fire", a - 1, FXB), rkf("p20", a - 1, FXB), rkf("p5", W("p36", "five-pound"), FXB)], labels=[lab(BALT, -1.8, 1.2, "THE SECOND BURST", W("p36", "burst"), RED), lab(BALT, 1.4, -1.0, "5 PSI: A LITTLE OVER 1 KM", W("p36", "five-pound"), WHITE)])
a, b = b, S("p37")
RGD("c6-coast", a, b, [(offp(BALT, 0, 0), 400), (offp(BALT, 0, 0), 250)], step=2.0, legend=LEG, **FIX("DAY AFTER", "SIMULATED"),
    rings=[rg(BALT, 1.158, a - 1, RED, "5 PSI RING", False)], cities=[mk(TALLINN, "TALLINN", a, WHITE, "dot", 6), mk(HELSINKI, "HELSINKI", a, WHITE, "dot", 6)], labels=[lab(BALT, 40, -45, "NO COAST IN THE RING", W("p36", "coast"), YELLOW)])
a, b = S("p37"), W("p37", "in")
RGD("c6-lines", a, b, [([20.0, 58.5], 4400), ([22.0, 56.5], 3400)], step=2.0, legend=LEG, **FIX("DAY AFTER", "SIMULATED"),
    lines=[ln(LAU, TGT, a, a + 0.1, RED, None, True, 2), ln(BSEA, KURSK, a, a + 0.1, RED, None, True, 2), ln(KRY, RZE, a, a + 0.1, RED, None, True, 2), ln(SUBP, BALT, a, a + 0.1, RED, None, True, 2)],
    labels=[lab([34.0, 62.0], 0, 0, "RED: MISSILE TRACKS", W("p37", "missile"), RED), lab([34.0, 60.8], 0, 0, "THE OTHER LINES?", W("p37", "tracks"), YELLOW)])
a, b = b, W("p37", "meeting")
RGD("c6-calls", a, b, [([-20.0, 48.0], 10500), ([-18.0, 49.0], 9800)], step=2.2, tag="REAL HISTORY", source=SRC_B6, **FIX("OCT 2022", "REAL EVENT"), highlight=[hl("643", AMBER, 0.08), hl("840", BLUE, 0.08)],
    lines=[ln(WASH, MOSCOW, W("p37", "calls"), W("p37", "calls") + 1.8, WHITE, "DEFENSE CHIEFS' CALLS", True, 3)], cities=[mk(WASH, "WASHINGTON", a, BLUE, "target", 8), mk(MOSCOW, "MOSCOW", a, AMBER, "target", 8)])
a, b = b, W("p37", "our")
RGD("c6-ankara", a, b, [(ANKARA, 2800), (offp(ANKARA, 0, 100), 1600), (offp(ANKARA, 0, 200), 2200)], step=3.0, tag="REAL HISTORY", source=SRC_B6, **FIX("OCT TO NOV 2022", "REAL EVENT"), highlight=[hl("792", WHITE, 0.08), hl("643", AMBER, 0.06)],
    cities=[mk(ANKARA, "ANKARA MEETING", a, WHITE, "target", 9)], labels=[lab(ANKARA, -300, 150, "MEETING IN ANKARA", W("p37", "ankara"), WHITE), lab(ANKARA, 250, -150, "OPENED OCT AND NOV 2022", W("p37", "october"), YELLOW)])
a, b = b, S("p38")
RGD("c6-only", a, b, [([24.0, 49.0], 6600), ([26.0, 50.0], 6000)], step=3.0, legend=LEG, **FIX("DAY AFTER", "SIMULATED"),
    lines=[ln(ANKARA, MOSCOW, a + 0.4, a + 1.8, WHITE, "THE 2022 CHANNELS", True, 3), ln(ANKARA, BRUSSELS, a + 0.8, a + 2.2, WHITE, None, True, 3)], cities=FOUR(a),
    labels=[lab([30.0, 58.0], 0, 0, "THE ONLY LINES THAT CAN STOP IT", W("p37", "only"), YELLOW), lab([40.0, 46.0], 0, 0, "HOUR 25?", W("p37", "twenty-five"), WHITE)])
a, b = S("p38"), W("p38", "princeton's")
RGD("c6-fail", a, b, [([30.0, 54.8], 3000), ([26.0, 54.8], 3800)], step=2.6, legend=LEG, **FIX("DAY AFTER", "SIMULATED"), cities=FOUR(a),
    labels=[lab([22.0, 58.5], 0, 0, "IF THEY FAIL", W("p38", "fail"), RED), lab([22.0, 57.0], 0, 0, "THE OTHER END OF THE LADDER", W("p38", "ladder"), YELLOW)])
a, b = b, W("p38", "its")
EUC = [([10.0, 52.0], 4600), ([12.0, 52.0], 3800), ([12.0, 53.0], 4400)]
RGD("c6-plan", a, b, EUC, step=3.0, tag="REAL DATA", source=SRC_A29, highlight=[hl("643", AMBER, 0.08)] + [hl(i, BLUE, 0.08) for i in NATO_ISO], **FIX("2019", "PRINCETON MODEL"),
    cities=[mk(WARSAW, "WARSAW", a, WHITE, "dot", 7), mk([13.4, 52.5], "BERLIN", a, WHITE, "dot", 7), mk([2.35, 48.86], "PARIS", a, WHITE, "dot", 7), mk([-0.13, 51.5], "LONDON", a, WHITE, "dot", 7), mk(MOSCOW, "MOSCOW", a, AMBER, "dot", 7)],
    labels=[lab([-4.0, 60.0], 0, 0, "PRINCETON PLAN A (A MODEL)", W("p38", "princeton's"), YELLOW), lab([-4.0, 57.5], 0, 0, "A FULL RUSSIA-NATO WAR", W("p38", "full"), WHITE), lab([-4.0, 44.0], 0, 0, "90M+ DEAD AND INJURED", W("p38", "ninety"), RED), lab([-4.0, 41.5], 0, 0, "IN THE FIRST HOURS", W("p38", "first"), WHITE)])
a, b = b, W("p38", "and", 3)
RGD("c6-notfc2", a, b, [([27.0, 55.0], 3400), ([29.0, 54.5], 2900)], step=3.0, legend=LEG, **FIX("DAY AFTER", "SIMULATED"), cities=FOUR(a),
    labels=[lab([16.0, 58.0], 0, 0, "A MODEL, NOT A FORECAST", W("p38", "forecast"), YELLOW), lab([16.0, 56.5], 0, 0, "NOT THIS CHAIN", W("p38", "chain"), WHITE)])
a, b = b, S("p39")
RGD("c6-notoll", a, b, [([30.0, 54.8], 3300), ([30.0, 54.8], 2900)], step=2.4, legend=LEG, **FIX("DAY AFTER", "SIMULATED"), cities=FOUR(a),
    labels=[lab([40.0, 59.0], 0, 0, "THIS CHAIN: NO DEATH TOLL", W("p38", "death"), RED)])
a, b = S("p39"), S("p40")
RGD("c6-end", a, b, [([30.0, 54.8], 3200), ([30.0, 54.8], 2900), ([28.0, 54.8], 3500)], step=3.0, legend=LEG, **FIX("HOUR 24", "SIMULATION ENDS"), cities=FOUR(a),
    labels=[lab([40.0, 59.5], 0, 0, "HOUR 24: THE SIMULATION ENDS", W("p39", "ends"), YELLOW), lab([40.0, 58.0], 0, 0, "HOUR 25?", W("p39", "twenty-five"), WHITE)])

# ------------------------------------------------------------------ end slate
END = round(max(w["end"] for w in WORDS if not w["word"].startswith("[")) + 10, 2)
add(id="end", type="endslate", start=round(S("p40"), 3), end=END, tag="", title="Next scenario", line="One Sarmat, ten warheads, ten cities.")

LIM = 10.0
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

merge_pass()
add_context()
clamp_labels()
drop_offframe()
FL0 = FLT + 0.1
b0 = round(FL0 + 0.5, 2)
flash_ts = [s["start"] + s["flashT"] + 0.1 for s in shots if s.get("flashT") is not None]
booms = sorted(round(t, 2) for t in flash_ts)
episode = {"slug": EP.name, "fps": 60, "width": 1920, "height": 1080, "durationSeconds": END,
           "banner": {"start": b0, "end": round(b0 + 3.5, 2)},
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
    dur = s["end"] - s["start"]
    flag += "  <-- SHORT" if dur < 1.2 else ""
    flag += "  <-- LONG" if dur > 10.5 else ""
    print(f"{s['id']:14} {s['type']:9} {s['start']:7.1f} {s['end']:7.1f} {dur:5.1f}{flag}")
    prev = s["end"]
print(len(shots), "shots,", episode["durationSeconds"], "s")
print("dropped:", DROPPED)
