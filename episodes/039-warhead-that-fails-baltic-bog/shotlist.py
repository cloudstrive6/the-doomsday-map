"""Director pass for episode 039: one simulated Iskander at Lielvarde air base whose warhead does not work.
Cold open: the flash as designed (AS DESIGNED: DOES NOT HAPPEN) inside 8 s under the banner, then the dud, a hole in a bog.
Chapter 05 draws the rings with the same caption. No flash and no ring on anything that "happens" in the story.
Colours: Russia amber, Latvia, NATO and the US blue, red only for the nuclear comparison and SIMULATION,
white for the bog, yellow highlights, muted for reference places.
"""
import json
import math
from pathlib import Path

EP = Path(__file__).parent
timing = json.load(open(EP / "narration" / "timing.json", encoding="utf-8"))
sc = json.load(open(EP / "scenario.computed.json", encoding="utf-8"))
WORDS = json.load(open(EP / "narration" / "words.json", encoding="utf-8"))
U = {u["id"]: u for u in timing["units"]}
RED, TEAL, AMBER, ORANGE, WHITE, YELLOW, BLUE = "#FF3B3B", "#3ED6C8", "#F2B01E", "#FF7A1A", "#FFFFFF", "#FFD23F", "#6EA8FF"
MUTED = "#8FA0B5"
SUN = sc["sun"]
ST = next(s for s in sc["strikes"] if s["id"] == "designed-lielvarde")
BG = next(s for s in sc["strikes"] if s["id"] == "failed-bog")
FX = ST["effects"]


def S(pid):
    return U[pid]["start"]


def W(pid, word, nth=1):
    word = word.strip(".,;:?!\"").lower()
    hits = [w for w in WORDS if w["unit"] == pid and w["word"].strip(".,;:?!\"").lower() == word]
    if len(hits) >= nth:
        return round(hits[nth - 1]["start"] - 0.15, 3)
    raise SystemExit(f"W: no word {word!r} #{nth} in {pid}")


def offp(c, dx, dy):
    return [round(c[0] + dx / (111.32 * math.cos(math.radians(c[1]))), 5), round(c[1] + dy / 111.0, 5)]


def lerp_pt(p, q, f):
    return [round(p[0] + (q[0] - p[0]) * f, 5), round(p[1] + (q[1] - p[1]) * f, 5)]


# ------------------------------------------------------------------ places [lon, lat]
GZ = [ST["target_lon"], ST["target_lat"]]            # the runway (comparison strike, does not happen)
BOG = [BG["target_lon"], BG["target_lat"]]           # where the dud comes down
LAUNCH = [ST["launch_lon"], ST["launch_lat"]]        # Chernyakhovsk area (location simulated)
REMBATE = [24.78393, 56.75522]
LVTOWN = [24.79589, 56.72637]
OGRESGALS = [24.73377, 56.8066]
RIGA = [24.105, 56.946]
ADAZI = [24.32, 57.08]
KGRAD = [20.51, 54.71]
VILNIUS = [25.28, 54.69]
TALLINN = [24.75, 59.44]
WARSAW = [21.01, 52.23]
BRUSSELS = [4.35, 50.85]
WASH = [-77.04, 38.9]
LONDON = [-0.12, 51.5]
PARIS = [2.35, 48.85]
MOSCOW = [37.6, 55.75]
PUNGGYE = [129.08, 41.28]
GOLDSBORO = [-77.99, 35.38]
PALOMARES = [-1.8, 37.25]
SAT = [6.0, 59.0]                                    # drawing position only
LATVIA, LITHUANIA, ESTONIA, RUSSIA, POLAND, USA, CANADA, SPAIN, UK, FRANCE, NKOREA = "428", "440", "233", "643", "616", "840", "124", "724", "826", "250", "408"
# mapped bog outline (OpenStreetMap way 150718929, research C7) and the mapped runway
BOGPTS = [[24.79375,56.76333],[24.79437,56.7631],[24.79615,56.76343],[24.79942,56.76095],[24.79481,56.75903],[24.79435,56.75947],[24.79265,56.76203],[24.78919,56.76265],[24.78823,56.7634],[24.78737,56.76451],[24.78756,56.76514],[24.78914,56.76567],[24.79061,56.76603],[24.79288,56.76648],[24.79474,56.76567],[24.79481,56.76418],[24.79375,56.76333]]
RUNWAY = [[24.8567, 56.79154], [24.85105, 56.7666]]

shots = []
BOGVIEW = {}


def add(**k):
    shots.append(k)


# ------------------------------------------------------------------ items (absolute times; localised per shot)
def L(at, text, t=None, color=WHITE, until=None):
    d = {"at": at, "text": text, "color": color}
    if t is not None:
        d["t"] = t
    if until is not None:
        d["until"] = until
    return d


def mk(at, label=None, t=None, color=WHITE, kind="dot", size=8):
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


def arc(p0, p1, t0, t1, color, loft=0.2, width=3):
    return {"from": p0, "to": p1, "t0": t0, "t1": t1, "color": color, "width": width, "loft": loft}


def rg(at, km, t, color=WHITE, label=None, dashed=False):
    d = {"at": at, "km": km, "color": color, "t": t, "dashed": dashed}
    if label:
        d["label"] = label
    return d


def circ(c, km, n=48):
    return [offp(c, km * math.cos(2 * math.pi * i / n), km * math.sin(2 * math.pi * i / n)) for i in range(n)]


def zn(points, t, color=RED, label=None, fill=0.14, pulse=True):
    d = {"points": points, "color": color, "t": t, "fillOpacity": fill, "strokeWidth": 2.4, "solid": True, "pulse": pulse}
    if label:
        d["label"] = label
    return d


def ship(path, t0, t1, color=AMBER, label=None, size=15, t=None):
    d = {"path": path, "t0": t0, "t1": t1, "kind": "pla", "color": color, "size": size}
    if label:
        d["label"] = label
    if t is not None:
        d["t"] = t
    return d


def hl(iso, color, a=0.14):
    r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
    return {"iso": iso, "color": color, "fill": f"rgba({r},{g},{b},{a})"}


def cl(iso, text, color):
    return {"iso": iso, "text": text, "color": color}


HLPR = [hl(POLAND, BLUE, 0.14), hl(RUSSIA, AMBER, 0.16)]
LEG = [{"text": "RUSSIA", "color": AMBER}, {"text": "POLAND AND NATO", "color": BLUE}]


def localise(kw, a, b):
    def rel(t):
        return round(max(0.0, t - a), 2)

    out = {}
    for key, items in kw.items():
        if key in ("labels", "cities", "sites", "rings", "zones", "markers", "ships"):
            res = []
            for it in items:
                it = dict(it)
                if "t" in it:
                    if it["t"] > b - 2.0:  # never reveal in the last 2 s: pull it a little ahead of its word
                        if it["t"] > b - 1.0:
                            print(f"LATE {key} {it.get('text') or it.get('label')} {it['t']:.1f} in {a:.1f}-{b:.1f}")
                        it["t"] = max(a, b - 2.0)
                    it["t"] = rel(it["t"])
                    if it["t"] <= 0.02:
                        del it["t"]
                if "until" in it:
                    it["until"] = rel(it["until"])
                if key == "ships":
                    it["t0"], it["t1"] = rel(it["t0"]), round(max(0.2, it["t1"] - a), 2)
                res.append(it)
            out[key] = res
        elif key in ("lines", "arcs"):
            res = []
            for it in items:
                it = dict(it)
                if it["t0"] > b - 0.6:
                    print(f"LATE line {it['t0']:.1f} in {a:.1f}-{b:.1f}")
                    it["t0"] = b - 1.0
                if it["t1"] <= a:
                    it["t0"], it["t1"] = 0, 0.05
                else:
                    it["t0"] = rel(it["t0"])
                    it["t1"] = round(max(it["t0"] + 0.15, it["t1"] - a), 2)
                res.append(it)
            out[key] = res
        else:
            out[key] = items
    return out


def keys_for(a, b, cam):
    """cam: [(center, widthKm) or (abs time, center, widthKm)]; untimed views are spread evenly over the shot"""
    if len(cam[0]) == 3:
        return [{"t": round(t - a, 2), "center": c, "widthKm": w} for t, c, w in cam]
    n = len(cam) - 1
    return [{"t": round((b - a) * i / n, 2), "center": c, "widthKm": w} for i, (c, w) in enumerate(cam)]


# dim reference places so no map is a bare outline (skipped where the shot already names something close by)
BALT = [("RIGA", RIGA), ("DAUGAVPILS", [26.53, 55.87]), ("SIAULIAI", [23.31, 55.93]), ("LIEPAJA", [21.01, 56.51]), ("KAUNAS", [23.9, 54.9]),
        ("VILNIUS", VILNIUS), ("TALLINN", TALLINN), ("TARTU", [26.72, 58.38]), ("PSKOV", [28.33, 57.82]), ("KALININGRAD", KGRAD),
        ("VENTSPILS", [21.56, 57.39]), ("REZEKNE", [27.33, 56.51]), ("PANEVEZYS", [24.36, 55.73]), ("VALMIERA", [25.42, 57.54]), ("JELGAVA", [23.72, 56.65])]


def km_between(p, q):
    return math.hypot((p[0] - q[0]) * 111.2 * math.cos(math.radians(q[1])), (p[1] - q[1]) * 111.2)


def inside(at, ks):
    """at sits well inside the frame at every camera key"""
    return all(abs(at[0] - k["center"][0]) * 111.2 * math.cos(math.radians(k["center"][1])) < 0.4 * k["widthKm"]
               and abs(at[1] - k["center"][1]) * 111.2 < 0.19 * k["widthKm"] for k in ks)


def context(cam_keys, kw):
    w = min(k["widthKm"] for k in cam_keys)
    wmax = max(k["widthKm"] for k in cam_keys)
    lat, lon = cam_keys[0]["center"][1], cam_keys[0]["center"][0]
    if wmax > 2200 or w < 80 or not (53 < lat < 60 and 17 < lon < 30):
        return
    named = [i for key in ("cities", "labels") for i in kw.get(key, [])]
    extra = [mk(at, name, None, MUTED, size=4) for name, at in BALT
             if inside(at, cam_keys) and all(abs(at[0] - i["at"][0]) * 62 > w * 0.17 or abs(at[1] - i["at"][1]) * 111 > w * 0.045 for i in named)
             and not any(name in (i.get("text") or i.get("label") or "") for i in named)]
    kw["cities"] = list(kw.get("cities", [])) + extra[:6]


def bv(f, north, width):
    """a view f of the way from the bog to the runway, north km up"""
    return (offp(lerp_pt(BOG, GZ, f), 0.0, north), width)


def R(sid, a, b, cam, tag, ctx=True, **kw):
    ks = keys_for(a, b, cam)
    if ctx:
        context(ks, kw)
    add(id=sid, type="region", start=round(a, 3), end=round(b, 3), tag=tag,
        view={"center": ks[0]["center"], "widthKm": ks[0]["widthKm"]}, camera=ks, **localise(kw, a, b))


def in_context(kw, a):
    """a bog shot with its surroundings: runway, Rembate and named labels; text clears the polygon and the village"""
    labels = []
    for it in kw.get("labels", []):
        it = dict(it)
        dx = (it["at"][0] - BOG[0]) * 111.32 * math.cos(math.radians(BOG[1]))
        dy = (it["at"][1] - BOG[1]) * 111.0
        if math.hypot(dx, dy) < 1.2 and abs(dy) > 0.05:
            it["at"] = offp(BOG, dx, 0.75 if dy > 0 else -1.6)
        labels.append(it)
    said = " ".join(i["text"] for i in labels)
    if "THE BASE" not in said:
        labels.append(L(offp(GZ, -0.3, -0.5), "THE BASE", color=BLUE))
    if "REMBATE" not in said:
        labels.append(L(offp(REMBATE, 0.03, -0.08), "REMBATE", color=MUTED))
    outlines = list(kw.get("outlines", []))
    if RWY not in outlines:
        outlines.append(RWY)
    sites = list(kw.get("sites", []))
    if not any(x["at"] == REMBATE for x in sites):
        sites.append({"at": REMBATE, "color": MUTED})
    return dict(kw, labels=labels, outlines=outlines, sites=sites)


