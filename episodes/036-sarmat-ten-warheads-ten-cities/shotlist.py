"""Director pass for episode 036: one simulated Sarmat, ten warheads, ten East Coast cities in under three minutes.
Payoff first: the flash on New York on the word "ten" (about 4 s), under the banner. Actors: Russia amber, US blue,
red for strikes and SIMULATION, white neutral, yellow for highlights. Clocks are relative (T+ since launch).
"""
import math
import json
from pathlib import Path

EP = Path(__file__).parent
timing = json.load(open(EP / "narration" / "timing.json", encoding="utf-8"))
sc = json.load(open(EP / "scenario.computed.json", encoding="utf-8"))
WORDS = json.load(open(EP / "narration" / "words.json", encoding="utf-8"))
U = {u["id"]: u for u in timing["units"]}
RED, TEAL, AMBER, ORANGE, WHITE, YELLOW, BLUE = "#FF3B3B", "#3ED6C8", "#F2B01E", "#FF7A1A", "#FFFFFF", "#FFD23F", "#6EA8FF"
MUTED = "#8FA0B5"
SUN = sc["sun"]
KMY = 111.0
EARLY = 90.0


def S(pid):
    return U[pid]["start"]


def W(pid, word, nth=1):
    word = word.strip(".,;:?!\"").lower()
    hits = [w for w in WORDS if w["unit"] == pid and w["word"].strip(".,;:?!\"").lower() == word]
    if len(hits) >= nth:
        return round(hits[nth - 1]["start"] - 0.15, 3)
    raise SystemExit(f"W: no word {word!r} #{nth} in {pid}")


def offp(c, dx, dy):
    return [round(c[0] + dx / (111.32 * math.cos(math.radians(c[1]))), 5), round(c[1] + dy / KMY, 5)]


def kmxy(c, p):
    return ((p[0] - c[0]) * 111.32 * math.cos(math.radians(p[1])), (p[1] - c[1]) * KMY)


shots = []


def add(**k):
    shots.append(k)


# ------------------------------------------------------------------ item builders (absolute times; the segment engines localise them)
def L(at, text, t, color=WHITE, hold=4.5):
    return {"at": at, "text": text, "color": color, "t": t, "hold": hold}


def fl(c, fx, fy, w, text, t, color=WHITE, hold=4.5):
    return L(offp(c, fx * w, fy * w * 0.56), text, t, color, hold)


def mk(at, label=None, t=None, color=WHITE, kind="dot", size=6):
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


def rg(at, km, t, color=WHITE, label=None, dashed=True):
    d = {"at": at, "km": km, "color": color, "t": t, "dashed": dashed}
    if label:
        d["label"] = label
    return d


def circ(c, km, n=48):
    return [offp(c, km * math.cos(2 * math.pi * i / n), km * math.sin(2 * math.pi * i / n)) for i in range(n)]


def zn(points, t, color=RED, label=None, fill=0.18):
    d = {"points": points, "color": color, "t": t, "fillOpacity": fill, "strokeWidth": 2.4, "solid": True}
    if label:
        d["label"] = label
    return d


def cl(iso, text, color):
    return {"iso": iso, "text": text, "color": color}


def hlc(iso, color, a=0.10):
    r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
    return {"iso": iso, "color": color, "fill": f"rgba({r},{g},{b},{a})"}


def mmss(s):
    s = int(round(abs(s)))
    return f"{s // 60:02d}:{s % 60:02d}"


def FIX(clock, label):
    return {"clock": clock, "clockLabel": label, "clockRate": 0}


def TP(minutes, label="SINCE LAUNCH"):
    return FIX("T+" + mmss(minutes * 60), label)


# ------------------------------------------------------------------ segment engines
def split_points(a, b, maxlen):
    n = max(1, math.ceil((b - a) / maxlen - 1e-9))
    pts = [a]
    for i in range(1, n):
        t = a + (b - a) * i / n
        cands = [w["start"] - 0.15 for w in WORDS if abs(w["start"] - 0.15 - t) < 1.0]
        if cands:
            t = min(cands, key=lambda x: abs(x - t))
        pts.append(round(t, 3))
    pts.append(round(b, 3))
    return pts


def lerp_pt(p, q, f):
    return [p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f]


def make_pos(a, b, pts):
    def pos(t):
        f = max(0.0, min(1.0, (t - a) / (b - a))) * (len(pts) - 1)
        k = min(int(f), len(pts) - 2)
        u = f - k
        (c0, w0), (c1, w1) = pts[k], pts[k + 1]
        return lerp_pt(c0, c1, u), w0 + (w1 - w0) * u
    return pos


def localise(kw, pa, pb):
    out = {}
    for key, items in kw.items():
        if key in ("labels", "cities", "rings", "zones", "markers"):
            res = []
            for it in items:
                it = dict(it)
                t = it.get("t")
                hold = it.pop("hold", None)
                if t is not None:
                    if t >= pb - 0.25:
                        continue
                    rel = t - pa
                    if hold is not None and key == "labels" and t + hold <= pa:
                        continue
                    if rel <= 0.01:
                        del it["t"]
                    else:
                        it["t"] = round(rel, 2)
                    if hold is not None and key == "labels":
                        un = t + hold - pa
                        if un < pb - pa - 0.3:
                            it["until"] = round(un, 2)
                res.append(it)
            out[key] = res
        elif key == "lines":
            res = []
            for it in items:
                it = dict(it)
                if it["t0"] >= pb - 0.25:
                    continue
                if it["t1"] <= pa:
                    it["t0"], it["t1"] = 0, 0.05
                else:
                    it["t0"] = round(max(0, it["t0"] - pa), 2)
                    it["t1"] = round(max(it["t0"] + 0.1, it["t1"] - pa), 2)
                res.append(it)
            out[key] = res
        else:
            out[key] = items
    return out


def rseg(sid, a, b, pts, tag="SIMULATION", maxlen=None, step=3.8, clock=None, **kw):
    maxlen = maxlen or (6.5 if a < EARLY else 8.0)
    cuts = split_points(a, b, maxlen)
    pos = make_pos(a, b, pts)
    for i in range(len(cuts) - 1):
        pa, pb = cuts[i], cuts[i + 1]
        n = max(1, math.ceil((pb - pa) / step))
        ks = []
        for j in range(n + 1):
            t = pa + (pb - pa) * j / n
            c, w = pos(t)
            ks.append({"t": round(t - pa, 2), "center": [round(c[0], 4), round(c[1], 4)], "widthKm": round(w, 1)})
        d = localise(kw, pa, pb)
        ck = clock(pa, pb) if callable(clock) else ({"clock": clock} if isinstance(clock, str) else (clock or {}))
        add(id=sid if len(cuts) == 2 else f"{sid}-{i + 1}", type="region", start=round(pa, 3), end=round(pb, 3), tag=tag,
            view={"center": ks[0]["center"], "widthKm": ks[0]["widthKm"]}, camera=ks, **ck, **d)


def gseg(sid, a, b, keys, tag="SIMULATION", clock=None, **kw):
    """globe shot; keys: (abs time, lat, lon, scale); arcs and markers carry absolute times"""
    assert b - a < 10.5, (sid, b - a)
    ks = [{"t": 0 if i == 0 else round(t - a, 2), "lat": la, "lon": lo, "scale": s} for i, (t, la, lo, s) in enumerate(keys)]
    for ar in kw.get("arcs", []):
        ar["t0"] = round(ar["t0"] - a, 2)
        ar["t1"] = round(max(ar["t0"] + 0.2, ar["t1"] - a), 2)
    for m in kw.get("markers", []):
        if "t" in m:
            m["t"] = None if m["t"] <= a + 0.01 else round(m["t"] - a, 2)
            if m["t"] is None:
                del m["t"]
    ck = {"clock": clock} if isinstance(clock, str) else (clock or {})
    add(id=sid, type="globe", start=round(a, 3), end=round(b, 3), tag=tag, sun=SUN, camera=ks, **ck, **kw)


def ckeys(a, b, c0, w0, c1, w1, step=3.8):
    return [(c0, w0), (c1, w1)]


def chapter(sid, a, dur, kicker, title, tag):
    add(id=sid, type="chapter", start=round(a, 3), end=round(a + dur, 3), tag=tag, kicker=kicker, title=title)
    return round(a + dur, 3)


def stamp(sid, a, b, text, line, color=WHITE, tag="REAL DATA", **kw):
    add(id=sid, type="stamp", start=round(a, 3), end=round(b, 3), tag=tag, text=text, line=line, color=color, **kw)


def num(sid, a, b, value, label, sub=None, color=WHITE, tag="SIMULATION", **kw):
    add(id=sid, type="number", start=round(a, 3), end=round(b, 3), tag=tag, value=value, label=label, sub=sub, color=color, **kw)


# ------------------------------------------------------------------ places and effects [lon, lat]
ST = {s["id"]: s for s in sc["strikes"]}
FX = ST["w02-newyork"]["effects"]
UZHUR = [ST["w03-boston"]["launch_lon"], ST["w03-boston"]["launch_lat"]]
ORDER = ["boston", "detroit", "newyork", "cleveland", "pittsburgh", "philadelphia", "washington", "norfolk", "charlotte", "atlanta"]
NAME = {"boston": "BOSTON", "detroit": "DETROIT", "newyork": "NEW YORK", "cleveland": "CLEVELAND", "pittsburgh": "PITTSBURGH",
        "philadelphia": "PHILADELPHIA", "washington": "WASHINGTON", "norfolk": "NORFOLK", "charlotte": "CHARLOTTE", "atlanta": "ATLANTA"}
P, IMP = {}, {}
for k in ORDER:
    s = ST["w%02d-%s" % ({"boston": 3, "detroit": 8, "newyork": 2, "cleveland": 7, "pittsburgh": 6, "philadelphia": 4, "washington": 1, "norfolk": 5, "charlotte": 9, "atlanta": 10}[k], k)]
    P[k] = [s["target_lon"], s["target_lat"]]
    IMP[k] = s["impact_min"]
NYC, ECC = P["newyork"], [-79.0, 38.1]
MOSCOW, WASH = [37.62, 55.75], [-77.04, 38.9]
PLESETSK, GREELY, VAND = [40.3, 62.9], [-145.7, 63.95], [-120.6, 34.7]
HL_RU_US = [hlc("643", AMBER, 0.09), hlc("840", BLUE, 0.08)]


def tens(t_first, color=RED, label=False, size=7, gap=0.0):
    return [mk(P[k], NAME[k] if label else None, t_first + i * gap, color, "target", size) for i, k in enumerate(ORDER)]


