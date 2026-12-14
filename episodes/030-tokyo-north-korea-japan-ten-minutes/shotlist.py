"""Director pass for episode 030: one simulated Nodong launch at Tokyo Station, payoff first (flash on "detonates", about 3.8 s, under the banner).
Actors: Japan teal, North Korea amber, red for strikes and SIMULATION.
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


ST = {s["id"]: s for s in sc["strikes"]}
FX = ST["nodong-tokyo"]["effects"]
GZ = [ST["nodong-tokyo"]["target_lon"], ST["nodong-tokyo"]["target_lat"]]
KING = [ST["nodong-tokyo"]["launch_lon"], ST["nodong-tokyo"]["launch_lat"]]
CITY = "tokyo"
END = round(max(w["end"] for w in WORDS if not w["word"].startswith("[")) + 10, 2)
SUNAN, PYO, SEO, HAM = [125.67, 39.22], [125.75, 39.02], [126.98, 37.57], [127.54, 39.92]
SAPP, AOM, HAKO, ERIMO = [141.35, 43.06], [140.74, 40.82], [140.73, 41.77], [143.25, 41.93]
SEND, NIIG, OSAK, NAGO = [140.87, 38.27], [139.05, 37.92], [135.5, 34.69], [136.9, 35.18]
YOKO, CHIB, SAIT, HACH = [139.64, 35.45], [140.12, 35.61], [139.65, 35.86], [139.32, 35.67]
PUNG, HIRO, KENG, BUSAN, VLAD = [129.08, 41.28], [132.46, 34.39], [130.8, 32.8], [129.04, 35.18], [131.89, 43.12]
LAND17A, LAND17B, LAND22 = [148.7, 42.0], [155.0, 41.0], [158.0, 40.0]
MUBONG = [126.4, 40.0]
HLJ = [hl("392", TEAL, 0.08), hl("408", AMBER, 0.09)]
HLJK = HLJ + [hl("410", WHITE, 0.04)]
LEG = [{"text": "JAPAN", "color": TEAL}, {"text": "NORTH KOREA", "color": AMBER}]
CLN = [cl("408", "NORTH KOREA", AMBER), cl("392", "JAPAN", TEAL)]
CTX = [("PYONGYANG", PYO), ("SEOUL", SEO), ("SAPPORO", SAPP), ("AOMORI", AOM), ("SENDAI", SEND), ("NIIGATA", NIIG), ("OSAKA", OSAK),
       ("NAGOYA", NAGO), ("YOKOHAMA", YOKO), ("BUSAN", BUSAN), ("VLADIVOSTOK", VLAD), ("HAKODATE", HAKO)]
SRC_A = "CSIS Missile Threat; Al Jazeera, 2017-08-29"
SRC_B = "CSIS Missile Threat; UCS, 2017-09"
SRC_C = "CBS News; Nippon.com, 2022-10-04"
SRC_D = "CP24; The Defense Post, 2026-12-09"
SRC_E = "SIPRI, 2026-06-08; CRS IF10472, 2026-10-13"
SRC_F = "Arms Control Association; CSIS Missile Threat"
SRC_G = "CSIS Missile Threat; TIME"
SRC_H = "Arab News, 2026-03-31"
SRC_I = "TIME (38 North study, 2017)"
SRC_J = "Nippon.com; CBC; Al Jazeera"


def MAINT(**k):
    return k


# ------------------------------------------------------------------ flight clock and the missile (piecewise: alert at T+03:00)
LT = round(S("p24") + 3.0, 2)
DET = W("p32", "detonates")
ANCH = [(LT, 0.0), (S("p26"), 180.0), (DET, 390.0)]


def story(t):
    if t <= ANCH[0][0]:
        return 0.0
    for (t0, s0), (t1, s1) in zip(ANCH, ANCH[1:]):
        if t <= t1:
            return s0 + (s1 - s0) * (t - t0) / (t1 - t0)
    return 390.0


def ckp(a, b, label="SINCE LAUNCH"):
    s0 = story(a)
    return {"clock": "T+" + mmss(s0), "clockLabel": label, "clockRate": round((story(b) - s0) / (b - a), 2)}


def MF(a, b, label="NODONG-CLASS", size=26):
    fa, fb = story(a) / 390.0, story(b) / 390.0
    if story(b) <= 0:
        return []
    return [ship([lerp(KING, GZ, fa), lerp(KING, GZ, fb)], a, b, "pla", RED, label, size, t=a + 0.02)]


def aegis(a, b, at, label="AEGIS SHIP", t=None):
    return ship([at, at], a, b, "ally", TEAL, label, 22, t=a if t is None else t, wake=False)


def rgs(*keys):
    r = []
    for k in keys:
        d = {"fire": (FX["fireball_km"], WHITE), "p20": (FX["psi20_km"], ORANGE), "p5": (FX["psi5_km"], RED), "b": (FX["thermal3_km"], AMBER), "p1": (FX["psi1_km"], TEAL)}[k]
        r.append(rg(GZ, d[0], 0.0, d[1], None, False))
    return r


def CKO(a):
    return {"clock": "T+" + mmss(390 + (a - FLT)), "clockLabel": "SINCE LAUNCH", "clockRate": 1}


def tline(sid, a, b, title, sub, segs, hl_=None, cur=None, total=6.5, tag="SIMULATION", **kw):
    d = dict(id=sid, type="timeline", start=round(a, 3), end=round(b, 3), tag=tag, title=title, sub=sub, total=total, unit="min", segments=segs, **kw)
    if hl_:
        d["highlight"] = hl_
    if cur is not None:
        d["cursorTo"] = cur
    add(**d)


def HOLD(v):
    return v


# ================================================================== Cold open [SIMULATION]
FLT = round(W("p01", "detonates") + 0.05, 2)
S2, S3, S4, S5 = S("p02"), S("p03"), S("p04"), S("p05")
a, b = 0.0, FLT
RG("open-run", a, b, [([133.0, 38.0], 1700), ([137.5, 36.4], 800)], step=2.0, highlight=HLJ, countryLabels=[cl("408", "NORTH KOREA", AMBER)], **cd(a, b, 0, FLT, 390, "SINCE LAUNCH"),
   ships=[fly(a, b, KING, GZ, 0.0, FLT, "MISSILE", 26, RED, "pla")],
   cities=[mk(KING, "LAUNCHER (SIMULATED)", 0.0, AMBER, "base", 8), mk(GZ, "TOKYO STATION", 0.0, RED, "target", 8), mk(YOKO, "YOKOHAMA", 1.8, WHITE, "dot", 6)],
   labels=[lb([134.0, 40.9], "SEA OF JAPAN", 0.7, WHITE), lb([137.6, 37.2], "JAPAN", 0.5, TEAL)])
a, b = FLT, S2
CT("open-flash", a, b, CITY, GZ, [(offp(GZ, 0, -1.0), 30), (offp(GZ, 0, -1.0), 22), (offp(GZ, 0, -1.0), 28)], step=2.0, flash=a + 0.1, **CKO(a),
   rings=[rk("fire", a + 0.3), rk("p20", a + 0.9), rk("p5", a + 1.6)], labels=[lb(offp(GZ, -5, 3), "TOKYO STATION", a + 0.4, WHITE)])
a, b = S2, S3
CT("open-notreal", a, b, CITY, GZ, [(offp(GZ, 0, -1.5), 24), (offp(GZ, 0, -1.5), 32), (offp(GZ, 0, -1.5), 40)], step=2.6, **CKO(a),
   rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a + 1.6), rk("p1", a + 3.2)],
   labels=[lb(offp(GZ, -9, 3), "IT HAS NOT HAPPENED", W("p02", "not"), YELLOW), lb(offp(GZ, 11, -6), "SIMULATION", W("p02", "simulation"), RED)])
a, b = S3, W("p03", "ten")
RG("open-earlier", a, b, [([133.0, 38.2], 1700), ([133.5, 38.0], 1500)], step=2.4, highlight=HLJ, countryLabels=CLN, **CKD(a, 390, "BEFORE THE FLASH", 1),
   lines=[ln(KING, GZ, a + 0.3, a + 1.8, RED, "6.5 MINUTES", True, 3)], cities=[mk(KING, "LAUNCHER (SIMULATED)", a, AMBER, "base", 8), mk(GZ, "TOKYO", a, RED, "target", 8)])
a, b = b, W("p03", "road")
RG("open-ten", a, b, [(offp(KING, 60, -20), 700), (offp(KING, 20, 0), 480)], step=2.0, highlight=HLJ, **FIX("06:10", "JAPAN TIME"),
   cities=[mk(KING, "LAUNCHER (SIMULATED)", a, AMBER, "base", 8), mk(SEO, "SEOUL", a, WHITE, "dot", 6)], labels=[lb(offp(KING, 90, 70), "TEN PAST SIX", a + 0.3, YELLOW)])
a, b = b, S4
RG("open-road", a, b, [(offp(KING, 20, 0), 380), (offp(KING, 6, 0), 200)], step=2.6, highlight=HLJ, **FIX("T+00:00", "SINCE LAUNCH"),
   cities=[mk(KING, "ONE LAUNCHER", W("p03", "launcher"), AMBER, "base", 10), mk(HAM, "HAMHUNG", a + 0.3, WHITE, "dot", 6)],
   labels=[lb(offp(KING, 70, 45), "EAST COAST ROAD", a + 0.3, WHITE), lb(offp(KING, -40, -45), "ONE MISSILE RAISED", W("p03", "missile"), RED)])
a, b = S4, W("p04", "question")
RG("open-nobody", a, b, [(offp(GZ, -20, 0), 360), (offp(GZ, 0, 0), 190)], step=2.6, highlight=HLJ, **FIX("06:10", "JAPAN TIME"),
   cities=[mk(GZ, "TOKYO STATION", a, RED, "target", 8), mk(YOKO, "YOKOHAMA", a, WHITE, "dot", 7), mk(SAIT, "SAITAMA", a, WHITE, "dot", 7), mk(CHIB, "CHIBA", a, WHITE, "dot", 7)],
   labels=[lb(offp(GZ, -60, 35), "NOBODY KNOWS YET", a + 0.3, YELLOW)])
a, b = b, S5
CT("open-platforms", a, b, CITY, GZ, [(offp(GZ, 0, -0.4), 14), (offp(GZ, 0, -0.2), 6), (GZ, 3.0)], step=2.2, **FIX("06:10", "JAPAN TIME"),
   labels=[lb(offp(GZ, 1.6, 0.8), "HOW MANY MINUTES?", W("p04", "many"), YELLOW), lb(offp(GZ, -1.4, -0.6), "THE PLATFORMS", W("p04", "platforms"), WHITE)])

# ================================================================== Chapter 01 [REAL DATA]
a = chapter("c1-card", S5, 3.7, "CHAPTER 01", "The morning the sirens sounded", "REAL DATA")
b = S("p06")
RG("c1-sunan", a, b, [(offp(SUNAN, 40, 0), 520), (offp(SUNAN, 90, 20), 320)], step=2.2, tag="REAL DATA", source=SRC_A, highlight=HLJ, **FIX("29 AUG 2017", "REAL EVENT"),
   ships=[ship([SUNAN, offp(SUNAN, 90, 25)], a + 0.8, b, "pla", RED, "HWASONG-12", 24, t=a + 0.8)],
   cities=[mk(SUNAN, "SUNAN", a, AMBER, "base", 8), mk(PYO, "PYONGYANG", a + 0.2, WHITE, "dot", 7)])
PATH17 = [SUNAN, ERIMO, LAND17A]
a, b = S("p06"), W("p06", "crossed")
RG("c1-peak", a, b, [([135.0, 41.5], 1400), ([140.0, 42.0], 1000)], step=2.4, tag="REAL DATA", source=SRC_A, highlight=HLJ, **FIX("29 AUG 2017", "REAL EVENT"),
   ships=[ship(PATH17, a, b + 3, "pla", RED, "HWASONG-12", 24, t=a)],
   cities=[mk(SUNAN, "SUNAN", a, AMBER, "base", 7), mk(SAPP, "SAPPORO", a + 0.5, TEAL, "dot", 7)], labels=[lb([133.0, 43.5], "PEAK: ABOUT 550 KM", W("p06", "peaked"), YELLOW)])
a, b = b, W("p06", "alerts")
RG("c1-hok", a, b, [([142.5, 42.5], 900), ([143.5, 42.5], 650)], step=2.4, tag="REAL DATA", source=SRC_A, highlight=HLJ, **FIX("29 AUG 2017", "REAL EVENT"),
   ships=[ship([[138.5, 42.1], ERIMO, LAND17A], a - 1.0, a + 4.5, "pla", RED, "HWASONG-12", 24, t=a)],
   cities=[mk(ERIMO, "CAPE ERIMO", a, TEAL, "dot", 7), mk(SAPP, "SAPPORO", a, TEAL, "dot", 7)], labels=[lb([141.0, 44.3], "ABOUT 6 MIN AFTER LAUNCH", W("p06", "six"), YELLOW)])
a, b = b, W("p06", "japan")
RG("c1-alerts", a, b, [([140.5, 40.0], 1100), ([140.0, 38.5], 1300)], step=2.4, tag="REAL DATA", source=SRC_J, highlight=HLJ,
   cities=[mk(SAPP, "SAPPORO", a, TEAL, "dot", 8), mk(AOM, "AOMORI", a, TEAL, "dot", 8), mk(SEND, "SENDAI", a, TEAL, "dot", 8), mk(NIIG, "NIIGATA", a + 0.3, TEAL, "dot", 8), mk(GZ, "TOKYO", a + 0.6, TEAL, "dot", 8)],
   labels=[lb([143.5, 38.0], "ALERTS: 12 PREFECTURES", a + 0.2, YELLOW)])
a, b = b, S("p07")
RG("c1-nofire", a, b, [(offp(ERIMO, -40, 0), 600), (offp(ERIMO, -10, 0), 800)], step=2.0, tag="REAL DATA", source=SRC_A, highlight=HLJ,
   ships=[ship([[139.0, 42.2], ERIMO, LAND17A], a - 1.0, b, "pla", RED, "NOT FIRED AT", 24, t=a)], cities=[mk(ERIMO, "CAPE ERIMO", a, TEAL, "dot", 7)],
   labels=[lb([141.0, 44.0], "JAPAN DID NOT FIRE", a + 0.2, YELLOW)])
a, b = S("p07"), W("p07", "flew")
RG("c1-model", a, b, [([133.0, 38.5], 1700), ([135.0, 39.0], 1900)], step=2.4, tag="REAL DATA", highlight=HLJ, countryLabels=CLN,
   lines=[ln(SUNAN, ERIMO, a + 0.3, a + 2.0, WHITE, "2017: OUR MODEL", True, 3)], cities=[mk(SUNAN, "SUNAN", a, AMBER, "base", 8), mk(GZ, "TOKYO", a, TEAL, "dot", 8)],
   labels=[lb([132.0, 44.0], "WITH ONE CHANGE", W("p07", "change"), YELLOW)])
a, b = b, W("p07", "ours")
RG("c1-14", a, b, [([137.0, 41.5], 1300), ([141.0, 42.0], 900)], step=2.4, tag="REAL DATA", source=SRC_A, highlight=HLJ, **FIX("29 AUG 2017", "REAL EVENT"),
   lines=[ln(SUNAN, ERIMO, a - 1, a - 0.9, WHITE, None, True, 3), ln(ERIMO, LAND17A, a - 1, a - 0.9, WHITE, "14 MIN", True, 3)],
   ships=[ship(PATH17, a, b, "pla", RED, "PASSES OVERHEAD", 24, t=a)], cities=[mk(SUNAN, "SUNAN", a, AMBER, "base", 7)],
   labels=[lb([135.0, 44.0], "14 MINUTES IN THE AIR", W("p07", "fourteen"), YELLOW)])
a, b = b, S("p08")
RG("c1-65", a, b, [([133.0, 38.0], 1700), ([136.0, 37.0], 1200)], step=2.4, tag="SIMULATION", highlight=HLJ, countryLabels=CLN, **FIX("T+06:30", "OURS: ARRIVAL"),
   lines=[ln(KING, GZ, a + 0.2, a + 2.4, RED, "OURS: 6.5 MIN", False, 4)], cities=[mk(KING, "LAUNCHER (SIMULATED)", a, AMBER, "base", 8), mk(GZ, "TOKYO", a, RED, "target", 8)],
   labels=[lb([132.5, 34.0], "DOES NOT PASS OVER", W("p07", "does"), YELLOW)])
a, b = S("p08"), W("p08", "rough")
RG("c1-ten", a, b, [([133.0, 38.0], 1900), ([135.0, 37.5], 1000)], step=2.6, tag="REAL DATA", source="CBC; Japan Ministry of Defense", highlight=HLJ, countryLabels=CLN,
   lines=[ln(KING, GZ, a + 1.5, a + 3.5, YELLOW, "ROUGHLY 10 MIN OR LESS", True, 3)], cities=[mk(KING, "LAUNCHER (SIMULATED)", a, AMBER, "base", 7), mk(GZ, "TOKYO", a, TEAL, "dot", 8)],
   labels=[lb([137.0, 44.0], "JAPAN'S GOVERNMENT, ONE REPORT", a + 0.3, WHITE)])
a, b = b, W("p08", "our")
RG("c1-plan", a, b, [([133.0, 38.0], 1500), ([136.5, 36.5], 1000)], step=2.4, tag="REAL DATA", source="CBC; Japan Ministry of Defense", highlight=HLJ,
   lines=[ln(KING, GZ, a - 4, a - 3.9, YELLOW, None, True, 3)], cities=[mk(GZ, "TOKYO", a, TEAL, "dot", 8)], labels=[lb([138.0, 41.0], "A ROUGH PLANNING FIGURE", a + 0.2, YELLOW)])
a, b = b, S("p09")
RG("c1-engine", a, b, [([134.5, 38.0], 1900), ([135.0, 37.5], 1000)], step=2.4, tag="SIMULATION", highlight=HLJ, **FIX("T+06:30", "OUR ENGINE"),
   lines=[ln(KING, GZ, a + 0.2, a + 2.0, RED, "OUR ENGINE: 6.5 MIN", False, 4)], cities=[mk(KING, "LAUNCHER (SIMULATED)", a, AMBER, "base", 8), mk(GZ, "TOKYO", a, RED, "target", 8)])
a, b = S("p09"), W("p09", "nodong-class")
RG("c1-km", a, b, [(offp(KING, 480, -150), 1500), (offp(KING, 520, -150), 1300)], step=2.6, tag="SIMULATION", highlight=HLJ,
   lines=[ln(KING, GZ, a + 0.2, a + 2.8, RED, "ABOUT 1,170 KM", False, 4)], cities=[mk(KING, "LAUNCHER (SIMULATED)", a, AMBER, "base", 8), mk(GZ, "TOKYO", a, RED, "target", 8)])
a, b = b, W("p09", "so")
RG("c1-range", a, b, [([134.0, 37.5], 3900), ([134.0, 37.5], 3500)], step=2.6, tag="REAL DATA", source=SRC_F, highlight=HLJ,
   rings=[rg(KING, 1200, W("p09", "twelve"), YELLOW, "1,200 KM", True), rg(KING, 1500, W("p09", "fifteen"), YELLOW, "1,500 KM", True)],
   cities=[mk(KING, "LAUNCHER (SIMULATED)", a, AMBER, "base", 8), mk(GZ, "TOKYO", a, TEAL, "dot", 8)])
a, b = b, S("p10")
RG("c1-inside", a, b, [([136.5, 37.0], 2200), ([138.5, 36.0], 1500)], step=2.4, tag="REAL DATA", source=SRC_F, highlight=HLJ,
   rings=[rg(KING, 1200, a - 1, YELLOW, None, True), rg(KING, 1500, a - 1, YELLOW, None, True)],
   cities=[mk(GZ, "TOKYO: INSIDE THE RANGE", a, RED, "target", 9), mk(KING, "LAUNCHER (SIMULATED)", a, AMBER, "base", 7)])
a, b = S("p10"), W("p10", "its")
RG("c1-sipri", a, b, [(offp(PYO, 60, -60), 1000), (offp(PYO, 120, -40), 800), (offp(PYO, 80, -20), 1000)], step=3.2, tag="REAL DATA", source=SRC_E, highlight=HLJ,
   cities=[mk(PYO, "PYONGYANG", a, AMBER, "dot", 8), mk(SEO, "SEOUL", a, WHITE, "dot", 7)],
   labels=[lb(offp(PYO, 130, 90), "SIPRI: ABOUT 60 WARHEADS", W("p10", "sipri"), YELLOW), lb(offp(PYO, 130, 30), "CRS: ABOUT 50", W("p10", "congressional"), WHITE)])
a, b = b, W("p10", "anywhere")
RG("c1-test", a, b, [(offp(PUNG, 20, 0), 600), (offp(PUNG, 20, 0), 400)], step=2.4, tag="REAL DATA", source=SRC_G, highlight=HLJ,
   cities=[mk(PUNG, "PUNGGYE-RI TEST SITE", a, AMBER, "base", 9)], labels=[lb(offp(PUNG, 60, -40), "LAST TEST: 2017", W("p10", "twenty"), YELLOW)])
a, b = b, W("p10", "hiroshima")
add(id="c1-yield", type="bars", start=round(a, 3), end=round(b, 3), tag="REAL DATA", title="2017 TEST YIELD, KILOTONS", sub="estimates differ by who measures", source=SRC_G,
    bars=[{"label": "HIROSHIMA", "value": 15, "display": "ABOUT 15", "color": MUTED}, {"label": "LOW ESTIMATE", "value": 50, "display": "ABOUT 50", "color": AMBER}, {"label": "HIGH ESTIMATE", "value": 250, "display": "ABOUT 250", "color": AMBER}])
a, b = b, S("p11")
RG("c1-hiro", a, b, [(offp(HIRO, 200, 100), 1800), (offp(HIRO, 120, 40), 1100)], step=2.2, tag="REAL DATA", highlight=HLJ,
   cities=[mk(HIRO, "HIROSHIMA: ABOUT 15 KT", a, TEAL, "target", 9), mk(GZ, "TOKYO", a, TEAL, "dot", 7)])
a, b = S("p11"), S("p12")
RG("c1-warn", a, b, [([138.5, 38.5], 2000), ([138.5, 38.5], 1500)], step=2.4, tag="REAL DATA", highlight=HLJ, legend=LEG, caption="What has Japan done with its warnings so far?",
   cities=[mk(SAPP, "SAPPORO", a, TEAL, "dot", 8), mk(GZ, "TOKYO", a, TEAL, "dot", 8)], labels=[lb([143.5, 35.5], "J-ALERT: 2017 TO 2026", a + 0.4, YELLOW)])

# ================================================================== Chapter 02 [REAL HISTORY]
a = chapter("c2-card", S("p12"), 3.7, "CHAPTER 02", "How close it has come", "REAL HISTORY")
b = W("p12", "spent")
PATH17B = [SUNAN, ERIMO, LAND17B]
RG("c2-sep", a, b, [([139.0, 42.0], 1500), ([143.0, 42.0], 1100)], step=2.4, tag="REAL HISTORY", source=SRC_B, highlight=HLJ, **FIX("15 SEP 2017", "REAL EVENT"),
   ships=[ship(PATH17B, a, a + 5, "pla", RED, "HWASONG-12", 24, t=a)], cities=[mk(SUNAN, "SUNAN", a, AMBER, "base", 7), mk(ERIMO, "HOKKAIDO", a + 0.3, TEAL, "dot", 8)])
a, b = b, S("p13")
RG("c2-19", a, b, [([145.0, 41.5], 1500), ([147.0, 41.0], 2000)], step=2.4, tag="REAL HISTORY", source=SRC_B, highlight=HLJ, **FIX("15 SEP 2017", "REAL EVENT"),
   lines=[ln(ERIMO, LAND17B, a - 1, a - 0.9, WHITE, None, True, 3)], ships=[ship([[142.0, 41.9], LAND17B], a, b, "pla", RED, None, 22, t=a)],
   labels=[lb([144.0, 44.3], "19 MINUTES IN THE AIR", a + 0.2, YELLOW), lb([151.0, 38.0], "JAPAN DID NOT FIRE", W("p12", "japan"), WHITE)])
a, b = S("p13"), W("p13", "trains")
PATH22 = [MUBONG, AOM, LAND22]
END22 = [146.0, 40.2]
RG("c2-2022", a, b, [([133.0, 40.0], 1400), ([137.0, 40.2], 1400), ([141.0, 40.3], 1400)], step=2.4, tag="REAL HISTORY", source=SRC_C, highlight=HLJ, **FIX("4 OCT 2022", "REAL EVENT"),
   lines=[ln(MUBONG, AOM, a + 0.3, a + 3.0, RED, None, False, 3), ln(AOM, END22, a + 3.0, a + 5.5, RED, None, False, 3)],
   ships=[ship([MUBONG, AOM, END22], a + 0.3, a + 6.0, "pla", RED, None, 24, t=a + 0.3)], cities=[mk(AOM, "AOMORI", a, TEAL, "dot", 8), mk(MUBONG, "LAUNCH AREA", a, AMBER, "base", 8)],
   labels=[lb([141.0, 43.6], "FIRST OVER JAPAN SINCE 2017", W("p13", "first"), YELLOW), lb([146.6, 41.4], "ABOUT 22 MIN", a + 3.5, RED)])
a, b = b, W("p13", "residents")
RG("c2-trains", a, b, [([142.0, 41.9], 700), ([141.5, 42.0], 520)], step=2.4, tag="REAL HISTORY", source=SRC_C, highlight=HLJ, **FIX("4 OCT 2022", "REAL EVENT"),
   cities=[mk(SAPP, "HOKKAIDO", a, TEAL, "dot", 9), mk(AOM, "AOMORI", a, TEAL, "dot", 9)], labels=[lb([144.0, 42.9], "TRAINS STOPPED", W("p13", "stopped"), RED)])
a, b = b, W("p13", "report")
RG("c2-shelter", a, b, [([141.5, 41.5], 600), ([141.0, 40.5], 1000)], step=2.4, tag="REAL HISTORY", source=SRC_C, highlight=HLJ, **FIX("4 OCT 2022", "REAL EVENT"),
   cities=[mk(SAPP, "HOKKAIDO", a, TEAL, "dot", 9), mk(AOM, "AOMORI", a, TEAL, "dot", 9)], labels=[lb([143.5, 39.0], "TOLD TO TAKE SHELTER", W("p13", "take"), YELLOW)])
a, b = b, W("p13", "our")
tline("c2-alert", a, b, "OCTOBER 2022: LAUNCH TO IMPACT AREA, MINUTES", "alert about six minutes after launch, in one report", [{"from": 0, "to": 6, "label": "NO ALERT YET", "color": MUTED}, {"from": 6, "to": 22, "label": "AFTER THE ALERT", "color": TEAL}],
      {"from": 6, "to": 9, "label": "ALERT AT 6 MIN"}, 6, total=22, tag="REAL HISTORY", source=SRC_C)
a, b = b, S("p14")
RG("c2-ours", a, b, [([133.5, 38.0], 1700), ([136.0, 37.0], 1300)], step=2.2, tag="SIMULATION", highlight=HLJ, **FIX("T+06:30", "OURS: ARRIVAL"),
   lines=[ln(KING, GZ, a + 0.2, a + 2.2, RED, "OURS: 6.5 MIN", False, 4)], cities=[mk(KING, "LAUNCHER (SIMULATED)", a, AMBER, "base", 7), mk(GZ, "TOKYO", a, RED, "target", 8)],
   labels=[lb([132.0, 34.0], "ONLY HALF A MINUTE MORE", a + 0.3, YELLOW)])
a, b = S("p14"), W("p14", "first")
RG("c2-dec", a, b, [([130.0, 39.5], 1500), ([132.0, 39.2], 800)], step=2.6, tag="REAL HISTORY", source=SRC_D, highlight=HLJK, **FIX("9 DEC 2026", "REAL EVENT"),
   ships=[ship([PYO, [134.5, 39.5]], a + 0.5, b + 2, "pla", AMBER, "SHORT-RANGE MISSILES", 22, t=a + 0.5)], cities=[mk(PYO, "PYONGYANG", a, AMBER, "dot", 8)], labels=[lb([131.0, 41.5], "MORE THAN 800 KM", a + 2.6, YELLOW)])
a, b = b, W("p14", "it")
RG("c2-eez", a, b, [([135.0, 39.0], 1500), ([136.0, 39.0], 1200)], step=2.4, tag="REAL HISTORY", source=SRC_D, highlight=HLJK, **FIX("9 DEC 2026", "REAL EVENT"),
   cities=[mk([134.0, 39.5], "FIRST ONE LANDED", W("p14", "landed"), RED, "target", 8), mk(NIIG, "NIIGATA", a, TEAL, "dot", 8)], labels=[lb([135.5, 42.0], "OUTSIDE JAPAN'S EEZ", W("p14", "outside"), YELLOW)])
a, b = b, W("p14", "next")
RG("c2-notattack", a, b, [([135.0, 38.5], 1500), ([136.0, 38.5], 1900)], step=2.4, tag="REAL HISTORY", source=SRC_D, highlight=HLJK, legend=LEG,
   cities=[mk(NIIG, "NIIGATA", a, TEAL, "dot", 8), mk(GZ, "TOKYO", a, TEAL, "dot", 8)], labels=[lb([134.0, 41.5], "NOT AN ATTACK ON JAPAN", a + 0.3, YELLOW)])
a, b = b, S("p15")
RG("c2-nextday", a, b, [([130.0, 39.5], 1500), ([131.0, 39.0], 1200)], step=2.2, tag="REAL HISTORY", source=SRC_D, highlight=HLJK, **FIX("10 DEC 2026", "NEXT DAY"),
   ships=[ship([PYO, [133.0, 39.2]], a, b, "pla", AMBER, "MORE LAUNCHES", 22, t=a), ship([PYO, [132.0, 38.6]], a + 0.3, b, "pla", AMBER, None, 22, t=a + 0.3)], cities=[mk(PYO, "PYONGYANG", a, AMBER, "dot", 8)])
a, b = S("p15"), W("p15", "its")
RG("c2-never", a, b, [([136.0, 37.0], 1700), ([135.0, 37.0], 1300)], step=2.4, tag="REAL HISTORY", source=SRC_F, highlight=HLJ, legend=LEG,
   cities=[mk(GZ, "TOKYO", a, TEAL, "dot", 8), mk(SEND, "SENDAI", a, TEAL, "dot", 8)], labels=[lb([131.0, 33.5], "NEVER FIRED AN INTERCEPTOR", a + 0.3, YELLOW)])
a, b = b, W("p15", "pac-3")
RG("c2-aegis", a, b, [([133.5, 38.0], 1300), ([134.0, 38.0], 1100)], step=2.4, tag="REAL HISTORY", source=SRC_F, highlight=HLJ,
   ships=[aegis(a, b, [133.0, 39.0], "AEGIS SHIP", a + 0.2), aegis(a, b, [136.0, 40.5], None, a + 0.6)], cities=[mk(GZ, "TOKYO", a, TEAL, "dot", 8)],
   labels=[lb([133.0, 41.8], "LAYER 1: AEGIS, IN SPACE", W("p15", "aegis"), TEAL)])
a, b = b, W("p15", "about")
RG("c2-pac", a, b, [(offp(GZ, 0, 0), 400), (offp(GZ, 0, 0), 250)], step=2.4, tag="REAL HISTORY", source=SRC_F, highlight=HLJ,
   cities=[mk(GZ, "TOKYO", a, TEAL, "base", 9), mk(YOKO, "YOKOHAMA", a, TEAL, "dot", 7)], labels=[lb(offp(GZ, 60, 60), "LAYER 2: PAC-3, LAST SECONDS", a + 0.3, TEAL)])
a, b = b, S("p16")
RG("c2-eight", a, b, [([135.0, 39.0], 1100), ([135.0, 38.5], 1400)], step=2.2, tag="REAL HISTORY", source=SRC_F, highlight=HLJ,
   ships=[aegis(a, b, [132.5, 38.0], None, a), aegis(a, b, [134.5, 40.0], None, a + 0.2), aegis(a, b, [136.5, 37.5], None, a + 0.4), aegis(a, b, [133.5, 36.5], None, a + 0.6)],
   labels=[lb([135.0, 42.5], "ABOUT EIGHT SHIPS PLANNED", a + 0.3, YELLOW)])
a, b = S("p16"), W("p16", "failed")
RG("c2-sm3", a, b, [([135.0, 38.0], 1500), ([135.0, 38.0], 1100)], step=2.6, tag="REAL HISTORY", source=SRC_F, highlight=HLJ,
   ships=[aegis(a, b, [134.0, 39.0], "SHIP INTERCEPTOR", a + 0.3)], labels=[lb([134.0, 42.0], "SM-3 BLOCK IIA", W("p16", "sm-3"), TEAL)])
a, b = b, W("p16", "the", 2)
add(id="c2-failed", type="isotype", start=round(a, 3), end=round(b, 3), tag="REAL HISTORY", headline="SM-3 BLOCK IIA INTERCEPT TESTS", label="TESTS FAILED", total=3, filled=2, per="test", color=RED, cols=3, sub="the last one on 2018-01-31", source=SRC_F)
a, b = b, W("p16", "the", 3)
RG("c2-jan", a, b, [([135.0, 38.0], 1500), ([135.0, 38.0], 1200)], step=2.0, tag="REAL HISTORY", source=SRC_F, highlight=HLJ, **FIX("31 JAN 2018", "LAST FAILED TEST"),
   labels=[lb([135.0, 40.5], "LAST FAILED TEST: JANUARY 2018", a + 0.2, RED)])
a, b = b, S("p17")
RG("c2-2028", a, b, [([136.5, 36.0], 1400), ([136.0, 36.0], 1700), ([135.0, 36.5], 1900)], step=2.6, tag="REAL HISTORY", source="TWZ; Arms Control Association", highlight=HLJ,
   ships=[aegis(a, b, [134.0, 38.5], "FIRST SHIP: 2028", W("p16", "first")), aegis(a, b, [137.0, 39.0], "SECOND: 2029", W("p16", "second"))],
   labels=[lb([133.0, 43.0], "TWO DEDICATED SHIPS", a + 0.4, YELLOW)])
a, b = S("p17"), W("p17", "what")
add(id="c2-flights", type="bars", start=round(a, 3), end=round(b, 3), tag="REAL HISTORY", title="FLIGHT TIME OVER OR NEAR JAPAN, MINUTES", sub="all three real overflights lasted longer than ours", source=SRC_J,
    bars=[{"label": "AUG 2017", "value": 14, "display": "14", "color": MUTED}, {"label": "SEP 2017", "value": 19, "display": "19", "color": MUTED}, {"label": "OCT 2022", "value": 22, "display": "ABOUT 22", "color": MUTED}, {"label": "OUR SIMULATION", "value": 6.5, "display": "6.5", "color": RED}])
a, b = b, S("p18")
RG("c2-short", a, b, [([135.0, 38.0], 1500), ([137.0, 37.0], 1200)], step=2.0, tag="SIMULATION", highlight=HLJ,
   lines=[ln(KING, GZ, a + 0.2, a + 1.6, RED, "SHORTER THAN THE CHAIN", False, 4)], cities=[mk(GZ, "TOKYO", a, RED, "target", 8)])

# ================================================================== Chapter 03 [SIMULATION]
a = chapter("c3-card", S("p18"), 3.7, "CHAPTER 03", "The launch", "SIMULATION")
b = W("p18", "the", 3)
RG("c3-site", a, b, [(offp(KING, 60, 0), 700), (offp(KING, 20, 0), 400)], step=2.4, highlight=HLJ,
   cities=[mk(KING, "LAUNCHER (SIMULATED)", a, AMBER, "base", 9), mk(HAM, "HAMHUNG", W("p18", "hamhung"), WHITE, "dot", 7)], labels=[lb(offp(KING, 90, 45), "INLAND OF HAMHUNG", W("p18", "inland"), YELLOW)])
a, b = b, W("p18", "target")
RG("c3-invented", a, b, [(offp(KING, 20, 0), 400), (offp(KING, 0, 0), 300)], step=2.2, highlight=HLJ,
   cities=[mk(KING, "THIS SITE IS INVENTED", a, AMBER, "base", 10)])
a, b = b, W("p18", "marunouchi")
CT("c3-target", a, b, CITY, GZ, [(offp(GZ, 0, -1), 40), (offp(GZ, 0, -0.5), 22), (GZ, 10)], step=2.4, **FIX("SIMULATION", "OUR TARGET"),
   labels=[lb(offp(GZ, -3.0, 1.5), "TOKYO STATION", W("p18", "station"), RED)])
a, b = b, W("p18", "it")
CT("c3-marunouchi", a, b, CITY, GZ, [(GZ, 10), (GZ, 6)], step=2.4, **FIX("SIMULATION", "OUR TARGET"),
   labels=[lb(offp(GZ, 1.2, 0.5), "MARUNOUCHI", a + 0.1, WHITE), lb(offp(GZ, -1.5, -0.6), "RAIL AND OFFICE CORE", W("p18", "rail"), YELLOW)])
a, b = b, S("p19")
RG("c3-notclaim", a, b, [(offp(GZ, -250, 100), 700), (offp(GZ, 100, 0), 1500)], step=2.4, highlight=HLJ, countryLabels=CLN, **FIX("SIMULATION", "OUR CHOICE"),
   cities=[mk(GZ, "TOKYO", a, RED, "target", 8)], labels=[lb(offp(GZ, -200, 160), "NOT A CLAIM ABOUT TARGETING", a + 0.3, YELLOW)])
a, b = S("p19"), W("p19", "estimates")
add(id="c3-yield", type="bars", start=round(a, 3), end=round(b, 3), tag="SIMULATION", title="WARHEAD YIELD, KILOTONS", sub="our choice: the low end of the 2017 test estimates",
    bars=[{"label": "HIROSHIMA", "value": 15, "display": "ABOUT 15", "color": MUTED}, {"label": "OUR SIMULATION", "value": 50, "display": "50", "color": RED}, {"label": "2017 TEST, HIGH ESTIMATE", "value": 250, "display": "ABOUT 250", "color": MUTED}])
a, b = b, W("p19", "it")
RG("c3-nosource", a, b, [(offp(KING, 150, 0), 1700), (offp(KING, 250, -20), 800)], step=2.6, highlight=HLJ, **FIX("SIMULATION", "OUR CHOICE"),
   cities=[mk(KING, "NODONG WARHEAD: UNKNOWN", a, AMBER, "base", 8)], labels=[lb(offp(KING, 180, 140), "NO SOURCE GIVES THE YIELD", a + 0.3, YELLOW)])
a, b = b, S("p20")
CT("c3-air", a, b, CITY, GZ, [(offp(GZ, 0, -2), 30), (offp(GZ, 0, -2), 36)], step=2.4, **FIX("SIMULATION", "OUR CHOICE"), rings=[rk("p20", a + 0.4), rk("p5", a + 1.4)],
   labels=[lb(offp(GZ, 7, 3), "AIR BURST: WIDEST BLAST", W("p19", "air"), RED)])
a, b = S("p20"), W("p20", "no")
RG("c3-notrigger", a, b, [([132.0, 38.5], 1900), ([132.0, 38.5], 1600)], step=2.6, highlight=HLJ, countryLabels=CLN, **FIX("SIMULATION", "NO TRIGGER"),
   labels=[lb([131.0, 34.5], "WE DO NOT SAY WHY", a + 0.4, YELLOW)], cities=[mk(GZ, "TOKYO", a, TEAL, "dot", 8), mk(KING, None, a, AMBER, "base", 7)])
a, b = b, W("p20", "united")
RG("c3-source", a, b, [([132.0, 38.5], 1600), ([133.0, 38.5], 1300)], step=2.2, highlight=HLJ, **FIX("SIMULATION", "NO TRIGGER"),
   labels=[lb([131.0, 35.0], "NO SOURCE SUPPORTS A TRIGGER", a + 0.2, YELLOW)], cities=[mk(GZ, "TOKYO", a, TEAL, "dot", 8)])
a, b = b, W("p20", "and")
RG("c3-un", a, b, [(offp(PYO, 100, -50), 1300), (offp(PYO, 120, -50), 1000)], step=2.6, tag="REAL DATA", source="UN Security Council resolutions", highlight=HLJK,
   cities=[mk(PYO, "PYONGYANG", a, AMBER, "dot", 8)], labels=[lb(offp(PYO, 120, 120), "UN RESOLUTIONS BAN LAUNCHES", W("p20", "resolutions"), WHITE)])
a, b = b, W("p20", "we", 2)
RG("c3-reject", a, b, [(offp(PYO, 100, -50), 1000), (offp(PYO, 80, -30), 1300)], step=2.6, tag="REAL DATA", source="UN Security Council resolutions", highlight=HLJK,
   cities=[mk(PYO, "PYONGYANG", a, AMBER, "dot", 8)], labels=[lb(offp(PYO, 100, 100), "NORTH KOREA REJECTS THEM", W("p20", "rejects"), AMBER), lb(offp(PYO, 100, 40), "CITES SELF-DEFENCE", W("p20", "right"), AMBER)])
a, b = b, W("p20", "this")
RG("c3-capital", a, b, [(offp(GZ, 0, 0), 700), (offp(GZ, 0, 0), 450)], step=2.4, highlight=HLJ, **FIX("SIMULATION", "OUR CHOICE"),
   cities=[mk(GZ, "TOKYO: THE CAPITAL", a, RED, "target", 9), mk(YOKO, "YOKOHAMA", a, WHITE, "dot", 7)], labels=[lb(offp(GZ, 100, 60), "ALSO THE BETTER MAPPED CITY", W("p20", "better"), YELLOW)])
a, b = b, S("p21")
tline("c3-stress", a, b, "A STRESS TEST OF ONE THING", "the warning chain", [{"from": 0, "to": 3, "label": "DETECT", "color": AMBER}, {"from": 3, "to": 4, "label": "ALERT", "color": TEAL}, {"from": 4, "to": 6.5, "label": "REACH PEOPLE", "color": RED}], None, 6.5, total=6.5)
a, b = S("p21"), W("p21", "the")
RG("c3-detect", a, b, [(offp(KING, 150, -60), 1400), (offp(KING, 150, -20), 1000)], step=2.4, highlight=HLJ, **ckp(a, a + 1.0) if False else FIX("T+00:00", "SINCE LAUNCH"),
   ships=[ship([KING, offp(KING, 130, -45)], a + 0.4, b, "pla", RED, "LAUNCH", 22, t=a + 0.4)], cities=[mk(KING, "LAUNCHER (SIMULATED)", a, AMBER, "base", 8)],
   labels=[lb(offp(KING, 280, 20), "SATELLITES AND RADAR", W("p21", "satellites"), WHITE)])
a, b = b, W("p21", "sirens")
RG("c3-jalert", a, b, [(offp(GZ, -80, 20), 1300), (offp(GZ, -20, 0), 700)], step=2.4, highlight=HLJ, **FIX("T+00:00", "SINCE LAUNCH"),
   lines=[ln(offp(KING, 300, -100), GZ, a + 0.2, a + 2.0, WHITE, "DETECTION", True, 3)], cities=[mk(GZ, "J-ALERT", W("p21", "j-alert"), TEAL, "base", 9)])
a, b = b, S("p22")
CT("c3-alerts", a, b, CITY, GZ, [(GZ, 40), (GZ, 26)], step=2.4, **FIX("T+00:00", "SINCE LAUNCH"),
   labels=[lb(offp(GZ, -6, 5), "SIRENS", W("p21", "sirens"), TEAL), lb(offp(GZ, 6, 4), "PHONE ALERTS", W("p21", "phone"), TEAL), lb(offp(GZ, 0, -7), "TELEVISION", W("p21", "television"), TEAL)])
a, b = S("p22"), W("p22", "between")
tline("c3-delay", a, b, "DELAY FROM LAUNCH TO FIRST ALERT, MINUTES", "reports from past launches", [{"from": 0, "to": 1, "label": "", "color": MUTED}, {"from": 1, "to": 6, "label": "ABOUT 1 TO ABOUT 6", "color": TEAL}, {"from": 6, "to": 6.5, "label": "", "color": MUTED}], {"from": 1, "to": 6, "label": "ONE TO SIX"}, 6, total=6.5, tag="REAL DATA", source=SRC_J)
a, b = b, S("p23")
RG("c3-past", a, b, [([138.0, 38.5], 1800), ([137.0, 38.0], 1500)], step=2.0, tag="REAL DATA", source=SRC_J, highlight=HLJ,
   lines=[ln(SUNAN, ERIMO, a - 1, a - 0.9, WHITE, None, True, 2)], labels=[lb([140.0, 44.0], "PAST LAUNCHES: 1 TO 6 MIN", a + 0.2, YELLOW)])
a, b = S("p23"), W("p23", "that")
tline("c3-three", a, b, "OUR WARNING DELAY", "launch to alert", [{"from": 0, "to": 3, "label": "3 MIN: OUR CHOICE", "color": TEAL}, {"from": 3, "to": 6.5, "label": "3.5 MIN LEFT", "color": RED}], {"from": 0, "to": 3, "label": "OUR CHOICE"}, 3, total=6.5, **FIX("T+03:00", "ALERT"))
a, b = b, S("p24")
CT("c3-leaves", a, b, CITY, GZ, [(GZ, 30), (GZ, 18)], step=2.4, **FIX("T+03:00", "ALERT"),
   labels=[lb(offp(GZ, -5, 4), "WHAT DOES IT LEAVE?", a + 0.2, YELLOW)])

# ================================================================== Chapter 04 [SIMULATION]
a = chapter("c4-card", S("p24"), 3.0, "CHAPTER 04", "The minutes", "SIMULATION")
b = W("p24", "japan's")
RG("c4-climb", a, b, [(offp(KING, 160, 0), 900), (offp(KING, 280, 0), 1200)], step=2.2, highlight=HLJ, **ckp(a, b),
   ships=MF(a, b), cities=[mk(KING, "LAUNCHER (SIMULATED)", a, AMBER, "base", 8)], labels=[lb(offp(KING, 330, 130), "ARCS OUT OVER THE SEA", W("p24", "arcs"), YELLOW)])
a, b = b, S("p25")
RG("c4-aegis", a, b, [(offp(KING, 400, -20), 1300), (offp(KING, 520, -60), 1500)], step=2.2, highlight=HLJ, **ckp(a, b),
   ships=MF(a, b) + [aegis(a, b, [133.5, 38.8], "AEGIS HOLDS THE TRACK", a + 0.3)], cities=[mk(GZ, "TOKYO", a, TEAL, "dot", 8)])
a, b = S("p25"), W("p25", "pac-3")
RG("c4-hold", a, b, [([134.5, 38.0], 1700), ([136.0, 37.5], 1400)], step=2.6, highlight=HLJ, **ckp(a, b),
   ships=MF(a, b) + [aegis(a, b, [133.5, 38.8], "AEGIS", a)], cities=[mk(GZ, "TOKYO", a, TEAL, "dot", 8)], labels=[lb([132.0, 42.0], "THE LAST LAYER", a + 0.4, YELLOW)])
a, b = b, S("p26")
RG("c4-pac3", a, b, [(offp(GZ, -80, 40), 800), (offp(GZ, -20, 0), 500)], step=2.4, highlight=HLJ, **ckp(a, b),
   ships=MF(a, b), cities=[mk(GZ, "TOKYO", a, TEAL, "base", 9), mk(YOKO, "YOKOHAMA", a, TEAL, "dot", 7)], labels=[lb(offp(GZ, 100, 90), "PAC-3: FINAL SECONDS ONLY", W("p25", "final"), TEAL)])
a, b = S("p26"), W("p26", "sirens")
CT("c4-buzz", a, b, CITY, GZ, [(GZ, 22), (GZ, 30)], step=2.4, **ckp(a, b, "ALERT: SINCE LAUNCH"),
   labels=[lb(offp(GZ, -3.5, 2.5), "TOKYO: PHONES BUZZ AT ONCE", a, TEAL), lb(offp(GZ, 3.5, -2), "T+03:00: ALERT", a, YELLOW)], cities=[mk(GZ, "TOKYO STATION", a, RED, "target", 9)])
a, b = b, W("p26", "winter")
CT("c4-sirens", a, b, CITY, GZ, [(GZ, 30), (offp(GZ, 0, -1.0), 16)], step=2.4, **ckp(a, b),
   labels=[lb(offp(GZ, -5, 3), "SIRENS START", a + 0.2, TEAL)])
a, b = b, S("p27")
CT("c4-commute", a, b, CITY, GZ, [(offp(GZ, 0, -1.0), 16), (offp(GZ, 0, -0.5), 8)], step=2.6, **ckp(a, b),
   labels=[lb(offp(GZ, 2.0, 1.0), "WINTER MORNING", a + 0.2, WHITE), lb(offp(GZ, -2.0, -1.0), "INDOORS OR ON TRAINS", W("p26", "indoors"), YELLOW)])
a, b = S("p27"), S("p28")
RG("c4-shelter", a, b, [([138.0, 37.0], 2200), ([138.0, 36.5], 1600)], step=2.0, highlight=HLJ, **ckp(a, b),
   ships=MF(a, b), cities=[mk(GZ, "TOKYO", a, TEAL, "dot", 8)], labels=[lb([136.0, 41.0], "SHELTERS: STILL BEING BUILT", a + 0.2, YELLOW)])
a, b = S("p28"), W("p28", "in")
CT("c4-platforms", a, b, CITY, GZ, [(GZ, 3.0), (GZ, 2.2)], step=2.4, **ckp(a, b),
   labels=[lb(offp(GZ, 0.5, 0.25), "TRAINS STILL ARRIVING", W("p28", "trains"), WHITE)])
a, b = b, W("p28", "a")
CT("c4-halt", a, b, CITY, GZ, [(GZ, 2.2), (GZ, 6.0), (GZ, 12)], step=2.6, **ckp(a, b),
   labels=[lb(offp(GZ, 1.5, 0.8), "RAIL OPERATORS HALT TRAINS", W("p28", "halt"), RED), lb(offp(GZ, -2.0, -1.0), "AS IN THE NORTH, 2022", W("p28", "north"), YELLOW)])
a, b = b, S("p29")
CT("c4-stops", a, b, CITY, GZ, [(GZ, 12), (GZ, 6)], step=2.4, **ckp(a, b),
   labels=[lb(offp(GZ, 2.0, 1.0), "A TRAIN STOPS WHEREVER IT IS", W("p28", "stops"), RED)])
a, b = S("p29"), W("p29", "ships")
RG("c4-down", a, b, [([134.5, 38.0], 1900), ([139.0, 36.5], 1100)], step=2.4, highlight=HLJ, countryLabels=[cl("408", "NORTH KOREA", AMBER)], **ckp(a, b),
   ships=MF(a, b), cities=[mk(GZ, "TOKYO", a, TEAL, "dot", 8)], labels=[lb([134.0, 35.5], "PAST THE MIDDLE: TURNS DOWN", a, WHITE)])
a, b = b, S("p30")
RG("c4-fire", a, b, [([136.0, 37.5], 1500), ([138.0, 37.0], 1100)], step=2.4, highlight=HLJ, **ckp(a, b),
   ships=MF(a, b) + [aegis(a, b, [135.0, 38.5], "AEGIS", a), aegis(a, b, [136.5, 38.8], None, a)],
   lines=[ln([135.0, 38.5], offp(GZ, -120, 80), a + 0.8, a + 2.0, TEAL, "INTERCEPTORS", True, 3), ln([136.5, 38.8], offp(GZ, -90, 80), a + 1.0, a + 2.2, TEAL, None, True, 3)],
   cities=[mk(GZ, "TOKYO", a, TEAL, "dot", 8)])
a, b = S("p30"), W("p30", "none")
RG("c4-nobody", a, b, [([140.0, 40.0], 1500), ([140.0, 40.0], 1200)], step=2.4, tag="REAL HISTORY", source=SRC_J, highlight=HLJ, **FIX("2017 AND 2022", "REAL EVENTS"),
   labels=[lb([142.0, 43.5], "2017: LET PASS", a + 0.3, YELLOW), lb([143.5, 38.0], "2022: NONE REPORTED FIRED", W("p30", "twenty"), YELLOW)])
a, b = b, S("p31")
RG("c4-never", a, b, [([138.0, 37.5], 1500), ([138.0, 37.5], 1900)], step=2.4, tag="REAL HISTORY", source=SRC_J, highlight=HLJ,
   labels=[lb([138.0, 41.5], "NEVER FIRED IN ANGER", a + 0.3, RED)])
a, b = S("p31"), W("p31", "the", 3)
RG("c4-fails", a, b, [([137.0, 37.0], 1300), ([139.0, 36.3], 800)], step=2.6, highlight=HLJ, **ckp(a, b),
   ships=MF(a, b) + [aegis(a, b, [135.0, 38.5], "AEGIS", a)], lines=[ln([135.0, 38.5], [137.5, 37.5], a + 0.3, a + 1.4, TEAL, None, True, 3)],
   labels=[lb([136.0, 40.5], "INTERCEPTION FAILS", W("p31", "interception"), RED)], cities=[mk(GZ, "TOKYO", a, TEAL, "dot", 8)])
a, b = b, S("p32")
RG("c4-choice", a, b, [([139.5, 36.5], 700), ([139.7, 35.9], 400)], step=2.4, highlight=HLJ, **ckp(a, b),
   ships=MF(a, b), cities=[mk(GZ, "TOKYO", a, TEAL, "dot", 8)], labels=[lb([138.0, 38.0], "OUR CHOICE, NOT A FORECAST", W("p31", "choice"), YELLOW)])
a, b = S("p32"), DET
RG("c4-last", a, b, [(offp(GZ, -50, 20), 320), (offp(GZ, -10, 0), 200)], step=2.0, highlight=HLJ, **ckp(a, b),
   ships=MF(a, b, "WARHEAD", 24), cities=[mk(GZ, "TOKYO STATION", a, RED, "target", 8)])
a, b = DET, W("p32", "that")
CT("c4-flash", a, b, CITY, GZ, [(offp(GZ, 0, -1.0), 30), (offp(GZ, 0, -1.0), 22), (offp(GZ, 0, -1.0), 28)], step=2.0, flash=a + 0.1, **CKO(a) if False else {"clock": "T+06:30", "clockLabel": "SINCE LAUNCH", "clockRate": 1},
   rings=[rk("fire", a + 0.3), rk("p20", a + 0.9), rk("p5", a + 1.6)], labels=[lb(offp(GZ, -5, 3), "06:16:30", a + 0.4, WHITE)])
a, b = b, W("p32", "three")
CT("c4-moment", a, b, CITY, GZ, [(offp(GZ, 0, -1.5), 30), (offp(GZ, 0, -1.5), 36)], step=2.4, **{"clock": "T+06:40", "clockLabel": "SINCE LAUNCH", "clockRate": 1},
   rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1)], labels=[lb(offp(GZ, -9, 3), "THE MOMENT WE BEGAN WITH", a + 0.3, YELLOW)])
a, b = b, S("p33")
tline("c4-3half", a, b, "FROM PHONE TO BLAST", "alert at 3:00, burst at 6:30", [{"from": 0, "to": 3, "label": "BEFORE THE ALERT", "color": MUTED}, {"from": 3, "to": 6.5, "label": "3.5 MIN", "color": RED}], {"from": 3, "to": 6.5, "label": "3.5 MIN"}, 6.5, total=6.5)

# ================================================================== Chapter 05 [SIMULATION]
C5 = S("p33")


def CK5(a):
    return {"clock": "T+" + mmss(390 + (a - C5)), "clockLabel": "SINCE LAUNCH", "clockRate": 1}


a = chapter("c5-card", S("p33"), 3.7, "CHAPTER 05", "One warhead, ring by ring", "SIMULATION")
b = S("p34")
CT("c5-hiro", a, b, CITY, GZ, [(offp(GZ, 0, -1), 36), (offp(GZ, 0, -1), 20)], step=2.4, **CK5(a),
   labels=[lb(offp(GZ, -5, 3), "50 KT AIR BURST", W("p33", "air"), RED), lb(offp(GZ, 5, -2), "3X HIROSHIMA", W("p33", "more"), YELLOW)])
a, b = S("p34"), W("p34", "tokyo")
CT("c5-fire", a, b, CITY, GZ, [(GZ, 3.2), (GZ, 1.8)], step=2.4, **CK5(a), rings=[rk("fire", W("p34", "fireball"))],
   labels=[lb(offp(GZ, 0.55, 0.35), "FIREBALL: 290 M RADIUS", W("p34", "two"), WHITE)])
a, b = b, W("p34", "nothing")
CT("c5-station", a, b, CITY, GZ, [(GZ, 1.8), (GZ, 1.4)], step=2.4, **CK5(a), rings=[rk("fire", a - 1)],
   labels=[lb(offp(GZ, 0.25, 0.1), "TOKYO STATION: INSIDE", W("p34", "tokyo"), RED)])
a, b = b, S("p35")
CT("c5-centre", a, b, CITY, GZ, [(GZ, 1.4), (GZ, 2.4)], step=2.4, **CK5(a), rings=[rk("fire", a - 1)],
   labels=[lb(offp(GZ, 0.4, 0.3), "NOTHING AT THE CENTRE SURVIVES", a + 0.3, YELLOW)])
a, b = S("p35"), W("p35", "almost")
CT("c5-20", a, b, CITY, GZ, [(GZ, 2.6), (GZ, 2.2)], step=2.4, **CK5(a), rings=[rk("fire", a - 1), rk("p20", W("p35", "twenty"))],
   labels=[lb(offp(GZ, 0.55, 0.3), "20 PSI: 0.5 KM RADIUS", W("p35", "twenty"), ORANGE)])
a, b = b, S("p36")
CT("c5-1km", a, b, CITY, GZ, [(GZ, 2.2), (GZ, 3.2)], step=2.4, **CK5(a), rings=[rk("fire", a - 1), rk("p20", a - 1)],
   labels=[lb(offp(GZ, 0.7, 0.45), "ONLY 1 KM ACROSS", W("p35", "only"), YELLOW)])
a, b = S("p36"), W("p36", "enough")
CT("c5-5", a, b, CITY, GZ, [(GZ, 4.0), (GZ, 7.0)], step=2.4, **CK5(a), rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", W("p36", "two"))],
   labels=[lb(offp(GZ, 1.5, 1.0), "5 PSI: 2.5 KM RADIUS", W("p36", "two"), RED)])
a, b = b, W("p36", "that")
CT("c5-flat", a, b, CITY, GZ, [(GZ, 7.0), (GZ, 8.0)], step=2.4, **CK5(a), rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1)],
   labels=[lb(offp(GZ, 1.6, 1.2), "FLATTENS MOST BUILDINGS", a + 0.2, RED)])
a, b = b, S("p37")
CT("c5-area", a, b, CITY, GZ, [(GZ, 8.0), (GZ, 11.0)], step=2.4, **CK5(a), rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1)],
   labels=[lb(offp(GZ, 2.6, 1.8), "ABOUT 20 SQ KM", W("p36", "covers"), RED)])
a, b = S("p37"), W("p37", "anyone")
CT("c5-burn", a, b, CITY, GZ, [(GZ, 7.5), (GZ, 13.0)], step=2.4, **CK5(a), rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", W("p37", "three"))],
   labels=[lb(offp(GZ, 3.0, 2.2), "THIRD-DEGREE BURNS", W("p37", "three"), AMBER)])
a, b = b, S("p38")
CT("c5-window", a, b, CITY, GZ, [(GZ, 13.0), (GZ, 8.0)], step=2.4, **CK5(a), rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", a - 1)],
   labels=[lb(offp(GZ, 3.2, 2.4), "ANYONE AT A WINDOW IS EXPOSED", a + 0.2, AMBER)])
a, b = S("p38"), W("p38", "windows")
CT("c5-1", a, b, CITY, GZ, [(GZ, 14.0), (GZ, 22.0)], step=2.4, **CK5(a), rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", a - 1), rk("p1", W("p38", "seven"))],
   labels=[lb(offp(GZ, 5.0, 3.3), "1 PSI: 6.8 KM RADIUS", W("p38", "seven"), TEAL)])
a, b = b, S("p39")
CT("c5-glass", a, b, CITY, GZ, [(GZ, 22.0), (GZ, 30.0)], step=2.4, **CK5(a), rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", a - 1), rk("p1", a - 1)],
   labels=[lb(offp(GZ, 6.0, 5.0), "FLYING GLASS INJURES PEOPLE", a + 0.2, TEAL), lb(offp(GZ, -8.0, -6.0), "13.5 KM ACROSS", W("p38", "circle"), WHITE)])
a, b = S("p39"), W("p39", "the", 2)
CT("c5-fallout", a, b, CITY, GZ, [(GZ, 30.0), (GZ, 36.0)], step=2.6, **CK5(a), rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", a - 1), rk("p1", a - 1)],
   labels=[lb(offp(GZ, 9.0, 6.0), "LITTLE LOCAL FALLOUT", a + 0.3, YELLOW)])
a, b = b, S("p40")
CT("c5-damage", a, b, CITY, GZ, [(GZ, 42.0), (GZ, 24.0)], step=2.6, **CK5(a), rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", a - 1), rk("p1", a - 1)],
   labels=[lb(offp(GZ, -10.0, 7.0), "FLASH, BLAST AND FIRES", a + 0.2, RED)])
a, b = S("p40"), W("p40", "the")
RG("c5-notoll", a, b, [(offp(GZ, 0, 0), 600), (offp(GZ, 0, 0), 900)], step=2.8, highlight=HLJ, **FIX("SIMULATION", "OUR CHOICE"),
   cities=[mk(GZ, "TOKYO", a, RED, "target", 8)], labels=[lb(offp(GZ, -110, 110), "NO DEATH TOLL SHOWN", a + 0.3, YELLOW), lb(offp(GZ, 80, -90), "NO STUDY FITS ONE WARHEAD", W("p40", "published"), WHITE)])
a, b = b, S("p41")
RG("c5-study", a, b, [([134.0, 37.0], 1600), ([133.0, 37.5], 1900)], tag="REAL DATA", source=SRC_I, highlight=HLJK, step=2.8,
   cities=[mk(GZ, "TOKYO", W("p40", "tokyo"), RED, "target", 8), mk(SEO, "SEOUL", W("p40", "seoul"), RED, "target", 8)],
   labels=[lb([134.0, 42.5], "2017 STUDY: THE WHOLE ARSENAL", a + 0.2, YELLOW)])

# ================================================================== Chapter 06 [SIMULATION]
a = chapter("c6-card", S("p41"), 3.7, "CHAPTER 06", "The day after", "SIMULATION")
b = W("p41", "trains")
KANTO = [([139.7, 35.8], 190), ([139.7, 35.7], 160)]
RG("c6-rail", a, b, KANTO, step=2.6, highlight=HLJ, **FIX("DAY AFTER", "SIMULATED"),
   lines=[ln(GZ, c, W("p41", "line") + 0.2 * i, W("p41", "line") + 0.9 + 0.2 * i, RED, "STOPPED" if i == 0 else None, True, 3) for i, c in enumerate([YOKO, CHIB, SAIT, HACH])],
   cities=[mk(GZ, "TOKYO STATION", a, RED, "target", 8), mk(YOKO, "YOKOHAMA", a, WHITE, "dot", 7), mk(CHIB, "CHIBA", a, WHITE, "dot", 7), mk(SAIT, "SAITAMA", a, WHITE, "dot", 7), mk(HACH, "HACHIOJI", a, WHITE, "dot", 7)],
   labels=[lb(offp(GZ, -50, 50), "EVERY LINE IN: STOPPED", W("p41", "every"), RED)])
a, b = b, W("p41", "so")
RG("c6-north", a, b, [([141.0, 40.5], 1100), ([141.0, 41.0], 900)], step=2.6, tag="REAL HISTORY", source=SRC_C, highlight=HLJ, **FIX("4 OCT 2022", "REAL EVENT"),
   cities=[mk(SAPP, "HOKKAIDO", a, TEAL, "dot", 8), mk(AOM, "AOMORI", a, TEAL, "dot", 8)], labels=[lb([143.5, 38.8], "2022: NORTHERN TRAINS STOPPED", W("p41", "north"), YELLOW)])
a, b = b, S("p42")
RG("c6-least", a, b, KANTO, step=2.6, highlight=HLJ, **FIX("DAY AFTER", "SIMULATED"),
   cities=[mk(GZ, "TOKYO STATION", a, RED, "target", 8), mk(YOKO, "YOKOHAMA", a, WHITE, "dot", 7), mk(CHIB, "CHIBA", a, WHITE, "dot", 7)], labels=[lb(offp(GZ, -50, 50), "A STOP IS THE LEAST", a + 0.3, YELLOW)])
a, b = S("p42"), W("p42", "depend")
CT("c6-warn", a, b, CITY, GZ, [(GZ, 30), (GZ, 26)], step=2.6, **FIX("DAY AFTER", "SIMULATED"), rings=[rk("p5", a - 1), rk("p1", a - 1)],
   labels=[lb(offp(GZ, -8, 6), "DID THE WARNING KEEP WORKING?", a + 0.3, YELLOW)])
a, b = b, W("p42", "there")
CT("c6-power", a, b, CITY, GZ, [(GZ, 26), (GZ, 34)], step=2.6, **FIX("DAY AFTER", "SIMULATED"), rings=[rk("p5", a - 1), rk("p1", a - 1)],
   labels=[lb(offp(GZ, 7, 5), "POWER AND NETWORKS DOWN", W("p42", "power"), RED)])
a, b = b, S("p43")
CT("c6-nostudy", a, b, CITY, GZ, [(GZ, 34), (GZ, 28)], step=2.6, **FIX("DAY AFTER", "SIMULATED"), rings=[rk("p5", a - 1), rk("p1", a - 1)],
   labels=[lb(offp(GZ, -8, 6), "NO TOKYO STUDY: OUR CHOICE", a + 0.3, YELLOW)])
a, b = S("p43"), W("p43", "winter")
CT("c6-breathe", a, b, CITY, GZ, [(GZ, 24), (GZ, 30)], step=2.6, **FIX("DAY AFTER", "SIMULATED"), rings=[rk("p5", a - 1)],
   labels=[lb(offp(GZ, -6, 5), "ANYTHING TO BREATHE?", a + 0.3, YELLOW), lb(offp(GZ, 6, -5), "LITTLE LOCAL FALLOUT", W("p43", "little"), WHITE)])
a, b = b, W("p43", "that")
RG("c6-wind", a, b, [(offp(GZ, 40, 0), 320), (offp(GZ, 70, 0), 500)], step=2.6, highlight=HLJ, **FIX("DAY AFTER", "SIMULATED"),
   plume={"at": GZ, "bearing": 90, "lengthKm": 140, "widthKm": 14, "t0": a + 0.2, "t1": a + 6.0, "color": ORANGE, "label": "THIN PLUME, NO DOSE SHOWN"},
   cities=[mk(GZ, None, a, RED, "target", 8), mk(CHIB, "CHIBA", a, WHITE, "dot", 7)], labels=[lb(offp(GZ, -20, 55), "WESTERLY WIND (ASSUMED)", W("p43", "westerly"), YELLOW), lb(offp(GZ, 100, -45), "OUT TO THE PACIFIC", W("p43", "pacific"), ORANGE)])
a, b = b, S("p44")
RG("c6-assume", a, b, [(offp(GZ, 70, 0), 500), (offp(GZ, 70, 0), 700)], step=2.4, highlight=HLJ, **FIX("DAY AFTER", "SIMULATED"),
   plume={"at": GZ, "bearing": 90, "lengthKm": 140, "widthKm": 14, "t0": -3.0 + a, "t1": a - 2.0, "color": ORANGE},
   cities=[mk(GZ, None, a, RED, "target", 8)], labels=[lb(offp(GZ, 20, 90), "THAT IS AN ASSUMPTION", a + 0.3, YELLOW)])
a, b = S("p44"), W("p44", "only")
CT("c6-noshelter", a, b, CITY, GZ, [(GZ, 22), (GZ, 18)], step=2.6, **FIX("DAY AFTER", "SIMULATED"), rings=[rk("p5", a - 1), rk("p1", a - 1)],
   labels=[lb(offp(GZ, -5, 4), "NO SHELTER BUILT FOR THIS", a + 0.3, YELLOW)])
a, b = b, S("p45")
CT("c6-buildings", a, b, CITY, GZ, [(GZ, 18), (GZ, 6)], step=2.6, **FIX("DAY AFTER", "SIMULATED"), rings=[rk("p5", a - 1)],
   labels=[lb(offp(GZ, 1.5, 1.0), "ONLY THE BUILDINGS THEY ARE IN", W("p44", "only"), RED)])
a, b = S("p45"), W("p45", "march")
RG("c6-next", a, b, [([136.0, 37.0], 2100), ([136.0, 36.0], 1700)], step=2.4, highlight=HLJ, **FIX("DAY AFTER", "SIMULATED"),
   cities=[mk(GZ, "TOKYO", a, RED, "target", 8)], labels=[lb([134.0, 41.0], "WHAT DOES JAPAN DO NEXT?", a + 0.3, YELLOW)])
a, b = b, W("p45", "one")
RG("c6-type12", a, b, [([133.0, 35.5], 2800), ([133.0, 35.5], 2400)], step=2.6, tag="REAL DATA", source=SRC_H, highlight=HLJ, **FIX("31 MAR 2026", "REAL EVENT"),
   rings=[rg(KENG, 1000, W("p45", "thousand"), TEAL, "ABOUT 1,000 KM", True)], cities=[mk(KENG, "CAMP KENGUN, KUMAMOTO", a + 0.4, TEAL, "base", 9), mk(GZ, "TOKYO", a, TEAL, "dot", 7)])
a, b = b, W("p45", "what", 2)
RG("c6-reach", a, b, [([133.0, 35.5], 2400), ([135.0, 36.0], 2000)], step=2.4, tag="REAL DATA", source=SRC_H, highlight=HLJ, **FIX("31 MAR 2026", "REAL EVENT"),
   rings=[rg(KENG, 1000, a - 1, TEAL, None, True)], cities=[mk(KENG, "CAMP KENGUN", a, TEAL, "base", 8)], labels=[lb([131.0, 41.0], "ITS FIRST WITH THAT REACH", W("p45", "first"), YELLOW)])
a, b = b, S("p46")
RG("c6-open", a, b, [([135.0, 36.0], 2000), ([137.0, 37.0], 1500)], step=2.2, highlight=HLJ, **FIX("DAY AFTER", "SIMULATED"),
   cities=[mk(GZ, "TOKYO", a, RED, "target", 8)], labels=[lb([134.0, 41.0], "THE SIMULATION LEAVES IT OPEN", a + 0.3, YELLOW)])
a, b = S("p46"), W("p46", "this")
RG("c6-pacific", a, b, [([146.0, 39.5], 3200), ([148.0, 39.5], 3600)], step=2.6, tag="REAL HISTORY", source=SRC_J, highlight=HLJ,
   lines=[ln(SUNAN, LAND17A, a + 0.2, a + 1.4, TEAL, "AUG 2017", True, 3), ln(SUNAN, LAND17B, a + 0.6, a + 1.8, TEAL, "SEP 2017", True, 3), ln(MUBONG, LAND22, a + 1.0, a + 2.2, TEAL, "OCT 2022", True, 3)],
   labels=[lb([157.0, 44.0], "ALL ENDED IN THE PACIFIC", W("p46", "pacific"), YELLOW), lb([157.0, 36.0], "NO DAMAGE ON LAND", W("p46", "damage"), WHITE)])
a, b = b, W("p46", "reports")
CT("c6-this", a, b, CITY, GZ, [(GZ, 40.0), (GZ, 24.0)], step=2.4, **FIX("DAY AFTER", "SIMULATED"), rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", a - 1), rk("p1", a - 1)],
   labels=[lb(offp(GZ, -9, 6), "THIS ONE DOES NOT", a + 0.3, RED)])
a, b = b, round(b + 4.4, 2)
tline("c6-alert", a, b, "FIRST ALERT AFTER LAUNCH, PAST REPORTS", "one to six minutes", [{"from": 0, "to": 1, "label": "", "color": MUTED}, {"from": 1, "to": 6, "label": "ABOUT 1 TO ABOUT 6 MIN", "color": TEAL}, {"from": 6, "to": 6.5, "label": "", "color": MUTED}],
      {"from": 1, "to": 6, "label": "THE WARNING WINDOW"}, 6, total=6.5, tag="REAL DATA", source=SRC_J)
a, b = b, S("p47")
CT("c6-final", a, b, CITY, GZ, [(GZ, 12.0), (GZ, 26.0), (GZ, 40.0)], step=2.4, **FIX("DAY AFTER", "SIMULATED"), rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", a - 1), rk("p1", a - 1)],
   labels=[lb(offp(GZ, -9, 6), "3.5 MIN FROM PHONE TO BLAST", a + 0.3, YELLOW)])

# ------------------------------------------------------------------ end slate and output
add(id="end", type="endslate", start=round(S("p47"), 3), end=END, tag="", title="Next scenario", line="The Cuban Missile Crisis, hour by hour, then the same thirteen days with today's missiles.")


# ------------------------------------------------------------------ merge short neighbours into longer keyed shots (after 90 s)
LIM = 12.0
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