def C(sid, a, b, cam, tag, rings=(), flash=None, **kw):
    if sid in BOGVIEW:
        cam, kw = BOGVIEW[sid], in_context(kw, a)
    ks = keys_for(a, b, cam)
    rs = []
    for r in rings:
        r = dict(r)
        r["t"] = round(max(-2.0, r["t"] - a), 2)
        rs.append(r)
    sh = dict(id=sid, type="city", start=round(a, 3), end=round(b, 3), tag=tag, city="lielvarde", gz=GZ,
              view={"center": ks[0]["center"], "widthKm": ks[0]["widthKm"]}, camera=ks, rings=rs, **localise(kw, a, b))
    if flash is not None:
        sh["flashT"] = round(flash - a, 2)
    add(**sh)


def G(sid, a, b, cam, tag, **kw):
    n = len(cam) - 1
    ks = [{"t": round((b - a) * i / n, 2), "lat": la, "lon": lo, "scale": s} for i, (la, lo, s) in enumerate(cam)]
    add(id=sid, type="globe", start=round(a, 3), end=round(b, 3), tag=tag, sun=SUN, camera=ks, **localise(kw, a, b))


def CARD(sid, kind, a, b, tag, **kw):
    assert b - a <= 4.3, (sid, b - a)
    add(id=sid, type=kind, start=round(a, 3), end=round(b, 3), tag=tag, **kw)


def chapter(sid, a, kicker, title, tag):
    CARD(sid, "chapter", a, a + 3.4, tag, kicker=kicker, title=title)
    return round(a + 3.4, 3)



def poly(pts, color):
    return {"points": pts, "color": color}


def ring(key, t):
    d = {"fb": {"km": round(FX["fireball_km"], 2), "label": "FIREBALL", "color": WHITE, "angle": 330},
         "p20": {"km": round(FX["psi20_km"], 1), "label": "HEAVY BLAST", "color": ORANGE, "angle": 55},
         "p5": {"km": round(FX["psi5_km"], 1), "label": "HOMES COLLAPSE", "color": RED, "angle": 75},
         "b": {"km": round(FX["thermal3_km"], 1), "label": "BURNS", "color": AMBER, "angle": 125},
         "p1": {"km": round(FX["psi1_km"], 1), "label": "WINDOWS", "color": YELLOW, "angle": 35}}[key]
    return dict(d, t=t)


RWY = poly(RUNWAY, BLUE)
BOGO = poly(BOGPTS, WHITE)
FIREBALL = poly(circ(GZ, FX["fireball_km"]), RED)
CORDON = poly(circ(BOG, 2.0), YELLOW)
NOPE = "AS DESIGNED: DOES NOT HAPPEN"


def FIX(clock, label="LATVIA TIME (SIM)"):
    return {"clock": clock, "clockLabel": label, "clockRate": 0}


def TP(minute):
    """ticking story clock from the launch"""
    return {"clock": f"T+{int(minute):02d}:00", "clockLabel": "SINCE LAUNCH (SIM)", "clockRate": 1}


def hi(*pairs):
    return [hl(i, c, a) for i, c, a in pairs]


HB = hi((LATVIA, BLUE, 0.24), (LITHUANIA, BLUE, 0.08), (ESTONIA, BLUE, 0.08), (RUSSIA, AMBER, 0.18))
LEG = [{"text": "RUSSIA", "color": AMBER}, {"text": "LATVIA AND NATO", "color": BLUE}]


def pos(f):
    return lerp_pt(LAUNCH, BOG, f)


def flight(a, b, f0, f1, label=None):
    lines = [ln(pos(f0), pos(f1), a, b, AMBER, width=4)]
    if f0 > 0:
        lines.insert(0, ln(LAUNCH, pos(f0), a - 1, a, AMBER, width=4))
    return dict(lines=lines, ships=[ship([pos(f0), pos(f1)], a, b, AMBER, label)])


END = round(max(w["end"] for w in WORDS) + 10, 2)
BASE = lambda t=None: mk(GZ, "LIELVARDE AIR BASE", t, BLUE, "base", 10)

BOGVIEW.update({
    "open-dud": [bv(0.45, 0, 9.0), bv(0.3, -0.2, 6.8)],
    "open-question": [bv(0.2, -0.5, 6.4), bv(0.45, 0, 9.0)],
    "c1-ourdud": [bv(0.45, 0, 9.0), bv(0.4, 0, 7.4)],
    "c1-harm": [bv(0.15, -0.4, 6.0), bv(0.2, -0.6, 7.4)],
    "c1-looks": [bv(0.5, 0.2, 10.0), bv(0.4, 0, 7.6)],
    "c1-weak": [bv(0.2, -0.5, 7.2), bv(0.15, -0.3, 6.0), bv(0.4, 0, 8.4)],
    "c2-soft": [bv(0.25, -0.4, 6.4), bv(0.45, 0, 8.6)],
    "c2-walk": [bv(0.45, 0, 9.2), bv(0.25, -0.3, 6.4)],
    "c4-noflash": [bv(0.45, 0.3, 11.0), bv(0.4, 0, 8.0)],
    "c4-rembate": [bv(0.15, -0.6, 6.0), bv(0.2, -0.7, 7.4)],
    "c4-nothing": [bv(0.45, 0, 8.6), bv(0.4, 0, 7.2)],
    "c4-police": [bv(-0.1, 0.5, 12.0), bv(0.2, -0.3, 7.0)],
    "c4-crater": [bv(0.2, -0.3, 6.4), bv(0.3, 0, 9.0), bv(0.35, 0, 11.0)],
    "c4-noblast": [bv(0.5, 0, 9.0), bv(0.45, 0, 7.8)],
    "c4-escaped": [bv(0.15, -0.5, 7.4), bv(0.2, -0.4, 6.0)],
    "c4-answer": [bv(0.5, 0, 12.0), bv(0.4, -0.2, 8.4), bv(0.2, -0.4, 6.2)],
    "c4-attempted": [bv(0.0, 0.8, 13.0), bv(0.4, 0, 9.0), bv(0.2, -0.4, 6.4)],
    "c5-crater": [bv(0.25, -0.3, 7.6), bv(0.2, -0.4, 6.0)],
    "c6-who": [bv(0.45, 0, 9.4), bv(0.4, 0, 7.6)],
    "c6-slow": [bv(0.15, -0.5, 7.0), bv(0.1, -0.5, 6.0)],
    "c6-recover": [bv(0.5, 0.2, 10.0), bv(0.4, 0, 8.0)],
    "c6-intent": [bv(0.15, -0.5, 6.2), bv(0.45, 0, 9.0)],
    "c6-peat": [bv(0.45, 0, 9.0), bv(0.3, -0.2, 6.6)],
})

# ================================================================== cold open: the flash that does not happen, then the dud
FL = W("p01", "hits")
R("open-in", 0.0, FL, [([23.4, 55.8], 640), ([24.4, 56.55], 330)], "SIMULATION", highlight=HB, **FIX("04:16"),
  cities=[mk(GZ, "NATO AIR BASE", color=BLUE, kind="target", size=11), mk(RIGA, "RIGA")],
  labels=[L([25.4, 56.85], "LATVIA", 0.9, BLUE)],
  lines=[ln(LAUNCH, pos(0.65), -1.0, -0.5, AMBER, width=4), ln(pos(0.65), BOG, 0.05, FL, AMBER, width=4)],
  ships=[ship([pos(0.65), BOG], 0.05, FL, AMBER)])
shots[-1]["lines"][0].update(t0=-1.0, t1=-0.5)   # the first leg is already drawn on frame 0
a, b = FL, W("p01", "this")
C("open-flash", a, b, [(GZ, 7.0), (GZ, 17.0)], "SIMULATION", flash=a + 0.05, outlines=[FIREBALL], caption=NOPE,
  rings=[ring("p5", a + 0.5), ring("p1", a + 1.2)], **FIX("04:16"))
a, b = b, S("p02")
C("open-dud", a, b, [(offp(BOG, 0.5, 0), 6.0), (offp(BOG, 0.2, 0), 3.4)], "SIMULATION", outlines=[BOGO], **FIX("04:16"),
  sites=[{"at": BOG, "color": WHITE, "t": a + 0.05}],
  labels=[L(offp(BOG, 0.0, 0.45), "WHAT HAPPENS: NO FLASH", a + 0.5, YELLOW)])
a, b = S("p02"), W("p02", "instead")
C("open-had", a, b, [(GZ, 18.0), (GZ, 12.0)], "SIMULATION", outlines=[RWY, FIREBALL], caption=NOPE,
  rings=[ring("p5", a - 2), ring("p1", W("p02", "flash"))],
  labels=[L(offp(GZ, 0.3, 0.8), "NATO AIR BASE", W("p02", "nato"), BLUE)], **FIX("04:16"))
a, b = b, S("p03")
C("open-short", a, b, [(lerp_pt(BOG, GZ, 0.5), 10.0), (lerp_pt(BOG, GZ, 0.35), 7.0)], "SIMULATION", outlines=[BOGO, RWY], **FIX("04:16"),
  sites=[{"at": BOG, "color": WHITE}],
  labels=[L(offp(BOG, -0.3, 0.8), "A HOLE IN WET PEAT", W("p02", "hole"), YELLOW), L(offp(GZ, 0.0, -0.2), "THE BASE", a + 0.05, BLUE),
          L(lerp_pt(BOG, GZ, 0.5), "4 KM SHORT", W("p02", "four"), WHITE)])
a, b = S("p03"), W("p03", "the")
R("open-launch", a, b, [(offp(LAUNCH, 30, 40), 420), ([22.7, 55.6], 700)], "SIMULATION", highlight=HB, legend=LEG, **FIX("04:12"),
  cities=[mk(LAUNCH, "LAUNCH (SIM)", color=AMBER, kind="base", size=10)],
  labels=[L(offp(KGRAD, 0, -55), "KALININGRAD REGION", W("p03", "kaliningrad"), AMBER)],
  **flight(a + 0.6, b, 0.0, 0.4))
a, b = b, S("p04")
R("open-unknown", a, b, [([23.4, 55.8], 760), ([23.9, 56.1], 620)], "SIMULATION", highlight=HB, legend=LEG, **FIX("04:13"),
  cities=[mk(GZ, "LIELVARDE", color=BLUE, kind="target", size=10)],
  labels=[L(pos(0.55), "PAYLOAD: UNKNOWN", W("p03", "what"), YELLOW)], **flight(a, b, 0.4, 0.62))
a, b = S("p04"), W("p04", "who")
C("open-question", a, b, [(BOG, 3.0), (BOG, 6.0)], "SIMULATION", outlines=[BOGO], **FIX("04:16"),
  sites=[{"at": BOG, "color": WHITE}],
  labels=[L(offp(BOG, 0.0, 0.5), "A NUCLEAR ATTACK?", W("p04", "nuclear"), YELLOW)])
a, b = b, S("p05")
G("open-who", a, b, [(52, 14, 1300), (54, 20, 1900)], "SIMULATION", highlight=[{"iso": LATVIA, "color": BLUE}],
  markers=[mk([24.6, 56.8], "WHO DECIDES?", a + 0.15, YELLOW, "target", 11)], **FIX("04:16"))

# ================================================================== chapter 01: a bang too small [REAL DATA]
a = chapter("c1-card", S("p05"), "CHAPTER 01", "A bang too small", "REAL DATA")
b = W("p05", "seismic")
R("c1-korea", a, b, [([127.5, 39.8], 1500), ([128.6, 40.8], 800)], "REAL DATA", highlight=hi((NKOREA, AMBER, 0.2)),
  countryLabels=[cl(NKOREA, "NORTH KOREA", AMBER)], source="FAS; 2006 test records",
  cities=[mk(PUNGGYE, "FIRST NUCLEAR TEST", W("p05", "first"), YELLOW, "target", 11)],
  labels=[L([127.6, 42.6], "9 OCTOBER 2006", a + 0.2, WHITE)])
a, b = b, S("p06")
G("c1-seismic", a, b, [(42, 125, 700), (45, 105, 520)], "REAL DATA", highlight=[{"iso": NKOREA, "color": AMBER}], source="Arms Control Association",
  markers=[mk(PUNGGYE, "SHOCK", a + 0.1, YELLOW, "target", 10), mk([106.0, 47.0], "SEISMIC STATIONS", W("p05", "stations"), WHITE)],
  arcs=[arc(PUNGGYE, [106.0, 47.0], W("p05", "far"), W("p05", "far") + 1.2, WHITE, 0.15)])
a, b = S("p06"), W("p06", "it")
CARD("c1-yield", "bars", a, a + 4.0, "REAL DATA", title="NORTH KOREA, 2006", sub="kilotons", source="Public yield estimates; FAS",
     bars=[{"label": "REPORTEDLY EXPECTED", "value": 4, "display": "ABOUT 4 KT", "color": MUTED}, {"label": "WHAT HAPPENED", "value": 1, "display": "UNDER 1 KT", "color": AMBER}])