def rings_all(t, km, color=RED):
    return [rg(P[k], km, t, color, None, False) for k in ORDER]


def zones_all(t, km=FX["psi5_km"]):
    return [zn(circ(P[k], km), t) for k in ORDER]


def rk(key, t):
    d = {"fire": {"km": FX["fireball_km"], "label": "FIREBALL", "color": WHITE, "angle": 300},
         "p20": {"km": FX["psi20_km"], "label": "20 PSI", "color": ORANGE, "angle": 20},
         "p5": {"km": FX["psi5_km"], "label": "5 PSI", "color": RED, "angle": 80},
         "b": {"km": FX["thermal3_km"], "label": "BURNS", "color": AMBER, "angle": 150},
         "p1": {"km": FX["psi1_km"], "label": "1 PSI", "color": TEAL, "angle": 200}}[key]
    return dict(d, t=t)


def CT(sid, a, b, city, gz, pts, rings=(), flash=None, tag="SIMULATION", step=3.8, clock=None, **kw):
    pos = make_pos(a, b, pts)
    n = max(1, math.ceil((b - a) / step))
    ks = []
    for j in range(n + 1):
        t = a + (b - a) * j / n
        c, w = pos(t)
        ks.append({"t": round(t - a, 2), "center": [round(c[0], 4), round(c[1], 4)], "widthKm": round(w, 1)})
    d = localise(kw, a, b)
    rs = []
    for r in rings:
        r = dict(r)
        r["t"] = round(max(0.05, r["t"] - a), 2)
        rs.append(r)
    ck = {"clock": clock} if isinstance(clock, str) else (clock or {})
    sh = dict(id=sid, type="city", start=round(a, 3), end=round(b, 3), tag=tag, city=city, view={"center": ks[0]["center"], "widthKm": ks[0]["widthKm"]},
              gz=gz, camera=ks, rings=rs, **ck, **d)
    if flash is not None:
        sh["flashT"] = round(flash - a, 2)
    add(**sh)


def FLASH(sid, a, b, k, w0, w1, extra_labels=(), hit=None, clock=True):
    """one arrival: region shot centred between the previous hits and the city, a burst on the city at a+0.1"""
    i = ORDER.index(k)
    hit = ORDER[:i] if hit is None else hit
    c0 = lerp_pt(P[ORDER[i - 1]], P[k], 0.55) if i else P[k]
    cities = [mk(P[h], None, None, RED, "dot", 7) for h in hit] + [mk(P[k], NAME[k], None, RED, "target", 9)]
    labs = [fl(P[k], 0.0, -0.17, w1, "%.1f MIN" % IMP[k], a + 0.5, YELLOW, 6)] + list(extra_labels)
    rseg(sid, a, b, [(c0, w0), (P[k], w1)], step=3.0, maxlen=9, cities=cities, labels=labs,
         rings=[rg(P[k], FX["psi5_km"], a + 0.6, RED, None, False), rg(P[k], FX["psi1_km"], a + 1.0, TEAL, None, True)],
         clock=TP(IMP[k]) if clock else None, burst=None, _burst={"at": P[k], "km": 12, "fade": 4})


# ------------------------------------------------------------------ the film
END = round(max(w["end"] for w in WORDS if not w["word"].startswith("[")) + 10, 2)
FLT = round(W("p01", "ten") + 0.05, 2)

# ---- cold open (payoff first)
a = 0.0
rseg("open-run", a, FLT, [(ECC, 2500), ([-76.0, 39.5], 1700)], step=1.4, maxlen=9, countryLabels=[cl("840", "UNITED STATES", BLUE)], highlight=HL_RU_US,
     cities=[mk(P[k], None, 0.4 + 0.3 * i, RED, "target", 7) for i, k in enumerate(ORDER)], labels=[L([-84.0, 42.8], "ONE MISSILE", 0.3, YELLOW, 3.5), L([-70.5, 36.0], "TEN FLASHES", W("p01", "become"), RED, 3)],
     **FIX("T+28:00", "MINUTE TWENTY-EIGHT"))
b = W("p02", "simulation")
CT("open-flash", FLT, b, "new-york", NYC, [(NYC, 90), (NYC, 38)], flash=FLT + 0.1, step=2.2, clock=FIX("T+28:00", "NEW YORK"),
   rings=[dict(rk("fire", FLT + 0.5)), dict(rk("p20", FLT + 1.1)), dict(rk("p5", FLT + 1.7))],
   labels=[L(offp(NYC, -7, 9), "NEW YORK CITY", FLT + 0.0, WHITE, 5), L(offp(NYC, 9, -8), "300 KT AIRBURST (ASSUMED)", FLT + 1.4, RED, 5)])
a, b2 = b, S("p03")
rseg("open-notreal", a, b2, [([-80.0, 39.0], 2400), ([-78.0, 40.0], 1700)], step=2.4, maxlen=9, highlight=HL_RU_US, cities=tens(a, RED, False, 7),
     labels=[L([-72.0, 35.5], "SIMULATION", a + 0.1, RED, 6), L([-86.0, 43.0], "IT HAS NOT HAPPENED", W("p02", "not"), YELLOW, 5)], **FIX("SIM", "NOT REAL EVENTS"))
a, b = S("p03"), W("p03", "single")
gseg("open-dot-a", a, b, [(a, 55, 60, 520), (b, 58, 80, 700)], markers=[mk(UZHUR, "UZHUR (SIM LAUNCH SITE)", a + 0.3, AMBER, "base", 8)], highlight=[{"iso": "643", "color": AMBER}], **FIX("T-00:30", "HALF AN HOUR BEFORE"))
a, b = b, S("p04")
gseg("open-dot-b", a, b, [(a, 58, 80, 700), (a + 2.4, 66, 40, 640), (b, 62, -10, 520)], arcs=[{"from": UZHUR, "to": P["boston"], "t0": a + 0.5, "t1": b - 0.3, "color": RED, "width": 3, "loft": 0.3}],
     markers=[mk(UZHUR, None, None, AMBER, "base", 8), mk(P["boston"], "BOSTON", a + 0.3, BLUE, "dot", 7)], highlight=[{"iso": "643", "color": AMBER}, {"iso": "840", "color": BLUE}], **FIX("T+00:00", "ONE DOT, SIBERIA"))
a, b = S("p04"), W("p04", "why")
rseg("open-q-a", a, b, [([-79.0, 39.0], 3600), ([-79.0, 38.6], 2700)], step=2.4, maxlen=9, highlight=HL_RU_US, cities=[mk(P["newyork"], None, a + 0.2, RED, "target", 7)],
     labels=[L([-90.0, 46.0], "ONE DOT", a + 0.2, YELLOW, 3), L([-90.0, 43.5], "TEN CITIES", W("p04", "ten"), RED, 3)], **FIX("T+27:24", "SIMULATION"))
a, b = b, S("p05")
rseg("open-q-b", a, b, [(P["newyork"], 900), (ECC, 2300)], step=2.4, maxlen=9, highlight=HL_RU_US, cities=tens(a, RED, False, 7),
     labels=[L([-72.0, 35.0], "THE SHIELD", W("p04", "shield"), BLUE, 3.5)], **FIX("T+27:24", "SIMULATION"))

# ---- chapter 01 [REAL DATA]
a = chapter("c1-card", S("p05"), 3.7, "CHAPTER 01", "One missile, ten warheads", "REAL DATA")
RUC = [75.0, 58.0]
b = W("p05", "he")
rseg("c1-duty", a, b, [([60.0, 56.0], 4800), ([48.0, 56.0], 3800), ([70.0, 58.0], 5200)], tag="REAL DATA", step=3.0, maxlen=9, highlight=HL_RU_US, countryLabels=[cl("643", "RUSSIA", AMBER)],
     cities=[mk(MOSCOW, "MOSCOW", None, AMBER, "dot", 7)], labels=[L([70.0, 66.0], "PUTIN: SARMAT ON COMBAT DUTY", W("p05", "sarmat"), WHITE, 6), L([90.0, 50.0], "\"A COUPLE OF MONTHS AGO\"", W("p05", "couple"), YELLOW, 5)], **FIX("13 DEC 2026", "REAL EVENT"))
a, b = b, S("p06")
rseg("c1-nodata", a, b, [([70.0, 58.0], 5000), ([85.0, 58.0], 3600), ([88.0, 56.0], 2600)], tag="REAL DATA", step=3.0, highlight=HL_RU_US, countryLabels=[cl("643", "RUSSIA", AMBER)],
     labels=[L([60.0, 62.0], "NO BASE", W("p05", "base"), WHITE, 5), L([60.0, 58.0], "NO DATE", W("p05", "date"), WHITE, 4), L([60.0, 54.0], "NO COUNT", W("p05", "count"), WHITE, 4),
             L([100.0, 62.0], "STILL NEEDS MORE TESTING", W("p05", "testing"), YELLOW, 5)], **FIX("13 DEC 2026", "REAL EVENT"))
a = S("p06")
stamp("c1-unconf", a, a + 3.4, "NOT CONFIRMED", "by outside observers", YELLOW, "REAL DATA")
a, b = a + 3.4, S("p07")
rseg("c1-2023", a, b, [([50.0, 57.0], 3400), ([45.0, 56.0], 2400)], tag="REAL DATA", step=2.6, highlight=HL_RU_US, countryLabels=[cl("643", "RUSSIA", AMBER)],
     labels=[L([60.0, 62.0], "ANNOUNCED BEFORE: 2023", W("p06", "before"), AMBER, 4), L([60.0, 58.0], "NOT BORNE OUT", W("p06", "borne"), WHITE, 4)], **FIX("2023", "THE SAME CLAIM"))
a, b = S("p07"), W("p07", "failure")
rseg("c1-t1", a, b, [(PLESETSK, 3000), (PLESETSK, 1700)], tag="REAL DATA", step=2.8, highlight=HL_RU_US, countryLabels=[cl("643", "RUSSIA", AMBER)],
     cities=[mk(PLESETSK, "PLESETSK TEST SITE", None, AMBER, "base", 8)], labels=[fl(PLESETSK, -0.2, 0.2, 2400, "APRIL 2022: SUCCESS", W("p07", "successful"), WHITE, 6)], **FIX("2022 TO 2026", "TEST RECORD"))
