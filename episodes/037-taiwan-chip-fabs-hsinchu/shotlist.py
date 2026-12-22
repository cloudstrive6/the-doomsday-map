"""Director pass for episode 037: one simulated 8 kt air burst over Hsinchu Science Park, then the supply chain.
Payoff first: the glider closes on Hsinchu, the flash lands on the word "flash" (about 4 s) under the banner.
Colours: China amber, Taiwan teal, US and allies blue, red only for strikes and SIMULATION, white neutral, yellow highlights.
Clocks are relative or local time of day; no scenario date is ever shown. No fallout plume anywhere.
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
ST = sc["strikes"][0]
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
GZ = [ST["target_lon"], ST["target_lat"]]
LAUNCH = [ST["launch_lon"], ST["launch_lat"]]
PINGTAN = [119.79, 25.50]
TAIPEI = [121.565, 25.035]
HCITY = [120.969, 24.807]
HQ = [121.013, 24.773]
FAB20 = [121.003, 24.764]
BAOSHAN = [121.045, 24.728]
TAICHUNG = [120.61, 24.21]
TAINAN = [120.27, 23.10]
KAOH = [120.31, 22.72]
ISLAND = [120.9, 23.75]
STRAIT = [119.6, 24.6]
KEELUNG = [121.75, 25.16]
QUAKE = [120.82, 23.86]
KUMAMOTO = [130.75, 32.88]
SAMSUNG = [127.05, 37.21]
PHOENIX = [-112.07, 33.45]
CUPERTINO = [-122.03, 37.32]
DETROIT = [-83.05, 42.33]
STUTTGART = [9.18, 48.78]
DRESDEN = [13.74, 51.05]
ASML = [5.40, 51.41]
AUSTIN = [-97.74, 30.27]
BEIJING = [116.4, 39.9]
WASH = [-77.04, 38.9]
NAGASAKI = [129.87, 32.75]
TW, CN, US = "158", "156", "840"

shots = []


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


def mk(at, label=None, t=None, color=WHITE, kind="dot", size=7):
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


def rg(at, km, t, color=WHITE, label=None, dashed=False):
    d = {"at": at, "km": km, "color": color, "t": t, "dashed": dashed}
    if label:
        d["label"] = label
    return d


def circ(c, km, n=40):
    return [offp(c, km * math.cos(2 * math.pi * i / n), km * math.sin(2 * math.pi * i / n)) for i in range(n)]


def zn(points, t, color=RED, label=None, fill=0.16, pulse=True):
    d = {"points": points, "color": color, "t": t, "fillOpacity": fill, "strokeWidth": 2.4, "solid": True, "pulse": pulse}
    if label:
        d["label"] = label
    return d


def ship(path, t0, t1, kind="cargo", label=None, size=11, t=None):
    d = {"path": path, "t0": t0, "t1": t1, "kind": kind, "size": size}
    if kind == "pla":
        d["color"] = AMBER
    if kind == "us":
        d["color"] = BLUE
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


HLTW = [hl(TW, TEAL, 0.18), hl(CN, AMBER, 0.10)]
LEG = [{"text": "CHINA", "color": AMBER}, {"text": "TAIWAN", "color": TEAL}]


def localise(kw, a, b):
    dur = b - a

    def rel(t):
        return round(max(0.0, t - a), 2)

    out = {}
    for key, items in kw.items():
        if key in ("labels", "cities", "sites", "rings", "zones", "markers", "ships"):
            res = []
            for it in items:
                it = dict(it)
                if "t" in it:
                    if it["t"] > b - 1.5:
                        print(f"LATE {key} {it.get('text') or it.get('label')} {it['t']:.1f} in {a:.1f}-{b:.1f}")
                        it["t"] = b - 1.5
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


def R(sid, a, b, cam, tag, **kw):
    ks = keys_for(a, b, cam)
    add(id=sid, type="region", start=round(a, 3), end=round(b, 3), tag=tag,
        view={"center": ks[0]["center"], "widthKm": ks[0]["widthKm"]}, camera=ks, **localise(kw, a, b))


def C(sid, a, b, cam, tag, rings=(), flash=None, gz=GZ, **kw):
    ks = keys_for(a, b, cam)
    rs = []
    for r in rings:
        r = dict(r)
        r["t"] = round(max(-2.0, r["t"] - a), 2)
        rs.append(r)
    # city shots draw no `cities`; named places become `sites` (a solid dot on the point, label right beside it)
    if kw.get("cities"):
        kw["sites"] = [{k: v for k, v in m.items() if k in ("at", "color", "t")} for m in kw.pop("cities")]
    sh = dict(id=sid, type="city", start=round(a, 3), end=round(b, 3), tag=tag, city="hsinchu", gz=gz,
              view={"center": ks[0]["center"], "widthKm": ks[0]["widthKm"]}, camera=ks, rings=rs, **localise(kw, a, b))
    if flash is not None:
        sh["flashT"] = round(flash - a, 2)
    add(**sh)


# Baoshan No. 2 reservoir: the largest OSM water polygon at BAOSHAN, traced in teal
_water = json.load(open(EP.parents[1] / "video" / "public" / "city" / "hsinchu.json", encoding="utf-8"))["water"]
RESERVOIR = max((w for w in _water if abs(sum(p[0] for p in w) / len(w) - BAOSHAN[0]) < 0.02
                 and abs(sum(p[1] for p in w) / len(w) - BAOSHAN[1]) < 0.01), key=len)
RES_OUT = [{"points": RESERVOIR, "color": TEAL}]


def G(sid, a, b, cam, tag, **kw):
    n = len(cam) - 1
    ks = [{"t": round((b - a) * i / n, 2), "lat": la, "lon": lo, "scale": s} for i, (la, lo, s) in enumerate(cam)]
    add(id=sid, type="globe", start=round(a, 3), end=round(b, 3), tag=tag, sun=SUN, camera=ks, **localise(kw, a, b))


def CARD(sid, kind, a, b, tag, **kw):
    assert b - a <= 4.7, (sid, b - a)
    add(id=sid, type=kind, start=round(a, 3), end=round(b, 3), tag=tag, **kw)


def chapter(sid, a, kicker, title, tag):
    CARD(sid, "chapter", a, a + 3.4, tag, kicker=kicker, title=title)
    return round(a + 3.4, 3)


def ring(key, t):
    d = {"fire": {"km": FX["fireball_km"], "label": "FIREBALL", "color": WHITE, "angle": 300},
         "p20": {"km": FX["psi20_km"], "label": "20 PSI", "color": ORANGE, "angle": 55},
         "p5": {"km": FX["psi5_km"], "label": "5 PSI", "color": RED, "angle": 75},
         "b": {"km": FX["thermal3_km"], "label": "BURNS", "color": AMBER, "angle": 140},
         "p1": {"km": FX["psi1_km"], "label": "WINDOWS", "color": YELLOW, "angle": 225}}[key]
    return dict(d, t=t)


def mmss(s):
    s = int(round(max(0, s)))
    return f"{s // 60:02d}:{s % 60:02d}"


def FIX(clock, label):
    return {"clock": clock, "clockLabel": label, "clockRate": 0}


END = round(max(w["end"] for w in WORDS if not w["word"].startswith("[")) + 10, 2)
FLASH_T = W("p01", "flash")

# ================================================================== cold open (payoff first)
R("open-in", 0.0, FLASH_T, [([119.6, 25.0], 650), ([120.6, 24.85], 260)], "SIMULATION",
  highlight=HLTW, legend=LEG, **FIX("03:46", "HSINCHU, TAIWAN"),
  cities=[mk(GZ, "HSINCHU CHIP PARK", color=RED, kind="target", size=10), mk(TAIPEI, "TAIPEI", color=TEAL)],
  lines=[ln(LAUNCH, lerp_pt(LAUNCH, GZ, 0.55), 0.0, 0.05, RED), ln(lerp_pt(LAUNCH, GZ, 0.55), GZ, 0.1, FLASH_T - 0.05, RED)],
  ships=[ship([lerp_pt(LAUNCH, GZ, 0.55), GZ], 0.1, FLASH_T - 0.05, "pla", size=14)])
C("open-flash", FLASH_T, S("p02"), [(GZ, 6.0), (GZ, 10.5), (GZ, 17.0)], "SIMULATION", flash=FLASH_T + 0.1, **FIX("03:46", "HSINCHU, TAIWAN"),
  rings=[ring("fire", FLASH_T + 0.5), ring("p5", FLASH_T + 1.2), ring("p1", FLASH_T + 2.6)],
  labels=[L(offp(GZ, -2.6, 2.2), "HSINCHU SCIENCE PARK", FLASH_T + 0.9), L(offp(GZ, 2.4, -2.6), "NOT REAL: SIMULATION", W("p01", "simulation"), RED)])

a, b = S("p02"), W("p02", "heading")
R("open-launch", a, b, [(LAUNCH, 420), ([118.6, 25.55], 620)], "SIMULATION", highlight=HLTW, legend=LEG, **FIX("T-06:00", "SIX MINUTES EARLIER"),
  cities=[mk(LAUNCH, "SOUTHERN CHINA (SIM LAUNCH)", color=AMBER, kind="base", size=9), mk(GZ, "HSINCHU", W("p02", "leaves"), RED, "target", 9)],
  lines=[ln(LAUNCH, lerp_pt(LAUNCH, GZ, 0.3), W("p02", "one"), b, RED)],
  ships=[ship([LAUNCH, lerp_pt(LAUNCH, GZ, 0.3)], W("p02", "one"), b, "pla", "ONE MISSILE", 14, W("p02", "one"))])
a, b = b, S("p03")
R("open-arrive", a, b, [([118.9, 25.4], 560), ([120.7, 24.9], 280)], "SIMULATION", highlight=HLTW, legend=LEG, **FIX("T-04:30", "SIMULATION"),
  cities=[mk(GZ, "HSINCHU", color=RED, kind="target", size=10), mk(TAIPEI, "TAIPEI", W("p02", "supply"), TEAL)],
  lines=[ln(LAUNCH, lerp_pt(LAUNCH, GZ, 0.3), a - 1, a, RED), ln(lerp_pt(LAUNCH, GZ, 0.3), lerp_pt(LAUNCH, GZ, 0.85), a, b, RED)],
  ships=[ship([lerp_pt(LAUNCH, GZ, 0.3), lerp_pt(LAUNCH, GZ, 0.85)], a, b, "pla", size=14)],
  labels=[L([120.6, 24.35], "WHERE MANY CHIPS ARE MADE", W("p02", "computer"), YELLOW)])
a, b = S("p03"), W("p03", "so")
G("open-world", a, b, [(30, 160, 430), (35, 200, 520)], "SIMULATION", highlight=[{"iso": TW, "color": TEAL}],
  markers=[mk([121.0, 24.8], "TAIWAN", color=TEAL, size=9), mk(CUPERTINO, "PHONES", W("p03", "phones"), WHITE), mk(DETROIT, "CARS", W("p03", "cars"), WHITE),
           mk([-122.3, 47.6], "AI", W("p03", "artificial"), YELLOW)],
  arcs=[{"from": [121.0, 24.8], "to": CUPERTINO, "t0": W("p03", "phones") - 0.3, "t1": W("p03", "phones") + 1.4, "color": TEAL, "width": 3, "loft": 0.25},
        {"from": [121.0, 24.8], "to": DETROIT, "t0": W("p03", "cars") - 0.3, "t1": W("p03", "cars") + 1.6, "color": TEAL, "width": 3, "loft": 0.35},
        {"from": [121.0, 24.8], "to": [-122.3, 47.6], "t0": W("p03", "artificial"), "t1": b - 0.4, "color": TEAL, "width": 3, "loft": 0.2}])
a, b = b, S("p04")
G("open-question", a, b, [(35, 80, 420), (30, 118, 800)], "SIMULATION", highlight=[{"iso": TW, "color": TEAL}],
  markers=[mk([121.0, 24.8], "IF THIS SUPPLY STOPS", color=RED, size=10), mk(STUTTGART, "HOW LONG?", W("p03", "how"), YELLOW, size=9),
           mk(SAMSUNG, "UNTIL THE WORLD RUNS SHORT?", W("p03", "until"), YELLOW)],
  arcs=[{"from": [121.0, 24.8], "to": STUTTGART, "t0": a, "t1": b - 0.5, "color": RED, "width": 3, "loft": 0.3}])

# ================================================================== chapter 01: where the chips come from [REAL DATA]
a = chapter("c1-card", S("p04"), "CHAPTER 01", "Where the chips come from", "REAL DATA")
b = W("p04", "about")
C("c1-water", a, b, [([121.038, 24.742], 13), ([121.048, 24.734], 9), ([121.053, 24.7315], 7.0)], "REAL DATA", gz=BAOSHAN, outlines=RES_OUT, **FIX("SPRING 2021", "DROUGHT"),
  labels=[L(offp(BAOSHAN, 0.2, 1.0), "BAOSHAN NO. 2 RESERVOIR", W("p04", "one") - 0.4, TEAL), L(offp(BAOSHAN, -2.0, 1.4), "CHIP PARK: NORTH-WEST", W("p04", "chip"), WHITE),
          L(offp(BAOSHAN, -1.8, -1.3), "TRUCKS CARRIED WATER", W("p04", "carried"), YELLOW)])
a, b = b, S("p05")
CARD("c1-seven", "number", a, b, "REAL DATA", value="7%", label="HSINCHU RESERVOIR LEVEL, APRIL 2021", sub="about seven percent full", color=TEAL, source="BBC; The Register, 2021")
a, b = S("p05"), W("p05", "power")
C("c1-need", a, b, [(HQ, 5.0), (GZ, 9.0)], "REAL DATA", gz=HQ,
  labels=[L(offp(HQ, -0.6, 0.5), "CHIP PLANTS", W("p05", "plants"), WHITE), L(offp(GZ, 0.8, -1.2), "WHAT THEY NEED", W("p05", "need"), YELLOW)])
a, b = b, W("p05", "by")
C("c1-need2", a, b, [([121.044, 24.737], 11.0), ([121.053, 24.7315], 8.0)], "REAL DATA", gz=BAOSHAN, outlines=RES_OUT,
  labels=[L(offp(BAOSHAN, -1.4, 1.6), "STEADY POWER", None, YELLOW), L(offp(BAOSHAN, 0.2, 1.0), "VERY LARGE AMOUNTS OF WATER", W("p05", "large"), TEAL)])
a, b = b, W("p05", "eight")
R("c1-grid", a, b, [([121.0, 24.3], 700), ([120.9, 24.1], 440)], "REAL DATA", highlight=[hl(TW, TEAL, 0.18)],
  countryLabels=[cl(TW, "TAIWAN", TEAL)], cities=[mk(GZ, "TSMC, HSINCHU", color=TEAL, size=9)],
  labels=[L([121.0, 23.45], "TSMC: ABOUT 8% OF POWER, 2023", W("p05", "estimate"), WHITE)],
  ships=[ship([[118.5, 22.0], [121.5, 21.0]], a, b + 4, "cargo")])
a, b = b, a + 7.2 if False else S("p06") - 0.6
CARD("c1-eight", "number", a, b, "REAL DATA", value="ABOUT 8%", label="OF TAIWAN'S ELECTRICITY WENT TO TSMC", sub="one estimate, 2023", color=TEAL, source="S&P Global via TrendForce")
a, b = b, W("p06", "hsinchu")
C("c1-flash-park", a, b, [(GZ, 16.0), (GZ, 7.0)], "REAL DATA",
  labels=[L(GZ, "THE PARK UNDER OUR FLASH", W("p06", "flash"), YELLOW)],
  cities=[mk(GZ, None, color=RED, kind="target", size=12)])
a, b = b, W("p06", "with")
R("c1-taipei", a, b, [([121.2, 24.8], 320), ([121.3, 24.95], 190)], "REAL DATA", highlight=[hl(TW, TEAL, 0.18)],
  cities=[mk(GZ, "HSINCHU SCIENCE PARK", color=TEAL, kind="target", size=10), mk(TAIPEI, "TAIPEI", W("p06", "south"), WHITE, size=9)],
  lines=[ln(GZ, TAIPEI, W("p06", "hour's"), W("p06", "south") + 0.8, YELLOW, dashed=True)],
  labels=[L([121.65, 24.65], "ABOUT AN HOUR'S DRIVE", W("p06", "drive"), YELLOW)])
a, b = b, S("p07")
C("c1-500", a, b, [(GZ, 12.0), (GZ, 6.0)], "REAL DATA", labels=[L(offp(GZ, -1.2, 0.9), "ROUGHLY 500 TECH COMPANIES", W("p06", "five"), YELLOW),
                                                                  L(offp(GZ, 1.0, -0.9), "ONE PARK", W("p06", "technology"))])
a, b = S("p07"), W("p07", "research")
C("c1-tsmc", a, b, [(HQ, 7.0), (HQ, 4.2), (HQ, 3.0)], "REAL DATA", gz=HQ, cities=[mk(HQ, None, color=TEAL)],
  labels=[L(HQ, "TSMC HEADQUARTERS", W("p07", "headquarters"), TEAL), L(offp(HQ, -0.9, 0.55), "WORLD'S BIGGEST CONTRACT CHIPMAKER", W("p07", "biggest"), WHITE)])
a, b = b, W("p07", "newest") + 0.9
C("c1-tsmc2", a, b, [(HQ, 9.0), (GZ, 13.0)], "REAL DATA",
  labels=[L(offp(GZ, 0.0, -2.2), "ALSO IN THIS PARK: TSMC R&D CENTRE", None, TEAL)])
a, b = b, W("p07", "and", 2)
C("c1-2nm", a, b, [(FAB20, 3.0), (FAB20, 5.5)], "REAL DATA", gz=FAB20, cities=[mk(FAB20, None, color=TEAL)],
  labels=[L(FAB20, "FAB 20: 2 NANOMETRES", W("p07", "two"), YELLOW), L(offp(FAB20, -0.7, 0.55), "NEWEST PROCESS", a + 0.3)])
a, b = b, S("p08")
R("c1-kaoh", a, b, [([120.8, 23.9], 520), ([120.7, 23.8], 500)], "REAL DATA", highlight=[hl(TW, TEAL, 0.18)],
  cities=[mk(GZ, "HSINCHU", color=TEAL, size=9), mk(KAOH, "KAOHSIUNG: 2 NM TOO", W("p07", "city"), TEAL, "target", 10)],
  lines=[ln(GZ, KAOH, a, a + 1.6, YELLOW, dashed=True)])
a, b = S("p08"), W("p08", "estimates")
R("c1-most", a, b, [(ISLAND, 800), (ISLAND, 480)], "REAL DATA", highlight=[hl(TW, TEAL, 0.25)], countryLabels=[cl(TW, "TAIWAN", TEAL)],
  labels=[L([123.4, 22.6], "MOST OF THE MOST ADVANCED CHIPS", W("p08", "most", 2), YELLOW), L([118.6, 22.4], "BY MOST COUNTS", a + 0.2)],
  ships=[ship([[120.0, 22.0], [124.0, 20.5]], a, b + 2, "cargo"), ship([[121.9, 25.3], [125.5, 27.0]], a + 1, b + 2, "cargo")])
a, b = b, a + 4.6 if False else W("p08", "that")
CARD("c1-bars", "bars", W("p08", "estimates"), W("p08", "that") - 1.1, "REAL DATA", title="TAIWAN'S SHARE OF ADVANCED CHIPS",
     sub="different definitions and years", source="SIA and BCG; Bloomberg Economics",
     bars=[{"label": "SIA/BCG, 2019 DATA", "value": 92, "display": "92%", "color": TEAL}, {"label": "SIA/BCG, 2022 DATA", "value": 69, "display": "69%", "color": TEAL},
           {"label": "BLOOMBERG, 2026", "value": 62, "display": "62%", "color": TEAL}])
a, b = W("p08", "that") - 1.1, S("p09")
G("c1-phones", a, b, [(25, 135, 650), (30, 175, 520)], "REAL DATA", highlight=[{"iso": TW, "color": TEAL}],
  markers=[mk([121.0, 24.8], "TAIWAN", color=TEAL, size=10), mk(CUPERTINO, "MOST HIGH-END PHONE CHIPS", W("p08", "most", 3), YELLOW)],
  arcs=[{"from": [121.0, 24.8], "to": CUPERTINO, "t0": a + 0.2, "t1": b - 0.6, "color": TEAL, "width": 3, "loft": 0.3}])
a, b = S("p09"), W("p09", "also")
G("c1-apple", a, b, [(32, -150, 520), (30, 170, 640)], "REAL DATA", highlight=[{"iso": TW, "color": TEAL}, {"iso": US, "color": BLUE}],
  markers=[mk(CUPERTINO, "APPLE: ITS MOST POWERFUL CHIPS", W("p09", "powerful"), BLUE, size=9), mk([121.0, 24.8], "MADE BY TSMC, MOSTLY HERE", W("p09", "made"), TEAL, size=10)],
  arcs=[{"from": [121.0, 24.8], "to": CUPERTINO, "t0": W("p09", "made"), "t1": b - 0.3, "color": TEAL, "width": 3, "loft": 0.3}])
a, b = b, W("p09", "business")
CARD("c1-seventy", "number", a, b - 1.3, "REAL DATA", value="7 IN 10", label="CONTRACT CHIPMAKING DOLLARS GO TO TSMC", sub="about seven in ten, or more", color=TEAL,
     source="TrendForce, 2026; Bloomberg Economics")
a, b = b - 1.3, S("p10")
G("c1-design", a, b, [(35, 100, 480), (55, 40, 560), (72, -20, 520)], "REAL DATA", highlight=[{"iso": TW, "color": TEAL}],
  markers=[mk([121.0, 24.8], "TSMC BUILDS", color=TEAL, size=10), mk(CUPERTINO, "OTHERS DESIGN", W("p09", "other"), BLUE), mk(STUTTGART, "OTHERS DESIGN", W("p09", "design"), BLUE)],
  arcs=[{"from": STUTTGART, "to": [121.0, 24.8], "t0": a, "t1": a + 2.0, "color": BLUE, "width": 3, "loft": 0.3},
        {"from": CUPERTINO, "to": [121.0, 24.8], "t0": a + 1.5, "t1": b - 0.5, "color": BLUE, "width": 3, "loft": 0.3}])
a, b = S("p10"), W("p10", "but")
R("c1-south", a, b, [(ISLAND, 620), ([120.6, 23.8], 520)], "REAL DATA", highlight=[hl(TW, TEAL, 0.18)],
  cities=[mk(GZ, "HSINCHU", color=TEAL, size=9), mk(TAICHUNG, "TAICHUNG", W("p10", "taichung"), TEAL, "target", 9),
          mk(TAINAN, "TAINAN", W("p10", "tainan"), TEAL, "target", 9), mk(KAOH, "KAOHSIUNG", W("p10", "kaohsiung"), TEAL, "target", 9)],
  labels=[L([122.6, 23.8], "NOT ALL IN HSINCHU", a + 0.3, YELLOW)])
a, b = b, W("p10", "how")
R("c1-routes", a, b, [(ISLAND, 900), (ISLAND, 1500)], "REAL DATA", highlight=[hl(TW, TEAL, 0.2)], countryLabels=[cl(TW, "ONE ISLAND", TEAL)],
  lines=[ln(KAOH, [114.2, 20.5], W("p10", "sea"), b, WHITE, dashed=True), ln(TAIPEI, [129.0, 30.5], W("p10", "air"), b, WHITE, dashed=True)],
  labels=[L([117.3, 20.6], "SEA ROUTES", W("p10", "sea")), L([127.5, 28.8], "AIR ROUTES", W("p10", "air"))],
  ships=[ship([[120.0, 22.3], [114.5, 20.5]], a, b, "cargo"), ship([[123.0, 24.0], [127.0, 22.6]], a, b, "cargo"), ship([[122.0, 25.5], [126.0, 31.0]], a, b, "cargo")])
a, b = b, S("p11")
G("c1-reach", a, b, [(25, 121, 800), (30, 160, 430)], "REAL DATA", highlight=[{"iso": TW, "color": TEAL}],
  markers=[mk([121.0, 24.8], "TROUBLE HERE...", color=TEAL, size=10), mk(CUPERTINO, "...REACHES EVERYONE ELSE?", W("p10", "reach"), YELLOW)],
  arcs=[{"from": [121.0, 24.8], "to": CUPERTINO, "t0": a + 0.3, "t1": b - 0.3, "color": YELLOW, "width": 3, "loft": 0.3}])

# ================================================================== chapter 02: three warnings [REAL HISTORY]
a = chapter("c2-card", S("p11"), "CHAPTER 02", "Three warnings", "REAL HISTORY")
b = W("p11", "china")
R("c2-vote", a, b, [(ISLAND, 900), (ISLAND, 700)], "REAL HISTORY", highlight=HLTW, legend=LEG, **FIX("MARCH 1996", "THE FIRST WARNING"),
  cities=[mk(TAIPEI, "TAIPEI", color=TEAL, size=9)], labels=[L([123.3, 23.6], "FIRST DIRECT PRESIDENTIAL ELECTION", W("p11", "first"), YELLOW)],
  ships=[ship([[124.0, 24.0], [123.0, 21.5]], a, b, "cargo")])
a, b = b, W("p11", "america")
SPN, SPS = [122.15, 25.45], [119.85, 22.45]
R("c2-missiles", a, b, [([119.8, 23.9], 1100), ([120.4, 23.9], 1000)], "REAL HISTORY", highlight=HLTW, legend=LEG, **FIX("MARCH 1996", "MISSILE TESTS"),
  lines=[ln([117.8, 27.0], SPN, W("p11", "fired"), W("p11", "fired") + 2.0, AMBER, dashed=True), ln([116.4, 24.8], SPS, W("p11", "missiles"), W("p11", "missiles") + 2.0, AMBER, dashed=True)],
  zones=[zn(circ(SPN, 40), W("p11", "sea"), AMBER), zn(circ(SPS, 40), W("p11", "off"), AMBER)],
  labels=[L(offp(SPN, 115, 0), "OFF KEELUNG", W("p11", "main"), AMBER), L(offp(SPS, -135, 0), "OFF KAOHSIUNG", W("p11", "ports"), AMBER)])
a, b = b, S("p12")
R("c2-carrier", a, b, [([124.5, 22.5], 1400), ([123.0, 23.7], 1060)], "REAL HISTORY", highlight=HLTW,
  legend=LEG + [{"text": "UNITED STATES", "color": BLUE}], **FIX("MARCH 1996", "US RESPONSE"),
  ships=[ship([[129.0, 19.0], [123.4, 22.8]], a, b, "us", "SECOND CARRIER GROUP", 18), ship([[129.4, 24.5], [124.0, 24.4]], a, b, "us", "CARRIER GROUP", 14)],
  zones=[zn(circ(SPN, 40), a - 0.0, AMBER), zn(circ(SPS, 40), a, AMBER)])
a, b = S("p12"), W("p12", "a")
CARD("c2-1999", "stamp", a, b, "REAL HISTORY", text="21 SEPTEMBER 1999", line="THE CHI-CHI EARTHQUAKE", color=WHITE, source="USGS; contemporary reports")
a, b = b, W("p12", "by")
R("c2-quake", a, b, [(QUAKE, 560), ([120.9, 24.3], 340)], "REAL HISTORY", highlight=[hl(TW, TEAL, 0.18)], **FIX("1999", "EARTHQUAKE"),
  cities=[mk(QUAKE, "EPICENTRE", color=ORANGE, kind="target", size=10), mk(GZ, "HSINCHU SCIENCE PARK", W("p12", "hsinchu's"), TEAL, size=10)],
  rings=[rg(QUAKE, 30, a + 0.4, ORANGE), rg(QUAKE, 65, a + 1.0, ORANGE, dashed=True), rg(QUAKE, 110, a + 1.8, ORANGE, dashed=True)],
  labels=[L([121.4, 24.45], "POWER CUT", W("p12", "power"), YELLOW)])
a, b = b, W("p12", "tsmc")
CARD("c2-price", "number", a, b, "REAL HISTORY", value="$15 TO $16.58", label="MEMORY CHIP SPOT PRICE IN ONE DAY", sub="by one report, 64-megabit chips", color=YELLOW, source="Contemporary trade reports, 1999")
a, b = b, W("p12", "one", 2)
C("c2-six", a, b, [(GZ, 9.0), (GZ, 14.0)], "REAL HISTORY", **FIX("27 SEP 1999", "POWER BACK"),
  labels=[L(offp(GZ, -1.5, 1.2), "TSMC POWER SUPPLY BACK", W("p12", "full"), TEAL), L(offp(GZ, 1.2, -1.2), "SIX DAYS LATER", W("p12", "six"), YELLOW)])
a, b = b, S("p13")
G("c2-felt", a, b, [(24, 121, 900), (30, 160, 420)], "REAL HISTORY", highlight=[{"iso": TW, "color": TEAL}],
  markers=[mk([121.0, 24.8], "ONE PARK GOES DARK", color=ORANGE, size=10), mk(CUPERTINO, "FELT FAR AWAY", W("p12", "felt"), YELLOW)],
  arcs=[{"from": [121.0, 24.8], "to": CUPERTINO, "t0": a + 0.2, "t1": b - 0.4, "color": ORANGE, "width": 3, "loft": 0.3}])
a, b = S("p13"), W("p13", "one")
G("c2-short", a, b, [(25, 115, 700), (35, 60, 480)], "REAL HISTORY", highlight=[{"iso": TW, "color": TEAL}],
  markers=[mk([121.0, 24.8], "2021: CHIP SHORTAGE", color=YELLOW, size=10), mk(STUTTGART, "NOBODY ATTACKED TAIWAN", W("p13", "nobody"), WHITE)],
  arcs=[{"from": [121.0, 24.8], "to": STUTTGART, "t0": a + 0.3, "t1": b - 0.5, "color": MUTED, "width": 2.5, "loft": 0.3}])
a, b = b, W("p13", "seven")
G("c2-cars", a, b, [(40, 20, 520), (42, -70, 560)], "REAL HISTORY", highlight=[{"iso": US, "color": BLUE}],
  markers=[mk(STUTTGART, "CARMAKERS", a + 0.1, WHITE, size=10), mk(DETROIT, "OUTPUT LOST", W("p13", "lost"), YELLOW, size=10)],
  arcs=[{"from": STUTTGART, "to": DETROIT, "t0": a + 0.3, "t1": b - 0.3, "color": YELLOW, "width": 3, "loft": 0.3}])
a, b = b, S("p14")
CARD("c2-77", "number", a, b, "REAL HISTORY", value="7.7 MILLION", label="VEHICLES OF OUTPUT LOST IN 2021", sub="one estimate, worldwide", color=YELLOW,
     countTo=7.7, decimals=1, suffix=" MILLION", source="AlixPartners, 2021")
a, b = S("p14"), W("p14", "typical")
G("c2-survey", a, b, [(40, -60, 450), (39, -85, 750)], "REAL HISTORY", highlight=[{"iso": US, "color": BLUE}],
  markers=[mk(WASH, "US GOVERNMENT SURVEY", W("p14", "government"), BLUE, size=10), mk(CUPERTINO, "THE SCARCEST CHIPS", W("p14", "scarcest"), YELLOW)])
a, b = b, W("p14", "that", 2)
CARD("c2-five", "number", a, b, "REAL HISTORY", value="UNDER 5 DAYS", label="TYPICAL STOCK OF THE SCARCEST CHIPS", sub="buyers who answered, 2021", color=YELLOW,
     source="US Commerce Department survey, 2022")
a, b = b, S("p15")
R("c2-war", a, b, [(ISLAND, 1500), (STRAIT, 700)], "REAL HISTORY", highlight=HLTW, legend=LEG, **FIX("2021", "ONE BAD YEAR, NOT TODAY"),
  labels=[L([123.5, 23.0], "THE NEXT SHOCK: A WAR?", W("p14", "war") - 1.0, YELLOW)],
  ships=[ship([[118.6, 23.2], [119.7, 24.0]], a, b + 2, "pla"), ship([[120.0, 26.3], [121.0, 26.0]], a, b + 2, "pla"), ship([[124.5, 24.5], [123.0, 23.6]], a, b + 2, "cargo")])

# ================================================================== chapter 03: the trigger [SIMULATION]
a = chapter("c3-card", S("p15"), "CHAPTER 03", "The trigger", "SIMULATION")
b = W("p15", "it")
R("c3-war", a, b, [(ISLAND, 1100), (ISLAND, 760)], "SIMULATION", highlight=HLTW, legend=LEG,
  labels=[L([123.6, 24.2], "CONVENTIONAL WAR", W("p15", "war"), RED), L([116.5, 27.5], "IN OUR SIMULATION", a + 0.2, YELLOW)],
  ships=[ship([[117.8, 22.8], [119.5, 23.3]], a, b, "pla"), ship([[120.3, 26.8], [121.6, 26.2]], a, b, "pla"), ship([[123.8, 22.0], [122.6, 23.0]], a, b, "pla")])
a, b = b, S("p16")
RINGSHIPS = [[119.6, 23.7], [120.9, 26.0], [122.9, 25.0], [122.6, 22.6], [120.6, 21.3], [119.3, 22.2]]
R("c3-blockade", a, b, [(ISLAND, 1050), (ISLAND, 1250)], "SIMULATION", highlight=HLTW, legend=LEG,
  zones=[zn(circ(ISLAND, 250), W("p15", "blockade"), AMBER, fill=0.07)],
  ships=[ship([lerp_pt(p, [p[0] + 1.6, p[1] - 0.8], 0), [p[0] + 0.6 * (-1) ** i, p[1] + 0.5 * (-1) ** (i // 2)]], a, b + 1, "pla") for i, p in enumerate(RINGSHIPS)],
  labels=[L([121.0, 20.6], "A BLOCKADE", W("p15", "blockade"), AMBER), L([116.8, 27.6], "GOING BADLY FOR BEIJING", W("p15", "badly"), RED)],
  cities=[mk([116.9, 27.2], None, color=AMBER)])
a, b = S("p16"), W("p16", "ran")
R("c3-csis", a, b, [([122.0, 24.5], 1800), ([121.0, 24.0], 1100)], "REAL DATA", highlight=HLTW, legend=LEG, source="CSIS, The First Battle of the Next War, 2023",
  labels=[L([121.0, 29.0], "CLOSEST WAR GAME: AN INVASION", W("p16", "invasion"), YELLOW), L([126.0, 20.5], "CSIS, WASHINGTON", W("p16", "csis"))],
  lines=[ln([118.3, 24.6], [120.4, 24.4], W("p16", "invasion"), b, AMBER, width=5)],
  ships=[ship([[117.5, 23.0], [119.6, 23.6]], a, b + 1, "pla")])
a, b = b, W("p16", "in", 2)
CARD("c3-24", "number", a, b - 0.2, "REAL DATA", value="24", label="WAR GAMES OF A CHINESE INVASION OF TAIWAN", sub="run by CSIS, Washington", color=AMBER, countTo=24, source="CSIS, 2023")
a, b = b - 0.2, W("p16", "those")
R("c3-losses", a, b, [([121.5, 24.3], 800), ([125.0, 24.0], 1600)], "REAL DATA", highlight=HLTW,
  legend=LEG + [{"text": "US AND ALLIES", "color": BLUE}], source="CSIS, 2023",
  labels=[L([121.0, 27.8], "MOST RUNS: INVASION FAILED", W("p16", "failed"), TEAL), L([128.5, 27.0], "DOZENS OF SHIPS LOST", W("p16", "dozens"), BLUE),
          L([128.5, 19.5], "HUNDREDS OF AIRCRAFT LOST", W("p16", "hundreds"), BLUE),
          L([121.0, 20.0], "TAIWAN'S ECONOMY DEVASTATED", W("p16", "economy"), YELLOW)],
  ships=[ship([[130.0, 24.0], [125.0, 23.5]], a, b + 1, "us", size=15), ship([[131.0, 27.0], [126.0, 25.5]], a, b + 1, "us", size=15), ship([[129.0, 20.0], [124.0, 22.0]], a, b + 1, "us", size=15)])
a, b = b, S("p17")
R("c3-economy", a, b, [([121.0, 24.3], 720), ([121.0, 24.3], 560)], "REAL DATA", highlight=[hl(TW, TEAL, 0.2)], source="CSIS, 2023",
  labels=[L([118.6, 23.5], "WAR GAMES: NO NUCLEAR STRIKE ON HSINCHU", a + 0.2, WHITE), L([122.0, 23.2], "CONVENTIONAL ONLY", W("p16", "conventional"), WHITE)],
  cities=[mk(TAIPEI, "TAIPEI", color=TEAL), mk(GZ, "HSINCHU", color=TEAL)],
  ships=[ship([[123.6, 24.0], [122.6, 23.6]], a, b, "cargo")])
a, b = S("p17"), W("p17", "it")
G("c3-nfu", a, b, [(35, 90, 420), (36, 108, 700)], "REAL DATA", highlight=[{"iso": CN, "color": AMBER}],
  markers=[mk(BEIJING, "CHINA'S DECLARED POLICY", a + 0.2, AMBER, size=10)], source="China's 2019 defence white paper")
a, b = b, W("p17", "that", 2)
CARD("c3-stamp", "stamp", a, a + 4.0, "REAL DATA", text="NO FIRST USE", line="NEVER FIRST, UNDER ANY CIRCUMSTANCES", color=AMBER, source="China's 2019 defence white paper")
a, b = a + 4.0, W("p17", "this")
G("c3-still", a, b, [(36, 108, 700), (32, 116, 950)], "REAL DATA", highlight=[{"iso": CN, "color": AMBER}],
  markers=[mk(BEIJING, "POLICY UNCHANGED", W("p17", "changed") - 1.0, YELLOW, size=10)], source="China's foreign ministry, December 2026")
a, b = b, S("p18")
R("c3-break", a, b, [([114.0, 34.0], 4600), ([116.5, 32.8], 3700)], "SIMULATION", highlight=HLTW, legend=LEG,
  cities=[mk(BEIJING, "BEIJING", color=AMBER, size=9)], labels=[L([108.0, 29.0], "OUR SCENARIO: THE POLICY IS BROKEN", W("p17", "break"), RED)],
  lines=[ln(BEIJING, LAUNCH, a + 0.3, b - 0.5, RED, dashed=True)])
a, b = S("p18"), W("p18", "and")
CARD("c3-620", "number", a, b + 0.2, "REAL DATA", value="ABOUT 620", label="CHINA'S NUCLEAR WARHEADS", sub="SIPRI and FAS", color=AMBER, countTo=620, prefix="ABOUT ",
     source="SIPRI Yearbook 2026; FAS Nuclear Notebook")
a, b = b + 0.2, W("p18", "so")
R("c3-apart", a, b, [([106.0, 35.0], 6200), ([110.0, 32.0], 4600)], "REAL DATA", highlight=[hl(CN, AMBER, 0.16)], source="FAS; SIPRI",
  countryLabels=[cl(CN, "CHINA", AMBER)],
  labels=[L([98.0, 41.0], "MOST WARHEADS THOUGHT TO BE STORED", a + 0.1, AMBER), L([108.0, 24.5], "APART FROM THEIR MISSILES", W("p18", "apart"), YELLOW)])
a, b = b, S("p19")
R("c3-fitted", a, b, [([112.5, 29.0], 1700), ([117.4, 26.0], 700)], "SIMULATION", highlight=HLTW, legend=LEG,
  cities=[mk(LAUNCH, "LAUNCH BRIGADE (SIM)", None, AMBER, "base", 10), mk(LAUNCH, None, W("p18", "fitted"), RED, "target", 16)],
  
  lines=[ln([108.0, 32.0], LAUNCH, a + 0.1, W("p18", "released"), RED, dashed=True)],
  labels=[L([117.4, 27.3], "ONE WARHEAD FITTED (ASSUMED)", W("p18", "fitted"), RED), L([117.4, 24.4], "RELEASED FOR USE", W("p18", "released"), RED)])
a, b = S("p19"), W("p19", "no")
R("c3-choose", a, b, [([121.0, 24.6], 420), ([121.0, 24.7], 200)], "SIMULATION", highlight=[hl(TW, TEAL, 0.18)],
  cities=[mk(GZ, "HSINCHU: OUR CHOICE", color=RED, kind="target", size=12)],
  lines=[ln(GZ, [122.6, 25.4], W("p19", "knot"), W("p19", "knot") + 1.6, TEAL), ln(GZ, [119.8, 23.7], W("p19", "supply"), W("p19", "supply") + 1.6, TEAL),
         ln(GZ, [122.5, 24.0], W("p19", "chain"), W("p19", "chain") + 1.4, TEAL)],
  labels=[L([121.0, 24.35], "ONE KNOT IN THE SUPPLY CHAIN", W("p19", "knot"), YELLOW)])
a, b = b, S("p20")
C("c3-nosource", a, b, [(GZ, 18.0), (GZ, 8.0)], "SIMULATION",
  labels=[L(offp(GZ, -2.0, 1.4), "NO SOURCE SAYS CHINA WOULD", W("p19", "source"), YELLOW), L(offp(GZ, 1.4, -1.3), "AIM AT CHIP PLANTS", W("p19", "aim"), YELLOW)],
  cities=[mk(GZ, None, color=RED, kind="target", size=12)])
a, b = S("p20"), W("p20", "the", 4)
R("c3-launcher", a, b, [([119.1, 25.4], 760), ([119.25, 25.4], 530)], "SIMULATION", highlight=HLTW, legend=LEG,
  cities=[mk(LAUNCH, "YONG'AN AREA, FUJIAN (SIM)", W("p20", "yong'an"), AMBER, "base", 10), mk(GZ, "HSINCHU PARK", W("p20", "launcher"), RED, "target", 10)],
  lines=[ln(LAUNCH, GZ, W("p20", "three"), W("p20", "park"), YELLOW, dashed=True)],
  labels=[L(lerp_pt(LAUNCH, GZ, 0.5), "ABOUT 390 KM", W("p20", "kilometres"), YELLOW)])
a, b = b, W("p20", "the", 6)
R("c3-nearest", a, b, [([120.3, 25.1], 460), ([120.4, 25.1], 300)], "SIMULATION", highlight=HLTW, legend=LEG,
  cities=[mk(PINGTAN, "NEAREST MAINLAND POINT", color=AMBER, size=10), mk(GZ, "HSINCHU", color=RED, kind="target", size=10)],
  lines=[ln(PINGTAN, GZ, a + 0.6, a + 2.4, WHITE, dashed=True)],
  labels=[L(lerp_pt(PINGTAN, GZ, 0.5), "ABOUT 150 KM", W("p20", "fifty"), WHITE)])
a, b = b, W("p20", "its")
G("c3-df17", a, b, [(28, 112, 900), (26, 118, 1300), (25, 120, 1000)], "REAL DATA", highlight=[{"iso": CN, "color": AMBER}], source="CSIS Missile Threat",
  markers=[mk(LAUNCH, "DF-17", a + 0.1, AMBER, "base", 10), mk([121.0, 24.8], "HYPERSONIC GLIDER", W("p20", "hypersonic"), YELLOW),
           mk(LAUNCH, "CAN CARRY A NUCLEAR WARHEAD", W("p20", "nuclear"), WHITE)],
  arcs=[{"from": LAUNCH, "to": [121.0, 24.8], "t0": W("p20", "hypersonic") - 0.3, "t1": b - 1.0, "color": AMBER, "width": 3, "loft": 0.2}])
a, b = b, S("p21")
R("c3-range", a, b, [(LAUNCH, 2400), (LAUNCH, 7400), ([118.5, 25.5], 1400)], "REAL DATA", highlight=HLTW, legend=LEG, source="CSIS Missile Threat",
  cities=[mk(LAUNCH, "DF-17", color=AMBER, kind="base", size=9), mk(GZ, "HSINCHU", W("p20", "short"), RED, "target", 9)],
  rings=[rg(LAUNCH, 1800, W("p20", "range"), AMBER)], labels=[L([117.4, 37.0], "AT LEAST 1,800 KM", W("p20", "eighteen"), AMBER)])
a, b = S("p21"), W("p21", "the")
CARD("c3-yield", "number", a, b - 0.6, "SIMULATION", value="8 KT", label="ASSUMED YIELD, ONE WARHEAD", sub="our simulation choice", color=RED)
a, b = b - 0.6, S("p22")
G("c3-pentagon", a, b, [(36, -100, 500), (38, -80, 620), (30, 118, 800)], "REAL DATA", highlight=[{"iso": US, "color": BLUE}, {"iso": CN, "color": AMBER}],
  markers=[mk(WASH, "PENTAGON: LOW-YIELD BELOW 10 KT", W("p21", "estimates"), BLUE, size=10), mk(LAUNCH, "NO SOURCE SAYS THIS MISSILE HAS ONE", W("p21", "source"), YELLOW)],
  source="Pentagon China report via FAS, 2025")
a, b = S("p22"), S("p23")
R("c3-one", a, b, [([119.4, 25.3], 520), ([119.6, 25.2], 800)], "SIMULATION", highlight=HLTW, legend=LEG,
  cities=[mk(LAUNCH, "ONE MISSILE", color=AMBER, kind="base", size=10), mk(GZ, "ONE WARHEAD", W("p22", "warhead"), RED, "target", 11)],
  lines=[ln(LAUNCH, GZ, W("p22", "how"), b - 0.1, RED, dashed=True)], labels=[L(lerp_pt(LAUNCH, GZ, 0.5), "HOW LONG?", W("p22", "long"), YELLOW)])

# ================================================================== chapter 04: six minutes [SIMULATION]
TL = W("p23", "lifts")
TB = W("p28", "bursts")
RATE = round(360.0 / (TB - TL), 3)


def fpos(t):
    return lerp_pt(LAUNCH, GZ, max(0.0, min(1.0, (t - TL) / (TB - TL))))


def TP(a):
    return {"clock": "T+" + mmss((a - TL) * RATE), "clockLabel": "SINCE LAUNCH (SIM)", "clockRate": RATE}


def flight(a, b, **kw):
    lines = [ln(LAUNCH, fpos(a), a - 1, a, RED), ln(fpos(max(a, TL)), fpos(b), max(a, TL), b, RED)]
    sh = [ship([fpos(max(a, TL)), fpos(b)], max(a, TL), b, "pla", size=15, t=max(a, TL) if a < TL else None)]
    return dict(lines=lines if a > TL else [lines[1]], ships=sh)


a = chapter("c4-card", S("p23"), "CHAPTER 04", "Six minutes", "SIMULATION")
b = S("p24")
R("c4-lift", a, b, [(LAUNCH, 520), (lerp_pt(LAUNCH, GZ, 0.15), 320)], "SIMULATION", highlight=HLTW, legend=LEG,
  cities=[mk(LAUNCH, "LIFT-OFF, FUJIAN", TL, AMBER, "base", 10)], lines=[ln(LAUNCH, fpos(b), TL, b, RED)],
  ships=[ship([LAUNCH, fpos(b)], TL, b, "pla", size=15, t=TL)], clock="03:40", clockLabel="TAIWAN TIME (SIM)", clockRate=0,
  short={"camera": [{"t": 0, "center": [119.2, 25.35], "widthKm": 620}, {"t": 8.44, "center": [119.4, 25.3], "widthKm": 600}],
         "cities": [mk(LAUNCH, "LAUNCH SITE (SIM)", color=AMBER, kind="base", size=10), mk(GZ, "HSINCHU CHIP PARK", color=RED, kind="target", size=11)]})
a, b = b, W("p24", "the", 2)
C("c4-ahead", a, b, [(GZ, 11.0), (HQ, 4.6), ([121.008, 24.77], 3.4)], "SIMULATION", **TP(a),
  cities=[mk(HQ, None, W("p24", "headquarters"), TEAL, size=10), mk(FAB20, None, W("p24", "important"), TEAL, size=10)],
  labels=[L(HQ, "TSMC HQ AND FAB 12A", W("p24", "headquarters"), TEAL), L(FAB20, "FAB 20 (2 NM)", W("p24", "important"), TEAL),
          L(offp(HQ, -0.9, 0.6), "AHEAD OF THE MISSILE", W("p24", "ground"), YELLOW)])
a, b = b, S("p25")
C("c4-umc", a, b, [(GZ, 6.0), (GZ, 3.8), (GZ, 6.5)], "SIMULATION", **TP(a),
  labels=[L(offp(GZ, -0.7, 0.7), "SAME PARK: UMC", W("p24", "umc"), WHITE), L(offp(GZ, 0.9, -0.6), "SAME PARK: MEDIATEK", W("p24", "mediatek"), WHITE),
          L(offp(GZ, 0.9, 0.7), "SECOND CONTRACT CHIPMAKER", W("p24", "second"), YELLOW)])
a, b = S("p25"), S("p26")
R("c4-glide", a, b, [([118.7, 25.6], 650), ([119.6, 25.2], 440), ([120.0, 25.0], 560)], "SIMULATION", highlight=HLTW, legend=LEG, **TP(a),
  cities=[mk(LAUNCH, "FUJIAN", color=AMBER, kind="base", size=8), mk(GZ, "HSINCHU", color=RED, kind="target", size=10)],
  labels=[L([119.9, 26.0], "GLIDER SEPARATES", W("p25", "separates"), YELLOW), L([119.5, 24.1], "TAIWAN STRAIT", W("p25", "strait") - 0.3, WHITE),
          L([120.5, 24.0], "ABOUT 6 MINUTES IN OUR MODEL", W("p25", "six"), WHITE)], **flight(a, b))
a, b = S("p26"), S("p27")
R("c4-city", a, b, [([120.9, 24.9], 340), ([121.25, 24.95], 210)], "SIMULATION", highlight=[hl(TW, TEAL, 0.18)], **TP(a),
  cities=[mk(GZ, "NEARLY HALF A MILLION PEOPLE", W("p26", "nearly"), TEAL, "target", 10), mk(TAIPEI, "TAIPEI", W("p26", "taipei"), WHITE, size=10)],
  rings=[rg(GZ, 30, W("p26", "county"), TEAL, dashed=True)],
  lines=[ln(GZ, TAIPEI, W("p26", "taipei"), W("p26", "sixty") + 0.6, YELLOW, dashed=True)],
  labels=[L([121.55, 24.65], "ABOUT 60 KM", W("p26", "sixty"), YELLOW)])
a, b = S("p27"), W("p27", "and", 2)
C("c4-asleep", a, b, [([120.98, 24.8], 17.0), (GZ, 9.0)], "SIMULATION", **TP(a),
  labels=[L(offp(GZ, -2.0, 1.5), "ASSUMED: MOST PEOPLE INDOORS", W("p27", "indoors"), WHITE), L(offp(GZ, 1.6, -1.4), "ASLEEP, 3:40 AT NIGHT", W("p27", "asleep"), YELLOW)],
  cities=[mk(GZ, None, color=RED, kind="target", size=10)])
a, b = b, TB
R("c4-nowarn", a, b, [([120.3, 24.9], 420), ([120.75, 24.85], 190)], "SIMULATION", highlight=HLTW, **TP(a),
  cities=[mk(GZ, "HSINCHU", color=RED, kind="target", size=12)],
  labels=[L([120.3, 25.2], "NO WARNING CLAIMED", W("p27", "warning"), WHITE), L([120.9, 24.5], "NO DECISION CLAIMED", W("p27", "decision"), WHITE),
          L([120.5, 24.3], "THE SAME FEW MINUTES", W("p27", "minutes") - 0.2, YELLOW)],
  **flight(a, b))
a, b = TB, S("p29")
C("c4-burst", a, b, [(GZ, 4.5), (GZ, 8.0)], "SIMULATION", flash=a + 0.1, clock="T+06:00", clockLabel="AIR BURST (SIM)", clockRate=0,
  rings=[ring("fire", a + 0.7), ring("p5", a + 1.5)], labels=[L(offp(GZ, -1.8, 1.8), "AIR BURST OVER THE PARK", a + 1.0, RED)],
  short={"labels": [L(offp(GZ, 0, -1.0), "AIR BURST OVER THE PARK", 1.0, RED)]})
a, b = S("p29"), W("p29", "what")
R("c4-nagasaki", a, b, [([125.4, 28.8], 2700), ([125.4, 28.6], 2250)], "SIMULATION", highlight=HLTW,
  cities=[mk(GZ, "HSINCHU (SIMULATION)", color=RED, kind="target", size=11), mk(NAGASAKI, "NAGASAKI, 1945", W("p29", "nagasaki"), WHITE, size=10)],
  lines=[ln(NAGASAKI, GZ, W("p29", "nagasaki") + 0.3, b - 0.8, WHITE, dashed=True)],
  labels=[L([128.5, 26.0], "FIRST USE IN WAR SINCE 1945", a + 0.2, YELLOW)])
a, b = b, S("p30")
C("c4-what", a, b, [(GZ, 15.0), (GZ, 9.0)], "SIMULATION", rings=[ring("fire", a - 2), ring("p5", a - 2)],
  labels=[L(offp(GZ, -2.5, 2.0), "WHAT HAS IT DESTROYED?", a + 0.2, YELLOW)])

# ================================================================== chapter 05: ring by ring [SIMULATION]
a = chapter("c5-card", S("p30"), "CHAPTER 05", "One warhead, ring by ring", "SIMULATION")
CK = FIX("T+06:00", "RING BY RING")
b = S("p31")
C("c5-fire", a, b, [(GZ, 3.4), (GZ, 1.8), (GZ, 2.3)], "SIMULATION", flash=W("p30", "fireball"), rings=[ring("fire", W("p30", "fireball"))], **CK,
  labels=[L(offp(GZ, -0.3, 0.22), "ABOUT 280 M ACROSS", W("p30", "eighty"), WHITE), L(offp(GZ, 0.3, -0.28), "SMALLER THAN HIROSHIMA", W("p30", "smaller"), YELLOW)],
  short={"sites": [{"at": GZ, "color": RED}],
         "labels": [L(offp(GZ, 0, 0.35), "AIM POINT: CHIP PARK", color=RED, until=2.0), L(offp(GZ, -0.3, 0.22), "ABOUT 280 M ACROSS", 4.3, WHITE),
                    L(offp(GZ, 0.3, -0.28), "SMALLER THAN HIROSHIMA", 7.44, YELLOW)]})
a, b = b, S("p32")
C("c5-p20", a, b, [(GZ, 1.7), (GZ, 2.2)], "SIMULATION", rings=[ring("p20", W("p31", "about"))], **CK,
  labels=[L(offp(GZ, -0.45, -0.38), "REINFORCED CONCRETE DESTROYED", W("p31", "reinforced"), ORANGE)])
a, b = b, S("p33")
C("c5-p5", a, b, [(GZ, 2.5), (GZ, 6.4), (GZ, 7.0)], "SIMULATION", rings=[ring("p20", a - 2), ring("p5", W("p32", "reaches"))], **CK,
  labels=[L(offp(GZ, -1.8, 1.3), "MOST HOMES COLLAPSE", W("p32", "homes"), RED), L(offp(GZ, 1.5, -1.5), "NEARLY 6 SQUARE KM", W("p32", "six"), RED)])
a, b = b, S("p34")
C("c5-tsmc", a, b, [(HQ, 4.5), (HQ, 2.6), ([121.006, 24.768], 3.4)], "SIMULATION", rings=[ring("p20", a - 2), ring("p5", a - 2)], **CK,
  cities=[mk(HQ, None, color=TEAL, size=11), mk(FAB20, None, W("p33", "newest"), TEAL, size=11)],
  lines=[] if False else [],
  labels=[L(HQ, "TSMC HQ: ABOUT 400 M", W("p33", "headquarters"), TEAL), L(FAB20, "FAB 20: ABOUT 1 KM", W("p33", "newest"), TEAL),
          L(offp(GZ, -0.7, 0.55), "INSIDE THE 5 PSI RING", W("p33", "inside"), RED)],
  short={"rings": [dict(ring("p20", 0), t=-2.0), dict(ring("p5", 0), t=-2.0, angle=180)],
         "labels": [L(HQ, "TSMC HQ: ABOUT 400 M", 1.27, TEAL), L(FAB20, "FAB 20: ABOUT 1 KM", 6.35, TEAL),
                    L(offp(GZ, 0, 0.4), "INSIDE THE 5 PSI RING", 4.49, RED, until=7.2)]})
a, b = b, S("p35")
C("c5-plant", a, b, [([121.008, 24.7685], 3.4), ([121.009, 24.769], 4.2), (GZ, 4.9)], "SIMULATION", rings=[ring("p5", a - 2)], **CK,
  cities=[mk(HQ, None, color=TEAL, size=11), mk(FAB20, None, color=TEAL, size=11)],
  labels=[L(HQ, "TSMC HQ", None, TEAL), L(FAB20, "FAB 20", None, TEAL), L(offp(GZ, 0.8, -0.5), "A CHIP PLANT IS NOT A HOUSE", W("p34", "plant"), WHITE), L(offp(GZ, -0.8, 0.8), "CLEAN ROOMS: NOT KNOWN", W("p34", "clean"), WHITE),
          L(offp(GZ, 0.9, 0.4), "ASSUMED: NO RESTART FOR YEARS", W("p34", "assume"), RED)])
a, b = b, S("p36")
mid = W("p35", "park")
C("c5-campus", a, mid, [(GZ, 4.5), ([121.0, 24.775], 8.0)], "SIMULATION", rings=[ring("p5", a - 2)], **CK,
  labels=[L(offp(GZ, -1.6, 0.9), "OTHER COMPANIES ARE CLOSE", W("p35", "close"), WHITE), L(offp(GZ, 1.5, -1.0), "NOT LISTED AS DESTROYED", W("p35", "not"), YELLOW)])
C("c5-campus2", mid, b, [([120.99, 24.778], 11.0), ([121.005, 24.775], 7.0)], "SIMULATION", rings=[ring("p5", a - 2)], **CK,
  labels=[L(offp(GZ, -1.4, -1.6), "PARK SPREADS OVER SEVERAL CAMPUSES", W("p35", "several"), TEAL), L(offp(GZ, 1.4, 1.2), "NOT ALL INSIDE THE RINGS", W("p35", "all"), WHITE)])
a, b = b, S("p37")
C("c5-burns", a, b, [(GZ, 6.0), (GZ, 8.0), (GZ, 17.5)], "SIMULATION", rings=[ring("p5", a - 2), ring("b", W("p36", "third-degree")), ring("p1", W("p36", "windows"))], **CK,
  labels=[L(HCITY, "HSINCHU CITY", None, WHITE), L(offp(GZ, -2.2, 1.6), "EXPOSED SKIN BURNS: 1.5 KM", W("p36", "burns"), AMBER), L(offp(GZ, 3.5, -3.2), "GLASS SHATTERS: 3.7 KM", W("p36", "shatter"), YELLOW)])
a, b = b, S("p38")
C("c5-homes", a, b, [([121.0, 24.775], 10.0), ([120.995, 24.785], 7.0)], "SIMULATION", rings=[ring("p5", a - 2), ring("b", a - 2), ring("p1", a - 2)], **CK,
  labels=[L(offp(GZ, -1.9, 1.0), "HOMES AND STREETS INSIDE", W("p37", "homes"), WHITE), L(offp(GZ, 1.7, -1.3), "BURNS AND FLYING GLASS", W("p37", "burns"), AMBER),
          L(offp(GZ, -1.2, -2.0), "PEOPLE WHO NEVER MADE A CHIP", W("p37", "never"), YELLOW)])
a, b = b, S("p39")
C("c5-centre", a, b, [(GZ, 11.0), ([120.99, 24.792], 17.0)], "SIMULATION", rings=[ring("p5", a - 2), ring("b", a - 2), ring("p1", a - 2)], **CK,
  cities=[mk(HCITY, None, W("p38", "centre"), TEAL, size=12)],
  lines=[] if False else [],
  labels=[L(offp(HCITY, -1.0, -0.6), "HSINCHU CENTRE: ABOUT 5.5 KM", W("p38", "centre"), TEAL), L(offp(GZ, 2.6, -2.8), "BEYOND THE WINDOW RING", W("p38", "beyond"), YELLOW),
          L(offp(GZ, -3.5, -4.0), "NOT A FLATTENED CITY", a + 0.3, WHITE)])
a, b = S("p39"), W("p39", "we")
CARD("c5-split", "split", a, b + 0.1, "SIMULATION",
     left={"title": "AIR BURST", "sub": "used here: little local fallout", "color": RED, "kind": "airburst"},
     right={"title": "GROUND BURST", "sub": "far more fallout: not used", "color": MUTED, "kind": "groundburst"})
a, b = b + 0.1, W("p39", "we", 2)
R("c5-wind", a, b, [([120.4, 24.6], 480), ([120.5, 24.5], 320)], "SIMULATION", highlight=HLTW,
  cities=[mk(GZ, "HSINCHU", color=RED, kind="target", size=10)],
  lines=[ln([121.9, 25.55], [121.2, 24.95], W("p39", "wind"), W("p39", "wind") + 1.4, WHITE, width=5),
         ln([120.8, 24.62], [119.9, 23.95], W("p39", "drift"), W("p39", "strait"), WHITE, dashed=True)],
  labels=[L([121.3, 24.9], "WINTER WIND: FROM THE NORTH-EAST", W("p39", "north-east"), WHITE), L([119.7, 23.9], "TOWARD THE STRAIT", W("p39", "strait") - 0.4, WHITE)])
a, b = b, S("p40")
C("c5-notoll", a, b, [(GZ, 9.0), (GZ, 16.0)], "SIMULATION", rings=[ring("p5", a - 2), ring("p1", a - 2)],
  labels=[L(HCITY, "HSINCHU CITY", None, WHITE), L(offp(GZ, -3.0, 2.3), "NO DEATH TOLL GIVEN", W("p39", "death"), YELLOW), L(offp(GZ, 2.5, -2.4), "NO PUBLISHED STUDY OF THIS STRIKE", W("p39", "study"), WHITE)])
a, b = S("p40"), W("p40", "kaohsiung")
R("c5-pull", a, b, [(GZ, 260), ([120.85, 24.0], 520), ([120.7, 23.7], 660)], "SIMULATION", highlight=[hl(TW, TEAL, 0.18)],
  legend=[{"text": "STRUCK (SIM)", "color": RED}, {"text": "UNTOUCHED BY THE BLAST", "color": TEAL}],
  cities=[mk(GZ, "HSINCHU", color=RED, kind="target", size=11), mk(TAICHUNG, "TAICHUNG: 75 KM", W("p40", "taichung"), TEAL, size=11),
          mk(TAINAN, "TAINAN: 200 KM", W("p40", "tainan"), TEAL, size=11)],
  lines=[ln(GZ, TAICHUNG, W("p40", "taichung"), W("p40", "taichung") + 1.2, WHITE, dashed=True), ln(GZ, TAINAN, W("p40", "tainan"), W("p40", "tainan") + 1.4, WHITE, dashed=True)],
  labels=[L([122.7, 23.4], "3 AND 5 NANOMETRE CHIPS", W("p40", "three"), TEAL)])
a, b = b, S("p41")
R("c5-kaoh", a, b, [([120.65, 23.75], 700), ([120.7, 23.75], 680)], "SIMULATION", highlight=[hl(TW, TEAL, 0.18)],
  legend=[{"text": "STRUCK (SIM)", "color": RED}, {"text": "UNTOUCHED BY THE BLAST", "color": TEAL}],
  cities=[mk(GZ, "HSINCHU", color=RED, kind="target", size=11), mk(TAINAN, "TAINAN", color=TEAL, size=11), mk(KAOH, "KAOHSIUNG: 240 KM", a + 0.2, TEAL, "target", 12)],
  lines=[ln(GZ, KAOH, a + 0.3, a + 2.0, WHITE, dashed=True)], labels=[L([122.3, 22.6], "ITS 2 NM LINES STILL STAND", W("p40", "lines") - 0.3, TEAL)])
a, b = S("p41"), W("p41", "samsung")
G("c5-abroad", a, b, [(34, 135, 900), (35, 170, 500), (35, 172, 540), (35, 178, 570)], "REAL DATA", highlight=[{"iso": US, "color": BLUE}, {"iso": "392", "color": BLUE}],
  source="TSMC fab list, 2026",
  markers=[mk(KUMAMOTO, "JAPAN", a + 0.2, BLUE, size=10), mk(KUMAMOTO, "PRODUCING, OLDER CHIPS", W("p41", "older") - 0.4, WHITE, size=10), mk(PHOENIX, "ARIZONA: PRODUCING", W("p41", "arizona"), BLUE, size=10)],
  arcs=[{"from": [121.0, 24.8], "to": PHOENIX, "t0": W("p41", "arizona") - 0.5, "t1": b - 0.5, "color": BLUE, "width": 3, "loft": 0.3}])
a, b = b, W("p41", "so")
R("c5-samsung", a, b, [([125.0, 30.9], 3600), ([125.2, 30.9], 3450)], "REAL DATA", highlight=[hl("410", BLUE, 0.18), hl(TW, TEAL, 0.18)], source="TrendForce; SIA",
  cities=[mk(SAMSUNG, "SAMSUNG: ADVANCED LINES", color=BLUE, size=11), mk(GZ, "HSINCHU", color=RED, kind="target", size=10), mk(KUMAMOTO, "KUMAMOTO", color=BLUE, size=9)],
  lines=[ln(GZ, SAMSUNG, W("p41", "blast") - 0.3, W("p41", "blast") + 1.0, WHITE, dashed=True)],
  labels=[L([121.0, 29.0], "THE BLAST TOUCHES NONE OF THESE", W("p41", "none") - 0.4, YELLOW)])
a, b = b, S("p42")
C("c5-why", a, b, [(GZ, 8.0), (GZ, 17.0)], "SIMULATION", rings=[ring("p5", a - 2), ring("p1", a - 2)],
  labels=[L(HCITY, "HSINCHU CITY", None, WHITE), L(offp(GZ, -3.0, 2.2), "SO WHY WOULD THE WORLD RUN SHORT?", a + 0.2, YELLOW)])

# ================================================================== chapter 06: the day after [SIMULATION]
a = chapter("c6-card", S("p42"), "CHAPTER 06", "The day after", "SIMULATION")
b = S("p43")
R("c6-war", a, b, [(ISLAND, 560), (ISLAND, 1100)], "SIMULATION", highlight=HLTW, legend=LEG,
  cities=[mk(GZ, "ONE WARHEAD", color=RED, kind="target", size=11)],
  zones=[zn(circ(ISLAND, 260), W("p42", "war"), AMBER, fill=0.09)],
  labels=[L([121.0, 21.0], "THE WAR DECIDES", W("p42", "war"), RED)],
  ships=[ship([[118.0, 22.5], [119.4, 23.4]], a, b, "pla"), ship([[122.0, 27.0], [122.3, 25.9]], a, b, "pla")])
a, b = S("p43"), W("p43", "after")
R("c6-day1", a, b, [(ISLAND, 700), ([120.6, 23.75], 640)], "SIMULATION", highlight=[hl(TW, TEAL, 0.18)], **FIX("DAY 1", "SIMULATION"),
  cities=[mk(GZ, "PARK HIT", color=RED, kind="target", size=10), mk(TAICHUNG, "TAICHUNG: CHECKS", W("p43", "plants"), YELLOW, "ring", 9),
          mk(TAINAN, "TAINAN: CHECKS", W("p43", "stop"), YELLOW, "ring", 9), mk(KAOH, "KAOHSIUNG: CHECKS", W("p43", "check"), YELLOW, "ring", 9)],
  labels=[L([122.6, 23.0], "PROTECT STAFF", W("p43", "staff") - 0.3, WHITE), L([118.8, 23.6], "ASSUMED: PLANTS STOP", W("p43", "assume"), WHITE)],
  short={"camera": [{"t": 0, "center": [120.9, 23.2], "widthKm": 700}, {"t": 7.77, "center": [120.6, 23.2], "widthKm": 640}]})
a, b = b, W("p43", "that")
CARD("c6-seventy", "number", a, a + 4.2, "REAL HISTORY", value="OVER 70%", label="OF TSMC TOOLS BACK IN 10 HOURS", sub="after the April 2024 earthquake", color=TEAL, source="Focus Taiwan; The Register, 2024")
C("c6-quake", a + 4.2, b, [(HQ, 7.0), (HQ, 3.6)], "REAL HISTORY", gz=HQ, **FIX("APRIL 2024", "EARTHQUAKE"), cities=[mk(HQ, None, color=TEAL, size=11)],
  labels=[L(HQ, "TSMC, HSINCHU", a + 4.4, TEAL), L(offp(HQ, 0.7, -0.6), "WITHIN TEN HOURS", W("p43", "ten"), YELLOW)])
a, b = b, S("p44")
R("c6-intact", a, b, [([121.0, 24.2], 520), ([120.9, 24.15], 430)], "SIMULATION", highlight=[hl(TW, TEAL, 0.18)], **FIX("DAY 1", "SIMULATION"),
  cities=[mk(GZ, "THIS TIME: A NUCLEAR BURST", color=RED, kind="target", size=11)],
  labels=[L([120.9, 23.6], "IN 2024, POWER AND TOOLS WERE INTACT", W("p43", "power"), YELLOW)],
  short={"cities": [mk(GZ, color=RED, kind="target", size=11)],
         "labels": [L([121.0, 25.45], "THIS TIME: A NUCLEAR BURST", color=RED), L([120.9, 23.6], "IN 2024, POWER AND TOOLS WERE INTACT", 1.09, YELLOW)]})
a, b = S("p44"), W("p44", "cargo")
R("c6-lanes", a, b, [(ISLAND, 1700), (ISLAND, 1200)], "SIMULATION", highlight=HLTW, legend=LEG, **FIX("WEEK 1", "SIMULATION"),
  ships=[ship([[121.0, 21.6], [129.0, 16.5]], a, b + 1, "cargo", size=14), ship([[122.6, 24.3], [131.0, 23.0]], a, b + 1, "cargo", size=14),
         ship([[122.2, 26.0], [128.5, 31.0]], a, b + 1, "cargo", size=14), ship([[119.0, 21.5], [112.0, 17.5]], a, b + 1, "cargo", size=14)],
  labels=[L([122.0, 19.0], "SHIPPING LANES EMPTY", W("p44", "shipping"), YELLOW)])
a, b = b, W("p44", "plants")
R("c6-cargo", a, b, [(ISLAND, 1350), (ISLAND, 1220)], "SIMULATION", highlight=HLTW, legend=LEG, **FIX("WEEK 1", "SIMULATION"),
  zones=[zn(circ(ISLAND, 280), a, AMBER, fill=0.09)],
  labels=[L([124.0, 25.6], "CARGO FLIGHTS STAY AWAY", a + 0.2, WHITE), L([117.8, 22.8], "CHIP EXPORTS HALT", W("p44", "exports"), YELLOW),
          L([123.8, 22.0], "POWER RATIONED", W("p44", "rationed") - 0.4, YELLOW)])
a, b = b, S("p45")
R("c6-rundown", a, b, [([120.6, 23.45], 560), ([120.5, 23.4], 500)], "SIMULATION", highlight=[hl(TW, TEAL, 0.18)], **FIX("WEEK 1", "SIMULATION"),
  cities=[mk(TAICHUNG, "TAICHUNG", color=TEAL, size=10), mk(TAINAN, "TAINAN", color=TEAL, size=10), mk(KAOH, "KAOHSIUNG", color=TEAL, size=10)],
  labels=[L([121.5, 23.2], "NEVER REACHED BY THE BLAST", W("p44", "blast"), WHITE), L([119.6, 23.5], "STILL RUNNING DOWN", W("p44", "run"), YELLOW)])
a, b = S("p45"), W("p45", "makers")
G("c6-weeks", a, b, [(30, 150, 520), (35, -160, 440), (40, -110, 560)], "SIMULATION", highlight=[{"iso": TW, "color": TEAL}], **FIX("WEEKS", "SIMULATION"),
  markers=[mk([121.0, 24.8], "BUYERS LIVE ON STOCK", W("p45", "living"), YELLOW, size=10), mk([-122.3, 47.6], "AI HARDWARE", W("p45", "artificial"), WHITE),
           mk(CUPERTINO, "PHONES", W("p45", "phones"), WHITE), mk(DETROIT, "CARS", W("p45", "cars"), WHITE)])
a, b = b, S("p46")
G("c6-medical", a, b, [(42, -60, 480), (48, 0, 700)], "REAL DATA", highlight=[{"iso": US, "color": BLUE}], source="AdvaMed; US Commerce Department",
  markers=[mk(WASH, "MEDICAL DEVICE MAKERS", W("p45", "medical"), BLUE, size=10), mk(STUTTGART, "COMPETE FOR WHAT IS LEFT", W("p45", "compete"), YELLOW, size=10)])
a, b = S("p46"), W("p46", "in")
R("c6-noanswer", a, b, [(ISLAND, 900), (ISLAND, 1500)], "SIMULATION", highlight=HLTW, legend=LEG, **FIX("WEEKS", "SIMULATION"),
  labels=[L([121.0, 29.0], "NO PUBLISHED DAY-BY-DAY ANSWER", W("p46", "published"), YELLOW)],
  ships=[ship([[126.0, 20.0], [130.0, 17.0]], a, b + 1, "cargo")])
a, b = b, W("p46", "our", 2)
G("c6-rand", a, b, [(36, -100, 480), (34, -118, 720), (35, -80, 520)], "REAL DATA", highlight=[{"iso": US, "color": BLUE}], source="RAND, 2023 tabletop exercise",
  markers=[mk(CUPERTINO, "RAND EXERCISE: SUPPLY NEARLY GONE", W("p46", "rand"), BLUE, size=10), mk(DETROIT, "DAMAGE SEVERE", W("p46", "severe"), RED, size=10),
           mk(WASH, "ALMOST IMMEDIATE", W("p46", "almost"), YELLOW)])
a, b = b, S("p47")
CARD("c6-reading", "number", a, b, "SIMULATION", value="DAYS TO WEEKS", label="BEFORE SOME CHIPS RUN SHORT", sub="our reading, not a published figure", color=YELLOW)
a, b = S("p47"), W("p47", "one", 2) if False else W("p47", "the")
C("c6-idle", a, b, [(GZ, 14.0), ([121.0, 24.77], 6.0)], "SIMULATION", **FIX("MONTHS", "SIMULATION"), rings=[ring("p5", a - 2)],
  labels=[L(offp(GZ, -1.8, 1.5), "MONTHS ON", a + 0.2, WHITE), L(offp(GZ, 1.3, -1.4), "IDLE PLANTS HARDER TO RESTART", W("p47", "harder"), YELLOW)])
a, b = b, W("p47", "after")
R("c6-asml", a, b, [([30.0, 48.0], 6500), ([10.0, 50.5], 2600), (ASML, 1200)], "REAL DATA", highlight=[hl("528", BLUE, 0.2)], source="ASML; Taipei Times (Bloomberg), 2024",
  cities=[mk(ASML, "ASML, THE NETHERLANDS", W("p47", "dutch"), BLUE, "target", 12)],
  lines=[ln(ASML, [60.0, 40.0], W("p47", "regular") - 0.5, W("p47", "regular") + 1.5, BLUE, dashed=True)],
  labels=[L([8.0, 47.0], "MACHINES FOR THE MOST ADVANCED CHIPS", W("p47", "machines"), WHITE), L([14.0, 53.5], "NEED REGULAR SERVICING", W("p47", "servicing") - 0.3, YELLOW)])
a, b = b, W("p47", "one", 2)
R("c6-texas", a, b, [([-96.0, 36.0], 4200), ([-97.5, 31.0], 1600)], "REAL HISTORY", highlight=[hl(US, BLUE, 0.12)], **FIX("FEB 2021", "TEXAS"),
  cities=[mk(AUSTIN, "SAMSUNG PLANT, AUSTIN", color=BLUE, size=11)], rings=[rg(AUSTIN, 220, W("p47", "cut"), ORANGE, dashed=True)],
  labels=[L([-97.7, 34.0], "POWER AND WATER CUT", W("p47", "power"), ORANGE)], source="Korea Herald; Korea Times, 2021")
a, b = b, S("p48")
CARD("c6-ninety", "number", a, a + 4.2, "REAL HISTORY", value="ABOUT 90%", label="BACK, SOME SIX WEEKS LATER", sub="Samsung, Austin, 2021", color=TEAL, source="Korea Herald; Korea Times, 2021")
R("c6-ninety-map", a + 4.2, b, [([-97.5, 31.0], 900), ([-97.0, 32.0], 1800)], "REAL HISTORY", highlight=[hl(US, BLUE, 0.12)],
  cities=[mk(AUSTIN, "AUSTIN, TEXAS", color=BLUE, size=11)], labels=[L([-97.7, 29.2], "WITH NO WAR AT ALL", a + 4.4, YELLOW)], source="Korea Herald; Korea Times, 2021")
a, b = S("p48"), W("p48", "germany's")
G("c6-running", a, b, [(36, -112, 700), (40, -160, 460), (34, 170, 650)], "SIMULATION", highlight=[{"iso": US, "color": BLUE}, {"iso": "392", "color": BLUE}],
  markers=[mk(PHOENIX, "ARIZONA: RUNNING", a + 0.2, BLUE, size=11), mk(KUMAMOTO, "JAPAN: RUNNING", W("p48", "japan"), BLUE, size=11),
           mk(PHOENIX, "CANNOT FILL THE GAP", W("p48", "cannot"), YELLOW)])
a, b = b, S("p49")
R("c6-dresden", a, b, [([10.5, 50.8], 2000), ([11.5, 50.8], 1400)], "SIMULATION", highlight=[hl("276", BLUE, 0.2)], countryLabels=[cl("276", "GERMANY", BLUE)],
  cities=[mk(DRESDEN, "DRESDEN: NOT YET BUILT", color=YELLOW, kind="ring", size=12)],
  labels=[L([11.0, 49.6], "STILL UNDER CONSTRUCTION", W("p48", "still"), WHITE)])
a, b = S("p49"), W("p49", "three")
G("c6-replace", a, b, [(32, 160, 520), (42, 180, 470), (42, -165, 540)], "REAL DATA", highlight=[{"iso": TW, "color": TEAL}, {"iso": US, "color": BLUE}],
  markers=[mk([121.0, 24.8], "REPLACING TAIWAN'S FOUNDRIES", W("p49", "replacing"), TEAL, size=10), mk(PHOENIX, "ELSEWHERE", W("p49", "take"), BLUE, size=10)],
  arcs=[{"from": [121.0, 24.8], "to": PHOENIX, "t0": a + 0.5, "t1": b - 0.5, "color": TEAL, "width": 3, "loft": 0.3}], source="SIA and BCG, 2021")
a, b = b, S("p50")
CARD("c6-350", "number", a, W("p49", "one"), "REAL DATA", value="$350 BILLION", label="AND 3+ YEARS TO REPLACE TAIWAN'S PLANTS", sub="one industry study, 2021", color=YELLOW,
     countTo=350, prefix="$", suffix=" BILLION", source="SIA and BCG, 2021")
G("c6-study", W("p49", "one"), b, [(32, -100, 650), (40, 0, 480)], "REAL DATA", highlight=[{"iso": US, "color": BLUE}],
  markers=[mk(PHOENIX, "ONE INDUSTRY STUDY, 2021", W("p49", "industry"), WHITE, size=10)], source="SIA and BCG, 2021")
a, b = S("p50"), W("p50", "bloomberg")
R("c6-wholewar", a, b, [([135.0, 33.5], 7000), ([128.0, 29.5], 4200)], "REAL DATA", highlight=HLTW + [hl(US, BLUE, 0.12)],
  legend=LEG + [{"text": "UNITED STATES", "color": BLUE}], source="Bloomberg Economics, February 2026",
  labels=[L([135.0, 34.0], "A WHOLE WAR, NOT THIS STRIKE", W("p50", "whole"), YELLOW)],
  ships=[ship([[147.0, 31.0], [133.0, 27.0]], a, b + 1, "us", size=14), ship([[117.0, 20.0], [122.0, 19.0]], a, b + 1, "pla", size=14)])
a, b = b, S("p51")
CARD("c6-10t", "number", a, a + 4.6, "REAL DATA", value="$10.6 TRILLION", label="FIRST-YEAR COST OF A US-CHINA WAR", sub="one estimate, a whole war", color=YELLOW,
     countTo=10.6, decimals=1, prefix="$", suffix=" TRILLION", source="Bloomberg Economics, February 2026")
G("c6-10t-map", a + 4.6, b, [(35, 150, 440), (30, 121, 700)], "REAL DATA", highlight=[{"iso": TW, "color": TEAL}, {"iso": US, "color": BLUE}, {"iso": CN, "color": AMBER}],
  markers=[mk([121.0, 24.8], "NOT THE COST OF ONE STRIKE", a + 4.8, WHITE, size=10)], source="Bloomberg Economics, February 2026")
a, b = S("p51"), S("p52")
R("c6-unknown", a, b, [(ISLAND, 1200), (ISLAND, 1350)], "SIMULATION", highlight=HLTW, legend=LEG, **FIX("MONTHS", "SIMULATION"),
  zones=[zn(circ(ISLAND, 260), a, AMBER, fill=0.09)],
  labels=[L([123.8, 25.2], "HOW MANY DIE: UNKNOWN", W("p51", "many"), WHITE), L([117.9, 23.4], "HOW LONG: UNKNOWN", W("p51", "long"), WHITE),
          L([123.8, 22.0], "HOW IT ENDS: UNKNOWN", W("p51", "war") - 0.6, YELLOW)])
a, b = S("p52"), S("p53")
R("c6-south", a, b, [(ISLAND, 820), ([120.6, 23.75], 640)], "SIMULATION", highlight=[hl(TW, TEAL, 0.18)], **FIX("MONTHS", "SIMULATION"),
  cities=[mk(GZ, "HSINCHU PARK", color=RED, kind="target", size=10), mk(TAINAN, "TAINAN: STANDING", W("p52", "plants"), TEAL, size=11),
          mk(KAOH, "KAOHSIUNG: STANDING", W("p52", "standing"), TEAL, size=11)],
  lines=[ln(KAOH, [117.5, 21.0], a + 0.3, a + 1.6, MUTED, dashed=True)],
  labels=[L([119.2, 22.7], "NO PLANES, NO SHIPS", W("p52", "ships"), YELLOW)])

add(id="end", type="endslate", start=round(S("p53"), 3), end=END, tag="", title="Is it nuclear?", line="The missiles nobody can tell apart.")

# ------------------------------------------------------------------ output
shots.sort(key=lambda s: s["start"])
# no card holds over 3.9 s: hand the remainder to the moving shot that follows it
for i, s in enumerate(shots[:-1]):
    nx = shots[i + 1]
    if s["type"] not in ("number", "stamp", "bars") or s["end"] - s["start"] <= 3.9 or nx["type"] not in ("region", "city", "globe"):
        continue
    d = round(s["end"] - (s["start"] + 3.8), 3)
    s["end"] = round(s["start"] + 3.8, 3)
    nx["start"] = s["end"]
    for k, v in nx.items():
        if k == "camera":
            for key in v[1:]:
                key["t"] = round(key["t"] + d, 2)
        elif isinstance(v, list):
            for it in v:
                if isinstance(it, dict):
                    for tk in ("t", "t0", "t1", "until"):
                        if isinstance(it.get(tk), (int, float)):
                            it[tk] = round(it[tk] + d, 2)
    if "flashT" in nx:
        nx["flashT"] = round(nx["flashT"] + d, 2)
booms = sorted(round(s["start"] + s["flashT"], 2) for s in shots if s.get("flashT") is not None)
b0 = round(min(FLASH_T - 0.3, W("p01", "simulation") - 0.3), 2)
episode = {"slug": EP.name, "fps": 60, "width": 1920, "height": 1080, "durationSeconds": END,
           "banner": {"start": b0, "end": round(b0 + 3.0, 2)},
           "musicPlan": [
               {"src": "bed_tense.mp3", "from": 0, "to": S("p04") + 1, "loop": [3, 92], "gain_db": -14},
               {"src": "bed.mp3", "from": S("p04") - 1, "to": S("p15") + 1, "loop": [2, 174], "gain_db": -17},
               {"src": "bed_tense.mp3", "from": S("p15") - 1, "to": END, "loop": [3, 92], "gain_db": -14},
           ],
           "sfxPlan": [{"src": "impact.mp3", "t": s["start"] + 0.15, "gain_db": -9} for s in shots if s["type"] == "chapter"]
                    + [{"src": "whoosh.mp3", "t": max(0, s["start"] - 0.4), "gain_db": -14} for s in shots if s["type"] == "stamp"]
                    + [{"src": "boom.mp3", "t": t, "gain_db": -4} for t in booms],
           "attribution": "Maps: Natural Earth (public domain); OpenStreetMap contributors (ODbL) via OpenFreeMap and OpenMapTiles. Imagery: NASA Blue Marble and Black Marble. Narration: AI-generated.",
           "shots": shots}
(EP / "episode.json").write_text(json.dumps(episode, indent=1, ensure_ascii=False), encoding="utf-8")
prev = 0
for s in shots:
    flag = "" if abs(s["start"] - prev) < 0.01 else f"  <-- gap/overlap {s['start'] - prev:+.2f}"
    dur = s["end"] - s["start"]
    flag += "  <-- SHORT" if dur < 1.2 else ""
    flag += "  <-- LONG" if dur > 12 else ""
    print(f"{s['id']:16} {s['type']:9} {s['start']:7.1f} {s['end']:7.1f} {dur:5.1f}{flag}")
    prev = s["end"]
print(len(shots), "shots,", END, "s")