R("c1-partial", a + 4.0, S("p07"), [([129.0, 41.3], 500), ([128.5, 41.0], 900)], "REAL DATA", highlight=hi((NKOREA, AMBER, 0.2)), source="FAS",
  cities=[mk(PUNGGYE, "UNDER 1 KILOTON", color=AMBER, kind="target", size=11)],
  labels=[L([129.0, 42.3], "A PARTIAL FAILURE", W("p06", "partial"), YELLOW), L([129.0, 40.2], "STILL A NUCLEAR EXPLOSION", W("p06", "still"), WHITE)])
a, b = S("p07"), W("p07", "the")
CARD("c1-fizzle", "stamp", a, a + 3.0, "REAL DATA", text="FIZZLE", line="A WEAK BLAST, BUT STILL NUCLEAR", color=AMBER)
R("c1-dud", a + 3.0, b, [([24.8, 56.7], 750), ([25.3, 56.8], 600)], "SIMULATION", highlight=HB, legend=LEG, countryLabels=[cl(RUSSIA, "RUSSIA", AMBER)], **FIX("04:16"),
  cities=[mk(BOG, "OUR BOG", color=WHITE, kind="target", size=11)],
  labels=[L([24.7, 57.25], "DUD: NO NUCLEAR YIELD", a + 3.2, YELLOW), L([24.7, 56.45], "NOT A FIZZLE", W("p07", "at") - 0.3, WHITE)])
a, b = b, S("p08")
C("c1-ourdud", a, b, [(BOG, 4.0), (BOG, 2.4)], "SIMULATION", outlines=[BOGO], sites=[{"at": BOG, "color": WHITE}], **FIX("04:16"),
  labels=[L(offp(BOG, 0.0, 0.34), "OURS IS A DUD", W("p07", "dud", 2) - 0.6, YELLOW)])
a, b = S("p08"), W("p08", "and")
C("c1-harm", a, b, [(BOG, 2.2), (offp(BOG, 0.3, -0.2), 4.5)], "SIMULATION", outlines=[BOGO], sites=[{"at": BOG, "color": WHITE}], **FIX("04:16"),
  labels=[L(offp(BOG, 0.0, 0.45), "NOT HARMLESS", W("p08", "harmless") - 0.3, YELLOW), L(offp(BOG, 0.3, -0.75), "HOLDS EXPLOSIVE", W("p08", "explosive"), ORANGE)])
a, b = b, S("p09")
R("c1-accidents", a, b, [([-35.0, 64.0], 12000), ([-32.0, 63.0], 10500)], "REAL DATA", source="US State Department; accident records",
  cities=[mk(PALOMARES, "SPAIN, 1966", W("p08", "real"), ORANGE, "target", 11), mk([-68.7, 76.5], "GREENLAND, 1968", W("p08", "accidents"), ORANGE, "target", 11)],
  labels=[L([-22.0, 47.0], "PLUTONIUM SCATTERED", W("p08", "plutonium"), YELLOW), L([-30.0, 37.0], "NO NUCLEAR BLAST", W("p08", "blast") - 0.6, WHITE)])
a, b = S("p09"), W("p09", "american")
CARD("c1-flashcard", "radar", a, a + 4.0, "REAL DATA", title="SIGNATURE OF A NUCLEAR BURST", lines=[{"k": "IN THE AIR", "v": "BRIGHT LIGHT"}, {"k": "PATTERN", "v": "TWO PEAKS"}], tracks=0, big="DOUBLE FLASH", bigColor=YELLOW)
G("c1-hide", a + 4.0, b, [(45, -20, 560), (48, 0, 760)], "REAL DATA", source="US Department of Energy, NNSA",
  markers=[mk([-15.0, 45.0], "HARD TO HIDE", a + 4.1, YELLOW, "target", 10)])
a, b = b, S("p10")
G("c1-gps", a, b, [(25, -90, 420), (40, -30, 520), (30, 40, 430)], "REAL DATA", highlight=[{"iso": USA, "color": BLUE}], source="US Department of Energy, NNSA",
  markers=[mk([-97.0, 38.0], "US SENSORS", a + 0.2, BLUE, "base", 10), mk([-50.0, 30.0], "ON GPS SATELLITES", W("p09", "gps"), BLUE, "sub", 11),
           mk([-20.0, 50.0], "ABOUT 20,000 KM UP", W("p09", "twenty"), YELLOW), mk([20.0, 20.0], "WHOLE GLOBE", W("p09", "whole"), WHITE),
           mk([60.0, 45.0], "AROUND THE CLOCK", W("p09", "around"), WHITE)],
  arcs=[arc([-97.0, 38.0], [-50.0, 30.0], a + 0.5, a + 2.0, BLUE, 0.4), arc([-50.0, 30.0], [20.0, 20.0], W("p09", "watch"), W("p09", "watch") + 1.5, BLUE, 0.4)])
a, b = S("p10"), W("p10", "listens")
G("c1-treaty", a, b, [(20, 0, 430), (35, 30, 620)], "REAL DATA", source="Test-ban monitoring system (IMS)",
  markers=[mk([10.0, 50.0], "A TREATY NETWORK", W("p10", "treaty"), WHITE), mk([30.0, 0.0], "HUNDREDS OF STATIONS", W("p10", "hundreds"), YELLOW),
           mk([-5.0, 25.0], None, a + 0.3, WHITE), mk([55.0, 30.0], None, a + 0.6, WHITE), mk([80.0, 50.0], None, a + 0.9, WHITE), mk([20.0, 65.0], None, a + 1.2, WHITE)])
a, b = b, S("p11")
CARD("c1-ims", "radar", a, a + 4.0, "REAL DATA", title="WHAT THE NETWORK SENSES", lines=[{"k": "ROCK", "v": "SEISMIC"}, {"k": "WATER", "v": "SOUND"}, {"k": "AIR", "v": "INFRASOUND"}, {"k": "DUST AND GAS", "v": "RADIOACTIVE"}], tracks=0, big="LISTENING", bigColor=YELLOW)
G("c1-sniff", a + 4.0, b, [(50, 25, 900), (55, 30, 1300)], "REAL DATA", source="Test-ban monitoring system (IMS)",
  markers=[mk([25.0, 57.0], "TRACES IN THE AIR", a + 4.1, YELLOW, "target", 10)])
a, b = S("p11"), W("p11", "only")
C("c1-looks", a, b, [(BOG, 8.0), (BOG, 4.0)], "SIMULATION", outlines=[BOGO], sites=[{"at": BOG, "color": WHITE}], **FIX("04:16"),
  labels=[L(offp(BOG, 0.0, 0.8), "NO EXPLOSION TO DETECT", a + 0.3, YELLOW), L(offp(BOG, 0.0, -0.6), "LYING STILL", W("p11", "lying"), WHITE)])
a, b = b, S("p12")
C("c1-weak", a, b, [(offp(BOG, 0.3, 0), 3.0), (BOG, 2.0), (BOG, 3.2)], "SIMULATION", outlines=[BOGO], sites=[{"at": BOG, "color": WHITE}], source="RAND commentary, 2016", **FIX("04:16"),
  labels=[L(offp(BOG, 0.0, 0.30), "A WEAK SIGNAL", W("p11", "weak"), YELLOW), L(offp(BOG, 0.0, -0.30), "LOST IN THE BACKGROUND", W("p11", "lost"), WHITE)])
a, b = S("p12"), S("p13")
G("c1-before", a, b, [(40, -40, 520), (42, -20, 650)], "REAL HISTORY",
  markers=[mk(GOLDSBORO, "1961", a + 0.1, ORANGE, "target", 11), mk(PALOMARES, "1966", W("p12", "down"), ORANGE, "target", 11)])

# ================================================================== chapter 02: what fell and did not explode [REAL HISTORY]
a = chapter("c2-card", S("p13"), "CHAPTER 02", "What fell and did not explode", "REAL HISTORY")
b = S("p14")
R("c2-goldsboro", a, b, [([-79.0, 36.0], 1100), ([-78.2, 35.5], 560)], "REAL HISTORY", highlight=hi((USA, BLUE, 0.1)), source="National Security Archive; AHF",
  cities=[mk(GOLDSBORO, "GOLDSBORO, NORTH CAROLINA", W("p13", "north"), YELLOW, "target", 11)],
  labels=[L([-78.0, 36.0], "B-52 BREAKS APART", W("p13", "broke"), WHITE), L([-78.0, 35.12], "2 HYDROGEN BOMBS", W("p13", "two"), ORANGE),
          L([-78.0, 34.9], "NO NUCLEAR EXPLOSION", W("p13", "neither"), YELLOW)],
  ships=[ship([[-80.0, 37.0], GOLDSBORO], a, W("p13", "broke"), BLUE)])
a, b = b, W("p14", "soft")
R("c2-farm", a, b, [([-77.99, 35.45], 1000), ([-77.99, 35.38], 650)], "REAL HISTORY", highlight=hi((USA, BLUE, 0.1)), source="National Security Archive; AHF",
  cities=[mk(GOLDSBORO, "WATERLOGGED FARMLAND", a + 0.2, ORANGE, "target", 12)],
  labels=[L([-77.99, 36.2], "PART WITH URANIUM SANK", W("p14", "uranium"), WHITE), L([-77.99, 34.6], "NEVER RECOVERED", W("p14", "never"), YELLOW)])
a, b = b, S("p15")
C("c2-soft", a, b, [(BOG, 3.0), (offp(BOG, 0.3, 0.1), 5.0)], "SIMULATION", outlines=[BOGO], sites=[{"at": BOG, "color": WHITE}], **FIX("04:16"),
  labels=[L(offp(BOG, 0.0, 0.5), "SOFT, WET GROUND", a + 0.2, YELLOW), L(offp(BOG, 0.3, -0.6), "HARD TO GET BACK", W("p14", "give"), WHITE)])
a, b = S("p15"), W("p15", "four")
R("c2-spain", a, b, [([-3.5, 39.0], 1500), ([-2.2, 37.6], 900)], "REAL HISTORY", highlight=hi((SPAIN, WHITE, 0.08)), source="US State Department; accident records",
  cities=[mk(PALOMARES, "PALOMARES", W("p15", "village"), YELLOW, "target", 12)],
  labels=[L([-4.6, 39.3], "SPAIN", color=MUTED), L([-0.6, 36.4], "MEDITERRANEAN SEA", color=MUTED), L([-2.5, 38.3], "JANUARY 1966", a + 0.2, WHITE), L([-2.3, 36.75], "B-52 AND TANKER COLLIDE", W("p15", "tanker"), ORANGE)],
  ships=[ship([[-5.0, 38.0], PALOMARES], a, W("p15", "collided") + 0.5, BLUE), ship([[0.5, 36.6], PALOMARES], a, W("p15", "collided") + 0.5, BLUE)])
a, b = b, S("p16")
R("c2-four", a, b, [([-1.8, 37.3], 320), ([-1.75, 37.25], 230)], "REAL HISTORY", highlight=hi((SPAIN, WHITE, 0.08)), source="US State Department; accident records",
  cities=[mk([-1.82, 37.25], None, a + 0.1, WHITE, "ring", 14), mk([-1.79, 37.26], None, a + 0.5, WHITE, "ring", 14), mk([-1.80, 37.23], None, a + 0.9, WHITE, "ring", 14), mk([-1.68, 37.22], None, a + 1.3, WHITE, "ring", 14)],
  labels=[L([-2.55, 37.55], "SPAIN", color=MUTED), L([-1.45, 36.9], "MEDITERRANEAN SEA", color=MUTED), L([-1.66, 37.3], "PALOMARES", color=YELLOW), L([-1.8, 37.6], "4 HYDROGEN BOMBS FELL", a + 0.3, YELLOW), L([-1.95, 36.92], "2 SPREAD PLUTONIUM", W("p15", "plutonium") - 0.8, ORANGE)])
a, b = S("p16"), W("p16", "anyone")
CARD("c2-clean", "stamp", a, a + 3.2, "REAL HISTORY", text="NO NUCLEAR BLAST", line="AND STILL A CLEANUP", color=ORANGE)
C("c2-walk", a + 3.2, S("p17"), [(offp(BOG, -0.6, -0.4), 5.0), (BOG, 2.6)], "SIMULATION", outlines=[BOGO], **FIX("04:16"),
  sites=[{"at": BOG, "color": WHITE}],
  labels=[L(BOG, "IMPACT HOLE", W("p16", "crater"), YELLOW), L(offp(BOG, 0.0, 0.65), "SMALL BOG", a + 3.4, WHITE), L(offp(BOG, -0.3, -1.5), "THINK BEFORE APPROACHING", W("p16", "think"), WHITE)])