a, b = b, W("p07", "second")
rseg("c1-t2", a, b, [(PLESETSK, 1700), (PLESETSK, 900)], tag="REAL DATA", step=2.8, highlight=HL_RU_US,
     cities=[mk(PLESETSK, "PLESETSK TEST SITE", None, AMBER, "base", 8)], labels=[fl(PLESETSK, -0.25, 0.22, 1600, "2023: FAILURE", W("p07", "failure"), RED, 5), fl(PLESETSK, 0.22, -0.22, 1200, "2024: SILO EXPLOSION", W("p07", "explosion"), RED, 5)], **FIX("2022 TO 2026", "TEST RECORD"))
a, b = b, S("p08")
rseg("c1-t3", a, b, [(PLESETSK, 900), (PLESETSK, 1700)], tag="REAL DATA", step=2.4, highlight=HL_RU_US,
     cities=[mk(PLESETSK, "PLESETSK TEST SITE", None, AMBER, "base", 8)], labels=[fl(PLESETSK, -0.25, 0.22, 1300, "MAY 2026: SECOND SUCCESS CLAIMED", b - 2.5, YELLOW, 4)], **FIX("2022 TO 2026", "TEST RECORD"))
a, b = S("p08"), W("p08", "about")
rseg("c1-spec", a, b, [(UZHUR, 2600), (UZHUR, 1800)], tag="REAL DATA", step=2.8, highlight=HL_RU_US, countryLabels=[cl("643", "RUSSIA", AMBER)],
     cities=[mk(UZHUR, "UZHUR", None, AMBER, "base", 8)], labels=[fl(UZHUR, -0.22, 0.25, 2400, "THREE-STAGE, LIQUID-FUELLED", W("p08", "three-stage"), WHITE, 5), fl(UZHUR, 0.22, -0.25, 2000, "SILO-BASED", W("p08", "silo"), WHITE, 3)], **FIX("2026", "REAL DATA"))
a, b = b, W("p08", "one")
rseg("c1-len", a, b, [(UZHUR, 1800), (UZHUR, 1200)], tag="REAL DATA", step=2.2, highlight=HL_RU_US,
     cities=[mk(UZHUR, "UZHUR", None, AMBER, "base", 8)], labels=[fl(UZHUR, -0.2, 0.2, 1600, "ABOUT 35 M LONG", W("p08", "thirty-five"), YELLOW, 4)], **FIX("2026", "REAL DATA"))
a, b = b, b + 3.6
num("c1-range", a, b, "18,000 KM", "ONE ESTIMATE OF ITS RANGE", "payload near ten tonnes", WHITE, "REAL DATA")
a, b = b, S("p09")
rseg("c1-range-map", a, b, [(UZHUR, 4000), (offp(UZHUR, -2500, 2000), 9000)], tag="REAL DATA", step=2.6, highlight=HL_RU_US,
     cities=[mk(UZHUR, "UZHUR", None, AMBER, "base", 8)], rings=[rg(UZHUR, 3000, a + 0.3, AMBER, "ESTIMATES VARY", True)], **FIX("2026", "REAL DATA"))
a, b = S("p09"), W("p09", "in", 2)
rseg("c1-uzhur", a, b, [(UZHUR, 2200), (UZHUR, 1200)], tag="REAL DATA", step=2.8, highlight=HL_RU_US, countryLabels=[cl("643", "RUSSIA", AMBER)],
     cities=[mk(UZHUR, "UZHUR, KRASNOYARSK KRAI", None, AMBER, "base", 9)], labels=[fl(UZHUR, 0.2, 0.22, 1800, "FIRST UNIT PLANNED HERE", W("p09", "first"), WHITE, 5)], **FIX("2026", "REAL DATA"))
a, b = b, S("p10")
rseg("c1-uzhur2", a, b, [(UZHUR, 1200), (UZHUR, 700)], tag="REAL DATA", step=2.6, highlight=HL_RU_US,
     cities=[mk(UZHUR, "UZHUR, KRASNOYARSK KRAI", None, AMBER, "base", 9)], labels=[fl(UZHUR, -0.25, 0.2, 900, "OUR SIMULATED MISSILE SITS HERE", W("p09", "simulated"), RED, 5)], **FIX("SIM", "WHERE OUR MISSILE SITS"))
a, b = S("p10"), W("p10", "by")
rseg("c1-key", a, b, [(UZHUR, 700), (UZHUR, 500)], tag="REAL DATA", step=2.4, highlight=HL_RU_US,
     cities=[mk(UZHUR, "UZHUR", None, AMBER, "base", 8)], labels=[fl(UZHUR, -0.2, 0.22, 600, "NOT RANGE", W("p10", "range"), YELLOW, 3)], **FIX("2026", "THE KEY NUMBER"))
a, b = b, b + 3.6
num("c1-ten", a, b, "UP TO 10", "INDEPENDENTLY TARGETABLE WARHEADS", "one estimate, on a single bus", WHITE, "REAL DATA")
a, b = b, S("p11")
FAN = [offp(UZHUR, -420 + 90 * i, -260 + 20 * abs(i - 4)) for i in range(10)]
rseg("c1-bus", a, b, [(UZHUR, 900), (offp(UZHUR, -150, -100), 1100)], tag="REAL DATA", step=2.4, highlight=HL_RU_US,
     lines=[ln(UZHUR, FAN[i], a + 0.2 + 0.12 * i, a + 1.5 + 0.12 * i, WHITE, None, True, 2) for i in range(10)],
     cities=[mk(UZHUR, "UZHUR", None, AMBER, "base", 8)], labels=[fl(UZHUR, 0.2, 0.22, 1000, "NO OFFICIAL COUNT", W("p10", "official"), YELLOW, 4)], **FIX("2026", "REAL DATA"))
a, b = S("p11"), S("p12")
rseg("c1-close", a, b, [(UZHUR, 1100), (offp(UZHUR, -300, 150), 1900)], tag="REAL DATA", step=1.8, maxlen=9, highlight=HL_RU_US,
     cities=[mk(UZHUR, "UZHUR", None, AMBER, "base", 8)], labels=[fl(UZHUR, 0.0, 0.25, 1500, "ONE MISSILE, MANY WARHEADS", W("p11", "carries"), YELLOW, 3)], **FIX("2026", "REAL DATA"))

# ---- chapter 02 [REAL HISTORY]
a = chapter("c2-card", S("p12"), 3.7, "CHAPTER 02", "Why a missile became a bus", "REAL HISTORY")
b = W("p12", "minuteman")
gseg("c2-1970", a, b, [(a, 50, -60, 420), (b, 52, -10, 620)], tag="REAL HISTORY", highlight=[{"iso": "643", "color": AMBER}, {"iso": "840", "color": BLUE}],
     markers=[mk(WASH, "UNITED STATES", a + 0.1, BLUE, "dot", 8), mk(MOSCOW, "MOSCOW", a + 1.5, AMBER, "dot", 8)], **FIX("ABOUT 1970", "REAL HISTORY"))
a, b = b, S("p13")
gseg("c2-m3", a, b, [(a, 52, -10, 620), (b, 54, 30, 900)], tag="REAL HISTORY", highlight=[{"iso": "643", "color": AMBER}, {"iso": "840", "color": BLUE}],
     arcs=[{"from": [-100.0, 45.0], "to": MOSCOW, "t0": a + 0.4, "t1": a + 2.2, "color": WHITE, "width": 3, "loft": 0.25}],
     markers=[mk(MOSCOW, "MOSCOW DEFENCE", a + 0.1, AMBER, "dot", 8), mk([-100.0, 45.0], "MINUTEMAN III", a + 0.4, BLUE, "dot", 7)], **FIX("ABOUT 1970", "FIRST WIDELY USED MIRV"))
a = S("p13")
stamp("c2-abm", a, a + 3.6, "1972", "ANTI-BALLISTIC MISSILE TREATY", WHITE, "REAL HISTORY")
a = a + 3.6
num("c2-abm-num", a, a + 3.6, "2 SITES, 200", "INTERCEPTORS ALLOWED EACH SIDE", "ABM Treaty, 1972", WHITE, "REAL HISTORY")
a = a + 3.6
b = W("p13", "soviet")
gseg("c2-75", a, b, [(a, 55, 20, 800), (b, 56, 40, 950)], tag="REAL HISTORY", highlight=[{"iso": "643", "color": AMBER}],
     markers=[mk(MOSCOW, "SOVIET UNION", a + 0.1, AMBER, "dot", 8)], **FIX("1972", "ABM TREATY"))
a, b = b, S("p14")
gseg("c2-75b", a, b, [(a, 56, 40, 950), (b, 56, 60, 1150)], tag="REAL HISTORY", highlight=[{"iso": "643", "color": AMBER}],
     markers=[mk(MOSCOW, "FIRST SOVIET MIRV, 1975", a + 0.2, AMBER, "dot", 8)], **FIX("1975", "FIRST SOVIET MIRV"))
a, b = S("p14"), W("p14", "one")
stamp("c2-voe", a, a + 3.6, "VOEVODA, 1988", "up to ten warheads in practice", AMBER, "REAL HISTORY")
a = a + 3.6
rseg("c2-voe-map", a, S("p15"), [(UZHUR, 3200), (UZHUR, 2000), (offp(UZHUR, 0, 0), 2600)], tag="REAL HISTORY", step=2.8, highlight=HL_RU_US,
     cities=[mk(UZHUR, None, None, AMBER, "base", 8)], labels=[fl(UZHUR, 0.0, 0.2, 2500, "ABOUT 40 STILL IN SERVICE", W("p14", "forty"), YELLOW, 6), fl(UZHUR, 0.0, 0.12, 2500, "SARMAT REPLACES IT", W("p14", "replaces"), WHITE, 5)], **FIX("ONE ESTIMATE", "REAL DATA"))
a, b = S("p15"), S("p16")
add(id="c2-yars", type="bars", start=round(a, 3), end=round(a + 5.0, 3), tag="REAL HISTORY", title="WARHEADS PER MISSILE (ONE ESTIMATE)", sub="Yars up to 3, Sarmat up to 10; no official count",
    source="published estimates", bars=[{"label": "YARS", "value": 3, "display": "UP TO 3", "color": AMBER}, {"label": "SARMAT", "value": 10, "display": "UP TO 10", "color": RED}])
a = a + 5.0
rseg("c2-yars-map", a, b, [(UZHUR, 1800), (UZHUR, 1100)], tag="REAL HISTORY", step=2.4, highlight=HL_RU_US, cities=[mk(UZHUR, "SARMAT", None, AMBER, "base", 8)],
     labels=[fl(UZHUR, 0.2, 0.2, 1400, "MORE THAN THREE TIMES", W("p15", "three", 2), YELLOW, 3)], **FIX("ONE ESTIMATE", "REAL DATA"))
