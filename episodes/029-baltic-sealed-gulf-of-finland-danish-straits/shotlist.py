"""Director pass for episode 029: builds episode.json from narration/timing.json, words.json and scenario.computed.json.
Run from the studio root:  python -m studio shotlist 029-baltic-sealed-gulf-of-finland-danish-straits
Payoff first: the warhead bursts over open water in the Gulf of Finland (flash on "bursts", about 6.4 s, under the banner),
then the run-up, the real geography and history of the two Baltic doors, the simulated closure (Days One to Six), the one
warning shot ring by ring, and the day after. Positions of ships and launchers are simulated and labelled so.
Actors: Russia amber, NATO and its members blue, Ukraine teal, red only for strikes and SIMULATION.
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
    d = {"fire": {"km": F["fireball_km"], "label": "", "color": WHITE}, "p20": {"km": F["psi20_km"], "label": "", "color": ORANGE},
         "p5": {"km": F["psi5_km"], "label": "", "color": RED}, "b": {"km": F["thermal3_km"], "label": "", "color": AMBER},
         "p1": {"km": F["psi1_km"], "label": "", "color": TEAL}}[key]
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



ST = {s["id"]: s for s in sc["strikes"]}
FX = ST["iskander-gulf"]["effects"]
GZ = [ST["iskander-gulf"]["target_lon"], ST["iskander-gulf"]["target_lat"]]
KING = [ST["iskander-gulf"]["launch_lon"], ST["iskander-gulf"]["launch_lat"]]
CITY = "open-baltic-sim"
HELS, TALL, HANKO, SPB = [24.94, 60.17], [24.75, 59.44], [22.95, 59.82], [30.3, 59.93]
PRIM, USTL, GOGL, VAIN = [28.6, 60.36], [28.3, 59.68], [26.97, 60.07], [26.37, 59.82]
KAL, BORN, KALB = [20.5, 54.71], [14.9, 55.1], [20.0, 54.75]
COPH, HELSB, MALMO = [12.57, 55.68], [12.62, 56.0], [13.0, 55.6]
BORNT = [17.0, 55.0]
KLB, KLT = [28.2, 59.95], [24.2, 59.75]
SPARTA, EAGLE = [26.6, 60.1], [24.6, 59.85]
PORV, ANIJA = [25.65, 60.35], [25.3, 59.45]
STOCK, GDAN, MOUTH = [18.07, 59.33], [18.65, 54.35], [23.45, 59.28]
GBELT, DROG = [11.0, 55.3], [12.72, 55.55]
HELSTK, HANKON = HELS, HANKO
HLRU = [hl("643", AMBER, 0.09)]
HLNATO = [hl("246", BLUE, 0.08), hl("233", BLUE, 0.08)]
HLDN = [hl("208", BLUE, 0.08), hl("752", BLUE, 0.07)]
HLB = HLRU + HLNATO + [hl("428", BLUE, 0.06), hl("440", BLUE, 0.06), hl("616", BLUE, 0.06)]
LEG = [{"text": "RUSSIA", "color": AMBER}, {"text": "NATO", "color": BLUE}]
CTX = [("HELSINKI", HELS), ("TALLINN", TALL), ("SAINT PETERSBURG", SPB), ("HANKO", HANKO), ("KOTKA", [26.95, 60.47]), ("NARVA", [28.2, 59.38]),
       ("KALININGRAD", KAL), ("GDANSK", GDAN), ("STOCKHOLM", STOCK), ("COPENHAGEN", COPH), ("RIGA", [24.1, 56.95]), ("TURKU", [22.27, 60.45]), ("MALMO", MALMO)]
SRC_A1 = "Euronews, 2026-11-22; gCaptain via Bloomberg"
SRC_G = "Wikipedia, Gulf of Finland; Natural Earth"
SRC_P = "OSW, 2026-04-01; Moscow Times"
SRC_E = "Bloomberg, 2026-12; Euronews, 2026-12-04"
SRC_D = "Danish Maritime Authority via Euronews, 2026-02-11"
SRC_C = "Carnegie; Baltic Sea incident records (approx. positions)"
SRC_J = "Euronews; Baltic Sea incident records (approx. positions)"
SRC_V = "Euronews, 2026-04; Moscow Times, 2026-04-14"
SRC_K = "Euronews, 2026-11-23; Moscow Times"
GULF = [[22.9, 59.85], [24.3, 60.2], [26.8, 60.25], [28.8, 60.3], [29.9, 60.0], [28.6, 59.62], [26.0, 59.62], [24.0, 59.55]]
LANE = [[23.3, 59.78], [25.2, 59.88], [27.0, 59.85], [28.4, 60.0]]
LANEZ = [[23.2, 59.88], [25.3, 59.98], [27.2, 59.95], [28.6, 60.12], [28.5, 59.88], [27.0, 59.76], [25.2, 59.8], [23.3, 59.7]]
STRAITZ = [[12.3, 56.1], [13.0, 56.1], [13.1, 55.45], [12.4, 55.4]]
SIMTAG = {"tag": "SIMULATION"}


def RGR(sid, a, b, pts, tag="SIMULATION", **kw):
    RG(sid, a, b, pts, tag=tag, **kw)


# ================================================================== Cold open [SIMULATION]
FLT = round(W("p01", "bursts") + 0.05, 2)
S2, S3, S4, S5 = S("p02"), S("p03"), S("p04"), S("p05")
a, b = 0.0, FLT
RG("open-run", a, b, [(offp(GZ, 50, 0), 440), (offp(GZ, 15, 0), 210)], step=3.2, highlight=HLNATO + HLRU, **cd(a, b, 0, FLT, 180, "SINCE LAUNCH"),
   ships=[fly(a, b, KING, GZ, 0.0, FLT, "MISSILE", 26, RED, "pla")],
   cities=[mk(HELS, "HELSINKI", 0.0, BLUE, "dot", 8), mk(TALL, "TALLINN", 0.0, BLUE, "dot", 8), mk(KING, "LAUNCHER (SIMULATED)", 0.0, AMBER, "base", 8), mk(GZ, "TARGET: OPEN WATER", 0.6, RED, "target", 8)],
   labels=[lb(VAIN, "VAINDLOO ISLAND", 1.6, WHITE)])
def CKO(a):
    return {"clock": "T+" + mmss(180 + (a - FLT)), "clockLabel": "SINCE LAUNCH", "clockRate": 1}


def CK5(a):
    return {"clock": "T+" + mmss(180 + (a - C5)), "clockLabel": "SINCE LAUNCH", "clockRate": 1}


a, b = FLT, S2
R("open-flash", a, b, [("s", GZ, 170), ("e", GZ, 140)], burst={"at": GZ, "t": a + 0.08, "km": 9, "fade": 5}, highlight=HLNATO + HLRU, **CKO(a),
   cities=[mk(HELS, "HELSINKI", a, BLUE, "dot", 8), mk(TALL, "TALLINN", a, BLUE, "dot", 8), mk(VAIN, "VAINDLOO", a + 0.5, WHITE, "dot", 7)],
   labels=[lb(offp(GZ, 0, -14), "AIRBURST, 10 KT", a + 0.6, RED)])
a, b = S2, S3
CT("open-notreal", a, b, CITY, GZ, [(offp(GZ, 0, -1.5), 26), (offp(GZ, 0, -1.5), 34), (offp(GZ, 0, -1.5), 42)], step=2.6, **CKO(a),
   rings=[rk("fire", a - 1), rk("p20", a + 0.4), rk("p5", a + 1.8)],
   labels=[lb(offp(GZ, -9, 3), "IT HAS NOT HAPPENED", W("p02", "not"), YELLOW), lb(offp(GZ, 11, -6), "SIMULATION", W("p02", "simulation"), RED)])
a, b = S3, W("p03", "five")
RG("open-launch", a, b, [(offp(KING, -30, 20), 380), (offp(KING, -30, 10), 230)], step=2.8, highlight=HLNATO + HLRU, **cd(a, b, S3, S3 + 6, 180, "BEFORE THE FLASH"),
   cities=[mk(KING, "ISKANDER LAUNCHER", a, AMBER, "base", 9), mk(GZ, "TARGET", a + 0.3, RED, "target", 8)],
   ships=[fly(a, b, KING, GZ, a + 1.0, a + 6.0, "ONE MISSILE", 24, RED, "pla")], labels=[lb(offp(KING, -60, 40), "LENINGRAD OBLAST", a + 0.4, AMBER)])
a, b = b, S4
RG("open-lane", a, b, [(offp(GZ, 0, 0), 420), (offp(GZ, 20, 0), 520)], step=2.0, highlight=HLNATO + HLRU, **FIX("DAY 01", "FIVE DAYS EARLIER"),
   zones=[zn(LANEZ, a + 0.2, RED, "SEA LANE CLOSED", 0.14, True)], cities=[mk(HELS, "HELSINKI", a, BLUE, "dot", 8), mk(TALL, "TALLINN", a, BLUE, "dot", 8), mk(SPB, "SAINT PETERSBURG", a, AMBER, "dot", 8)])
a, b = S4, W("p04", "so")
RG("open-notcity", a, b, [(offp(GZ, 0, 0), 300), (offp(GZ, 0, 0), 240)], step=2.5, highlight=HLNATO + HLRU, cities=[mk(GZ, "OPEN SEA", a, RED, "target", 9)], **FIX("DAY 06", "SIMULATED CRISIS"),
   labels=[lb(TALL, "NOT A CITY", W("p04", "city"), YELLOW), lb(USTL, "NOT A PORT", W("p04", "port"), YELLOW), lb(offp(GZ, 15, 25), "NOT A SHIP", W("p04", "ship"), YELLOW)])
a, b = b, W("p04", "answer")
RG("open-empty", a, b, [(offp(GZ, 0, 0), 240), (offp(GZ, 0, 0), 150), (offp(GZ, 10, 0), 190)], step=2.2, highlight=HLNATO + HLRU, cities=[mk(GZ, "EMPTY SEA", a, RED, "target", 9), mk(VAIN, "VAINDLOO", a, WHITE, "dot", 7)],
   labels=[lb(offp(GZ, -30, 30), "WHY A NUCLEAR WEAPON?", W("p04", "nuclear"), YELLOW)], caption="So why fire a nuclear weapon at empty sea?")
a, b = b, S5
G2("open-map", a, b, [(a, 56, 20, 200), (a + 2.3, 58, 22, 230), (b, 59.5, 25, 260)], tag="SIMULATION", highlight=[{"iso": "643", "color": AMBER}, {"iso": "246", "color": BLUE}, {"iso": "233", "color": BLUE}],
   markers=[mk(GZ, "THE FLASH", 0.3, RED, "target", 8), mk(SPB, "RUSSIA'S NEEDS", 1.4, AMBER, "dot", 7)], **FIX("DAY 06", "SIMULATED CRISIS"), caption="The answer is in the map of this sea.")

# ================================================================== Chapter 01 [REAL DATA]
a = chapter("c1-card", S5, 3.7, "CHAPTER 01", "A sea with two narrow doors", "REAL DATA")
b = W("p05", "bound")
RG("c1-sparta", a, b, [(offp(SPARTA, 40, -10), 260), (SPARTA, 160)], step=3.0, tag="REAL DATA", source=SRC_A1, **FIX("21 NOV 2026", "REAL EVENT"), highlight=HLNATO + HLRU,
   ships=[ship([offp(SPARTA, 20, -10), SPARTA], a, b, "cargo", AMBER, "SPARTA II", 22, t=a)],
   lines=[ln(offp(SPARTA, 60, 70), SPARTA, a + 0.8, a + 1.8, WHITE, "DRONE", True, 2), ln(offp(SPARTA, -60, 70), SPARTA, a + 1.2, a + 2.2, WHITE, "DRONE", True, 2)],
   cities=[mk(GOGL, "GOGLAND", a, WHITE, "dot", 7)], labels=[lb(offp(SPARTA, 30, 28), "TWO DRONES HIT", W("p05", "drones"), RED)])
a, b = b, W("p05", "sixteen")
RG("c1-kal", a, b, [(offp(SPARTA, 0, 0), 300), ([22.0, 57.5], 1500), ([21.5, 56.5], 1100)], step=3.0, tag="REAL DATA", source=SRC_A1, **FIX("21 NOV 2026", "REAL EVENT"), highlight=HLRU + HLNATO,
   lines=[ln(SPARTA, [21.6, 55.0], a + 0.2, b - 0.6, AMBER, "BOUND FOR KALININGRAD", True, 3)], cities=[mk(KAL, "KALININGRAD", a + 1.0, AMBER, "dot", 8)])
a, b = b, W("p05", "finnish", 2)
RG("c1-fire", a, b, [(offp(SPARTA, 0, 0), 220), (offp(SPARTA, 10, 0), 150)], step=2.8, tag="REAL DATA", source=SRC_A1, **FIX("21 NOV 2026", "REAL EVENT"), highlight=HLNATO + HLRU,
   ships=[ship([offp(SPARTA, -50, -40), offp(SPARTA, -9, -6)], a, b, "ally", BLUE, "FINNISH", 20, t=a + 0.5), ship([offp(SPARTA, -40, -60), offp(SPARTA, -6, -9)], a, b, "ally", BLUE, "ESTONIAN", 20, t=a + 0.8),
          ship([offp(SPARTA, 60, 20), offp(SPARTA, 9, 3)], a, b, "coastguard", AMBER, "RUSSIAN", 20, t=a + 1.1), ship([SPARTA, SPARTA], a, b, "cargo", RED, "BURNING", 22, t=a, wake=False)],
   labels=[lb(offp(SPARTA, 30, 25), "16 CREW TAKEN OFF", a + 0.2, WHITE)])
a, b = b, S("p06")
RG("c1-ukr", a, b, [(offp(SPARTA, 0, 0), 800), (offp([29.0, 55.0], 0, 0), 2400)], step=3.2, tag="REAL DATA", source=SRC_A1, highlight=[hl("804", TEAL, 0.10)] + HLRU + HLNATO,
   labels=[lb(offp(SPARTA, 60, 60), "UKRAINE NOT CONFIRMED", W("p05", "ukraine", 2), TEAL), lb(offp(SPARTA, -120, 20), "FINNISH OFFICIALS BELIEVE", W("p05", "believe"), WHITE)], cities=[mk(SPARTA, "SPARTA II", a, RED, "dot", 8)])
a, b = S("p06"), W("p06", "look")
RG("c1-flash", a, b, [(GZ, 190), (offp(GZ, 20, 0), 260)], step=3.0, tag="REAL DATA", highlight=HLNATO + HLRU, **FIX("DAY 06", "THE FLASH SITE"),
   cities=[mk(GZ, "WHERE THE FLASH LANDS", a, RED, "target", 9), mk(HELS, "HELSINKI", a, BLUE, "dot", 8), mk(TALL, "TALLINN", a, BLUE, "dot", 8)])
a, b = b, S("p07")
RG("c1-shape", a, b, [([25.5, 59.9], 330), ([25.5, 59.9], 560)], step=2.0, tag="REAL DATA", source=SRC_G, highlight=HLRU + HLNATO, zones=[zn(GULF, a + 0.3, WHITE, "THE GULF OF FINLAND", 0.07)])
a, b = S("p07"), W("p07", "at")
RG("c1-length", a, b, [(offp(HANKO, 100, 0), 520), ([26.5, 59.95], 640)], step=3.0, tag="REAL DATA", source=SRC_G, highlight=HLRU + HLNATO,
   lines=[ln(HANKO, SPB, a + 1.5, b - 1.0, WHITE, "ABOUT 400 KM", False, 3)], cities=[mk(HANKO, "HANKO", a, WHITE, "dot", 8), mk(SPB, "SAINT PETERSBURG", W("p07", "petersburg"), AMBER, "dot", 8)])
a, b = b, W("p07", "finland", 2)
RG("c1-mouth", a, b, [(offp(HANKO, 20, -20), 220), (offp(HANKO, 25, -20), 150)], step=2.4, tag="REAL DATA", source=SRC_G, highlight=HLNATO,
   lines=[ln(HANKO, MOUTH, a + 0.2, a + 1.4, YELLOW, "ABOUT 70 KM WIDE", False, 4)], cities=[mk(HANKO, "HANKO", a, WHITE, "dot", 8)])
a, b = b, S("p08")
RG("c1-sides", a, b, [([26.0, 59.9], 430), ([27.0, 59.9], 520)], step=2.8, tag="REAL DATA", source=SRC_G, highlight=HLRU + HLNATO, legend=LEG,
   cities=[mk(HELS, "FINLAND: NORTH", W("p07", "finland", 2) + 0.2, BLUE, "dot", 9), mk(TALL, "ESTONIA: SOUTH", W("p07", "estonia"), BLUE, "dot", 9), mk(SPB, "RUSSIA: THE HEAD", W("p07", "russia"), AMBER, "dot", 9)])

# ------------------------------------------------------------------ rest of Chapter 01 (after 88 s)
a, b = S("p08"), W("p08", "together")
RG("c1-ports", a, b, [(offp(PRIM, -80, -30), 380), (offp(PRIM, -50, -30), 260), (offp(USTL, 0, 30), 300)], step=3.0, tag="REAL DATA", source=SRC_P, highlight=HLRU + HLNATO,
   cities=[mk(PRIM, "PRIMORSK", a + 0.3, AMBER, "base", 9), mk(USTL, "UST-LUGA", W("p08", "ust-luga"), AMBER, "base", 9), mk(SPB, "SAINT PETERSBURG", a, AMBER, "dot", 7)],
   labels=[lb(offp(PRIM, -100, 70), "RUSSIA'S BIGGEST OIL PORTS", W("p08", "biggest"), YELLOW)])
a, b = b, S("p09")
RG("c1-third", a, b, [(offp(PRIM, -60, -30), 420), (offp(PRIM, -120, -60), 700), ([25.0, 59.0], 1000)], step=3.2, tag="REAL DATA", source=SRC_P, highlight=HLRU + HLNATO,
   cities=[mk(PRIM, "PRIMORSK", a, AMBER, "base", 9), mk(USTL, "UST-LUGA", a, AMBER, "base", 9)],
   labels=[lb([24.0, 59.9], "ABOUT 1/3 OF CRUDE EXPORTS", W("p08", "third"), YELLOW), lb([24.0, 59.2], "NEARLY HALF OF PRODUCTS", W("p08", "half"), YELLOW)])
a, b = S("p09"), W("p09", "next")
RG("c1-hormuz", a, b, [(offp(TALL, 50, 70), 600), (offp(TALL, 70, 80), 360)], step=3.2, tag="REAL DATA", source=SRC_E, highlight=HLNATO + HLRU,
   cities=[mk(TALL, "TALLINN", a, BLUE, "dot", 9), mk(HELS, "HELSINKI", a + 0.3, BLUE, "dot", 9)], lines=[ln(HANKO, MOUTH, a + 2.5, a + 4.0, RED, "A \"HORMUZ\" CLOSURE?", True, 4)],
   caption="\"Could do a 'Hormuz strait' here for them.\"", labels=[lb(offp(GZ, 0, 30), "ESTONIA'S PRIME MINISTER", a + 0.6, WHITE)])
a, b = b, S("p10")
RG("c1-hypo", a, b, [(offp(TALL, 70, 80), 360), (offp(TALL, 20, 30), 900)], step=3.0, tag="REAL DATA", source=SRC_E, highlight=HLNATO + HLRU,
   cities=[mk(TALL, "TALLINN", a, BLUE, "dot", 9)], labels=[lb(offp(TALL, 60, 130), "NEXT DAY: JUST HYPOTHETICAL", W("p09", "hypothetical"), YELLOW)])
a, b = S("p10"), W("p10", "two")
RG("c1-oresund", a, b, [(offp(HELSB, 0, -30), 340), (offp(HELSB, 0, -15), 190)], step=3.4, tag="REAL DATA", source=SRC_D, highlight=HLDN,
   cities=[mk(HELSB, "HELSINGBORG", a + 0.4, BLUE, "dot", 8), mk([12.6, 56.04], "HELSINGOR", a + 0.8, BLUE, "dot", 8), mk(COPH, "COPENHAGEN", a, BLUE, "dot", 8)],
   lines=[ln([12.6, 56.04], [12.7, 56.0], a + 2.0, a + 3.0, YELLOW, "ABOUT 4 KM", False, 5)])
a, b = b, W("p10", "nearly")
num("c1-292", a, b, "292", "voyages by sanctioned tankers", "Danish waters, 2025", AMBER, "REAL DATA", countTo=292, source=SRC_D)
a, b = b, S("p11")
RG("c1-daily", a, b, [(offp(DROG, 0, 40), 500), (offp(DROG, -40, -20), 900)], step=3.4, tag="REAL DATA", source=SRC_D, highlight=HLDN + HLRU,
   ships=[ship([offp(DROG, 80, 120), DROG, offp(DROG, -150, -20)], a, b, "tanker", AMBER, "SANCTIONED TANKER", 22, t=a)], labels=[lb(offp(DROG, 80, 70), "NEARLY ONE A DAY", W("p10", "one"), YELLOW)])
a, b = S("p11"), S("p12")
RG("c1-both", a, b, [([18.5, 57.5], 1700), ([18.5, 57.5], 1250), ([19.5, 57.5], 1700)], step=2.8, tag="REAL DATA", highlight=HLB, legend=LEG,
   cities=[mk(MOUTH, "DOOR 1: GULF OF FINLAND", a + 0.2, YELLOW, "ring", 8), mk(DROG, "DOOR 2: DANISH STRAITS", a + 2.4, YELLOW, "ring", 8)])

# ================================================================== Chapter 02 [REAL HISTORY]
a = chapter("c2-card", S("p12"), 3.7, "CHAPTER 02", "How close, and how fast", "REAL HISTORY")
b = W("p12", "suspected")
RG("c2-eagle", a, b, [(offp(EAGLE, 30, 0), 420), (EAGLE, 260)], step=3.0, tag="REAL HISTORY", source=SRC_C, **FIX("25 DEC 2024", "REAL EVENT"), highlight=HLNATO,
   ships=[ship([offp(EAGLE, -80, -20), EAGLE], a, b, "tanker", AMBER, "EAGLE S", 22, t=a)], cities=[mk(HELS, "HELSINKI", a, BLUE, "dot", 8), mk(TALL, "TALLINN", a, BLUE, "dot", 8)],
   labels=[lb(offp(EAGLE, 40, 40), "SHADOW FLEET TANKER", W("p12", "shadow"), YELLOW)])
a, b = b, W("p12", "finland", 2)
RG("c2-cable", a, b, [(offp(EAGLE, 0, -20), 300), (offp(EAGLE, 0, -40), 200)], step=3.0, tag="REAL HISTORY", source=SRC_C, **FIX("25 DEC 2024", "REAL EVENT"), highlight=HLNATO,
   lines=[ln(PORV, ANIJA, a + 0.2, a + 1.6, RED, "ESTLINK 2 (APPROX.)", False, 4)], cities=[mk(PORV, "PORVOO", a, BLUE, "dot", 7), mk(ANIJA, "ANIJA", a, BLUE, "dot", 7), mk(EAGLE, None, a, AMBER, "dot", 8)],
   labels=[lb(offp(EAGLE, 50, -30), "+ 4 DATA CABLES", W("p12", "four"), WHITE)])
a, b = b, S("p13")
RG("c2-court", a, b, [(offp(HELS, 0, -30), 240), (offp(HELS, 10, -20), 380), (offp(HELS, 40, -40), 520)], step=3.0, tag="REAL HISTORY", source=SRC_C, highlight=HLNATO,
   cities=[mk(HELS, "HELSINKI COURT", a, BLUE, "dot", 9), mk(EAGLE, "FINLAND SEIZED IT", a, AMBER, "dot", 8)], labels=[lb(offp(HELS, 80, 40), "CASE DISMISSED", W("p12", "dismissed"), YELLOW)])
a, b = S("p13"), W("p13", "circled")
RG("c2-jaguar", a, b, [([25.5, 59.8], 520), ([25.5, 59.7], 280)], step=3.2, tag="REAL HISTORY", source=SRC_J, **FIX("MAY 2025", "REAL EVENT"), highlight=HLNATO + HLRU,
   ships=[ship([[27.6, 59.85], [26.0, 59.78]], a, b, "tanker", AMBER, "JAGUAR", 22, t=a), ship([[24.2, 59.6], [25.7, 59.75]], a + 1, b, "ally", BLUE, "ESTONIA", 20, t=a + 1)],
   cities=[mk(TALL, "TALLINN", a, BLUE, "dot", 8)], labels=[lb(offp([26.0, 59.78], 0, 40), "INTERNATIONAL WATERS", a + 0.5, WHITE)])
a, b = b, W("p13", "nearest")
RG("c2-su35", a, b, [([26.0, 59.7], 300), ([26.0, 59.55], 220)], step=3.0, tag="REAL HISTORY", source=SRC_J, **FIX("MAY 2025", "REAL EVENT"), highlight=HLNATO + HLRU,
   ships=[ship([[27.5, 59.6], [26.4, 59.6], [26.2, 59.7], [26.0, 59.55]], a, b, "pla", AMBER, "SU-35", 22, t=a)],
   cities=[mk([26.0, 59.62], "JAGUAR", a, AMBER, "dot", 8)], labels=[lb([25.0, 59.3], "ESTONIAN AIRSPACE", W("p13", "estonian"), RED)])
a, b = b, S("p14")
RG("c2-nearest", a, b, [([25.5, 59.8], 400), ([25.5, 59.9], 750), ([24.0, 59.9], 1100)], step=3.2, tag="REAL HISTORY", source=SRC_J, highlight=HLNATO + HLRU,
   labels=[lb([25.0, 60.4], "NEAREST REAL STANDOFF", a + 0.3, YELLOW), lb([27.4, 59.2], "TO OUR SCENARIO", W("p13", "scenario"), RED)], cities=[mk(GZ, "OUR SCENARIO", W("p13", "scenario"), RED, "target", 8)])
a, b = S("p14"), W("p14", "because")
RG("c2-wont", a, b, [(offp(TALL, 30, 60), 500), (offp(TALL, 50, 70), 340)], step=3.0, tag="REAL DATA", source="Euronews, 2026-04-10 (Estonian Navy commander)", highlight=HLNATO + HLRU,
   cities=[mk(TALL, "ESTONIAN NAVY", a, BLUE, "base", 9)], labels=[lb(offp(TALL, 90, 120), "WILL NOT DETAIN TANKERS", W("p14", "will"), YELLOW)])
a, b = b, S("p15")
RG("c2-risk", a, b, [(offp(TALL, 50, 70), 340), (offp(GZ, 0, 0), 600)], step=2.8, tag="REAL DATA", source="Euronews, 2026-04-10", highlight=HLNATO + HLRU,
   labels=[lb(offp(GZ, -40, 40), "ESCALATION RISK TOO HIGH", W("p14", "risk"), RED)], cities=[mk(TALL, None, a, BLUE, "dot", 8)])
a, b = S("p15"), W("p15", "a", 2)
RG("c2-sparta", a, b, [(offp(SPARTA, 20, 0), 380), (offp(SPARTA, 0, 0), 200)], step=3.0, tag="REAL HISTORY", source=SRC_A1, **FIX("21 NOV 2026", "REAL EVENT"), highlight=HLNATO + HLRU,
   ships=[ship([offp(SPARTA, 12, -4), SPARTA], a, b, "cargo", RED, "SPARTA II", 22, t=a, wake=False)], labels=[lb(offp(SPARTA, 40, 30), "A BURNING SHIP", W("p15", "burning"), RED)])
a, b = b, S("p16")
RG("c2-patience", a, b, [(offp(SPARTA, 0, 0), 200), ([25.8, 59.9], 560), ([25.8, 59.9], 900)], step=3.4, highlight=HLNATO + HLRU, **FIX("SIMULATION", "OUR CHOICE"),
   ships=[ship([[29.0, 60.0], [27.5, 60.0]], a, b, "coastguard", AMBER, "RUSSIAN", 20, t=a), ship([[23.5, 59.8], [25.0, 59.9]], a, b, "ally", BLUE, "FINNISH", 20, t=a), ship([[24.0, 59.55], [25.4, 59.7]], a, b, "ally", BLUE, "ESTONIAN", 20, t=a)],
   labels=[lb([25.8, 60.5], "WHERE RUSSIA'S PATIENCE ENDS", W("p15", "patience"), YELLOW)])
a, b = S("p16"), W("p16", "iskander")
RG("c2-clock", a, b, [([26.5, 59.7], 520), ([26.8, 59.7], 360)], step=3.0, highlight=HLNATO + HLRU, **FIX("ABOUT 3 MIN", "FLIGHT TIME"),
   cities=[mk(KING, "ISKANDER (SIMULATED)", a, AMBER, "base", 9), mk(GZ, "TARGET", a, RED, "target", 8)], labels=[lb(offp(GZ, 10, 30), "THE CLOCK IS SHORT", a + 0.4, YELLOW)])
a, b = b, S("p17")
RG("c2-156", a, b, [(offp(GZ, 70, 0), 520), (offp(GZ, 70, 0), 400)], step=3.0, highlight=HLNATO + HLRU, **cd(a, b, a, b, 180, "FLIGHT TIME"),
   lines=[ln(KING, GZ, W("p16", "hundred"), W("p16", "about"), RED, "156 KM · ABOUT 3 MIN", False, 4)], cities=[mk(KING, "ISKANDER (SIMULATED)", a, AMBER, "base", 9), mk(GZ, None, a, RED, "target", 8)])
a, b = S("p17"), S("p18")
RG("c2-first", a, b, [([22.0, 56.5], 1600), ([21.0, 56.5], 1250), ([18.0, 57.5], 1700)], step=1.4, highlight=HLB, legend=LEG, countryLabels=[cl("643", "RUSSIA", AMBER)],
   labels=[lb([17.0, 59.0], "WHAT WOULD RUSSIA DO FIRST?", a + 0.2, YELLOW)], **FIX("SIMULATION", "DAY ONE NEXT"))

# ================================================================== Chapter 03 [SIMULATION]
a = chapter("c3-card", S("p18"), 3.7, "CHAPTER 03", "The lane closes", "SIMULATION")
b = W("p18", "approaches")
RG("c3-zone", a, b, [([25.8, 59.95], 520), ([25.8, 59.95], 330)], step=3.0, highlight=HLB, **DAY(1), legend=LEG,
   zones=[zn(LANEZ, a + 0.3, RED, "SECURITY ZONE (SIMULATED)", 0.16, True)], cities=[mk(HELS, "HELSINKI", a, BLUE, "dot", 8), mk(TALL, "TALLINN", a, BLUE, "dot", 8)])
a, b = b, W("p18", "escorted")
RG("c3-straits", a, b, [(offp(DROG, 0, 60), 420), (offp(DROG, -20, 60), 260)], step=2.8, highlight=HLDN, **DAY(1), zones=[zn(STRAITZ, a + 0.3, RED, "APPROACHES (SIMULATED)", 0.16, True)],
   cities=[mk(COPH, "COPENHAGEN", a, BLUE, "dot", 8)])
a, b = b, S("p19")
RG("c3-escort", a, b, [(offp(PRIM, -120, -40), 360), ([26.0, 59.95], 560)], step=2.4, highlight=HLRU + HLNATO, **DAY(1), legend=LEG,
   ships=[ship([PRIM, offp(PRIM, -120, -15), offp(PRIM, -280, -30)], a, b, "tanker", AMBER, "TANKER", 20, t=a), ship([USTL, offp(USTL, -120, 10), offp(USTL, -300, 20)], a + 0.4, b, "tanker", AMBER, "TANKER", 20, t=a + 0.4),
          ship([offp(PRIM, -20, -25), offp(PRIM, -140, 0), offp(PRIM, -300, -15)], a + 0.8, b, "coastguard", AMBER, "ESCORT", 20, t=a + 0.8)],
   cities=[mk(PRIM, "PRIMORSK", a, AMBER, "base", 8), mk(USTL, "UST-LUGA", a, AMBER, "base", 8)])
a, b = S("p19"), W("p19", "armed")
RG("c3-choice", a, b, [([25.8, 59.9], 640), ([26.8, 60.0], 420)], step=3.2, highlight=HLRU + HLNATO, **FIX("SIMULATION", "OUR CHOICE"), labels=[lb([25.0, 60.6], "A CHOICE OF THE SIMULATION", a + 0.3, YELLOW)])
a, b = b, S("p20")
RG("c3-armed", a, b, [([26.8, 60.0], 420), ([27.2, 60.0], 300), ([26.2, 60.0], 520)], step=3.2, highlight=HLRU + HLNATO, **FIX("SINCE MAY 2025", "REAL: ARMED SHIPS"),
   ships=[ship([[28.0, 60.0], [27.2, 60.05]], a, b, "coastguard", AMBER, "ARMED SHIP", 22, t=a), ship([[28.3, 59.8], [27.4, 59.85]], a, b, "coastguard", AMBER, "ARMED SHIP", 22, t=a + 0.4)],
   labels=[lb(offp(GOGL, 20, 60), "ESCORTS SINCE 2025", W("p19", "escorted"), YELLOW)], tag="REAL DATA")
a, b = S("p20"), W("p20", "coastal")
RG("c3-mines", a, b, [(offp(GOGL, -40, 0), 300), (offp(GOGL, 0, 0), 180)], step=3.0, highlight=HLRU + HLNATO, **DAY(2),
   zones=[zn([[26.5, 60.0], [27.3, 60.0], [27.4, 59.88], [26.6, 59.84]], a + 1.5, RED, "MINES (SIMULATED)", 0.2, True)], cities=[mk(GOGL, "GOGLAND", a, WHITE, "dot", 8)],
   labels=[lb(offp(GOGL, 60, 60), "THE NARROW LANE", W("p20", "narrow"), YELLOW)])
a, b = b, W("p20", "russia")
RG("c3-battery", a, b, [(offp(KAL, 0, 80), 700), (offp(KAL, -40, 40), 460)], step=3.0, highlight=HLRU + HLNATO + HLDN, **DAY(3),
   cities=[mk(KAL, "KALININGRAD BATTERIES", a, AMBER, "base", 9), mk(BORN, "BORNHOLM", a + 0.5, WHITE, "dot", 7)])
a, b = b, S("p21")
RG("c3-bastion", a, b, [(offp(KAL, -150, 120), 1100), (offp(KAL, -150, 120), 850), (offp(KAL, -100, 80), 1350)], step=3.4, highlight=HLRU + HLNATO + HLDN, **DAY(3),
   rings=[rg(KAL, 350, a + 0.6, AMBER, "BASTION RANGE: 350 KM (RUSSIA-STATED)", False)], cities=[mk(KAL, "KALININGRAD", a, AMBER, "base", 9), mk(BORN, "BORNHOLM", a, WHITE, "dot", 7)])
a, b = S("p21"), W("p21", "nato")
RG("c3-dksw", a, b, [([13.5, 56.0], 520), ([13.0, 56.5], 700)], step=3.0, highlight=HLDN + HLRU, legend=LEG, **DAY(3),
   cities=[mk(COPH, "DENMARK", a, BLUE, "dot", 8), mk([13.0, 55.6], "SWEDEN", a + 0.4, BLUE, "dot", 8)],
   ships=[ship([[11.5, 56.2], DROG, [13.6, 55.3]], a, b, "us", BLUE, "ESCORTED SHIP", 20, t=a)], labels=[lb([12.0, 57.0], "NOTHING CLOSED", W("p21", "close"), YELLOW)])
a, b = b, S("p22")
RG("c3-natoeg", a, b, [([15.5, 55.4], 700), ([16.5, 55.2], 480)], step=3.0, highlight=HLDN + HLRU + [hl("616", BLUE, 0.06)], legend=LEG, **DAY(3),
   ships=[ship([[10.5, 55.0], [13.5, 55.1], BORNT], a, b, "ally", BLUE, "NATO ESCORT GROUP", 24, t=a)], cities=[mk(BORN, "BORNHOLM", a, WHITE, "dot", 8), mk(KAL, "KALININGRAD", a, AMBER, "base", 8)])
a, b = S("p22"), W("p22", "neither")
RG("c3-share", a, b, [([26.0, 59.95], 500), ([26.0, 59.95], 340)], step=3.2, highlight=HLRU + HLNATO, legend=LEG, **DAY(3),
   ships=[ship([[28.5, 60.0], [26.5, 59.95]], a, b, "coastguard", AMBER, "RUSSIA", 22, t=a), ship([[23.5, 59.75], [25.4, 59.85]], a, b, "ally", BLUE, "NATO", 22, t=a)],
   labels=[lb([26.0, 60.5], "TWO NAVIES, A FEW MILES", W("p22", "two"), YELLOW)])
a, b = b, S("p23")
RG("c3-eachcan", a, b, [([26.0, 59.95], 340), ([26.0, 59.95], 230), ([26.0, 59.95], 400)], step=3.0, highlight=HLRU + HLNATO, legend=LEG, **DAY(3),
   ships=[ship([[26.5, 59.95], [25.9, 59.92]], a, b, "coastguard", AMBER, "RUSSIA", 22, t=a, wake=False), ship([[25.4, 59.85], [25.8, 59.9]], a, b, "ally", BLUE, "NATO", 22, t=a, wake=False)],
   labels=[lb([26.0, 60.3], "EACH CAN FIRE FIRST", W("p22", "each"), RED)])
a, b = S("p23"), W("p23", "mined")
RG("c3-story", a, b, [([26.0, 59.95], 420), ([25.5, 59.95], 560)], step=3.0, highlight=HLRU + HLNATO, legend=LEG, **DAY(3), labels=[lb([27.5, 60.5], "\"ONLY DEFENDING OUR SHIPS\"", a + 0.4, AMBER), lb([23.8, 59.45], "\"ONLY DEFENDING OUR SHIPS\"", a + 2.6, BLUE)])
a, b = b, W("p23", "why")
RG("c3-room", a, b, [(offp(GOGL, -40, -20), 300), (offp(GOGL, -40, -20), 500)], step=3.4, highlight=HLRU + HLNATO, **DAY(3),
   zones=[zn(LANEZ, a + 0.2, RED, "CLOSED ZONE", 0.12, True), zn([[26.5, 60.0], [27.3, 60.0], [27.4, 59.88], [26.6, 59.84]], a + 1.0, ORANGE, "MINED LANE", 0.2, True)],
   ships=[ship([[23.8, 59.7], [25.5, 59.85]], a + 2, b, "ally", BLUE, "ESCORT GROUP", 22, t=a + 2)])
a, b = b, S("p24")
RG("c3-someone", a, b, [(offp(KAL, -100, 90), 900), (offp(KAL, -100, 90), 1100)], step=3.0, highlight=HLRU + HLNATO + HLDN, **DAY(3),
   cities=[mk(KAL, "KALININGRAD", a, AMBER, "base", 9), mk(BORNT, "NATO ESCORT GROUP", a + 0.5, BLUE, "dot", 9)], labels=[lb(offp(BORNT, 0, 100), "DAY THREE: SOMEONE FIRES", W("p23", "someone"), RED)])

# ================================================================== Chapter 04 [SIMULATION]
a = chapter("c4-card", S("p24"), 3.7, "CHAPTER 04", "Six days, minute by minute", "SIMULATION")
T0, T1 = a + 1.2, S("p25") - 1.0
b = W("p24", "engine")
RG("c4-bastion", a, b, [(offp(KAL, -120, 40), 500), (offp(KAL, -140, 30), 340), (offp(KAL, -110, 20), 500)], step=3.0, highlight=HLRU + HLNATO + HLDN, **cd(a, b, T0, T1, 822, "SINCE LAUNCH"),
   ships=[fly(a, b, KALB, BORNT, T0, T1, "BASTION (CONVENTIONAL)", 24, RED, "pla")], cities=[mk(KALB, "BASTION BATTERY", a, AMBER, "base", 9), mk(BORNT, "NATO ESCORT GROUP", a + 0.4, BLUE, "dot", 9)],
   labels=[lb(offp(KAL, -150, 90), "DAY THREE", a + 0.2, YELLOW)])
a, b = b, S("p25")
RG("c4-bflight", a, b, [(offp(BORNT, 60, 0), 420), (BORNT, 250)], step=2.8, highlight=HLNATO + HLDN + HLRU, **cd(a, b, T0, T1, 822, "SINCE LAUNCH"),
   ships=[fly(a, b, KALB, BORNT, T0, T1, "BASTION", 24, RED, "pla")], cities=[mk(BORNT, "NATO ESCORT GROUP", a, BLUE, "dot", 9), mk(BORN, "BORNHOLM", a, WHITE, "dot", 7)],
   labels=[lb(offp(BORNT, 40, -35), "194 KM · ABOUT 14 MIN", a + 0.4, RED)])
a, b = S("p25"), W("p25", "insurers")
RG("c4-quiet", a, b, [(offp(VAIN, 0, 0), 420), (offp(VAIN, 0, 0), 280)], step=3.0, highlight=HLRU + HLNATO, **DAY(4),
   ships=[ship([offp(VAIN, dx, dy)] * 2, a, b, "tanker", AMBER, None, 18, t=a + 0.2 * i, wake=False) for i, (dx, dy) in enumerate([(-20, 15), (10, 20), (30, 5), (-5, -12)])],
   labels=[lb(offp(VAIN, 0, 70), "DAY FOUR IS QUIET", a + 0.3, YELLOW)], cities=[mk(VAIN, "VAINDLOO ANCHORAGE", a, WHITE, "dot", 7)])
a, b = b, W("p25", "no")
RG("c4-insurers", a, b, [([22.0, 58.0], 1500), ([21.0, 58.5], 1000)], step=3.2, highlight=HLB, **DAY(4),
   labels=[lb([27.5, 57.0], "INSURERS HOLD BACK", W("p25", "insurers"), YELLOW), lb([19.0, 60.5], "TANKERS WAIT AT ANCHOR", W("p25", "anchor"), AMBER)],
   lines=[ln(HELS, TALL, a + 2.6, a + 3.6, WHITE, "GOVERNMENTS TRADE MESSAGES", True, 3)])
a, b = b, S("p26")
RG("c4-ways", a, b, [([18.0, 57.5], 1600), ([14.0, 56.5], 700), ([19.0, 59.0], 1500)], step=3.2, highlight=HLB, **DAY(4),
   cities=[mk(MOUTH, "DOOR 1", a, YELLOW, "ring", 9), mk(DROG, "DOOR 2", a + 1.0, YELLOW, "ring", 9)], labels=[lb([18.0, 55.9], "NO DEADLINE, FEW WAYS OUT", W("p25", "read"), RED)])
a = S("p26")
T0, T1 = a + 2.4, S("p27") - 1.5
b = W("p26", "two")
RG("c4-kalibr", a, b, [(offp(KLB, -110, -10), 380), (offp(KLB, -100, 0), 260), (offp(KLB, -110, 10), 380)], step=3.0, highlight=HLRU + HLNATO, **cd(a, b, T0, T1, 948, "SINCE LAUNCH"),
   ships=[fly(a, b, KLB, KLT, T0, T1, "KALIBR", 24, RED, "pla"), ship([KLB, KLB], a, b, "coastguard", AMBER, "CORVETTE", 22, t=a, wake=False)],
   cities=[mk(KLB, None, a, AMBER, "base", 8)], labels=[lb(offp(KLB, -60, 55), "DAY FIVE", a + 0.2, YELLOW)])
a, b = b, S("p27")
RG("c4-kflight", a, b, [(offp(KLT, 80, 0), 420), (offp(KLT, 20, 0), 280)], step=3.0, highlight=HLRU + HLNATO, **cd(a, b, T0, T1, 948, "SINCE LAUNCH"),
   ships=[fly(a, b, KLB, KLT, T0, T1, "KALIBR", 24, RED, "pla")], cities=[mk(KLT, "NATO MINE-CLEARANCE GROUP", a, BLUE, "dot", 9), mk(TALL, "TALLINN", a, BLUE, "dot", 7)],
   labels=[lb(offp(KLT, 70, -40), "225 KM · ABOUT 16 MIN", a + 0.4, RED)])
a, b = S("p27"), S("p28")
RG("c4-conv", a, b, [(offp([22.0, 57.5], 0, 0), 1700), ([21.0, 57.8], 1300), ([22.5, 58.0], 1900)], step=3.4, highlight=HLB, legend=LEG, **DAY(5),
   cities=[mk(BORNT, "STRIKE 1", a, RED, "target", 9), mk(KLT, "STRIKE 2", a, RED, "target", 9)],
   labels=[lb([22.0, 60.8], "BOTH CONVENTIONAL", W("p27", "conventional"), YELLOW), lb([12.5, 58.0], "LANE CLOSED BY FORCE", W("p27", "shows"), AMBER), lb([27.0, 56.5], "NO CLEARING UNDER FIRE", W("p27", "clearance"), BLUE)])
a, b = S("p28"), W("p28", "mine-clearance")
RG("c4-turn", a, b, [(offp(BORNT, 60, 0), 700), (offp(BORNT, 90, 0), 560)], step=3.2, highlight=HLNATO + HLDN + HLRU, **DAY(5),
   ships=[ship([BORNT, [13.0, 55.2]], a + 1.5, b, "ally", BLUE, "ESCORT GROUP TURNS BACK", 24, t=a)], cities=[mk(BORN, "BORNHOLM", a, WHITE, "dot", 7)])
a, b = b, W("p28", "by")
RG("c4-pull", a, b, [(offp(KLT, 80, 0), 420), (offp(KLT, 40, 0), 520)], step=3.2, highlight=HLNATO + HLRU, **DAY(5),
   ships=[ship([KLT, offp(KLT, -140, 0)], a + 0.6, b, "ally", BLUE, "CLEARANCE GROUP PULLS OUT", 24, t=a)], cities=[mk(TALL, "TALLINN", a, BLUE, "dot", 7)])
a, b = b, S("p29")
RG("c4-closed", a, b, [([25.5, 59.9], 560), ([25.5, 59.9], 400)], step=2.8, highlight=HLRU + HLNATO, **DAY(5),
   zones=[zn(LANEZ, a + 0.3, RED, "LANE CLOSED IN PRACTICE", 0.18, True)], labels=[lb([25.5, 60.6], "WHAT DOES RUSSIA DO WITH THAT?", W("p28", "question"), YELLOW)])
a, b = S("p29"), W("p29", "this")
RG("c4-brigade", a, b, [(offp(KING, -20, 0), 360), (KING, 220)], step=2.8, highlight=HLRU + HLNATO, **DAY(6, "DAY SIX, MINUTE ZERO"),
   cities=[mk(KING, "ISKANDER-M BRIGADE", a, AMBER, "base", 9), mk(NARVA := [28.2, 59.38], "NARVA", a, WHITE, "dot", 6)], labels=[lb(offp(KING, 40, 40), "RECEIVES AN ORDER", W("p29", "receives"), RED)])
a, b = b, W("p29", "choice")
RG("c4-sim", a, b, [(KING, 220), (offp(KING, -90, 0), 520)], step=3.0, highlight=HLRU + HLNATO, **DAY(6, "DAY SIX, MINUTE ZERO"),
   cities=[mk(KING, "THIS SITE IS SIMULATED", a, AMBER, "base", 9)])
a, b = b, S("p30")
add(id="c4-yield", type="bars", start=round(a, 3), end=round(b, 3), tag="SIMULATION", title="WARHEAD YIELD, KILOTONS", sub="our choice sits inside one published estimate",
    bars=[{"label": "LOW ESTIMATE", "value": 5, "display": "5 KT", "color": MUTED}, {"label": "OUR SIMULATION", "value": 10, "display": "10 KT", "color": RED}, {"label": "HIGH ESTIMATE", "value": 50, "display": "50 KT", "color": MUTED}])
a, b = S("p30"), W("p30", "no")
RG("c4-strip", a, b, [(offp(GZ, 0, 0), 300), (offp(GZ, 0, 0), 180)], step=3.0, highlight=HLNATO + HLRU, **DAY(6, "DAY SIX, MINUTE ZERO"),
   cities=[mk(GZ, "THE POINT", a, RED, "target", 9)], labels=[lb(offp(GZ, 0, 60), "FINNISH TERRITORIAL SEA", a + 0.5, BLUE), lb(offp(GZ, 0, -60), "ESTONIAN TERRITORIAL SEA", W("p30", "territorial"), BLUE), lb(offp(GZ, 30, 12), "INTERNATIONAL WATERS", W("p30", "open"), WHITE)])
a, b = b, S("p31")
RG("c4-message", a, b, [(offp(GZ, 0, 0), 200), (offp(GZ, 0, 0), 420)], step=2.8, highlight=HLNATO + HLRU, **DAY(6, "DAY SIX, MINUTE ZERO"),
   cities=[mk(GZ, "NO SHIP IS THE TARGET", a, RED, "target", 9)], labels=[lb(offp(GZ, 0, -40), "A MESSAGE, NOT A STRIKE", W("p30", "message"), YELLOW)])
a, b = S("p31"), S("p32")
RG("c4-flight", a, b, [(offp(GZ, 55, 0), 400), (offp(GZ, 25, 0), 240)], step=2.2, highlight=HLNATO + HLRU, **cd(a, b, a, b - 0.3, 180, "SINCE LAUNCH"),
   ships=[fly(a, b, KING, GZ, a, b - 0.2, "ISKANDER-M", 26, RED, "pla")], cities=[mk(KING, "LAUNCHER (SIMULATED)", a, AMBER, "base", 8), mk(GZ, "THE POINT", a, RED, "target", 8)],
   labels=[lb(offp(GZ, 50, 40), "156 KM · 3 MIN", W("p31", "three"), RED)])

# ================================================================== Chapter 05 [SIMULATION]
cdur = round(max(2.4, min(3.6, W("p32", "bursts") - S("p32") + 0.05)), 2)
C5 = S("p32") + cdur + 0.1
a = chapter("c5-card", S("p32"), cdur, "CHAPTER 05", "One warhead, ring by ring", "SIMULATION")
b = W("p32", "fireball")
CT("c5-flash", a, b, CITY, GZ, [(offp(GZ, 0, -1.2), 30), (offp(GZ, 0, -1.2), 22), (offp(GZ, 0, -1.2), 14)], step=2.4, flash=a + 0.1, **CK5(a),
   rings=[rk("fire", a + 1.0)], labels=[lb(GZ, "GROUND ZERO: OPEN WATER", a + 0.5, WHITE)])
a, b = b, S("p33")
CT("c5-fire", a, b, CITY, GZ, [(GZ, 8), (GZ, 5), (GZ, 3.4)], step=2.4, **CK5(a), rings=[rk("fire", a - 1)],
   labels=[lb(offp(GZ, 0.5, 0.3), "FIREBALL: ABOUT 150 M RADIUS", a + 0.3, WHITE)])
a, b = S("p33"), W("p33", "land")
CT("c5-20", a, b, CITY, GZ, [(GZ, 3.6), (GZ, 2.2)], step=2.4, **CK5(a), rings=[rk("fire", a - 1), rk("p20", W("p33", "twenty"))],
   labels=[lb(offp(GZ, 0.55, 0.3), "20 PSI: 300 M", W("p33", "three"), ORANGE)])
a, b = b, S("p34")
CT("c5-sea", a, b, CITY, GZ, [(GZ, 2.2), (GZ, 5), (GZ, 30)], step=2.4, **CK5(a), rings=[rk("fire", a - 1), rk("p20", a - 1)],
   labels=[lb(offp(GZ, 3, 1.5), "NOTHING BUILT HERE: IT IS SEA", W("p33", "sea"), YELLOW)])
def rgs(*keys):
    r = []
    for k in keys:
        d = {"fire": (FX["fireball_km"], WHITE), "p20": (FX["psi20_km"], ORANGE), "p5": (FX["psi5_km"], RED), "b": (FX["thermal3_km"], AMBER), "p1": (FX["psi1_km"], TEAL)}[k]
        r.append(rg(GZ, d[0], 0.0, d[1], None, False))
    return r


a, b = S("p34"), W("p34", "that")
RG("c5-5", a, b, [(GZ, 150), (GZ, 170)], step=3.2, highlight=HLNATO + HLRU, **CK5(a), rings=rgs("fire", "p20") + [rg(GZ, FX["psi5_km"], W("p34", "five"), RED, None, False)],
   cities=[mk(GZ, None, a, RED, "target", 8), mk(VAIN, "VAINDLOO", a, WHITE, "dot", 7), mk(HELS, "HELSINKI", a, BLUE, "dot", 7), mk(TALL, "TALLINN", a, BLUE, "dot", 7)],
   labels=[lb(offp(GZ, -45, 22), "5 PSI: 1.46 KM", W("p34", "five"), RED)])
a, b = b, W("p34", "third-degree")
RG("c5-area", a, b, [(GZ, 170), (GZ, 190)], step=3.2, highlight=HLNATO + HLRU, **CK5(a), rings=rgs("fire", "p20", "p5"),
   cities=[mk(GZ, None, a, RED, "target", 8), mk(VAIN, "VAINDLOO", a, WHITE, "dot", 7), mk(HELS, "HELSINKI", a, BLUE, "dot", 7), mk(TALL, "TALLINN", a, BLUE, "dot", 7)],
   ships=[ship([offp(GZ, -30, -12)] * 2, a, b, "cargo", WHITE, "A SHIP", 22, t=a + 0.4, wake=False)],
   labels=[lb(offp(GZ, -50, 28), "6.7 SQ KM INSIDE 5 PSI", W("p34", "square"), RED)])
a, b = b, S("p35")
RG("c5-burn", a, b, [(GZ, 190), (GZ, 160)], step=3.2, highlight=HLNATO + HLRU, **CK5(a), rings=rgs("fire", "p20", "p5") + [rg(GZ, FX["thermal3_km"], a + 0.3, AMBER, None, False)],
   cities=[mk(GZ, None, a, RED, "target", 8), mk(VAIN, "VAINDLOO", a, WHITE, "dot", 7), mk(HELS, "HELSINKI", a, BLUE, "dot", 7)],
   labels=[lb(offp(GZ, -50, 30), "THIRD-DEGREE BURNS: 1.62 KM", a + 0.6, AMBER)])
a, b = S("p35"), S("p36")
RG("c5-1", a, b, [(GZ, 160), (GZ, 200)], step=3.2, highlight=HLNATO + HLRU, **CK5(a), rings=rgs("fire", "p20", "p5", "b") + [rg(GZ, FX["psi1_km"], W("p35", "one"), TEAL, None, False)],
   cities=[mk(GZ, None, a, RED, "target", 8), mk(VAIN, "VAINDLOO", a, WHITE, "dot", 7), mk(HELS, "HELSINKI", a, BLUE, "dot", 7), mk(TALL, "TALLINN", a, BLUE, "dot", 7)],
   labels=[lb(offp(GZ, -55, 32), "1 PSI: WINDOWS, 3.95 KM", W("p35", "windows"), TEAL)])
a, b = S("p36"), W("p36", "nearest")
RG("c5-inside", a, b, [(GZ, 150), (GZ, 170)], step=3.0, highlight=HLNATO + HLRU, **CK5(a),
   rings=[rg(GZ, 3.95, a - 1, TEAL, None, False), rg(GZ, 1.46, a - 1, RED, None, False)], cities=[mk(GZ, "EVERYTHING INSIDE: OPEN WATER", a, RED, "target", 9)])
a, b = b, W("p36", "estonian")
RG("c5-dist", a, b, [(offp(GZ, 0, 10), 190), (offp(GZ, 10, 10), 240)], step=3.0, highlight=HLNATO + HLRU, **CK5(a),
   rings=[rg(GZ, 3.95, a - 1, TEAL, None, False)], cities=[mk(GZ, None, a, RED, "target", 8), mk(VAIN, "VAINDLOO 22 KM", W("p36", "nearest"), WHITE, "dot", 8), mk(offp(GZ, 0, 34), "FINNISH COAST 34 KM", W("p36", "finnish"), BLUE, "dot", 8)],
   lines=[ln(GZ, VAIN, a + 0.2, a + 1.2, WHITE, None, True, 2), ln(GZ, offp(GZ, 0, 34), W("p36", "finnish"), W("p36", "finnish") + 1, BLUE, None, True, 2)])
a, b = b, W("p36", "none")
RG("c5-far", a, b, [(offp(GZ, 0, 0), 240), (offp(GZ, -10, 0), 300)], step=3.0, highlight=HLNATO + HLRU, **CK5(a),
   rings=[rg(GZ, 3.95, a - 1, TEAL, None, False)], cities=[mk(GZ, None, a, RED, "target", 8), mk(offp(GZ, 0, -48), "ESTONIAN COAST 48 KM", a + 0.2, BLUE, "dot", 8), mk(HELS, "HELSINKI 66 KM", W("p36", "helsinki"), BLUE, "dot", 8)],
   lines=[ln(GZ, offp(GZ, 0, -48), a + 0.2, a + 1.2, BLUE, None, True, 2), ln(GZ, HELS, W("p36", "helsinki"), W("p36", "helsinki") + 1, BLUE, None, True, 2)])
a, b = b, S("p37")
RG("c5-none", a, b, [(offp(GZ, -5, 0), 300), (offp(GZ, -5, 0), 190)], step=2.6, highlight=HLNATO + HLRU, **CK5(a),
   rings=[rg(GZ, 3.95, a - 1, TEAL, None, False)], cities=[mk(GZ, "NONE INSIDE ANY RING", a, RED, "target", 9), mk(VAIN, "VAINDLOO", a, WHITE, "dot", 7), mk(HELS, "HELSINKI", a, BLUE, "dot", 7), mk(TALL, "TALLINN", a, BLUE, "dot", 7)])
a, b = S("p37"), W("p37", "ship")
CT("c5-nostudy", a, b, CITY, GZ, [(GZ, 12), (GZ, 18)], step=3.0, **CK5(a), rings=[rk("fire", a - 1), rk("p5", a - 1), rk("p1", a - 1)],
   labels=[lb(offp(GZ, 3.0, 2.5), "NO PUBLISHED STUDY OF THIS", a + 0.4, YELLOW), lb(offp(GZ, -3.5, -2.8), "NO WAVES OR SHIP DAMAGE", W("p37", "waves"), WHITE)])
a, b = b, W("p37", "beyond")
CT("c5-dist2", a, b, CITY, GZ, [(GZ, 12), (GZ, 10)], step=3.0, **CK5(a), rings=[rk("fire", a - 1), rk("p5", a - 1), rk("p1", a - 1)],
   ships=[ship([offp(GZ, 4.5, 3.0), offp(GZ, 4.5, 3.0)], a, b, "cargo", WHITE, "A SHIP, 5.4 KM OUT", 22, t=a + 0.3, wake=False)],
   labels=[lb(offp(GZ, -3.0, 3.0), "WE DRAW ONLY DISTANCE", W("p37", "draw"), YELLOW)])
a, b = b, S("p38")
CT("c5-faded", a, b, CITY, GZ, [(GZ, 10), (GZ, 14)], step=3.0, **CK5(a), rings=[rk("fire", a - 1), rk("p5", a - 1), rk("p1", a - 1)],
   labels=[lb(offp(GZ, 4.4, 2.6), "BEYOND 4 KM: FADED", a + 0.3, TEAL)])
a, b = S("p38"), W("p38", "least")
RG("c5-why", a, b, [(offp(GZ, 20, 10), 360), (offp(GZ, 30, 10), 560)], step=3.2, highlight=HLNATO + HLRU, **FIX("SIMULATION", "OUR CHOICE"),
   cities=[mk(GZ, "THE BURST", a, RED, "target", 9), mk(PRIM, "PRIMORSK", a, AMBER, "base", 8), mk(USTL, "UST-LUGA", a, AMBER, "base", 8), mk(HELS, "HELSINKI", a, BLUE, "dot", 7), mk(TALL, "TALLINN", a, BLUE, "dot", 7)],
   labels=[lb(offp(GZ, -90, -30), "AWAY FROM ANY PORT", W("p38", "away"), YELLOW)])
a, b = b, S("p39")
G2("c5-nobody", a, b, [(a, 58, 22, 215), (a + 2.4, 56, 30, 190), (b, 52, 28, 160)], highlight=[{"iso": "643", "color": AMBER}, {"iso": "246", "color": BLUE}, {"iso": "233", "color": BLUE}], **FIX("SIMULATION", "OUR CHOICE"),
   markers=[mk(GZ, "THE LEAST ESCALATORY STEP WE COULD DESIGN", 0.3, RED, "target", 8)], caption="Whether any state would take it, nobody knows.")

# ================================================================== Chapter 06 [SIMULATION]
a = chapter("c6-card", S("p39"), 3.7, "CHAPTER 06", "The day after", "SIMULATION")
b = S("p40")
RG("c6-dark", a, b, [([25.5, 59.95], 600), ([25.5, 59.95], 760)], step=2.0, highlight=HLRU + HLNATO, **DAY(7, "THE DAY AFTER"),
   zones=[zn(LANEZ, a - 3.0, RED, "THE LANE GOES DARK", 0.22, True)], labels=[lb([25.5, 60.7], "THE LANE IS THE POINT", a + 0.2, YELLOW)], cities=[mk(GZ, None, a, RED, "target", 7)])
a, b = S("p40"), W("p40", "which")
RG("c6-ports", a, b, [(offp(PRIM, -50, -30), 420), (offp(USTL, 0, 20), 280), (offp(PRIM, -50, -30), 440)], step=3.2, highlight=HLRU + HLNATO, **DAY(7, "THE DAY AFTER"),
   cities=[mk(PRIM, "PRIMORSK", a, RED, "base", 10), mk(USTL, "UST-LUGA", a, RED, "base", 10)], labels=[lb(offp(PRIM, -120, 70), "LOADING STOPS", W("p40", "stop"), RED), lb(offp(USTL, 70, -60), "MARCH 2026: HALTED BEFORE", W("p40", "march"), TEAL)], source=SRC_P)
a, b = b, S("p41")
RG("c6-assume", a, b, [(offp(PRIM, -100, -40), 520), ([24.5, 59.8], 760)], step=3.0, highlight=HLRU + HLNATO, **DAY(7, "THE DAY AFTER"),
   cities=[mk(PRIM, "PRIMORSK", a, RED, "base", 9), mk(USTL, "UST-LUGA", a, RED, "base", 9)], labels=[lb([24.0, 60.6], "HOW LONG: OUR ASSUMPTION", a + 0.2, YELLOW)])
a, b = S("p41"), W("p41", "cables", 2)
RG("c6-ferries", a, b, [(offp(HELS, 10, -30), 260), (offp(HELS, 10, -40), 190)], step=3.4, highlight=HLNATO, **DAY(7, "THE DAY AFTER"),
   lines=[ln(HELS, TALL, a + 0.5, a + 2.5, WHITE, "FERRY ROUTE", False, 3)], cities=[mk(HELS, "HELSINKI", a, BLUE, "dot", 9), mk(TALL, "TALLINN", a, BLUE, "dot", 9)],
   labels=[lb(offp(HELS, 90, 15), "3 MILLION+ A YEAR (BLOOMBERG)", W("p41", "million"), YELLOW)])
a, b = b, W("p41", "in")
RG("c6-cables", a, b, [(offp(EAGLE, 0, -10), 300), (offp(EAGLE, 20, -10), 220)], step=3.0, highlight=HLNATO, **DAY(7, "THE DAY AFTER"), source=SRC_C,
   lines=[ln(PORV, ANIJA, a + 0.2, a + 1.4, RED, "ESTLINK 2 (APPROX.)", False, 4)], cities=[mk(PORV, "PORVOO", a, BLUE, "dot", 7), mk(ANIJA, "ANIJA", a, BLUE, "dot", 7)], labels=[lb(offp(EAGLE, 70, 40), "DAMAGED BEFORE", W("p41", "damaged"), YELLOW)])
a, b = b, S("p42")
RG("c6-port", a, b, [(offp(HELS, 10, -30), 230), (offp(HELS, 10, -30), 330)], step=3.2, highlight=HLNATO, **DAY(7, "THE DAY AFTER"),
   ships=[ship([offp(HELS, 3, -3)] * 2, a, b, "ally", WHITE, "FERRY IN PORT", 20, t=a, wake=False), ship([offp(TALL, 3, 3)] * 2, a, b, "ally", WHITE, "FERRY IN PORT", 20, t=a + 0.2, wake=False)],
   cities=[mk(HELS, "HELSINKI", a, BLUE, "dot", 8), mk(TALL, "TALLINN", a, BLUE, "dot", 8)], labels=[lb(offp(HELS, 80, -75), "OPERATORS WAIT FOR WORD", a + 2.5, YELLOW)])
a, b = S("p42"), W("p42", "engine")
RG("c6-wind", a, b, [(offp(GZ, 0, 0), 300), (offp(GZ, 20, 0), 420)], step=3.2, highlight=HLNATO + HLRU, **DAY(7, "THE DAY AFTER"),
   cities=[mk(GZ, "THE BURST", a, RED, "target", 8)], labels=[lb(offp(GZ, -90, 40), "WESTERLY WIND (ASSUMED)", W("p42", "westerly"), YELLOW)])
a, b = b, S("p43")
RG("c6-plume", a, b, [(offp(GZ, 30, 0), 420), (offp(GZ, 60, 10), 520)], step=3.2, highlight=HLNATO + HLRU, **DAY(7, "THE DAY AFTER"),
   plume={"at": GZ, "bearing": 85, "lengthKm": 90, "widthKm": 10, "t0": a + 0.3, "t1": a + 5.5, "color": ORANGE, "label": "THIN PLUME, NO DOSE SHOWN"},
   cities=[mk(GZ, None, a, RED, "target", 8), mk(HELS, "HELSINKI", a, BLUE, "dot", 7), mk(TALL, "TALLINN", a, BLUE, "dot", 7), mk(SPB, "SAINT PETERSBURG", a, AMBER, "dot", 7)],
   labels=[lb(offp(GZ, 50, 25), "DRIFTS EAST", W("p42", "thin"), ORANGE), lb(offp(GZ, -10, 45), "AWAY FROM HELSINKI AND TALLINN", W("p42", "away"), WHITE), lb(offp(GZ, 100, -45), "NO DOSE SHOWN", W("p42", "no"), YELLOW)])
a, b = S("p43"), W("p43", "announced")
RG("c6-kal", a, b, [(offp(USTL, -200, -200), 1000), (offp([23.0, 56.5], 0, 0), 900)], step=3.4, highlight=HLRU + HLB, legend=LEG, **DAY(7, "THE DAY AFTER"), source=SRC_K,
   lines=[ln(USTL, [20.0, 54.65], a + 0.5, a + 5.0, AMBER, "SEA ROUTE TO KALININGRAD", True, 3)], labels=[lb([24.0, 58.2], "MOST FREIGHT GOES BY SEA", W("p43", "most"), YELLOW)], cities=[mk(USTL, "UST-LUGA", a, AMBER, "base", 8), mk(KAL, "KALININGRAD", a, AMBER, "base", 8)])
a, b = b, S("p44")
RG("c6-30", a, b, [([22.0, 56.8], 900), ([21.5, 56.0], 700)], step=3.2, highlight=HLRU + HLB, **DAY(7, "THE DAY AFTER"), source=SRC_K,
   ships=[ship([[26.5, 59.4], [21.0, 56.0]], a, b, "cargo", AMBER, "FERRY", 20, t=a, wake=False)], labels=[lb([24.0, 56.4], "ABOUT 30 SHIPS AND FERRIES", a + 0.3, YELLOW), lb([18.5, 58.0], "RAIL FERRIES DUE ABOUT 2030", W("p43", "rail"), WHITE)],
   cities=[mk(KAL, "KALININGRAD", a, AMBER, "base", 8)])
a, b = S("p44"), W("p44", "sanctioned")
RG("c6-danish", a, b, [(offp(DROG, 0, 40), 420), (offp(DROG, -20, 20), 300)], step=3.2, highlight=HLDN, **DAY(7, "THE DAY AFTER"),
   labels=[lb(offp(DROG, 60, 100), "DANISH STRAITS GO QUIET", a + 0.3, YELLOW)], cities=[mk(COPH, "COPENHAGEN", a, BLUE, "dot", 8), mk(HELSB, "HELSINGBORG", a, BLUE, "dot", 7)])
a, b = b, S("p45")
RG("c6-wait", a, b, [(offp(DROG, 0, 20), 420), (offp(DROG, 0, 20), 650)], step=3.0, highlight=HLDN, **DAY(7, "THE DAY AFTER"), source=SRC_D,
   ships=[ship([offp(DROG, dx, dy)] * 2, a, b, "tanker", AMBER, None, 18, t=a + 0.2 * i, wake=False) for i, (dx, dy) in enumerate([(-30, 20), (-10, 30), (20, -20), (-40, -5)])],
   labels=[lb(offp(DROG, 80, 110), "SANCTIONED TANKERS NOW WAIT", W("p44", "wait"), AMBER)])
a, b = S("p45"), W("p45", "ask")
RG("c6-nato", a, b, [([18.0, 57.5], 1800), ([14.0, 56.0], 2800)], step=3.2, highlight=HLB, legend=LEG, **DAY(7, "THE DAY AFTER"),
   lines=[ln(HELS, [4.35, 50.85], a + 0.5, a + 3.5, BLUE, "CONSULTATIONS", False, 3), ln(TALL, [4.35, 50.85], a + 0.7, a + 3.7, BLUE, None, False, 3)],
   cities=[mk(HELS, "FINLAND", a, BLUE, "dot", 8), mk(TALL, "ESTONIA", a, BLUE, "dot", 8), mk([4.35, 50.85], "NATO, BRUSSELS", a + 0.5, BLUE, "base", 8)])
a, b = b, W("p45", "doors")
RG("c6-stops", a, b, [(offp([10.0, 53.0], 0, 0), 2600), ([14.0, 55.0], 2100)], step=3.4, highlight=HLB, **DAY(7, "THE DAY AFTER"),
   labels=[lb([14.0, 62.0], "THE SIMULATION STOPS HERE", a + 0.3, YELLOW), lb([5.0, 56.0], "BEFORE THE ALLIED DECISION", W("p45", "before"), WHITE)])
a, b = b, S("p46")
RG("c6-shut", a, b, [([18.5, 57.5], 1500), ([18.5, 57.5], 1250)], step=3.0, highlight=HLB, **DAY(7, "THE DAY AFTER"),
   cities=[mk(MOUTH, "DOOR 1: SHUT", a, RED, "ring", 9), mk(DROG, "DOOR 2: SHUT", a + 0.5, RED, "ring", 9)], labels=[lb([18.0, 61.0], "NEXT MOVE: NOT OURS", a + 1.6, YELLOW)])
a, b = S("p46"), S("p47")
RG("c6-water", a, b, [(offp(GZ, 0, 0), 150), (offp(GZ, 20, 0), 320), (offp(GZ, 60, 0), 640)], step=2.8, highlight=HLNATO + HLRU, **DAY(7, "THE DAY AFTER"),
   labels=[lb(offp(GZ, 0, 20), "THE SEA IS JUST WATER AGAIN", a + 0.4, WHITE)])

# ------------------------------------------------------------------ end slate and output
add(id="end", type="endslate", start=round(S("p47"), 3), end=END, tag="", title="Next scenario", line="The time to impact atlas: how long one missile takes to reach each capital.")

# ------------------------------------------------------------------ merge short neighbours into longer keyed shots (after 90 s)
LIM = 18.0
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
b0 = max(0.0, round(min(FLT - 0.3, W("p02", "simulation") - 0.3), 2))
flash_ts = [s["start"] + s["flashT"] + 0.1 for s in shots if s.get("flashT") is not None] + [s["burst"]["t"] + s["start"] + 0.1 for s in shots if "burst" in s and s["burst"]["t"] >= 0]
booms = sorted(round(t, 2) for t in flash_ts)
episode = {"slug": EP.name, "fps": 60, "width": 1920, "height": 1080, "durationSeconds": END,
           "banner": {"start": b0, "end": round(b0 + 3.0, 2)},
           "musicPlan": [
               {"src": "bed_tense.mp3", "from": 0, "to": S("p05") + 1, "loop": [3, 92], "gain_db": -14},
               {"src": "bed.mp3", "from": S("p05") - 1, "to": S("p18") + 1, "loop": [2, 174], "gain_db": -17},
               {"src": "bed_tense.mp3", "from": S("p18") - 1, "to": END, "loop": [3, 92], "gain_db": -14},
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