a, b = S("p17"), W("p17", "whether")
G("c2-vela", a, b, [(-10, -30, 430), (-35, -8, 640)], "REAL HISTORY", source="Public accounts of the 1979 Vela event",
  markers=[mk([-20.0, -20.0], "US SATELLITE", W("p17", "satellite"), BLUE, "sub", 11), mk([-3.0, -45.0], "DOUBLE FLASH", W("p17", "double"), YELLOW, "target", 12),
           mk([-30.0, -40.0], "SOUTH ATLANTIC", W("p17", "south"), WHITE, size=2)],
  flashes=[{"at": [-3.0, -45.0], "t": W("p17", "double"), "radius": 26}])
a, b = b, S("p18")
CARD("c2-argued", "stamp", a, b, "REAL HISTORY", text="STILL ARGUED", line="WAS IT A NUCLEAR TEST?", color=YELLOW)
a, b = S("p18"), S("p19")
R("c2-ours", a, b, [([23.4, 55.6], 900), ([23.6, 55.7], 760)], "SIMULATION", highlight=HB, legend=LEG, **FIX("04:12"),
  cities=[mk(LAUNCH, "ONE MISSILE", W("p18", "single"), AMBER, "base", 11), mk(GZ, "LIELVARDE", color=BLUE, kind="target", size=10)],
  labels=[L(pos(0.72), "NO FLASH AT ALL", W("p18", "flash"), YELLOW), L(pos(0.4), "ABOUT 4 MINUTES", W("p18", "four"), WHITE)],
  lines=[ln(LAUNCH, BOG, W("p18", "missile"), b - 0.8, AMBER, dashed=True)])

# ================================================================== chapter 03: one shot [SIMULATION]
a = chapter("c3-card", S("p19"), "CHAPTER 03", "One shot", "SIMULATION")
b = S("p20")
R("c3-crisis", a, b, [([23.0, 56.0], 1700), ([24.0, 56.2], 1150)], "SIMULATION", highlight=HB, legend=LEG,
  countryLabels=[cl(LATVIA, "LATVIA", BLUE)],
  labels=[L([29.0, 57.0], "RUSSIA AND NATO", W("p19", "russia"), YELLOW), L([23.0, 58.3], "A GRAVE CRISIS", W("p19", "grave"), RED), L([21.0, 54.1], "NO DATE, NO CAUSE", W("p19", "date"), WHITE)])
a, b = b, W("p20", "in", 2)
R("c3-doctrine", a, b, [([36.0, 56.0], 3200), ([38.0, 56.0], 2300)], "REAL DATA", highlight=hi((RUSSIA, AMBER, 0.2)), source="Arms Control Association; CRS, 2024",
  cities=[mk(MOSCOW, "PUBLISHED DOCTRINE", W("p20", "published"), AMBER, "target", 11)],
  labels=[L([37.0, 59.5], "SEVERAL SITUATIONS", W("p20", "situations"), WHITE), L([31.0, 54.0], "CONVENTIONAL ATTACK", W("p20", "conventional"), ORANGE),
          L([46.0, 54.0], "CRITICAL THREAT", W("p20", "critical"), YELLOW)])
a, b = b, S("p21")
R("c3-signal", a, b, [([23.2, 55.8], 900), ([24.0, 56.3], 600)], "SIMULATION", highlight=HB, legend=LEG,
  cities=[mk(GZ, "ONE TARGET", W("p20", "choose"), RED, "target", 13)],
  labels=[L(pos(0.45), "ONE NUCLEAR SHOT", W("p20", "one"), RED), L(pos(0.15), "AS A SIGNAL", W("p20", "signal"), YELLOW)],
  lines=[ln(LAUNCH, GZ, W("p20", "choose"), W("p20", "choose") + 1.2, RED, dashed=True)])
a, b = S("p21"), W("p21", "in")
CARD("c3-stock", "number", a, a + 4.0, "REAL DATA", value="1,000 TO 2,000", label="RUSSIAN TACTICAL NUCLEAR WARHEADS", sub="estimate", color=AMBER, source="Bulletin of the Atomic Scientists 2026; CRS")
R("c3-one", a + 4.0, S("p22"), [([26.0, 55.5], 1700), ([23.5, 55.6], 900)], "SIMULATION", highlight=HB, legend=LEG,
  cities=[mk(LAUNCH, "IN OUR STORY: ONE", W("p21", "one", 2), RED, "target", 12)],
  labels=[L([23.6, 57.2], "JUST ONE IS USED", W("p21", "just"), YELLOW)])
a, b = S("p22"), W("p22", "watching")
CARD("c3-iskander", "radar", a, a + 4.0, "REAL DATA", title="ISKANDER-M", lines=[{"k": "FIRED FROM", "v": "A TRUCK"}, {"k": "WARHEAD", "v": "NUCLEAR"}, {"k": "OR", "v": "CONVENTIONAL"}], tracks=1, big="DUAL CAPABLE", bigColor=AMBER, footer="CSIS Missile Threat")
R("c3-either", a + 4.0, b, [(offp(LAUNCH, 0, 0), 500), (offp(LAUNCH, 40, 40), 340)], "SIMULATION", highlight=HB, source="CSIS Missile Threat",
  cities=[mk(LAUNCH, "ISKANDER TRUCK", color=AMBER, kind="base", size=12)],
  labels=[L(offp(LAUNCH, 0, 55), "NUCLEAR OR CONVENTIONAL?", a + 4.3, YELLOW)])
a, b = b, S("p23")
R("c3-watch", a, b, [([23.0, 55.6], 800), ([23.8, 56.1], 620)], "SIMULATION", highlight=HB, legend=LEG,
  labels=[L(pos(0.55), "IN FLIGHT: YOU CANNOT TELL", W("p22", "tell") - 0.6, YELLOW)], **flight(a, b, 0.1, 0.7))
a, b = S("p23"), W("p23", "published")
R("c3-brigade", a, b, [([21.4, 54.8], 700), ([21.8, 54.65], 330)], "SIMULATION", highlight=HB, source="Shephard Media; satellite imagery reporting",
  cities=[mk(LAUNCH, "CHERNYAKHOVSK", color=AMBER, kind="base", size=12), mk(KGRAD, "KALININGRAD", color=MUTED, size=5)],
  labels=[L([21.81, 55.2], "A REAL BRIGADE", W("p23", "real"), WHITE), L([21.81, 54.98], "ISKANDER BRIGADE", W("p23", "brigade"), AMBER), L([21.81, 54.5], "NEAR THERE: OUR LAUNCHER", W("p23", "launcher"), RED, W("p23", "choice") - 1.0), L([21.81, 54.5], "EXACT SPOT: OUR CHOICE", W("p23", "choice") - 0.8, YELLOW)])
a, b = b, S("p24")
R("c3-range", a, b, [(LAUNCH, 1500), ([22.8, 55.3], 1250)], "SIMULATION", highlight=HB, legend=LEG, source="FAS / Bulletin 2026; CSIS",
  cities=[mk(LAUNCH, "LAUNCHER (SIM)", color=AMBER, kind="base", size=10)],
  rings=[{"at": LAUNCH, "km": 350, "color": AMBER, "t": W("p23", "three"), "label": "350 KM", "dashed": True},
         {"at": LAUNCH, "km": 500, "color": AMBER, "t": W("p23", "five"), "label": "500 KM", "dashed": True}],
  labels=[L([21.8, 53.2], "PUBLISHED RANGE", W("p23", "published"), YELLOW)])
a, b = S("p24"), W("p24", "it")
R("c3-target", a, b, [([23.4, 55.7], 750), ([24.4, 56.7], 320)], "SIMULATION", highlight=HB, legend=LEG,
  cities=[BASE(W("p24", "lielvarde")), mk(RIGA, "RIGA", W("p24", "riga") - 0.3)],
  lines=[ln(LAUNCH, GZ, W("p24", "three") - 1.0, W("p24", "three") + 0.4, AMBER, dashed=True), ln(GZ, RIGA, W("p24", "fifty"), W("p24", "fifty") + 0.8, WHITE, dashed=True)],
  labels=[L(lerp_pt(LAUNCH, GZ, 0.62), "ABOUT 300 KM", W("p24", "three"), YELLOW), L([24.55, 56.6], "ABOUT 50 KM FROM RIGA", W("p24", "fifty"), WHITE)])
a, b = b, W("p24", "about", 3)
C("c3-base", a, b, [(GZ, 14.0), (GZ, 6.0), (GZ, 9.0)], "REAL DATA", outlines=[RWY], source="Latvian Ministry of Defence; ERR News",
  labels=[L(offp(GZ, 0.0, 1.1), "NATO AIR POLICING", W("p24", "policing") - 0.5, BLUE), L(offp(GZ, 0.0, -0.9), "BEING EXPANDED", W("p24", "expanded"), WHITE),
          L(offp(GZ, 1.3, 0.2), "CANADIAN FUNDS, 2026", W("p24", "canadian-funded"), YELLOW)])
a, b = b, S("p25")
R("c3-adazi", a, b, [([24.5, 56.9], 260), ([24.4, 56.95], 200)], "REAL DATA", highlight=HB, source="Baltic Monitor; CTV News, 2026",
  countryLabels=[], cities=[mk(GZ, "LIELVARDE", color=BLUE, kind="base", size=10), mk(ADAZI, "ADAZI", a + 0.3, BLUE, "base", 12), mk(RIGA, "RIGA", color=MUTED, size=5)],
  lines=[ln(GZ, ADAZI, W("p24", "forty-five"), W("p24", "forty-five") + 1.0, WHITE, dashed=True)],
  labels=[L(lerp_pt(GZ, ADAZI, 0.5), "ABOUT 45 KM", W("p24", "forty-five") + 0.5, YELLOW), L([24.35, 57.22], "NATO BRIGADE, 14 NATIONS", W("p24", "brigade"), BLUE)])
a, b = S("p25"), W("p25", "what")
R("c3-leaves", a, b, [(LAUNCH, 300), (offp(LAUNCH, 40, 50), 480)], "SIMULATION", highlight=HB, legend=LEG, **FIX("04:12"),
  cities=[mk(LAUNCH, "04:12 LAUNCH", color=AMBER, kind="base", size=12)], **flight(W("p25", "leaves"), b, 0.0, 0.25))
a, b = b, S("p26")
CARD("c3-see", "radar", a, b, "SIMULATION", title="04:12: WHAT CAN ANYONE SEE?", lines=[{"k": "LAUNCH", "v": "?"}, {"k": "PATH", "v": "?"}, {"k": "WARHEAD", "v": "?"}], tracks=1, big="ONE TRACK", bigColor=YELLOW)

# ================================================================== chapter 04: the first hour [SIMULATION]
a = chapter("c4-card", S("p26"), "CHAPTER 04", "The first hour", "SIMULATION")
b = S("p27")
G("c4-heat", a, b, [(48, 5, 900), (55, 22, 1800)], "SIMULATION", highlight=[{"iso": RUSSIA, "color": AMBER}, {"iso": LATVIA, "color": BLUE}], **TP(0),
  markers=[mk(LAUNCH, "HEAT OF A LAUNCH", W("p26", "heat"), AMBER, "target", 11), mk(SAT, "US INFRARED SATELLITES", W("p26", "satellites") - 0.6, BLUE, "sub", 11),
           mk([30.0, 62.0], "NO WARHEAD SEEN", W("p26", "warhead"), YELLOW, size=2)],
  arcs=[arc([-22.0, 44.0], SAT, W("p26", "satellites") - 1.4, W("p26", "satellites") - 0.6, BLUE, 0.5), arc(SAT, [40.0, 66.0], W("p26", "satellites") - 0.6, W("p26", "satellites") + 0.4, BLUE, 0.5),
        arc(SAT, LAUNCH, W("p26", "see"), W("p26", "see") + 1.0, BLUE, 0.1)])
a, b = S("p27"), W("p27", "nuclear")
R("c4-radar", a, b, [([23.0, 55.4], 950), ([23.6, 55.8], 800)], "SIMULATION", highlight=HB, legend=LEG, **TP(1),
  cities=[mk(LAUNCH, "LAUNCH", color=AMBER, kind="base", size=9)],
  labels=[L(pos(0.3), "04:13: RADAR TRACK", W("p27", "radars"), YELLOW), L(pos(0.75), "HEADING INTO LATVIA", W("p27", "into"), WHITE)],
  **flight(a, b, 0.2, 0.62))