a, b = S("p16"), S("p16") + 3.8
stamp("c2-65", a, b, "1965 STUDY", "for the Pentagon's research agency", WHITE, "REAL HISTORY")
a, b = b, S("p17")
gseg("c2-decoy", a, b, [(a, 45, -80, 500), (a + 3.8, 42, -65, 600), (b, 40, -50, 720)], tag="REAL HISTORY", highlight=[{"iso": "840", "color": BLUE}],
     markers=[mk(WASH, "MORE WARHEADS BEAT DECOYS", a + 0.5, YELLOW, "dot", 8)], **FIX("1965", "SAME COST"))
a, b = S("p17"), W("p17", "russia")
rseg("c2-mm3", a, b, [([-100.0, 42.0], 3800), ([-96.0, 42.0], 2800)], tag="REAL HISTORY", step=3.0, highlight=[hlc("840", BLUE, 0.1)], countryLabels=[cl("840", "UNITED STATES", BLUE)],
     labels=[fl([-100.0, 42.0], -0.2, 0.2, 3000, "JUNE 2017: ONE WARHEAD EACH", W("p17", "single"), WHITE, 6), fl([-100.0, 42.0], 0.15, -0.2, 3000, "UNDER NEW START", W("p17", "under"), YELLOW, 5)], **FIX("JUNE 2017", "REAL HISTORY"))
a, b = b, S("p18")
rseg("c2-ru-kept", a, b, [(offp(UZHUR, -900, 200), 4200), (UZHUR, 3000)], tag="REAL HISTORY", step=3.0, highlight=HL_RU_US, countryLabels=[cl("643", "RUSSIA", AMBER)],
     labels=[fl(UZHUR, -0.15, 0.2, 3600, "RUSSIA KEPT MULTIPLE WARHEADS", W("p17", "kept"), AMBER, 5), fl(UZHUR, 0.15, -0.2, 3600, "AND BEGAN BUILDING SARMAT", W("p17", "began"), WHITE, 4)], **FIX("2017", "REAL HISTORY"))
a, b = S("p18"), W("p18", "and")
rseg("c2-test17", a, b, [(PLESETSK, 3000), (PLESETSK, 1800)], tag="REAL HISTORY", step=2.8, highlight=HL_RU_US, countryLabels=[cl("643", "RUSSIA", AMBER)],
     labels=[fl(PLESETSK, -0.2, 0.2, 2400, "DEC 2017: FIRST SILO TEST", W("p18", "first"), WHITE, 5), fl(PLESETSK, 0.2, -0.2, 2000, "REPORTED LAUNCH-SYSTEM FAULTS", W("p18", "reportedly"), YELLOW, 4)], **FIX("DEC 2017", "REAL HISTORY"))
a, b = b, W("p18", "in", 3)
rseg("c2-unveil", a, b, [(MOSCOW, 2600), (MOSCOW, 1500)], tag="REAL HISTORY", step=2.6, highlight=HL_RU_US, countryLabels=[cl("643", "RUSSIA", AMBER)],
     cities=[mk(MOSCOW, "MOSCOW", None, AMBER, "dot", 8)], labels=[fl(MOSCOW, 0.2, 0.2, 2000, "2018: PUTIN UNVEILS IT", W("p18", "unveiled"), WHITE, 5)], **FIX("2018", "REAL HISTORY"))
a, b = b, S("p19")
rseg("c2-oct25", a, b, [(UZHUR, 2400), (UZHUR, 1400)], tag="REAL HISTORY", step=2.6, highlight=HL_RU_US,
     cities=[mk(UZHUR, "UZHUR", None, AMBER, "base", 8)], labels=[fl(UZHUR, -0.2, 0.2, 1900, "OCT 2025: NOT YET DEPLOYED", W("p18", "admitted"), YELLOW, 5)], **FIX("OCT 2025", "REAL HISTORY"))
a, b = S("p19"), W("p19", "an")
rseg("c2-logic", a, b, [([-90.0, 42.0], 3400), ([-80.0, 40.0], 2200)], tag="REAL HISTORY", step=2.6, highlight=HL_RU_US,
     labels=[fl([-85.0, 41.0], -0.2, 0.2, 2800, "A DEFENDER MUST STOP EVERY WARHEAD", W("p19", "defender"), BLUE, 6)], cities=[mk(P["newyork"], None, None, BLUE, "dot", 7)], **FIX("60 YEARS", "THE SAME LOGIC"))
a, b = b, S("p20")
rseg("c2-one", a, b, [(P["newyork"], 900), (ECC, 2300)], tag="REAL HISTORY", step=2.6, highlight=HL_RU_US, cities=tens(a, RED, False, 7, 0.3),
     labels=[fl(ECC, 0.0, 0.3, 2300, "AN ATTACKER NEEDS ONE", W("p19", "only"), RED, 5), fl(ECC, 0.0, -0.3, 2300, "MINUTE ZERO NEXT", W("p19", "minute"), YELLOW, 4)], **FIX("60 YEARS", "THE SAME LOGIC"))

# ---- chapter 03 [SIMULATION]: minute zero
a = chapter("c3-card", S("p20"), 3.7, "CHAPTER 03", "Minute zero", "SIMULATION")
b = W("p20", "this")
rseg("c3-silo", a, b, [(UZHUR, 900), (UZHUR, 380)], step=2.4, highlight=HL_RU_US, cities=[mk(UZHUR, "UZHUR SILO (SIM)", None, RED, "target", 9)],
     labels=[fl(UZHUR, -0.22, 0.22, 600, "FIRST STAGE LIGHTS", W("p20", "first"), RED, 5)], **FIX("T+00:00", "SINCE LAUNCH"))
a, b = b, W("p20", "we", 2)
rseg("c3-choice", a, b, [(UZHUR, 380), (UZHUR, 900)], step=2.6, highlight=HL_RU_US, cities=[mk(UZHUR, "UZHUR SILO (SIM)", None, RED, "target", 9)],
     labels=[fl(UZHUR, -0.22, 0.22, 600, "OUR CHOICE: A LOADED MISSILE", W("p20", "choice"), YELLOW, 6)], **FIX("T+00:00", "SINCE LAUNCH"))
a, b = b, S("p21")
rseg("c3-nodate", a, b, [(UZHUR, 900), (offp(UZHUR, 300, 300), 1500)], step=2.6, highlight=HL_RU_US, cities=[mk(UZHUR, "UZHUR SILO (SIM)", None, RED, "target", 9)],
     labels=[fl(UZHUR, -0.22, 0.22, 1200, "NO DATE", W("p20", "date"), WHITE, 3), fl(UZHUR, -0.22, 0.12, 1200, "NO REASON", W("p20", "reason"), WHITE, 3)], **FIX("T+00:00", "SINCE LAUNCH"))
a, b = S("p21"), S("p22")
gseg("c3-boost", a, b, [(a, 60, 85, 600), (b, 75, 60, 900)], arcs=[{"from": UZHUR, "to": P["boston"], "t0": a + 0.2, "t1": b - 0.2, "color": RED, "width": 3, "loft": 0.3}],
     markers=[mk(UZHUR, "BOOST", a + 0.2, RED, "base", 8)], highlight=[{"iso": "643", "color": AMBER}], **FIX("T+00:03", "BOOST"))
a, b = S("p22"), W("p22", "one", 2)
gseg("c3-radar", a, b, [(a, 75, 40, 900), (b, 65, -20, 700)], arcs=[{"from": UZHUR, "to": P["boston"], "t0": a, "t1": a + 0.3, "color": RED, "width": 3, "loft": 0.3}],
     markers=[mk(UZHUR, "ONE LAUNCH", a + 0.2, RED, "base", 8), mk(P["boston"], None, None, BLUE, "dot", 7)], highlight=[{"iso": "643", "color": AMBER}, {"iso": "840", "color": BLUE}], **FIX("T+05:00", "EARLY WARNING"))
a, b = b, S("p23")
gseg("c3-one", a, b, [(a, 65, -20, 700), (b, 55, -50, 900)], arcs=[{"from": UZHUR, "to": P["boston"], "t0": a, "t1": a + 0.3, "color": RED, "width": 3, "loft": 0.3}],
     markers=[mk(UZHUR, None, None, RED, "base", 8), mk([-30.0, 70.0], "ONE TRACK, ONE MISSILE", a + 0.3, YELLOW, "dot", 7)], highlight=[{"iso": "840", "color": BLUE}], **FIX("T+05:00", "EARLY WARNING"))
a, b = S("p23"), W("p23", "spread")
gseg("c3-ten", a, b, [(a, 55, -50, 900), (b, 45, -78, 1500)], arcs=[{"from": UZHUR, "to": P[k], "t0": a + 0.5 + 0.2 * i, "t1": b - 0.1, "color": RED, "width": 2.5, "loft": 0.3} for i, k in enumerate(ORDER)],
     markers=[mk(UZHUR, None, None, RED, "base", 7)] + [mk(P[k], None, a + 1.0 + 0.2 * i, RED, "dot", 6) for i, k in enumerate(ORDER)], highlight=[{"iso": "840", "color": BLUE}], **FIX("T+22:00", "BUS SEPARATES"))
a, b = b, S("p24")
rseg("c3-foot", a, b, [(ECC, 2400), (ECC, 1900)], step=2.6, maxlen=9, highlight=HL_RU_US, cities=tens(a, RED, False, 7),
     lines=[ln(P["boston"], P["atlanta"], W("p23", "boston"), W("p23", "boston") + 1.5, YELLOW, "ABOUT 1,500 KM", True, 3)],
     labels=[fl(ECC, -0.2, 0.28, 2000, "ONE FOOTPRINT", W("p23", "footprint"), YELLOW, 4), fl(ECC, 0.28, -0.2, 2000, "BOSTON TO ATLANTA", W("p23", "atlanta"), WHITE, 5)], **FIX("T+22:00", "BUS SEPARATES"))
a, b = S("p24"), W("p24", "we", 2)
rseg("c3-assume", a, b, [(ECC, 2400), (ECC, 2000)], step=2.6, highlight=HL_RU_US, cities=tens(a, RED, False, 7),
     labels=[fl(ECC, -0.28, 0.28, 2000, "ALL TEN WARHEADS", W("p24", "all"), WHITE, 4), fl(ECC, -0.28, 0.2, 2000, "NEVER MORE", W("p24", "never"), WHITE, 3)], **FIX("SIM", "OUR ASSUMPTIONS"))