a, b = b, S("p28")
R("c4-sameline", a, b, [([23.8, 56.0], 700), ([23.4, 55.8], 560)], "SIMULATION", highlight=HB, legend=LEG, **TP(2),
  labels=[L(offp(pos(0.35), -60, 25), "NUCLEAR?", a + 0.1, RED), L(offp(pos(0.65), 60, -20), "CONVENTIONAL?", W("p27", "conventional"), ORANGE), L(offp(pos(0.82), -45, 30), "SAME LINE", W("p27", "same"), YELLOW)],
  **flight(a, b, 0.62, 0.82))
a, b = S("p28"), W("p28", "watchers")
R("c4-ends", a, b, [([24.8, 56.5], 750), ([25.4, 56.75], 600)], "SIMULATION", highlight=HB, legend=LEG, countryLabels=[cl(RUSSIA, "RUSSIA", AMBER)], **TP(4),
  cities=[mk(BOG, "04:16: TRACK ENDS", W("p28", "ends") - 0.4, YELLOW, "target", 12)], **flight(a, W("p28", "ends") + 0.4, 0.86, 1.0))
a, b = b, S("p29")
C("c4-noflash", a, b, [(BOG, 9.0), (BOG, 5.0)], "SIMULATION", outlines=[BOGO, RWY], sites=[{"at": BOG, "color": WHITE}], **TP(4),
  labels=[L(offp(BOG, 0.0, 0.9), "DOUBLE FLASH?", W("p28", "double"), WHITE), L(offp(BOG, 0.0, -0.8), "NONE", W("p28", "none"), YELLOW)])
a, b = S("p29"), W("p29", "one")
C("c4-short", a, b, [(lerp_pt(BOG, GZ, 0.5), 8.0), (lerp_pt(BOG, GZ, 0.5), 11.0), (lerp_pt(BOG, GZ, 0.4), 8.0)], "SIMULATION", outlines=[BOGO, RWY], sites=[{"at": BOG, "color": WHITE}], **TP(4),
  labels=[L(lerp_pt(BOG, GZ, 0.5), "ABOUT 4 KM SHORT", W("p29", "four"), YELLOW), L(offp(BOG, -0.4, 0.8), "A SMALL BOG", W("p29", "bog"), WHITE), L(offp(GZ, 0.0, -0.3), "THE BASE", W("p29", "base"), BLUE)])
a, b = b, W("p29", "about", 2)
C("c4-accuracy", a, b, [(GZ, 3.0), (lerp_pt(GZ, BOG, 0.5), 9.0)], "SIMULATION", outlines=[BOGO, RWY], source="CSIS Missile Threat (one estimate)", **TP(4),
  labels=[L(offp(GZ, 0.0, 0.25), "ACCURACY: TENS OF METRES", W("p29", "accuracy"), BLUE), L(lerp_pt(GZ, BOG, 0.55), "BADLY WRONG", W("p29", "badly"), YELLOW)])
a, b = b, S("p30")
C("c4-rembate", a, b, [(offp(BOG, 0, -0.3), 3.6), (offp(BOG, 0, -0.4), 5.0)], "SIMULATION", outlines=[BOGO], sites=[{"at": BOG, "color": WHITE}, {"at": REMBATE, "color": YELLOW, "t": W("p29", "village")}], **TP(4),
  labels=[L(offp(REMBATE, 0.0, -0.3), "REMBATE, ABOUT 1 KM", W("p29", "rembate") - 0.5, YELLOW)])
a, b = S("p30"), W("p30", "from")
CARD("c4-two", "radar", a, a + 4.0, "SIMULATION", title="TWO EXPLANATIONS", lines=[{"k": "ONE", "v": "CONVENTIONAL, FAILED"}, {"k": "TWO", "v": "NUCLEAR, FAILED"}], tracks=0, big="WHICH?", bigColor=YELLOW)
R("c4-alike", a + 4.0, S("p31"), [([25.4, 56.8], 600), ([25.0, 56.6], 750)], "SIMULATION", highlight=HB, legend=LEG, countryLabels=[cl(RUSSIA, "RUSSIA", AMBER)], **TP(6),
  cities=[mk(BOG, "FROM A DISTANCE", color=WHITE, kind="target", size=11), mk(RIGA, "RIGA", a + 4.2)],
  labels=[L([24.8, 56.25], "THE TWO CAN LOOK ALIKE", W("p30", "look") - 0.4, YELLOW)])
a, b = S("p31"), W("p31", "that")
R("c4-seismic", a, b, [([25.0, 57.0], 900), ([24.9, 56.8], 560)], "SIMULATION", highlight=HB, **TP(10),
  cities=[mk(BOG, "04:22: SEISMIC DATA", W("p31", "regional"), WHITE, "target", 11)],
  rings=[{"at": BOG, "km": 60, "color": WHITE, "t": W("p31", "seismic"), "dashed": True}, {"at": BOG, "km": 110, "color": WHITE, "t": W("p31", "data"), "dashed": True}],
  labels=[L([24.8, 56.15], "NO KILOTON-CLASS BLAST", W("p31", "nothing"), YELLOW)])
a, b = b, S("p32")
C("c4-nothing", a, b, [(BOG, 4.0), (BOG, 2.4)], "SIMULATION", outlines=[BOGO], sites=[{"at": BOG, "color": WHITE}], **TP(10),
  labels=[L(offp(BOG, 0.0, 0.34), "WHAT IS IN THE PEAT?", W("p31", "lying"), YELLOW)])
a, b = S("p32"), W("p32", "in", 1)
C("c4-police", a, b, [(offp(BOG, -1.0, -0.5), 9.0), (BOG, 5.0)], "SIMULATION", outlines=[BOGO], **TP(18),
  sites=[{"at": BOG, "color": WHITE}],
  labels=[L(offp(BOG, -1.4, 0.75), "04:30: POLICE AND SOLDIERS", W("p32", "police"), BLUE), L(offp(BOG, 0.3, -0.75), "NOBODY WALKS IN", W("p32", "nobody"), YELLOW)],
  )
a, b = b, S("p33")
R("c4-drone", a, b, [([24.6, 57.4], 750), ([24.8, 57.55], 580)], "REAL DATA", highlight=HB, source="Ukrainska Pravda; Ukrinform, October 2026",
  countryLabels=[cl(LATVIA, "LATVIA", BLUE)],
  labels=[L([22.4, 58.4], "OCTOBER 2026", a + 0.2, WHITE), L([22.4, 58.17], "ONE DRONE WRECK IN LATVIA", W("p32", "wreck"), ORANGE), L([22.4, 57.94], "FOUND ABOUT 6 DAYS LATER", W("p32", "six") - 0.3, YELLOW)])
a, b = S("p33"), W("p33", "rembate")
C("c4-crater", a, b, [(BOG, 2.6), (BOG, 6.0), (BOG, 9.0)], "SIMULATION", outlines=[BOGO, CORDON], sites=[{"at": BOG, "color": WHITE}], **TP(33),
  labels=[L(BOG, "04:45: CRATER FOUND", W("p33", "crater"), YELLOW), L(offp(BOG, 0.0, 0.65), "SMALL BOG", a + 0.3, WHITE), L(offp(BOG, 0.0, 2.2), "CORDON: ABOUT 2 KM", W("p33", "cordon"), WHITE)])
a, b = b, S("p34")
C("c4-road", a, b, [([24.765, 56.78], 16.0), ([24.76, 56.778], 20.0), ([24.775, 56.78], 17.0)], "SIMULATION", outlines=[BOGO, CORDON], **TP(33),
  sites=[{"at": REMBATE, "color": YELLOW}, {"at": OGRESGALS, "color": RED, "t": W("p33", "road")}],
  labels=[L(offp(REMBATE, -0.2, -0.45), "REMBATE CLEARED", W("p33", "rembate") + 0.1, YELLOW), L(offp(OGRESGALS, 0.2, 0.5), "ROAD FROM OGRESGALS SHUT", W("p33", "road"), RED), L(offp(BOG, 2.6, -1.4), "TO LIELVARDE: CLOSED", W("p33", "lielvarde"), WHITE)])
a, b = S("p34"), W("p34", "whether")
C("c4-noblast", a, b, [(BOG, 7.0), (BOG, 5.5)], "SIMULATION", outlines=[BOGO, CORDON], sites=[{"at": BOG, "color": WHITE}], **TP(40),
  labels=[L(offp(BOG, 0.0, 0.6), "NO EXPLOSION SEEN", a + 0.2, WHITE)])
a, b = b, S("p35")
C("c4-escaped", a, b, [(BOG, 5.0), (BOG, 3.0)], "SIMULATION", outlines=[BOGO], sites=[{"at": BOG, "color": WHITE}], **TP(41),
  labels=[L(offp(BOG, 0.0, 0.45), "MATERIAL ESCAPED? UNKNOWN", W("p34", "nuclear"), YELLOW), L(offp(BOG, 0.0, -0.55), "ACT AS IF IT MIGHT HAVE", W("p34", "crews"), WHITE)])
a, b = S("p35"), W("p35", "was")
CARD("c4-verdict", "radar", a, a + 4.2, "SIMULATION", title="05:12: ONE HOUR IN", lines=[{"k": "DETONATION", "v": "NONE"}, {"k": "OBJECT", "v": "IN THE BOG"}], tracks=0, big="NO DETONATION", bigColor=YELLOW)
R("c4-attempt", a + 4.2, S("p36"), [([24.6, 56.7], 380), ([23.6, 55.9], 750)], "SIMULATION", highlight=HB, legend=LEG, **TP(60),
  cities=[mk(BOG, "ATTACK ATTEMPTED?", W("p35", "attack"), RED, "target", 12)],
  labels=[L([25.6, 56.0], "NOBODY CAN SAY YET", W("p35", "nobody"), YELLOW)], lines=[ln(LAUNCH, BOG, a + 4.4, a + 5.7, AMBER, dashed=True)])
a, b = S("p36"), W("p36", "first")
CARD("c4-questions", "stamp", a, a + 3.0, "SIMULATION", text="TWO QUESTIONS", line="USED?  ATTEMPTED?", color=YELLOW)
C("c4-answer", a + 3.0, S("p37"), [(BOG, 10.0), (BOG, 5.0), (BOG, 2.4)], "SIMULATION", outlines=[BOGO], sites=[{"at": BOG, "color": WHITE}], **TP(60),
  labels=[L(offp(BOG, 0.0, 0.34), "USED? NO SENSOR SAW IT", W("p36", "not") - 0.3, WHITE), L(offp(BOG, 0.0, -0.3), "ATTEMPTED? ASK THE OBJECT", W("p36", "second"), YELLOW)])
a, b = S("p37"), W("p37", "poland")
R("c4-art4", a, b, [([17.0, 54.0], 3400), ([13.0, 53.5], 2700)], "SIMULATION", highlight=hi((LATVIA, BLUE, 0.35)), **FIX("DAY 1", "SIMULATION"),
  cities=[mk([24.6, 56.9], "LATVIA", color=BLUE, kind="target", size=11), mk(BRUSSELS, "NATO", W("p37", "nato"), BLUE, "base", 10)],
  lines=[ln([24.6, 56.9], BRUSSELS, W("p37", "asks"), W("p37", "consultations") + 0.6, BLUE, width=4)],
  labels=[L([15.0, 57.5], "ARTICLE 4: CONSULT", W("p37", "article"), YELLOW), L([14.0, 48.5], "ANY ALLY CAN ASK", W("p37", "any"), WHITE)])
a, b = b, S("p38")
R("c4-2025", a, b, [([21.5, 55.8], 3000), ([22.0, 56.0], 2500)], "REAL HISTORY", highlight=hi((POLAND, BLUE, 0.3), (ESTONIA, BLUE, 0.3)), source="NATO; PBS NewsHour, 2025",
  cities=[mk(WARSAW, "POLAND", a + 0.15, BLUE, "base", 10), mk(TALLINN, "ESTONIA", W("p37", "estonia"), BLUE, "base", 10)],
  labels=[L([21.0, 56.8], "BOTH, SEPTEMBER 2025", W("p37", "september"), WHITE), L([22.0, 54.3], "DECISIONS BY CONSENSUS", W("p37", "consensus") - 0.8, YELLOW)])
a, b = S("p38"), W("p38", "it", 1)
CARD("c4-call", "stamp", a, b if b - a >= 1.2 else a + 2.0, "SIMULATION", text="ARTICLE 4", line="A CALL TO CONSULT", color=BLUE)
a, b = shots[-1]["end"], S("p39")
CARD("c4-not5", "stamp", a, a + 3.2, "SIMULATION", text="NOT ARTICLE 5", line="NO DECISION ON COLLECTIVE DEFENCE", color=WHITE)
R("c4-nod", a + 3.2, b, [([18.0, 54.5], 2600), ([20.0, 55.0], 2100)], "SIMULATION", highlight=HB, **FIX("DAY 1", "SIMULATION"),
  labels=[L([21.0, 58.0], "NO DECISION SHOWN", a + 3.3, YELLOW)])