a, b = b, b + 3.6
num("c3-yield", a, b, "300 KT EACH", "AIRBURST, ASSUMED", "no published per-warhead yield exists", RED, "SIMULATION")
a, b = b, W("p24", "in")
rseg("c3-total-a", a, S("p25"), [(ECC, 2000), (ECC, 2500)], step=2.6, highlight=HL_RU_US, cities=tens(a, RED, False, 7),
     labels=[fl(ECC, -0.28, 0.28, 2200, "NO PUBLISHED YIELD: ASSUMED", W("p24", "assumed"), YELLOW, 4), fl(ECC, 0.2, -0.28, 2200, "TOTAL: 3 MEGATONS", W("p24", "megatons"), RED, 4)], **FIX("SIM", "OUR ASSUMPTIONS"))
a, b = S("p25"), W("p25", "we", 2)
rseg("c3-aim", a, b, [(ECC, 2500), (offp(P["newyork"], -80, -40), 700)], step=2.6, highlight=HL_RU_US, cities=tens(a, RED, True, 7),
     labels=[fl(ECC, -0.3, 0.3, 2500, "DOWNTOWN AIM POINTS", W("p25", "downtown"), WHITE, 5)], **FIX("SIM", "AIM POINTS WE PICKED"))
a, b = b, S("p26")
rseg("c3-noforecast", a, b, [(offp(P["newyork"], -80, -40), 700), (ECC, 2400)], step=2.6, highlight=HL_RU_US, cities=tens(a, RED, False, 7),
     labels=[fl(ECC, 0.0, 0.28, 2200, "NOT A FORECAST", W("p25", "forecast"), YELLOW, 4), fl(ECC, -0.2, 0.2, 2200, "NO REASON GIVEN", W("p25", "reason"), WHITE, 4)], **FIX("SIM", "AIM POINTS WE PICKED"))

# ---- chapter 04 [SIMULATION]: the arrivals
a = chapter("c4-card", S("p26"), 3.7, "CHAPTER 04", "Twenty-seven minutes", "SIMULATION")
rseg("c4-run", a, W("p26", "boston"), [(ECC, 2500), (P["boston"], 1000)], step=2.4, maxlen=9, highlight=HL_RU_US, **FIX("T+27:00", "SINCE LAUNCH"),
     cities=[mk(P["boston"], "BOSTON", None, RED, "target", 9)], labels=[fl(P["boston"], -0.2, 0.2, 1500, "FIRST ARRIVAL: 27.4 MIN", W("p26", "twenty-seven"), YELLOW, 4)])
FLASH("c4-boston", W("p26", "boston"), W("p27", "detroit"), "boston", 900, 420)
FLASH("c4-detroit", W("p27", "detroit"), W("p27", "new"), "detroit", 900, 450, [])
FLASH("c4-nyc", W("p27", "new"), W("p27", "arrive"), "newyork", 1200, 500, [])
FLASH("c4-cle", W("p27", "arrive"), W("p28", "pittsburgh"), "cleveland", 1000, 500, [L(offp(P["cleveland"], 0, 70), "28.0 MIN: BOTH AT ONCE", W("p27", "arrive"), YELLOW, 4)])
FLASH("c4-pit", W("p28", "pittsburgh"), W("p28", "philadelphia"), "pittsburgh", 900, 450)
FLASH("c4-phl", W("p28", "philadelphia"), W("p28", "washington"), "philadelphia", 900, 450)
FLASH("c4-was", W("p28", "washington"), S("p29"), "washington", 900, 450)
a, b = S("p29"), S("p30")
rseg("c4-sep", a, b, [(ECC, 2300), (ECC, 1900)], step=2.4, maxlen=9, highlight=HL_RU_US, cities=[mk(P[k], NAME[k], None, RED, "target", 7) for k in ORDER[:7]] + [mk(P[k], None, None, RED, "dot", 7) for k in ORDER[7:]],
     labels=[fl(ECC, 0.3, -0.3, 2000, "TEN SEPARATE EMERGENCIES", W("p29", "emergency"), YELLOW, 4)], **FIX("T+28:36", "SINCE LAUNCH"))
a, b = S("p30"), W("p30", "inside")
rseg("c4-ten", a, b, [(ECC, 2000), (ECC, 2500)], step=2.4, highlight=HL_RU_US, cities=[mk(P[k], None, None, RED, "target", 7) for k in ORDER],
     labels=[fl(ECC, -0.28, 0.3, 2200, "TEN WARHEADS", W("p30", "warheads"), WHITE, 3), fl(ECC, -0.28, 0.22, 2200, "TEN TARGETS", W("p30", "targets"), WHITE, 3)], **FIX("T+30:18", "ALL TEN HIT"))
a, b = b, b + 4.4
add(id="c4-window", type="timeline", start=round(a, 3), end=round(b, 3), tag="SIMULATION", title="ARRIVAL WINDOW", sub="minutes after launch", total=31, unit="min",
    segments=[{"from": 0, "to": 27.4, "label": "FLIGHT, ABOUT 27 MIN", "color": MUTED}, {"from": 27.4, "to": 30.3, "label": "2.9 MIN: ALL TEN", "color": RED}],
    highlight={"from": 27.4, "to": 30.3, "label": "LESS THAN 3 MIN"}, cursorTo=30.3)
a, b = b, S("p31")
rseg("c4-assume", a, b, [(P["newyork"], 1500), (ECC, 2200)], step=2.6, highlight=HL_RU_US, cities=[mk(P[k], None, None, RED, "target", 7) for k in ORDER],
     labels=[fl(ECC, -0.28, 0.3, 2000, "EVERY ONE AN AIRBURST", W("p30", "airburst"), RED, 5), fl(ECC, -0.28, 0.22, 2000, "300 KT: OUR ASSUMPTION", W("p30", "assumption"), YELLOW, 5)], **FIX("T+30:18", "ALL TEN HIT"))
a, b = S("p31"), W("p31", "atlanta")
rseg("c4-learn", a, b, [(lerp_pt(P["boston"], P["detroit"], 0.5), 2200), (lerp_pt(P["boston"], P["detroit"], 0.5), 1800)], step=2.4, highlight=HL_RU_US,
     cities=[mk(P["boston"], "BOSTON", None, RED, "target", 8), mk(P["detroit"], "DETROIT", None, RED, "target", 8)],
     lines=[ln(P["boston"], P["detroit"], W("p31", "detroit"), W("p31", "detroit") + 1.2, YELLOW, "UNDER 30 SECONDS", True, 3)], labels=[fl(P["boston"], 0.25, 0.2, 1200, "EACH CITY LEARNS AT THE FLASH", a + 0.3, WHITE, 5)], **FIX("T+27:24", "BOSTON"))
a, b = b, W("p32", "norfolk")
rseg("c4-learn2", a, b, [(ECC, 2800), (ECC, 2300)], step=2.4, highlight=HL_RU_US,
     cities=[mk(P["boston"], "BOSTON", None, RED, "target", 8), mk(P["atlanta"], "ATLANTA", None, RED, "target", 8)],
     lines=[ln(P["boston"], P["atlanta"], a + 0.3, a + 2.0, YELLOW, "UNDER 3 MIN", True, 3)], **FIX("T+27:24", "BOSTON"))
FLASH("c4-nor", W("p32", "norfolk"), W("p32", "charlotte"), "norfolk", 1000, 500, hit=ORDER[:7])
FLASH("c4-cha", W("p32", "charlotte"), W("p32", "atlanta"), "charlotte", 1000, 500, hit=ORDER[:8])
FLASH("c4-atl", W("p32", "atlanta"), S("p33"), "atlanta", 1000, 500, hit=ORDER[:9])
a, b = S("p33"), W("p33", "any")
rseg("c4-span", a, b, [(ECC, 2300), (ECC, 1900)], step=2.4, highlight=HL_RU_US, cities=[mk(P[k], None, None, RED, "target", 7) for k in ORDER],
     lines=[ln(P["boston"], P["atlanta"], a + 0.4, a + 2.4, YELLOW, "FIRST TO LAST: 2.9 MIN", True, 3)], **FIX("T+30:18", "ALL TEN HIT"))
a, b = b, S("p34")
rseg("c4-warn", a, b, [(ECC, 1900), (ECC, 2500)], step=2.6, highlight=HL_RU_US, cities=[mk(P[k], None, None, RED, "target", 7) for k in ORDER],
     labels=[fl(ECC, -0.28, 0.3, 2200, "WARNING FOR ATLANTA: UNDER 3 MIN", W("p33", "under"), YELLOW, 6), fl(ECC, 0.2, -0.3, 2200, "ALREADY FALLING TOWARD EVERY TARGET", W("p33", "already"), RED, 5)], **FIX("T+30:18", "ALL TEN HIT"))
a, b = S("p34"), W("p34", "forty")
rseg("c4-shield", a, b, [([-120.0, 52.0], 7000), ([-125.0, 52.0], 6000)], step=3.0, highlight=[hlc("840", BLUE, 0.1)], countryLabels=[cl("840", "UNITED STATES", BLUE)],
     labels=[fl([-120.0, 52.0], 0.2, -0.3, 6000, "THE SHIELD", W("p34", "shield"), BLUE, 4)], **FIX("2026", "REAL DATA"), tag="SIMULATION")
a, b = b, W("p34", "the", 3)
rseg("c4-gbi", a, b, [([-133.0, 49.5], 9000), ([-133.0, 49.5], 8300)], step=2.6, highlight=[hlc("840", BLUE, 0.1)], countryLabels=[cl("840", "UNITED STATES", BLUE)],
     cities=[mk(GREELY, "40: FORT GREELY, ALASKA", None, BLUE, "base", 8), mk(VAND, "4: VANDENBERG, CALIFORNIA", None, BLUE, "base", 8)],
     labels=[fl([-132.0, 50.0], 0.0, 0.0, 4200, "44 GROUND-BASED INTERCEPTORS", W("p34", "forty-four"), WHITE, 5)], **FIX("2026", "REAL DATA"), tag="SIMULATION")
a, b = b, S("p35")
rseg("c4-aca", a, b, [(ECC, 4600), (ECC, 3600)], step=2.6, highlight=HL_RU_US, cities=[mk(P[k], None, None, RED, "target", 6) for k in ORDER],
     labels=[fl(ECC, -0.2, 0.3, 4000, "ARMS CONTROL ASSOCIATION:", W("p34", "arms"), WHITE, 5), fl(ECC, -0.2, 0.22, 4000, "\"NEITHER INTENDED NOR CAPABLE\"", W("p34", "neither"), YELLOW, 6)], **FIX("2026", "REAL DATA"), tag="SIMULATION")
a, b = S("p35"), S("p35") + 3.8
num("c4-half", a, b, "ABOUT HALF", "OF INTERCEPTOR TESTS SUCCEEDED", "published record", WHITE, "SIMULATION")
a, b = b, W("p35", "ten", 2)
rseg("c4-multi", a, b, [([-100.0, 44.0], 4500), (ECC, 3000)], step=2.6, highlight=HL_RU_US, cities=[mk(P[k], None, None, RED, "target", 6) for k in ORDER[:3]],
     labels=[fl(ECC, -0.3, 0.3, 3500, "MULTIPLE INTERCEPTORS PER TARGET", W("p35", "multiple"), BLUE, 6)], **FIX("2026", "REAL DATA"))
a, b = b, S("p36")
rseg("c4-count", a, b, [(ECC, 2800), (ECC, 2000)], step=2.6, highlight=HL_RU_US, cities=[mk(P[k], None, a + 0.2 * i, RED, "target", 7) for i, k in enumerate(ORDER)],
     labels=[fl(ECC, -0.3, 0.3, 2400, "TEN TARGETS TO COUNT", W("p35", "targets"), YELLOW, 5), fl(ECC, 0.2, -0.3, 2400, "NO INTERCEPTOR ENGAGES (OUR CHOICE)", W("p35", "engages"), RED, 5)], **FIX("SIM", "NO RATIO STATED"))
a, b = S("p36"), S("p36") + 3.8
stamp("c4-arg", a, b, "A SHIELD COUNTS WARHEADS", "not missiles", YELLOW, "SIMULATION")
a, b = b, S("p37")
rseg("c4-arg-map", a, b, [(ECC, 2200), (ECC, 2800)], step=2.4, highlight=HL_RU_US, cities=[mk(P[k], None, None, RED, "target", 7) for k in ORDER],
     labels=[fl(ECC, -0.25, 0.3, 2500, "ONE MISSILE CAN CARRY TEN", W("p36", "ten"), RED, 4)], **FIX("SIM", "THE WHOLE ARGUMENT"))

# ---- chapter 05 [SIMULATION]: one warhead, ring by ring (New York)
a = chapter("c5-card", S("p37"), 3.7, "CHAPTER 05", "One warhead, ring by ring", "SIMULATION")
b = S("p38")
CT("c5-nyc", a, b, "new-york", NYC, [(NYC, 110), (NYC, 45)], flash=a + 0.3, step=2.4, clock=FIX("WARHEAD 2 OF 10", "NEW YORK CITY"),
   labels=[L(offp(NYC, -9, 8), "NEW YORK CITY", a, WHITE, 6), L(offp(NYC, 8, -7), "300 KT AIRBURST (ASSUMED)", a + 1.5, RED, 6)])
a, b = S("p38"), W("p38", "within")
CT("c5-fire", a, b, "new-york", NYC, [(NYC, 45), (NYC, 14)], step=2.6, clock=FIX("WARHEAD 2 OF 10", "NEW YORK CITY"), rings=[rk("fire", W("p38", "fireball"))],
   labels=[L(offp(NYC, -2, 2.4), "FIREBALL 0.6 KM", W("p38", "reaches"), WHITE, 5)])
a, b = b, S("p39")
CT("c5-p20", a, b, "new-york", NYC, [(NYC, 14), (NYC, 8)], step=2.6, clock=FIX("WARHEAD 2 OF 10", "NEW YORK CITY"), rings=[rk("fire", a - 1), rk("p20", W("p38", "twenty"))],
   labels=[L(offp(NYC, 1.6, 1.6), "20 PSI: 0.9 KM", W("p38", "twenty"), ORANGE, 4)])
a, b = S("p39"), W("p39", "that")
CT("c5-p5", a, b, "new-york", NYC, [(NYC, 12), (NYC, 22)], step=2.6, clock=FIX("WARHEAD 2 OF 10", "NEW YORK CITY"), rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", W("p39", "five"))],
   labels=[L(offp(NYC, 3.2, 3.2), "5 PSI: 4.5 KM", W("p39", "five"), RED, 4), L(offp(NYC, -5.5, -3), "WRECKS MOST BUILDINGS", W("p39", "wreck"), WHITE, 4)])
a, b = b, S("p40")
CT("c5-area", a, b, "new-york", NYC, [(NYC, 22), (NYC, 28)], step=2.6, clock=FIX("WARHEAD 2 OF 10", "NEW YORK CITY"), rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1)],
   labels=[L(offp(NYC, 4.5, -6), "ABOUT 65 SQ KM", a + 0.3, RED, 5)])
a, b = S("p40"), W("p40", "windows")
CT("c5-burn", a, b, "new-york", NYC, [(NYC, 28), (NYC, 40)], step=2.6, clock=FIX("WARHEAD 2 OF 10", "NEW YORK CITY"), rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", W("p40", "burns"))],
   labels=[L(offp(NYC, 6.5, 6.5), "THIRD-DEGREE BURNS: 6.5 KM", W("p40", "burns"), AMBER, 5)])
a, b = b, S("p41")
CT("c5-win", a, b, "new-york", NYC, [(NYC, 40), (NYC, 58)], step=2.2, clock=FIX("WARHEAD 2 OF 10", "NEW YORK CITY"), rings=[rk("fire", a - 1), rk("p20", a - 1), rk("p5", a - 1), rk("b", a - 1), rk("p1", W("p40", "break"))],
   labels=[L(offp(NYC, -10, 9), "WINDOWS BREAK: 12.3 KM", W("p40", "break"), TEAL, 5)])
a, b = S("p41"), S("p42")
CT("c5-fall", a, b, "new-york", NYC, [(NYC, 58), (NYC, 80)], step=2.4, clock=FIX("WARHEAD 2 OF 10", "AIRBURST"), rings=[rk(k, a - 1) for k in ("fire", "p20", "p5", "b", "p1")],
   labels=[L(offp(NYC, -14, 12), "LITTLE LOCAL FALLOUT", W("p41", "little"), WHITE, 4), L(offp(NYC, 14, -12), "BURST HEIGHT: OUR CHOICE", W("p41", "choice"), YELLOW, 4)])
a, b = S("p42"), S("p42") + 4.2
add(id="c5-split", type="split", start=round(a, 3), end=round(b, 3), tag="SIMULATION",
    left={"title": "AIRBURST", "sub": "chosen for all ten: little local fallout", "color": RED, "kind": "airburst"},
    right={"title": "GROUND BURST", "sub": "far more fallout: not used", "color": MUTED, "kind": "groundburst"})
a, b = b, S("p43")
rseg("c5-day", a, b, [(P["newyork"], 600), (ECC, 2300)], step=2.4, highlight=HL_RU_US, cities=[mk(P[k], None, None, RED, "target", 7) for k in ORDER],
     labels=[fl(ECC, -0.28, 0.3, 2000, "THAT CHOICE SHAPES THE DAY AFTER", W("p42", "shapes"), YELLOW, 5)], **FIX("SIM", "ALL TEN AIRBURSTS"))
a, b = S("p43"), W("p43", "inside")
rseg("c5-repeat", a, b, [(lerp_pt(P["newyork"], P["boston"], 0.4), 900), (lerp_pt(P["newyork"], P["boston"], 0.5), 1300)], step=2.4, highlight=HL_RU_US, rings=[rg(P["newyork"], FX["psi5_km"], a + 0.1, RED, "5 PSI", False), rg(P["boston"], FX["psi5_km"], W("p43", "boston"), RED, None, False)],
     cities=[mk(P["newyork"], "NEW YORK", None, RED, "target", 8), mk(P["boston"], "BOSTON", W("p43", "boston"), RED, "target", 8)], **FIX("T+28:00", "REPEAT IT TEN TIMES"))
a, b = b, S("p44")
rseg("c5-ten-rings", a, b, [(P["boston"], 700), (ECC, 2300)], step=2.4, highlight=HL_RU_US, cities=[mk(P[k], None, None, RED, "target", 7) for k in ORDER],
     rings=[rg(P[k], FX["psi5_km"], a + 0.15 * i, RED, None, False) for i, k in enumerate(ORDER)], labels=[fl(ECC, 0.25, -0.3, 2000, "INSIDE THREE MINUTES", W("p43", "three"), YELLOW, 4)], **FIX("T+30:18", "ALL TEN HIT"))
a, b = S("p44"), W("p44", "twenty-pound")
rseg("c5-t-fire", a, b, [(ECC, 2300), (ECC, 1800)], step=2.4, highlight=HL_RU_US, cities=[mk(P[k], None, None, RED, "target", 7) for k in ORDER], rings=rings_all(a + 0.2, FX["fireball_km"], WHITE),
     labels=[fl(ECC, -0.28, 0.3, 2000, "TEN FIREBALLS OF 0.6 KM", W("p44", "fireballs"), WHITE, 4)], **FIX("T+30:18", "ALL TEN HIT"))
a, b = b, W("p44", "ten", 4)
rseg("c5-t-20", a, b, [(ECC, 1800), (ECC, 1700)], step=2.4, highlight=HL_RU_US, cities=[mk(P[k], None, None, RED, "target", 7) for k in ORDER], rings=rings_all(a - 1, FX["fireball_km"], WHITE) + rings_all(a + 0.2, FX["psi20_km"], ORANGE),
     labels=[fl(ECC, -0.28, 0.3, 1800, "TEN 20 PSI ZONES", W("p44", "twenty-pound"), ORANGE, 4)], **FIX("T+30:18", "ALL TEN HIT"))
a, b = b, W("p44", "all")
rseg("c5-t-5", a, b, [(ECC, 1700), (P["washington"], 1100)], step=2.4, highlight=HL_RU_US, cities=[mk(P[k], None, None, RED, "target", 7) for k in ORDER], rings=rings_all(a + 0.2, FX["psi5_km"], RED) + rings_all(a + 2.0, FX["thermal3_km"], AMBER),
     labels=[fl(ECC, -0.28, 0.3, 1800, "TEN 5 PSI RINGS", W("p44", "five-pound"), RED, 3), fl(ECC, 0.2, -0.3, 1800, "TEN BURN RINGS: 6.5 KM", W("p44", "burn"), AMBER, 4)], **FIX("T+30:18", "ALL TEN HIT"))