a, b = S("p39"), W("p39", "nato")
R("c4-npg", a, b, [([7.0, 50.0], 2300), ([5.0, 50.5], 1700)], "REAL DATA", highlight=hi((FRANCE, MUTED, 0.3), *[(i, BLUE, 0.3) for i in ("056", "528", "276", "442", "208", "826", "578", "616", "203", "380", "724", "620", "703", "348", "705", "191", "642", "100", "008", "807", "499", "300", "233", "428", "440", "752", "246", "352", "792", "124", "840")]), source="NATO, 2026",
  cities=[mk(BRUSSELS, "NUCLEAR PLANNING GROUP", W("p39", "planning"), BLUE, "target", 12)],
  labels=[L([2.0, 46.5], "FRANCE: NOT IN IT", W("p39", "france"), WHITE), L([9.0, 53.0], "EVERY OTHER ALLY", W("p39", "every"), YELLOW)])
a, b = b, S("p40")
G("c4-control", a, b, [(52, -20, 520), (54, 0, 700)], "REAL DATA", highlight=[{"iso": USA, "color": BLUE}, {"iso": UK, "color": BLUE}, {"iso": LATVIA, "color": BLUE}], source="NATO deterrence policy",
  markers=[mk(BRUSSELS, "POLITICAL CONTROL", W("p39", "political"), YELLOW, "target", 11), mk([-35.0, 50.0], "STAYS WITH THE ALLIES", W("p39", "allies"), WHITE)])
a, b = S("p40"), W("p40", "britain")
R("c4-president", a, b, [([-85.0, 40.0], 5200), ([-79.0, 39.0], 3200)], "REAL DATA", highlight=hi((USA, BLUE, 0.2)), source="Congressional Research Service",
  cities=[mk(WASH, "US: PRESIDENT'S ORDER", W("p40", "president's") - 0.5, YELLOW, "target", 12)])
a, b = b, S("p41")
R("c4-bf", a, b, [([0.5, 50.5], 1700), ([1.0, 50.0], 1300)], "REAL DATA", highlight=hi((UK, BLUE, 0.25), (FRANCE, BLUE, 0.25)), source="Congressional Research Service",
  cities=[mk(LONDON, "BRITAIN DECIDES", a + 0.15, BLUE, "base", 11), mk(PARIS, "FRANCE DECIDES", W("p40", "france"), BLUE, "base", 11)])
a, b = S("p41"), W("p41", "so")
CARD("c4-norule", "stamp", a, a + 3.6, "SIMULATION", text="NO RULE FOUND", line="HOW DOES A FAILED ATTEMPT COUNT?", color=YELLOW)
C("c4-attempted", a + 3.6, S("p42"), [(BOG, 12.0), (BOG, 6.0), (BOG, 3.0)], "SIMULATION", outlines=[BOGO], sites=[{"at": BOG, "color": WHITE}], **TP(60),
  labels=[L(offp(BOG, 0.0, 0.42), "WHAT WAS ATTEMPTED?", W("p41", "attempted", 1), YELLOW), L(offp(BOG, 0.0, -0.4), "BUILT TO DO WHAT?", W("p41", "built"), WHITE)])

# ================================================================== chapter 05: the flash that did not happen [SIMULATION]
a = chapter("c5-card", S("p42"), "CHAPTER 05", "The flash that did not happen", "SIMULATION")
CK = dict(caption=NOPE, **FIX("04:16", "IF IT HAD WORKED"))
b = S("p43")
C("c5-works", a, b, [(GZ, 16.0), (GZ, 8.0)], "SIMULATION", outlines=[RWY], **CK,
  labels=[L(offp(GZ, 0.0, 0.9), "SAME LAUNCH", a + 0.1, WHITE), L(offp(GZ, 0.0, -0.9), "A WARHEAD THAT WORKS", W("p42", "works") - 0.6, RED)])
a, b = b, W("p43", "russia")
C("c5-assume", a, b, [(GZ, 5.0), (GZ, 8.0)], "SIMULATION", outlines=[RWY], **CK,
  labels=[L(offp(GZ, 0.0, 0.6), "10 KILOTONS (ASSUMED)", W("p43", "ten"), RED), L(offp(GZ, 0.0, -0.6), "AIR BURST OVER THE RUNWAY", W("p43", "bursting"), WHITE)])
a, b = b, S("p44")
CARD("c5-bars", "bars", a, a + 4.2, "SIMULATION", title="ISKANDER NUCLEAR YIELD", sub="Russia publishes none; outside estimates", source="Russia Matters; public estimates",
     bars=[{"label": "LOW ESTIMATE", "value": 5, "display": "A FEW KT", "color": MUTED}, {"label": "OUR CHOICE", "value": 10, "display": "10 KT", "color": RED}, {"label": "HIGH ESTIMATE", "value": 50, "display": "ABOUT 50 KT", "color": MUTED}])
C("c5-est", a + 4.2, b, [(GZ, 6.0), (GZ, 3.0)], "SIMULATION", outlines=[RWY], **CK)
a, b = S("p44"), S("p45")
C("c5-fire", a, b, [(GZ, 3.0), (GZ, 1.8)], "SIMULATION", flash=a + 0.05, outlines=[FIREBALL, RWY], **CK,
  labels=[L(offp(GZ, 0.0, -0.3), "FIREBALL: ABOUT 300 M", W("p44", "three"), WHITE)])
a, b = b, S("p46")
C("c5-p20", a, b, [(GZ, 1.8), (GZ, 2.8)], "SIMULATION", rings=[ring("p20", W("p45", "three"))], outlines=[FIREBALL, RWY], **CK,
  labels=[L(offp(GZ, 0.0, -0.45), "CONCRETE DESTROYED", W("p45", "concrete"), ORANGE)])
a, b = b, W("p46", "inside")
C("c5-p5", a, b, [(GZ, 3.4), (GZ, 6.8)], "SIMULATION", rings=[ring("p20", a - 2), ring("p5", W("p46", "one"))], outlines=[RWY], **CK,
  labels=[L(offp(GZ, -1.9, 0.9), "NEARLY 7 SQ KM", W("p46", "seven"), RED)])
a, b = b, W("p46", "the", 2)
C("c5-homes", a, b, [(GZ, 7.6), (GZ, 6.0)], "SIMULATION", rings=[ring("p5", a - 2)], outlines=[RWY], **CK,
  labels=[L(offp(GZ, 0.0, -0.9), "MOST HOMES COLLAPSE", W("p46", "collapse") - 0.5, RED)])
a, b = b, S("p47")
C("c5-runway", a, b, [(GZ, 6.0), (GZ, 4.6)], "SIMULATION", rings=[ring("p5", a - 2)], outlines=[RWY], **CK,
  labels=[L(offp(GZ, 0.55, 0.5), "RUNWAY: ABOUT 2.5 KM", W("p46", "runway"), BLUE), L(offp(GZ, -0.6, -0.6), "INSIDE THE RING", W("p46", "within") - 0.6, RED)])
a, b = S("p47"), W("p47", "anyone")
C("c5-burns", a, b, [(GZ, 5.0), (GZ, 7.6)], "SIMULATION", rings=[ring("p5", a - 2), ring("b", W("p47", "one"))], outlines=[RWY], **CK,
  labels=[L(offp(GZ, -2.0, 1.0), "THIRD-DEGREE BURNS", W("p47", "third-degree"), AMBER)])
a, b = b, S("p48")
C("c5-outdoors", a, b, [(GZ, 9.0), (GZ, 6.0)], "SIMULATION", rings=[ring("p5", a - 2), ring("b", a - 2)], outlines=[RWY], **CK,
  labels=[L(offp(GZ, 0.0, -0.9), "OUTDOORS: HEAT AND BLAST", a + 0.1, YELLOW)])
a, b = b, S("p49")
C("c5-windows", a, b, [(GZ, 9.0), (GZ, 18.0)], "SIMULATION", rings=[ring("p5", a - 2), ring("b", a - 2), ring("p1", W("p48", "reaches"))], outlines=[RWY], **CK,
  labels=[L(offp(GZ, -3.4, 1.8), "WINDOWS BREAK", W("p48", "windows"), YELLOW), L(offp(GZ, 3.6, -1.8), "FLYING GLASS", W("p48", "glass"), WHITE)])
a, b = b, W("p49", "that", 2)
C("c5-town", a, b, [(offp(GZ, -2.0, -3.0), 20.0), (offp(GZ, -2.4, -3.3), 17.5)], "SIMULATION", rings=[ring("p5", a - 2), ring("p1", a - 2)], **CK,
  sites=[{"at": REMBATE, "color": WHITE, "t": a + 0.1}, {"at": LVTOWN, "color": WHITE, "t": W("p49", "lielvarde")}],
  labels=[L(offp(REMBATE, -1.6, 0.6), "REMBATE: OUTSIDE", a + 0.3, WHITE), L(offp(LVTOWN, -2.0, 0.6), "LIELVARDE TOWN: OUTSIDE", W("p49", "outside"), WHITE)])
a, b = b, S("p50")
C("c5-farms", a, b, [(GZ, 9.0), (GZ, 12.0)], "SIMULATION", rings=[ring("p5", a - 2), ring("p1", a - 2)], **CK,
  labels=[L(offp(GZ, -1.4, 0.9), "NOT EVERYONE IS SAFE", W("p49", "safe") - 0.5, YELLOW), L(offp(GZ, 1.6, -1.0), "HOMES AND FARMS CLOSER", W("p49", "homes"), WHITE)])
a, b = S("p50"), W("p50", "we")
CARD("c5-split", "split", a, b, "SIMULATION",
     left={"title": "AIR BURST", "sub": "as designed only: does not happen", "color": RED, "kind": "airburst"},
     right={"title": "GROUND BURST", "sub": "far more fallout: not used", "color": MUTED, "kind": "groundburst"})
a, b = b, S("p51")
C("c5-notoll", a, b, [(GZ, 10.0), (GZ, 18.0)], "SIMULATION", rings=[ring("p5", a - 2), ring("p1", a - 2)], **CK,
  labels=[L(offp(GZ, -3.0, 1.8), "NO DEATH TOLL GIVEN", W("p50", "death"), YELLOW), L(offp(GZ, 3.0, -1.8), "NO PUBLISHED STUDY", W("p50", "study") - 0.5, WHITE)])
a, b = S("p51"), W("p51", "there")
C("c5-real", a, b, [(lerp_pt(BOG, GZ, 0.5), 16.0), (lerp_pt(BOG, GZ, 0.5), 11.0)], "SIMULATION", outlines=[BOGO, RWY], **FIX("04:16"),
  labels=[L(offp(GZ, 0.0, 0.6), "NO RINGS HERE", W("p51", "none"), YELLOW)])
a, b = b, S("p52")
C("c5-crater", a, b, [(BOG, 4.0), (BOG, 2.0)], "SIMULATION", outlines=[BOGO], sites=[{"at": BOG, "color": WHITE, "t": a + 0.1}], **FIX("04:16"),
  labels=[L(BOG, "IMPACT HOLE", a + 0.4, YELLOW), L(offp(BOG, 0.0, 0.65), "SMALL BOG", a + 0.2, WHITE), L(offp(BOG, 0.0, -1.5), "SOMETHING INSIDE IT", W("p51", "something"), YELLOW)])

# ================================================================== chapter 06: the day after [SIMULATION]
a = chapter("c6-card", S("p52"), "CHAPTER 06", "The day after", "SIMULATION")
b = W("p52", "rembate")
DAY = FIX("07:00", "FIRST LIGHT (SIM)")
C("c6-circle", a, b, [(BOG, 14.0), (BOG, 9.0)], "SIMULATION", outlines=[BOGO, CORDON], sites=[{"at": BOG, "color": WHITE}], **DAY,
  labels=[L(offp(BOG, 0.0, 2.3), "ONE CLOSED CIRCLE", W("p52", "closed") - 0.5, YELLOW)])
a, b = b, S("p53")
C("c6-empty", a, b, [(offp(BOG, -0.5, -0.3), 7.0), (offp(BOG, -0.7, -0.4), 5.6)], "SIMULATION", outlines=[BOGO, CORDON], sites=[{"at": REMBATE, "color": YELLOW}], **DAY,
  labels=[L(offp(REMBATE, 0.0, -0.45), "REMBATE: EMPTY", a + 0.15, YELLOW), L(offp(BOG, -0.6, 1.0), "ROAD SHUT", W("p52", "road"), RED)])