a, b = b, S("p45")
rseg("c5-corridor", a, b, [(P["washington"], 1100), (ECC, 2400)], step=2.4, highlight=HL_RU_US, cities=[mk(P[k], None, None, RED, "target", 7) for k in ORDER], rings=rings_all(a - 1, FX["psi5_km"], RED),
     lines=[ln(P["boston"], P["atlanta"], a + 0.2, a + 2.0, YELLOW, "CORRIDOR OF ABOUT 1,500 KM", True, 3)], **FIX("T+30:18", "ALL TEN HIT"))
a, b = S("p45"), W("p45", "outside")
CT("c5-dc", a, b, "washington", P["washington"], [(P["washington"], 36), (P["washington"], 24)], step=2.4, clock=FIX("WARHEAD 1 OF 10", "WASHINGTON"),
   rings=[dict(rk(k, a - 1)) for k in ("fire", "p20", "p5")],
   labels=[L(offp(P["washington"], 3, 3), "5 PSI: ABOUT 65 SQ KM", W("p45", "sixty-five"), RED, 4), L(offp(P["washington"], -4, -4), "MOST BUILDINGS WRECKED", W("p45", "wrecked"), WHITE, 4)])
a, b = b, S("p46")
CT("c5-dc2", a, b, "washington", P["washington"], [(P["washington"], 24), (P["washington"], 44)], step=2.4, clock=FIX("WARHEAD 1 OF 10", "WASHINGTON"),
   rings=[dict(rk(k, a - 1)) for k in ("fire", "p20", "p5")] + [rk("b", W("p45", "burn")), rk("p1", W("p45", "window"))],
   labels=[L(offp(P["washington"], 6, 5), "BURNS AND WINDOWS REACH THE SUBURBS", W("p45", "suburbs"), YELLOW, 4)])

# ---- chapter 06 [SIMULATION]: the day after
a = chapter("c6-card", S("p46"), 3.7, "CHAPTER 06", "The day after", "SIMULATION")
b = W("p46", "in")
rseg("c6-q", a, b, [(ECC, 2400), (ECC, 2000)], step=2.4, highlight=HL_RU_US, cities=tens(a, RED, False, 7),
     labels=[fl(ECC, -0.28, 0.3, 2200, "ONE DOT, TEN CITIES", W("p46", "dot"), YELLOW, 4)], **FIX("DAY AFTER", "SIMULATION"))
a, b = b, W("p46", "three")
rseg("c6-rings", a, b, [(ECC, 2000), (ECC, 1800)], step=2.4, highlight=HL_RU_US, cities=[mk(P[k], None, None, RED, "dot", 5) for k in ORDER], zones=zones_all(a + 0.3),
     labels=[fl(ECC, -0.28, 0.3, 2000, "TEN 5 PSI RINGS, ONE CORRIDOR", W("p46", "rings"), RED, 5)], **FIX("DAY AFTER", "SIMULATION"))
a, b = b, S("p47")
rseg("c6-mt", a, b, [(ECC, 1800), (ECC, 2300)], step=2.4, highlight=HL_RU_US, cities=[mk(P[k], None, None, RED, "dot", 5) for k in ORDER], zones=zones_all(a - 1),
     labels=[fl(ECC, 0.25, -0.3, 2000, "3 MEGATONS IN ALL", a + 0.2, RED, 4)], **FIX("DAY AFTER", "SIMULATION"))
a, b = S("p47"), W("p47", "between")
rseg("c6-notouch", a, b, [(P["newyork"], 600), (P["philadelphia"], 450)], step=2.4, highlight=HL_RU_US, cities=[mk(P["newyork"], "NEW YORK", None, RED, "dot", 6), mk(P["philadelphia"], "PHILADELPHIA", None, RED, "dot", 6)],
     zones=[zn(circ(P["newyork"], FX["psi5_km"]), a - 1), zn(circ(P["philadelphia"], FX["psi5_km"]), a - 1)], labels=[fl(P["newyork"], 0.25, 0.3, 600, "THE RINGS DO NOT TOUCH", W("p47", "touch"), YELLOW, 4)], **FIX("DAY AFTER", "SIMULATION"))
a, b = b, W("p47", "roads")
rseg("c6-between", a, b, [(P["philadelphia"], 450), (lerp_pt(P["philadelphia"], P["washington"], 0.5), 600)], step=2.4, highlight=HL_RU_US,
     zones=[zn(circ(P["philadelphia"], FX["psi5_km"]), a - 1), zn(circ(P["washington"], FX["psi5_km"]), a - 1)],
     cities=[mk(P["philadelphia"], "PHILADELPHIA", None, RED, "dot", 6), mk(P["washington"], "WASHINGTON", None, RED, "dot", 6)], labels=[fl(P["philadelphia"], 0.3, -0.3, 500, "THE CORRIDOR IS STILL THERE", W("p47", "corridor"), WHITE, 4)], **FIX("DAY AFTER", "SIMULATION"))
a, b = b, S("p48")
rseg("c6-roads", a, b, [(ECC, 1600), (ECC, 2500)], step=2.4, highlight=HL_RU_US, cities=[mk(P[k], None, None, RED, "dot", 5) for k in ORDER], zones=zones_all(a - 1),
     labels=[fl(ECC, 0.28, -0.3, 2000, "ROADS AND RAIL RUN THROUGH TEN ZONES", W("p47", "rail"), YELLOW, 6)], **FIX("DAY AFTER", "SIMULATION"))
a, b = S("p48"), W("p48", "nearest")
ROUTE = ["boston", "newyork", "philadelphia", "washington", "norfolk", "charlotte", "atlanta"]
rseg("c6-route", a, b, [(P["boston"], 900), (ECC, 2300)], step=2.4, highlight=HL_RU_US, cities=[mk(P[k], None, None, RED, "dot", 5) for k in ORDER], zones=zones_all(a - 1),
     lines=[ln(P[ROUTE[i]], P[ROUTE[i + 1]], a + 0.3 + 0.7 * i, a + 0.9 + 0.7 * i, WHITE, None, True, 3) for i in range(6)],
     labels=[fl(ECC, 0.28, -0.3, 2000, "BOSTON TO ATLANTA: AROUND TEN ZONES", W("p48", "ten"), WHITE, 5)], **FIX("DAY AFTER", "SIMULATION"))
a, b = b, S("p49")
rseg("c6-pair", a, b, [(lerp_pt(P["newyork"], P["philadelphia"], 0.5), 500), (lerp_pt(P["newyork"], P["philadelphia"], 0.5), 300)], step=2.4, highlight=HL_RU_US,
     zones=[zn(circ(P["newyork"], FX["psi5_km"]), a - 1), zn(circ(P["philadelphia"], FX["psi5_km"]), a - 1)],
     cities=[mk(P["newyork"], "NEW YORK", None, RED, "dot", 6), mk(P["philadelphia"], "PHILADELPHIA", None, RED, "dot", 6)], labels=[fl(lerp_pt(P["newyork"], P["philadelphia"], 0.5), 0.0, 0.28, 400, "NEAREST PAIR, SIDE BY SIDE", W("p48", "nearest"), YELLOW, 5)], **FIX("DAY AFTER", "SIMULATION"))
a, b = S("p49"), W("p49", "the", 3)
rseg("c6-fall", a, b, [(ECC, 2300), (ECC, 1800)], step=2.4, highlight=HL_RU_US, cities=[mk(P[k], None, None, RED, "dot", 5) for k in ORDER], zones=zones_all(a - 1),
     labels=[fl(ECC, -0.28, 0.3, 2000, "LITTLE LOCAL FALLOUT", W("p49", "little"), WHITE, 4)], **FIX("DAY AFTER", "SIMULATION"))
a, b = b, S("p50")
rseg("c6-fall2", a, b, [(ECC, 1800), (ECC, 2400)], step=2.4, highlight=HL_RU_US, cities=[mk(P[k], None, None, RED, "dot", 5) for k in ORDER], zones=zones_all(a - 1),
     labels=[fl(ECC, 0.28, -0.3, 2000, "BLAST AND FIRE RINGS MATTER", W("p49", "blast"), RED, 4), fl(ECC, -0.28, 0.3, 2000, "NO CLOUD DRIFTING DOWNWIND", W("p49", "cloud"), YELLOW, 4)], **FIX("DAY AFTER", "SIMULATION"))
a, b = S("p50"), W("p50", "not")
rseg("c6-time", a, b, [(ECC, 2700), (ECC, 1800)], step=2.4, highlight=HL_RU_US, cities=[mk(P[k], None, None, RED, "dot", 5) for k in ORDER], zones=zones_all(a - 1),
     labels=[fl(ECC, -0.28, 0.3, 2000, "THE SECOND THING THE MAP SHOWS", W("p50", "second"), YELLOW, 4)], **FIX("DAY AFTER", "SIMULATION"))
a, b = b, S("p51")
rseg("c6-time2", a, b, [(ECC, 1900), (ECC, 2500)], step=2.4, highlight=HL_RU_US, cities=[mk(P[k], None, None, RED, "dot", 5) for k in ORDER], zones=zones_all(a - 1),
     labels=[fl(ECC, 0.28, -0.3, 2000, "HARM IN TEN RINGS AND IN THE TIME IT TOOK", W("p50", "concentrated"), RED, 5)], **FIX("DAY AFTER", "SIMULATION"))

# ---- chapter 07 [REAL DATA]: the shield and the treaties, on paper
a = chapter("c7-card", S("p51"), 3.7, "CHAPTER 07", "The shield and the treaties, on paper", "REAL DATA")
b = a + 3.8
num("c7-cost", a, b, "$1.2 TRILLION", "ONE ESTIMATE: A NOTIONAL GOLDEN DOME", "over twenty years", BLUE, "REAL DATA")
a, b = b, S("p52")
rseg("c7-plan", a, b, [([-100.0, 45.0], 4000), ([-100.0, 45.0], 5600)], tag="REAL DATA", step=2.8, highlight=[hlc("840", BLUE, 0.1)], countryLabels=[cl("840", "UNITED STATES", BLUE)],
     labels=[fl([-100.0, 45.0], -0.2, 0.25, 4800, "A PLAN, NOT A WORKING SHIELD", W("p51", "plan"), YELLOW, 5), fl([-100.0, 45.0], 0.2, -0.25, 4800, "DID NOT EXIST FOR THESE 30 MINUTES", W("p51", "exist"), WHITE, 5)], **FIX("2026", "REAL DATA"))