WIND = lambda t0, t1: ln(offp(BOG, -2.6, -1.1), offp(BOG, -0.5, -0.2), t0, t1, WHITE)
ENE = [BOG, offp(GZ, 0.2, 1.1), offp(GZ, 0.6, -0.4)]
a, b = S("p53"), W("p53", "teams")
C("c6-wind", a, b, [(lerp_pt(BOG, GZ, 0.4), 12.0), (lerp_pt(BOG, GZ, 0.5), 9.0)], "SIMULATION", outlines=[BOGO, RWY, poly([offp(BOG, -2.6, -1.1), offp(BOG, -0.6, -0.25)], WHITE)], **DAY,
  labels=[L(offp(BOG, -1.4, -1.0), "LIGHT WIND: WSW", W("p53", "west-south-west") - 0.3, WHITE), L(offp(GZ, 0.0, 0.6), "TOWARD THE BASE", W("p53", "toward"), YELLOW)])
a, b = b, W("p53", "a", 4)
C("c6-samples", a, b, [(lerp_pt(BOG, GZ, 0.5), 9.0), (lerp_pt(BOG, GZ, 0.7), 7.0), (lerp_pt(BOG, GZ, 0.5), 10.0)], "SIMULATION", outlines=[BOGO, RWY, poly(ENE + [BOG], YELLOW)], **DAY,
  sites=[{"at": lerp_pt(BOG, GZ, 0.3), "color": YELLOW, "t": W("p53", "air", 1)}, {"at": lerp_pt(BOG, GZ, 0.55), "color": YELLOW, "t": W("p53", "soil")}, {"at": lerp_pt(BOG, GZ, 0.8), "color": YELLOW, "t": W("p53", "water")}],
  labels=[L(lerp_pt(BOG, GZ, 0.55), "SAMPLING: AIR, SOIL, WATER", W("p53", "samples"), YELLOW), L(offp(BOG, 1.2, -1.3), "NOT A FALLOUT PLUME", W("p53", "plume") - 0.8, WHITE),
          L(offp(BOG, 1.6, 1.3), "NO RELEASE CONFIRMED", W("p53", "release"), WHITE)])
a, b = b, S("p54")
R("c6-distance", a, b, [([25.3, 56.8], 600), ([24.9, 56.8], 720)], "SIMULATION", highlight=HB, legend=LEG, countryLabels=[cl(RUSSIA, "RUSSIA", AMBER)], **DAY,
  cities=[mk(BOG, "THE WRECK", color=WHITE, kind="target", size=11), mk(RIGA, "RIGA", a + 0.3)],
  labels=[L([24.8, 56.58], "A DISTANT READING WON'T SETTLE IT", W("p53", "distance") - 0.3, YELLOW)])
a, b = S("p54"), W("p54", "elsewhere")
C("c6-noflying", a, b, [(GZ, 9.0), (GZ, 5.0)], "SIMULATION", outlines=[RWY], **DAY,
  labels=[L(offp(GZ, 0.0, 0.7), "NORMAL FLYING STOPS", W("p54", "stops") - 0.5, YELLOW), L(offp(GZ, 0.0, -0.8), "WHILE SAMPLING RUNS", W("p54", "sampling"), WHITE)])
a, b = b, W("p54", "riga")
R("c6-elsewhere", a, b, [([24.6, 56.9], 620), ([25.0, 56.9], 480)], "SIMULATION", highlight=HB, **DAY,
  countryLabels=[cl(LATVIA, "LATVIA", BLUE)],
  labels=[L([23.3, 56.9], "POWER STAYS ON", W("p54", "power"), WHITE), L([26.3, 56.9], "PHONES WORK", W("p54", "phones"), WHITE), L([24.9, 56.3], "THERE WAS NO BLAST", W("p54", "blast") - 0.7, YELLOW)])
a, b = b, S("p55")
R("c6-riga", a, b, [([25.0, 56.85], 720), ([25.3, 56.9], 600)], "SIMULATION", highlight=HB, legend=LEG, countryLabels=[cl(RUSSIA, "RUSSIA", AMBER)], **DAY,
  cities=[mk(RIGA, "RIGA", color=BLUE, kind="target", size=12), mk(BOG, "THE BOG", color=WHITE, size=9)],
  lines=[ln(BOG, RIGA, a + 0.3, a + 1.6, WHITE, dashed=True)],
  labels=[L(lerp_pt(BOG, RIGA, 0.5), "ABOUT 50 KM", W("p54", "fifty"), YELLOW), L([24.35, 56.72], "UNTOUCHED, WAITING", W("p54", "untouched"), WHITE)])
a, b = S("p55"), W("p55", "who")
G("c6-allies", a, b, [(50, -60, 420), (55, -10, 560), (56, 18, 900)], "SIMULATION", highlight=[{"iso": USA, "color": BLUE}, {"iso": LATVIA, "color": BLUE}], **DAY, source="US NEST, Department of Energy",
  markers=[mk([24.6, 56.8], "SPECIALISTS ASKED FOR", W("p55", "asked") - 0.5, YELLOW, "target", 11), mk(WASH, "SUCH TEAMS EXIST", W("p55", "teams"), BLUE, "base", 10)],
  arcs=[arc(WASH, [24.6, 56.8], W("p55", "american"), W("p55", "american") + 1.5, BLUE, 0.35)])
a, b = b, S("p56")
C("c6-who", a, b, [(BOG, 5.0), (BOG, 3.4)], "SIMULATION", outlines=[BOGO], sites=[{"at": BOG, "color": WHITE}], **DAY,
  labels=[L(offp(BOG, 0.0, 0.5), "WHO HANDLES THE WARHEAD?", a + 0.2, YELLOW), L(offp(BOG, 0.0, -0.6), "NOT SETTLED", W("p55", "settled"), WHITE)])
a, b = S("p56"), W("p56", "an")
C("c6-slow", a, b, [(BOG, 2.4), (BOG, 1.8)], "SIMULATION", outlines=[BOGO], sites=[{"at": BOG, "color": WHITE}], **DAY,
  labels=[L(offp(BOG, 0.0, 0.25), "THE WORK IS SLOW", W("p56", "slow") - 0.5, WHITE)])
a, b = b, W("p56", "until")
CARD("c6-water", "number", a, a + 4.0, "REAL DATA", value="ABOUT 90%", label="WATER IN AN INTACT RAISED BOG", color=BLUE, source="NLWKN (one source)")
C("c6-recover", a + 4.0, b, [(BOG, 4.0), (BOG, 2.8)], "SIMULATION", outlines=[BOGO], sites=[{"at": BOG, "color": WHITE}], **DAY,
  labels=[L(offp(BOG, 0.0, 0.4), "SOFT, WET GROUND", a + 4.1, YELLOW)])
a, b = b, S("p57")
C("c6-intent", a, b, [(BOG, 2.6), (BOG, 6.0)], "SIMULATION", outlines=[BOGO, CORDON], sites=[{"at": BOG, "color": WHITE}], **DAY,
  labels=[L(offp(BOG, 0.0, 0.5), "REACH IT, EXAMINE IT", W("p56", "reach"), WHITE), L(offp(BOG, 0.0, -0.6), "INTENT: STILL OPEN", W("p56", "question"), YELLOW)])
a, b = S("p57"), W("p57", "a", 1)
G("c6-capitals", a, b, [(50, -5, 1100), (54, 14, 1500)], "SIMULATION", highlight=[{"iso": LATVIA, "color": BLUE}], **DAY,
  markers=[mk(LONDON, "LONDON", a + 0.2, BLUE), mk(BRUSSELS, "CONSULTATIONS GO ON", W("p57", "consultations"), YELLOW, "target", 10), mk(WARSAW, "WARSAW", a + 1.0, BLUE)])
a, b = b, W("p57", "no")
R("c6-proof", a, b, [([18.0, 55.0], 2100), ([22.0, 56.0], 1300)], "SIMULATION", highlight=HB, legend=LEG, **DAY,
  cities=[mk(BOG, "THE OBJECT", color=WHITE, kind="target", size=10)],
  labels=[L([17.0, 57.8], "IS AN ATTEMPT AN ATTACK?", W("p57", "argue") - 0.3, YELLOW), L([23.0, 54.2], "FIRST: PROOF", W("p57", "proof"), WHITE)])
a, b = b, S("p58")
CARD("c6-reply", "stamp", a, a + 3.0, "SIMULATION", text="NO REPLY CHOSEN", line="AND NONE RULED OUT", color=YELLOW)
R("c6-open", a + 3.0, b, [([20.0, 56.0], 1500), ([23.0, 56.4], 1150)], "SIMULATION", highlight=HB, legend=LEG, **DAY)
a, b = S("p58"), W("p58", "whether")
R("c6-nothing", a, b, [([24.8, 56.6], 750), ([25.4, 56.73], 600)], "SIMULATION", highlight=HB, legend=LEG, countryLabels=[cl(RUSSIA, "RUSSIA", AMBER)], **DAY,
  cities=[mk(BOG, "THE BOG", color=WHITE, kind="target", size=11), mk(RIGA, "RIGA", a + 0.6)],
  labels=[L([24.45, 57.05], "NOTHING HAS EXPLODED", W("p58", "nothing"), YELLOW)])
a, b = b, W("p58", "the", 3)
R("c6-judge", a, b, [([13.0, 53.5], 2900), ([14.0, 54.0], 2400)], "SIMULATION", highlight=HB, **DAY,
  cities=[mk(BRUSSELS, "ALLIES JUDGE TOGETHER", W("p58", "allies"), BLUE, "target", 11), mk([24.6, 56.9], "LATVIA", color=BLUE, size=10)],
  lines=[ln([24.6, 56.9], BRUSSELS, a + 0.2, a + 1.6, BLUE, width=4)],
  labels=[L([16.0, 57.5], "NOT YET SAID", W("p58", "yet") - 0.6, YELLOW)])
a, b = b, S("p59")
C("c6-peat", a, b, [(BOG, 3.6), (BOG, 2.2)], "SIMULATION", outlines=[BOGO], sites=[{"at": BOG, "color": WHITE}], **DAY,
  labels=[L(offp(BOG, 0.0, 0.3), "THE ANSWER IS IN THE PEAT", a + 0.2, YELLOW)])

add(id="end", type="endslate", start=round(S("p59"), 3), end=END, tag="", title="Russia's submarines in the Barents Sea", line="And the first nuclear step in the Arctic.")

# ------------------------------------------------------------------ output
shots.sort(key=lambda s: s["start"])


def merc(lat):
    return math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


def unmerc(y):
    return math.degrees(2 * math.atan(math.exp(y)) - math.pi / 2)


def keep_inside(s):
    """move each free text label so it sits inside the safe box of every camera key it is on screen for"""
    ks = s["camera"]
    for it in s.get("labels", []):
        t, until = it.get("t", 0), it.get("until", 1e9)
        hw = len(it["text"]) * 8.5 + 90
        xlo, xhi, ylo, yhi = -1e9, 1e9, -1e9, 1e9
        for i, k in enumerate(ks):
            if (i < len(ks) - 1 and ks[i + 1]["t"] <= t) or k["t"] >= until + 4:
                continue
            lon, lat = k["center"]
            dpp = k["widthKm"] / 1920 / (111.32 * math.cos(math.radians(lat)))   # degrees of longitude per pixel
            mpp = math.radians(dpp)
            xlo, xhi = max(xlo, lon + (hw - 960) * dpp), min(xhi, lon + (960 - hw) * dpp)
            ylo, yhi = max(ylo, merc(lat) - (850 - 540) * mpp), min(yhi, merc(lat) + (540 - 210) * mpp)
        if xlo > xhi or ylo > yhi:
            print("NOFIT", s["id"], it["text"])
            continue
        it["at"] = [round(min(max(it["at"][0], xlo), xhi), 5), round(unmerc(min(max(merc(it["at"][1]), ylo), yhi)), 5)]


for s in shots:
    if s["type"] in ("region", "city"):
        keep_inside(s)
# story clock: a shot sharing a minute with the one before carries on from where that one stopped
ticked = 0.0
for s in shots:
    if str(s.get("clock", "")).startswith("T+"):
        m, sec = s["clock"][2:].split(":")
        t0 = math.ceil(max(int(m) * 60 + int(sec), ticked))
        s["clock"] = f"T+{t0 // 60:02d}:{t0 % 60:02d}"
        ticked = t0 + (s["end"] - s["start"])
# Shorts only (vertical 1080x1920). The long video ignores the "short" key; all times here are shot-local.
# City widths are multiplied by 0.8 in the vertical cut; map text must sit between y 548 and 1150.
BYID = {s["id"]: s for s in shots}
CARDKEYS = dict.fromkeys(("title", "lines", "tracks", "big", "bigColor", "footer"))   # None removes a radar card key


def loc(sid, at):
    return round(max(0.0, at - BYID[sid]["start"]), 2)


def short(sid, **kw):
    BYID[sid].setdefault("short", {}).update(kw)


def keys(sid, *views):
    d = BYID[sid]["end"] - BYID[sid]["start"]
    ks = [{"t": round(d * i / (len(views) - 1), 2), "center": c, "widthKm": w} for i, (c, w) in enumerate(views)]
    return {"view": {"center": views[0][0], "widthKm": views[0][1]}, "camera": ks}


def texts(sid):
    """the shot's own labels by text, to reuse their timing"""
    return {x["text"]: x for x in BYID[sid].get("labels", [])}


def card_to_bog(sid, width, labels, **kw):
    short(sid, type="city", city="lielvarde", gz=GZ, rings=[], outlines=[BOGO], sites=[{"at": BOG, "color": WHITE}],
          labels=labels, **keys(sid, (BOG, width[0]), (BOG, width[1])), **CARDKEYS, **kw)


# close bog views: the REMBATE label lands on the bog polygon, so drop it and move the lower caption clear
for sid in ("c1-looks", "c1-weak", "c4-noflash"):
    short(sid, labels=[dict(x, at=offp(BOG, 0.0, -1.5)) if x["at"][1] < BOG[1] else x
                       for x in BYID[sid]["labels"] if x["text"] != "REMBATE"])

# s1 --------------------------------------------------------------
t = texts("c4-police")
short("c4-police", labels=[L(offp(BOG, 0.0, 0.75), "04:30: POLICE AND SOLDIERS", color=BLUE), L(offp(BOG, 0.0, 0.2), "SMALL BOG"),
                           L(offp(BOG, 0.0, -0.75), "NOBODY WALKS IN", t["NOBODY WALKS IN"].get("t"), YELLOW)])
t = texts("c4-crater")
short("c4-crater", labels=[L(offp(BOG, 0.0, 0.55), "SMALL BOG"),
                           L(offp(BOG, 0.0, -0.55), "04:45: CRATER FOUND", t["04:45: CRATER FOUND"].get("t"), YELLOW),
                           L(offp(BOG, 0.0, 1.75), "CORDON: ABOUT 2 KM", t["CORDON: ABOUT 2 KM"].get("t"))],
      **keys("c4-crater", (BOG, 7.5), (BOG, 8.5), (BOG, 10.0)))
t = texts("c4-road")
short("c4-road", sites=BYID["c4-road"]["sites"] + [{"at": LVTOWN, "color": WHITE}],
      labels=[t["REMBATE CLEARED"], t["ROAD FROM OGRESGALS SHUT"],
              L(offp(LVTOWN, -2.0, 0.45), "TO LIELVARDE: CLOSED", t["TO LIELVARDE: CLOSED"].get("t"))],
      **keys("c4-road", ([24.775, 56.758], 20.0), ([24.775, 56.757], 21.0)))
short("c4-noblast", labels=[L(offp(BOG, 0.0, 0.75), "NO EXPLOSION SEEN", texts("c4-noblast")["NO EXPLOSION SEEN"].get("t")),
                            L(offp(BOG, 0.0, -0.55), "SMALL BOG")],
      **keys("c4-noblast", (BOG, 8.2), (BOG, 7.6)))
card_to_bog("c4-verdict", (7.0, 4.5), [L(offp(BOG, 0.0, 0.7), "05:12: ONE HOUR IN"), L(offp(BOG, 0.0, 0.25), "OBJECT IN THE BOG", 1.0),
                                       L(offp(BOG, 0.0, -0.7), "NO DETONATION", 2.2, YELLOW)], **FIX("05:12"))

# the drone map: only Riga as a reference place
short("c4-drone", cities=[mk(RIGA, "RIGA", color=MUTED, size=5)])

# s1, s2 region maps: no legend (it sits under the Shorts overlay), countries named in the middle band ------------
RU_K = L([21.55, 54.95], "RUSSIA", color=AMBER)      # on the Kaliningrad region
LV = L([25.9, 57.1], "LATVIA", color=BLUE)
RIGA_M = mk(RIGA, "RIGA", color=MUTED, size=5)
short("c4-radar", legend=[], cities=[mk(LAUNCH, "LAUNCH", color=AMBER, kind="base", size=9), RIGA_M],
      labels=[RU_K, LV] + BYID["c4-radar"]["labels"], **keys("c4-radar", ([23.4, 55.8], 700), ([23.7, 55.9], 620)))
short("c4-sameline", legend=[], cities=[RIGA_M], labels=[RU_K, LV] + BYID["c4-sameline"]["labels"],
      **keys("c4-sameline", ([23.5, 55.8], 620), ([23.4, 55.8], 560)))
short("c4-ends", legend=[], countryLabels=[], cities=BYID["c4-ends"]["cities"][:1] + [RIGA_M],
      labels=[RU_K, L([26.2, 57.15], "LATVIA", color=BLUE)], **keys("c4-ends", ([23.8, 56.1], 650), ([24.2, 56.25], 580)))
short("c4-alike", legend=[], countryLabels=[], cities=BYID["c4-alike"]["cities"][:1] + [RIGA_M],
      labels=BYID["c4-alike"]["labels"] + [L([28.5, 57.0], "RUSSIA", color=AMBER), L([26.2, 57.35], "LATVIA", color=BLUE)])
short("c4-attempt", legend=[], cities=BYID["c4-attempt"]["cities"][:1] + [RIGA_M],
      labels=BYID["c4-attempt"]["labels"] + [RU_K, LV])
card_to_bog("c4-two", (6.0, 4.5), [L(offp(BOG, 0.0, 1.2), "TWO EXPLANATIONS", color=YELLOW),
                                   L(offp(BOG, 0.0, 0.75), "CONVENTIONAL, FAILED?", 1.4, ORANGE),
                                   L(offp(BOG, 0.0, -0.7), "NUCLEAR, FAILED?", 2.2, RED)])


# s3 --------------------------------------------------------------
def unproject(cam, x, y, r):
    """lon/lat under screen point (x, y) of a vertical globe of radius r centred on cam (lat, lon)"""
    vx, vy = (x - 540) / r, (960 - y) / r
    vz = math.sqrt(max(0.0, 1 - vx * vx - vy * vy))
    p0 = math.radians(cam[0])
    lat = math.asin(vy * math.cos(p0) + vz * math.sin(p0))
    lon = cam[1] + math.degrees(math.atan2(vx, vz * math.cos(p0) - vy * math.sin(p0)))
    return [round((lon + 180) % 360 - 180, 3), round(math.degrees(lat), 3)]


def tag(cam, r, y, text, t=None, color=WHITE):
    """a text-only globe marker (size 0: no dot on the ground), centred on the screen at height y"""
    w = len(text) * 23.1 + 26                 # 36 px mono plate
    return mk(unproject(cam, 540 - w / 2 - 24, y + 20, r), text, t, color, size=0)


def globe(sid, cam0, cam1, r, **kw):
    d = BYID[sid]["end"] - BYID[sid]["start"]
    short(sid, type="globe", sun=SUN, camera=[{"t": 0, "lat": cam0[0], "lon": cam0[1], "scale": r},
                                              {"t": round(d, 2), "lat": cam1[0], "lon": cam1[1], "scale": r * 1.03}], **kw)


# the flash card becomes the Earth with a two-peak flash on an unnamed ocean point, visible on frame 0
C0 = (35, -35)
FP = unproject(C0, 540, 960, 430)
globe("c1-flashcard", C0, (35, -31), 430,
      markers=[tag(C0, 430, 640, "ILLUSTRATION: A BURST"), tag(C0, 430, 1100, "TWO FLASHES OF LIGHT", 0.6, YELLOW)],
      flashes=[{"at": FP, "t": 0.0, "radius": 150, "hold": 1.2}, {"at": FP, "t": 1.4, "radius": 230, "hold": 2.6}], **CARDKEYS)
globe("c1-hide", C0, (35, -29), 430, markers=[tag(C0, 430, 1080, "HARD TO HIDE", color=YELLOW)],
      flashes=[{"at": FP, "t": 0.2, "radius": 110, "hold": 2.6}])
C1 = (20, -40)
gp = BYID["c1-gps"]
gd = gp["end"] - gp["start"]
tm = {m.get("label"): m.get("t") for m in gp["markers"]}
globe("c1-gps", C1, (20, -28), 350, highlight=[{"iso": USA, "color": BLUE}],
      markers=[tag(C1, 350, 665, "20,000 KM UP", tm["ABOUT 20,000 KM UP"], YELLOW),
               tag(C1, 350, 770, "US SENSORS ON GPS", tm["ON GPS SATELLITES"], BLUE),
               tag(C1, 350, 990, "WHOLE GLOBE", tm["WHOLE GLOBE"]),
               tag(C1, 350, 1090, "AROUND THE CLOCK", tm["AROUND THE CLOCK"])],
      # the lofted orbit: drawn slowly, so its bright head stays near the top of the orbit
      arcs=[arc([-110.0, 62.0], [40.0, 62.0], -14.0, gd + 9.0, BLUE, 0.5, 7)])
C2 = (30, 10)
d_ims = lambda w: loc("c1-ims", w)
globe("c1-ims", C2, (30, 18), 450,
      markers=[tag(C2, 450, 620, "LISTENING STATIONS", color=YELLOW),
               tag(C2, 450, 730, "ROCK: SEISMIC", d_ims(W("p10", "rock"))),
               tag(C2, 450, 850, "WATER: SOUND", d_ims(W("p10", "water"))),
               tag(C2, 450, 970, "AIR: INFRASOUND", d_ims(W("p10", "air"))),
               tag(C2, 450, 1090, "DUST: RADIOACTIVE", 3.2)], **CARDKEYS)
booms = sorted(round(s["start"] + s["flashT"], 2) for s in shots if s.get("flashT") is not None)
b0 = round(min(FL - 0.3, W("p01", "simulation") - 0.3), 2)
episode = {"slug": EP.name, "fps": 60, "width": 1920, "height": 1080, "durationSeconds": END,
           "banner": {"start": b0, "end": round(b0 + 3.5, 2), "line": "THE FLASH SHOWN DOES NOT HAPPEN"},
           "musicPlan": [
               {"src": "bed_tense.mp3", "from": 0, "to": S("p05") + 1, "loop": [3, 92], "gain_db": -14},
               {"src": "bed.mp3", "from": S("p05") - 1, "to": S("p19") + 1, "loop": [2, 174], "gain_db": -17},
               {"src": "bed_tense.mp3", "from": S("p19") - 1, "to": END, "loop": [3, 92], "gain_db": -14},
           ],
           "sfxPlan": [{"src": "impact.mp3", "t": round(s["start"] + 0.15, 2), "gain_db": -9} for s in shots if s["type"] == "chapter"]
                    + [{"src": "whoosh.mp3", "t": round(max(0, s["start"] - 0.4), 2), "gain_db": -14} for s in shots if s["type"] == "stamp"]
                    + [{"src": "radar.mp3", "t": round(s["start"] + 0.1, 2), "gain_db": -14} for s in shots if s["type"] == "radar"]
                    + [{"src": "boom.mp3", "t": t, "gain_db": -4} for t in booms],
           "attribution": "Maps: Natural Earth (public domain); OpenStreetMap contributors (ODbL) via OpenFreeMap and OpenMapTiles. Imagery: NASA Blue Marble and Black Marble. Narration: AI-generated.",
           "shots": shots}
(EP / "episode.json").write_text(json.dumps(episode, indent=1, ensure_ascii=False), encoding="utf-8")
prev = 0
for s in shots:
    flag = "" if abs(s["start"] - prev) < 0.01 else f"  <-- gap/overlap {s['start'] - prev:+.2f}"
    dur = s["end"] - s["start"]
    flag += "  <-- SHORT" if dur < 1.2 else ""
    flag += "  <-- LONG" if dur > (8 if s["start"] < 90 else 12) and s["type"] != "endslate" else ""
    print(f"{s['id']:16} {s['type']:9} {s['start']:7.1f} {s['end']:7.1f} {dur:5.1f}{flag}")
    prev = s["end"]
print(len(shots), "shots,", END, "s")