a, b = S("p52"), S("p52") + 3.8
stamp("c7-start", a, b, "5 FEB 2026", "NEW START EXPIRED", WHITE, "REAL DATA")
a, b = b, S("p53")
b = W("p52", "expired")
gseg("c7-1550", a, b, [(a, 52, 30, 500), (b, 52, 10, 640)], tag="REAL DATA", highlight=[{"iso": "643", "color": AMBER}, {"iso": "840", "color": BLUE}],
     markers=[mk(MOSCOW, "RUSSIA", a + 0.2, AMBER, "dot", 8), mk(WASH, "UNITED STATES", a + 0.8, BLUE, "dot", 8), mk([-30.0, 52.0], "1,550 DEPLOYED WARHEADS EACH", a + 1.6, YELLOW, "dot", 6)], **FIX("2010 TO 2026", "NEW START LIMIT"))
a, b = b, S("p53")
gseg("c7-1550b", a, b, [(a, 52, 10, 640), (a + 4.0, 50, -5, 700), (b, 48, -30, 800)], tag="REAL DATA", highlight=[{"iso": "643", "color": AMBER}, {"iso": "840", "color": BLUE}],
     markers=[mk(MOSCOW, "RUSSIA", None, AMBER, "dot", 8), mk(WASH, "UNITED STATES", None, BLUE, "dot", 8), mk([-20.0, 52.0], "NO TREATY LIMITS WHAT COMES NEXT", a + 0.6, RED, "dot", 6)], **FIX("2026", "NO TREATY LIMITS"))
a, b = S("p53"), W("p53", "dialogue")
gseg("c7-nov", a, b, [(a, 50, 70, 520), (b, 48, 30, 640)], tag="REAL DATA", highlight=[{"iso": "156", "color": RED}, {"iso": "643", "color": AMBER}, {"iso": "840", "color": BLUE}],
     markers=[mk([116.4, 39.9], "CHINA", a + 0.2, RED, "dot", 8), mk(MOSCOW, "RUSSIA", a + 0.8, AMBER, "dot", 8), mk(WASH, "UNITED STATES", a + 1.4, BLUE, "dot", 8)], **FIX("NOV 2026", "RISK-REDUCTION DIALOGUE"))
a, b = b, S("p54")
gseg("c7-nolimits", a, b, [(a, 48, 30, 640), (a + 4.5, 44, 10, 580), (b, 40, -20, 520)], tag="REAL DATA", highlight=[{"iso": "643", "color": AMBER}, {"iso": "840", "color": BLUE}],
     markers=[mk(MOSCOW, "A WAR CANNOT BE WON", a + 0.3, WHITE, "dot", 8), mk(WASH, "IT SET NO LIMITS", a + 2.2, YELLOW, "dot", 8)], **FIX("NOV 2026", "RISK-REDUCTION DIALOGUE"))

# ---- the day after, continued [SIMULATION]
a, b = S("p54"), W("p54", "spent")
rseg("c8-silos", a, b, [([-133.0, 49.5], 8800), ([-133.0, 49.5], 8200)], step=2.8, highlight=[hlc("840", BLUE, 0.1)], countryLabels=[cl("840", "UNITED STATES", BLUE)],
     cities=[mk(GREELY, "ALASKA: 40", None, BLUE, "base", 8), mk(VAND, "CALIFORNIA: 4", None, BLUE, "base", 8)],
     labels=[fl([-132.0, 50.0], 0.0, 0.0, 4400, "44 INTERCEPTORS STILL IN THEIR SILOS", W("p54", "silos"), WHITE, 5)], **FIX("DAY AFTER", "SIMULATION"))
a, b = b, S("p55")
rseg("c8-spent", a, b, [([-133.0, 49.5], 8200), (ECC, 4500)], step=2.8, highlight=[hlc("840", BLUE, 0.1)], zones=zones_all(a - 1),
     cities=[mk(GREELY, "ALASKA: 40", None, BLUE, "base", 8), mk(VAND, "CALIFORNIA: 4", None, BLUE, "base", 8)],
     labels=[fl(ECC, -0.2, 0.3, 4400, "BUILT FOR A LIMITED ATTACK", W("p54", "limited"), YELLOW, 5)], **FIX("DAY AFTER", "SIMULATION"))
a, b = S("p55"), W("p55", "because")
rseg("c8-nocas", a, b, [(ECC, 2400), (ECC, 1900)], step=2.4, highlight=HL_RU_US, cities=[mk(P[k], None, None, RED, "dot", 5) for k in ORDER], zones=zones_all(a - 1),
     labels=[fl(ECC, -0.28, 0.3, 2000, "NO CASUALTY FIGURE DRAWN", W("p55", "casualty"), YELLOW, 6)], **FIX("DAY AFTER", "SIMULATION"))
a, b = b, S("p56")
rseg("c8-nostudy", a, b, [(ECC, 1900), (ECC, 2500)], step=2.4, highlight=HL_RU_US, cities=[mk(P[k], None, None, RED, "dot", 5) for k in ORDER], zones=zones_all(a - 1),
     labels=[fl(ECC, 0.28, -0.3, 2000, "NO PUBLISHED STUDY COVERS THIS", W("p55", "study"), WHITE, 4), fl(ECC, -0.28, 0.3, 2000, "ONLY WHERE THE RINGS FALL", W("p55", "only"), RED, 4)], **FIX("DAY AFTER", "SIMULATION"))
a, b = S("p56"), W("p56", "and")
rseg("c8-end-a", a, b, [(ECC, 2500), (ECC, 2000)], step=2.4, highlight=HL_RU_US, cities=[mk(P[k], None, None, RED, "dot", 5) for k in ORDER], zones=zones_all(a - 1),
     labels=[fl(ECC, -0.28, 0.3, 2000, "ONE MISSILE, TEN WARHEADS", a + 0.2, WHITE, 4), fl(ECC, 0.25, -0.3, 2000, "TEN CITIES", W("p56", "ten", 2), RED, 4)], **FIX("T+30:18", "SIMULATION ENDS"))
a, b = b, S("p57")
rseg("c8-end-b", a, b, [(ECC, 2000), (ECC, 2700)], step=2.2, maxlen=9, highlight=HL_RU_US, cities=[mk(P[k], None, None, RED, "dot", 5) for k in ORDER], zones=zones_all(a - 1),
     labels=[fl(ECC, 0.0, 0.3, 2500, "THIRTY MINUTES NOBODY CAN TAKE BACK", W("p56", "thirty"), YELLOW, 5)], **FIX("T+30:18", "SIMULATION ENDS"))

# ---- end slate
add(id="end", type="endslate", start=round(S("p57"), 3), end=END, tag="", title="Next scenario", line="Taiwan's chip fabs: the day after.")

# ------------------------------------------------------------------ post-processing
for s in shots:
    for key in ("markers", "cities", "ships"):
        for m in s.get(key, []):
            if m.get("label") in (None, ""):
                m.pop("label", None)
    if "_burst" in s:
        bd = s.pop("_burst")
        bd["t"] = 0.1
        s["burst"] = bd
    s.pop("burst", None) if s.get("burst") is None else None


def clamp_labels(lim=0.78):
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


def drop_offframe(lim=0.72, cap=1.7):
    for sh in shots:
        if sh["type"] != "region":
            continue
        keys = sh["camera"]

        def need(p, k):
            x, y = kmxy(k["center"], p)
            w = k["widthKm"]
            return max(abs(x) / (lim * w / 2), abs(y) / (lim * 0.5625 * w / 2))
        fix = [c["at"] for c in sh.get("cities", []) if c.get("label") and any(need(c["at"], k) > 1 for k in keys) and max(need(c["at"], k) for k in keys) <= cap]
        for k in keys:
            f = max([1.0] + [need(p, k) for p in fix])
            k["widthKm"] = round(k["widthKm"] * f * 1.03, 1)
        sh["view"]["widthKm"] = keys[0]["widthKm"]
        keep = []
        for c in sh.get("cities", []):
            if c.get("label") and any(need(c["at"], k) > 1 for k in keys):
                DROPPED.append((sh["id"], c["label"]))
                continue
            keep.append(c)
        sh["cities"] = keep


clamp_labels()
drop_offframe()
flash_ts = [s["start"] + s["flashT"] + 0.1 for s in shots if s.get("flashT") is not None] + [s["start"] + s["burst"]["t"] + 0.1 for s in shots if "burst" in s]
booms = sorted(round(t, 2) for t in flash_ts)
b0 = round(FLT, 2)
episode = {"slug": EP.name, "fps": 60, "width": 1920, "height": 1080, "durationSeconds": END,
           "banner": {"start": b0, "end": round(b0 + 3.5, 2)},
           "musicPlan": [
               {"src": "bed_tense.mp3", "from": 0, "to": S("p05") + 1, "loop": [3, 92], "gain_db": -14},
               {"src": "bed.mp3", "from": S("p05") - 1, "to": S("p20") + 1, "loop": [2, 174], "gain_db": -17},
               {"src": "bed_tense.mp3", "from": S("p20") - 1, "to": END, "loop": [3, 92], "gain_db": -14},
           ],
           "sfxPlan": [{"src": "impact.mp3", "t": s["start"] + 0.15, "gain_db": -9} for s in shots if s["type"] == "chapter"]
                    + [{"src": "whoosh.mp3", "t": max(0, s["start"] - 0.4), "gain_db": -14} for s in shots if s["type"] == "stamp"]
                    + [{"src": "boom.mp3", "t": t, "gain_db": -4} for t in booms],
           "attribution": "Maps: Natural Earth (public domain); OpenStreetMap contributors (ODbL) via OpenFreeMap and OpenMapTiles. Imagery: NASA Blue Marble and Black Marble. Narration: AI-generated.",
           "shots": sorted(shots, key=lambda s: s["start"])}
(EP / "episode.json").write_text(json.dumps(episode, indent=1, ensure_ascii=False), encoding="utf-8")
prev = 0
for s in episode["shots"]:
    flag = "" if abs(s["start"] - prev) < 0.01 else f"  <-- gap/overlap {s['start'] - prev:+.2f}"
    dur = s["end"] - s["start"]
    flag += "  <-- SHORT" if dur < 1.2 else ""
    flag += "  <-- LONG" if dur > 10.5 else ""
    print(f"{s['id']:16} {s['type']:9} {s['start']:7.1f} {s['end']:7.1f} {dur:5.1f}{flag}")
    prev = s["end"]
print(len(shots), "shots,", episode["durationSeconds"], "s")
print("dropped:", DROPPED)
