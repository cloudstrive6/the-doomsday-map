"""Director pass for episode 038: one simulated Kinzhal launch at Lask air base, two endings (conventional, nuclear).
Payoff first: the missile closes on Lask and the flash lands on the word "flash" (about 4 s) under the banner.
Colours: Russia and China amber, NATO, Poland and the US blue, Ukraine teal, red only for nuclear strikes and SIMULATION,
orange for the conventional ending, white neutral, yellow highlights. Air burst: no crater, no fallout plume, anywhere.
"""
import json
import math
from pathlib import Path

EP = Path(__file__).parent
timing = json.load(open(EP / "narration" / "timing.json", encoding="utf-8"))
sc = json.load(open(EP / "scenario.computed.json", encoding="utf-8"))
WORDS = json.load(open(EP / "narration" / "words.json", encoding="utf-8"))
CITY = json.load(open(EP.parents[1] / "video" / "public" / "city" / "lask.json", encoding="utf-8"))
U = {u["id"]: u for u in timing["units"]}
RED, TEAL, AMBER, ORANGE, WHITE, YELLOW, BLUE = "#FF3B3B", "#3ED6C8", "#F2B01E", "#FF7A1A", "#FFFFFF", "#FFD23F", "#6EA8FF"
MUTED = "#8FA0B5"
SUN = sc["sun"]
ST = next(s for s in sc["strikes"] if s["id"] == "kinzhal-nuclear")
FX = ST["effects"]
FLIGHT_S = ST["flight_min"] * 60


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
CHKAL = [20.42, 54.77]
LASK = [19.1335, 51.593]
LODZ = [19.457, 51.769]
WARSAW = [21.01, 52.23]
KBORDER = [19.75, 54.40]
MOSCOW = [37.6, 55.75]
ANDOYA = [16.0, 69.3]
BARENTS = [42.0, 74.0]
SIRSA = [75.0, 29.5]
CHANNU = [72.35, 30.44]
PRZEW = [23.92, 50.47]
DNIPRO = [35.05, 48.47]
KAPYAR = [46.0, 48.6]
WASH = [-77.04, 38.9]
BRUSSELS = [4.35, 50.85]
LONDON = [-0.12, 51.5]
PARIS = [2.35, 48.85]
BERLIN = [13.4, 52.52]
ROME = [12.5, 41.9]
OTTAWA = [-75.7, 45.42]
VILNIUS = [25.28, 54.69]
MADRID = [-3.7, 40.42]
KYIV = [30.52, 50.45]
POLAND, RUSSIA, UKRAINE, NORWAY, INDIA, PAKISTAN, CHINA, USA = "616", "643", "804", "578", "356", "586", "156", "840"
# the 3 km runway as mapped by OpenStreetMap (the only two-point aeroway line about that long at the base)
RUNWAY = next(a["pts"] for a in CITY["aeroway"] if a["type"] == 2 and 0.035 < abs(a["pts"][-1][0] - a["pts"][0][0]) < 0.05
              and abs(a["pts"][0][1] - GZ[1]) < 0.01)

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
                    if it["t"] > b - 1.2:
                        print(f"LATE {key} {it.get('text') or it.get('label')} {it['t']:.1f} in {a:.1f}-{b:.1f}")
                        it["t"] = b - 1.2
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
LOCAL = [("PABIANICE", [19.354, 51.664]), ("ZDUNSKA WOLA", [18.933, 51.603]), ("BELCHATOW", [19.369, 51.367]),
         ("PIOTRKOW", [19.70, 51.405]), ("SIERADZ", [18.738, 51.594])]
NATIONAL = [("WARSAW", WARSAW), ("GDANSK", [18.65, 54.35]), ("KRAKOW", [19.94, 50.06]), ("POZNAN", [16.93, 52.41]),
            ("KALININGRAD", [20.51, 54.71]), ("VILNIUS", VILNIUS), ("MINSK", [27.56, 53.9]), ("BERLIN", BERLIN), ("LVIV", [24.03, 49.84])]
EAST = [("MOSCOW", MOSCOW), ("KYIV", KYIV), ("ODESA", [30.73, 46.48]), ("KHARKIV", [36.23, 49.99]), ("MINSK", [27.56, 53.9]),
        ("ST PETERSBURG", [30.3, 59.94]), ("VORONEZH", [39.2, 51.67]), ("WARSAW", WARSAW), ("VOLGOGRAD", [44.5, 48.7]),
        ("CHERNIHIV", [31.29, 51.49]), ("ZHYTOMYR", [28.66, 50.25]), ("CHERKASY", [32.06, 49.44]), ("VINNYTSIA", [28.47, 49.23]), ("POLTAVA", [34.55, 49.59])]


def km_between(p, q):
    return math.hypot((p[0] - q[0]) * 111.2 * math.cos(math.radians(q[1])), (p[1] - q[1]) * 111.2)


def inside(at, ks):
    """at sits in the frame, about 6% clear of the edges, at every camera key"""
    return all(abs(at[0] - k["center"][0]) * 111.2 * math.cos(math.radians(k["center"][1])) < 0.44 * k["widthKm"]
               and abs(at[1] - k["center"][1]) * 111.2 < 0.25 * k["widthKm"] for k in ks)


def context(cam_keys, kw):
    w = min(k["widthKm"] for k in cam_keys)
    wmax = max(k["widthKm"] for k in cam_keys)
    isos = {h["iso"] for h in kw.get("highlight", [])}
    if wmax > 3600 or not isos & {POLAND, UKRAINE, RUSSIA}:
        return
    lon = cam_keys[0]["center"][0]
    pool = LOCAL if wmax < 400 else (EAST if lon > 27 else NATIONAL)
    named = [i for key in ("cities", "labels") for i in kw.get(key, [])]
    clear = max(12, w * 0.09)
    extra = [mk(at, name, None, MUTED, size=4) for name, at in pool
             if inside(at, cam_keys) and all(km_between(at, i["at"]) > clear for i in named)
             and not any(name.split()[0] in (i.get("text") or i.get("label") or "") for i in named)]
    kw["cities"] = list(kw.get("cities", [])) + extra


def R(sid, a, b, cam, tag, ctx=True, **kw):
    ks = keys_for(a, b, cam)
    if ctx:
        context(ks, kw)
    add(id=sid, type="region", start=round(a, 3), end=round(b, 3), tag=tag,
        view={"center": ks[0]["center"], "widthKm": ks[0]["widthKm"]}, camera=ks, **localise(kw, a, b))


def C(sid, a, b, cam, tag, rings=(), flash=None, **kw):
    ks = keys_for(a, b, cam)
    rs = []
    for r in rings:
        r = dict(r)
        r["t"] = round(max(-2.0, r["t"] - a), 2)
        rs.append(r)
    sh = dict(id=sid, type="city", start=round(a, 3), end=round(b, 3), tag=tag, city="lask", gz=GZ,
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


def ring(key, t):
    d = {"p20": {"km": round(FX["psi20_km"], 1), "label": "HEAVY BLAST", "color": ORANGE, "angle": 55},
         "p5": {"km": round(FX["psi5_km"], 1), "label": "HOMES COLLAPSE", "color": RED, "angle": 75},
         "b": {"km": round(FX["thermal3_km"], 1), "label": "BURNS", "color": AMBER, "angle": 125},
         "p1": {"km": round(FX["psi1_km"], 1), "label": "WINDOWS", "color": YELLOW, "angle": 230}}[key]
    return dict(d, t=t)


FIREBALL = [{"points": circ(GZ, FX["fireball_km"]), "color": WHITE}]
RWY = [{"points": RUNWAY, "color": TEAL}]


def mmss(s):
    s = int(round(max(0, s)))
    return f"{s // 60:02d}:{s % 60:02d}"


def FIX(clock, label="POLISH TIME (SIM)"):
    return {"clock": clock, "clockLabel": label, "clockRate": 0}


def TP(sec, a, b, sec_end):
    """ticking flight clock: story second `sec` at a, `sec_end` at b"""
    return {"clock": "T+" + mmss(sec), "clockLabel": "SINCE RELEASE (SIM)", "clockRate": round((sec_end - sec) / (b - a), 2)}


def pos(sec):
    return lerp_pt(LAUNCH, GZ, max(0.0, min(1.0, sec / FLIGHT_S)))


def flight(a, b, s0, s1, label=None):
    """track drawn to the story position s0 at a, advancing to s1 at b"""
    lines = [ln(pos(s0), pos(s1), a, b, AMBER, width=4)]
    if s0 > 0:
        lines.insert(0, ln(LAUNCH, pos(s0), a - 1, a, AMBER, width=4))
    return dict(lines=lines, ships=[ship([pos(s0), pos(s1)], a, b, AMBER, label)])


END = round(max(w["end"] for w in WORDS if not w["word"].startswith("[")) + 10, 2)
FLASH_T = W("p01", "flash")

# ================================================================== cold open (payoff first)
R("open-in", 0.0, FLASH_T, [([19.5, 53.0], 1100), ([19.3, 52.0], 750)], "SIMULATION", highlight=HLPR, **FIX("05:34"),
  cities=[mk(GZ, "LASK AIR BASE", color=RED, kind="target", size=10), mk(LODZ, "LODZ"), mk(WARSAW, "WARSAW")],
  lines=[ln(LAUNCH, pos(120), 0.0, 0.05, AMBER, width=4), ln(pos(120), GZ, 0.1, FLASH_T - 0.05, AMBER, width=4)],
  ships=[ship([pos(120), GZ], 0.1, FLASH_T - 0.05)])
shots[-1]["lines"][0].update(t0=-1.0, t1=-0.5)
a, b = FLASH_T, S("p02")
C("open-flash", a, b, [(GZ, 5.0), (GZ, 9.0), (GZ, 14.0)], "SIMULATION", flash=a + 0.1, **FIX("05:34"),
  rings=[ring("p5", a + 0.9), ring("p1", a + 2.4)], outlines=FIREBALL,
  labels=[L(offp(GZ, -2.0, 1.6), "LASK AIR BASE, POLAND", a + 1.2), L(offp(GZ, 1.6, -1.8), "SIMULATION: NOT REAL", W("p01", "simulation"), RED)])
a, b = S("p02"), W("p02", "toward")
R("open-release", a, b, [(CHKAL, 330), ([20.3, 54.2], 520)], "SIMULATION", highlight=HLPR, legend=LEG, **FIX("05:30"),
  cities=[mk(LAUNCH, "RUSSIAN JET (SIM)", color=AMBER, kind="base", size=10)],
  labels=[L([20.8, 55.25], "FOUR MINUTES EARLIER", W("p02", "minutes"), YELLOW)],
  lines=[ln(LAUNCH, pos(60), W("p02", "drops"), b, AMBER, width=4)],
  ships=[ship([LAUNCH, pos(60)], W("p02", "drops"), b, AMBER, "ONE MISSILE", 15, W("p02", "drops"))])
a, b = b, S("p03")
R("open-south", a, b, [([19.8, 53.4], 1100), ([19.7, 53.0], 900)], "SIMULATION", highlight=HLPR, legend=LEG, **FIX("05:31"),
  cities=[mk(GZ, "LASK AIR BASE", color=RED, kind="target", size=10), mk(WARSAW, "WARSAW", a + 0.8)],
  **flight(a, b, 60, 120))
a, b = S("p03"), W("p03", "can", 2)
G("open-track", a, b, [(52, 14, 1900), (52, 22, 2600)], "SIMULATION", highlight=[{"iso": POLAND, "color": BLUE}, {"iso": RUSSIA, "color": AMBER}],
  markers=[mk(BRUSSELS, "PEOPLE TRACKING IT", W("p03", "tracking"), BLUE), mk(GZ, "WHERE IT IS GOING", W("p03", "going") - 0.4, WHITE, "target", 9)],
  arcs=[arc(LAUNCH, GZ, a + 0.1, b - 0.2, AMBER, 0.25)], **FIX("05:31"))
a, b = b, S("p04")
R("open-question", a, b, [([19.6, 52.7], 900), ([19.5, 52.4], 750)], "SIMULATION", highlight=HLPR, **FIX("05:32"),
  cities=[mk(GZ, "LASK", color=RED, kind="target", size=10)],
  labels=[L(pos(150), "IS IT NUCLEAR?", a + 0.2, YELLOW)], **flight(a, b, 140, 170))
a, b = S("p04"), W("p04", "same")
R("open-two", a, b, [([19.5, 53.0], 1000), ([19.5, 53.0], 820)], "SIMULATION", highlight=HLPR, legend=LEG,
  cities=[mk(LAUNCH, "ONE LAUNCH", color=AMBER, kind="base", size=10), mk(GZ, "TWO ENDINGS", W("p04", "two"), YELLOW, "target", 11)],
  lines=[ln(LAUNCH, GZ, a + 0.2, b, AMBER)])
a, b = b, W("p04", "only")
R("open-same", a, b, [([19.8, 53.2], 750), ([19.9, 53.2], 820)], "SIMULATION", highlight=HLPR, legend=LEG,
  cities=[mk(GZ, "SAME TARGET", color=WHITE, kind="target", size=10)],
  labels=[L(LAUNCH, "SAME JET", a + 0.05, AMBER), L(pos(100), "SAME MISSILE", W("p04", "missile") - 0.1, AMBER), L(pos(190), "SAME PATH", W("p04", "path") - 0.3, AMBER)],
  lines=[ln(LAUNCH, GZ, a - 1, a, AMBER, width=4)])
a, b = b, 34.0
C("open-one", a, b, [(GZ, 12.0), (GZ, 8.0)], "SIMULATION", flash=W("p04", "flash"), rings=[ring("p5", W("p04", "flash") + 0.3)],
  labels=[L(offp(GZ, -1.6, 1.4), "ONLY ONE ENDS IN THAT FLASH", a + 0.05, YELLOW)])

# ================================================================== chapter 01: the jet that sets off the sirens [REAL DATA]
a = chapter("c1-card", b, "CHAPTER 01", "The jet that sets off the sirens", "REAL DATA")
b = W("p05", "and")
R("c1-takeoff", a, b, [([37.0, 53.0], 1500), ([35.0, 51.0], 2300)], "REAL DATA", highlight=[hl(RUSSIA, AMBER, 0.16), hl(UKRAINE, TEAL, 0.16)],
  countryLabels=[cl(UKRAINE, "UKRAINE", TEAL), cl(RUSSIA, "RUSSIA", AMBER)], source="Ukrainska Pravda, 14 November 2023",
  labels=[L([42.0, 55.5], "ONE FIGHTER JET TAKES OFF", W("p05", "fighter"), AMBER)],
  ships=[ship([[44.0, 52.5], [39.0, 53.0]], a, b, AMBER)])
a, b = b, W("p05", "it", 1)
R("c1-alert", a, b, [([32.0, 49.0], 2100), ([31.5, 48.8], 1500)], "REAL DATA", highlight=[hl(UKRAINE, TEAL, 0.3), hl(RUSSIA, AMBER, 0.12)],
  countryLabels=[cl(UKRAINE, "UKRAINE", TEAL)], source="Ukrainska Pravda, 14 November 2023",
  cities=[mk(KYIV, "KYIV", color=TEAL)], labels=[L([31.0, 46.6], "MISSILE ALERT: WHOLE COUNTRY", W("p05", "all"), YELLOW)])
a, b = b, S("p06")
CARD("c1-240", "number", a, b - 0.0 if b - a <= 4.0 else a + 4.0, "REAL DATA", value="2 H 40 MIN", label="LENGTH OF THAT ONE ALERT", sub="one take-off, 14 November 2023", color=YELLOW, source="Ukrainska Pravda; New Voice of Ukraine")
a, b = shots[-1]["end"], W("p06", "which")
R("c1-mig", a, b, [([33.0, 50.0], 2600), ([41.0, 53.0], 1500)], "REAL DATA", highlight=[hl(RUSSIA, AMBER, 0.16), hl(UKRAINE, TEAL, 0.16)], source="CSIS Missile Threat",
  countryLabels=[cl(UKRAINE, "UKRAINE", TEAL)],
  labels=[L([41.0, 55.0], "THE JET: MIG-31K", W("p06", "mig-31k"), AMBER), L([41.0, 51.2], "MISSILE: KINZHAL, THE DAGGER", W("p06", "kinzhal"), YELLOW)],
  ships=[ship([[46.0, 54.0], [39.0, 53.0]], a, b + 2, AMBER)])
a, b = b, W("p06", "it", 2)
R("c1-reach", a, b, [([33.0, 49.5], 1900), ([31.5, 48.8], 2700)], "REAL DATA", highlight=[hl(RUSSIA, AMBER, 0.16), hl(UKRAINE, TEAL, 0.2)], source="Kyiv Post; Ukrainska Pravda",
  countryLabels=[cl(UKRAINE, "UKRAINE", TEAL)],
  labels=[L([31.0, 45.0], "ANY REGION OF UKRAINE", W("p06", "region"), YELLOW)],
  lines=[ln([40.0, 52.0], [24.0, 49.8], W("p06", "reach"), W("p06", "reach") + 1.2, AMBER, dashed=True), ln([40.0, 52.0], [30.7, 46.5], W("p06", "from"), W("p06", "from") + 1.0, AMBER, dashed=True)],
  ships=[ship([[41.0, 52.5], [40.0, 52.0]], a, b, AMBER)])
a, b = b, S("p07")
R("c1-same", a, b, [([20.0, 53.2], 900), ([19.7, 53.0], 800)], "SIMULATION", highlight=HLPR, legend=LEG,
  cities=[mk(LAUNCH, "SAME JET AND MISSILE (SIM)", color=AMBER, kind="base", size=10), mk(GZ, "LASK AIR BASE", W("p06", "simulation"), RED, "target", 10)],
  lines=[ln(LAUNCH, GZ, a + 0.3, b - 0.3, AMBER, dashed=True)])
a, b = S("p07"), W("p07", "every")
R("c1-either", a, b, [([36.0, 52.0], 2800), ([36.0, 52.0], 2500)], "REAL DATA", highlight=[hl(RUSSIA, AMBER, 0.16), hl(UKRAINE, TEAL, 0.18)], source="NTI 2019; CSIS Missile Threat",
  cities=[mk([39.0, 52.6], "KINZHAL", color=AMBER, kind="base", size=12)],
  labels=[L([36.0, 51.2], "CONVENTIONAL WARHEAD", W("p07", "conventional"), ORANGE), L([42.0, 51.2], "OR NUCLEAR WARHEAD", W("p07", "nuclear"), RED)])
a, b = b, W("p07", "in", 2)
R("c1-combat", a, b, [([33.0, 49.5], 1500), ([32.0, 49.0], 1150)], "REAL DATA", highlight=[hl(UKRAINE, TEAL, 0.2), hl(RUSSIA, AMBER, 0.12)], source="Kyiv Independent",
  countryLabels=[cl(UKRAINE, "UKRAINE", TEAL)],
  lines=[ln([39.0, 52.0], KYIV, W("p07", "known") - 0.2, W("p07", "known") + 1.0, ORANGE, dashed=True)],
  labels=[L([31.5, 47.2], "EVERY KNOWN COMBAT USE: CONVENTIONAL", W("p07", "combat"), ORANGE)])
a, b = b, W("p07", "found")
CARD("c1-2019", "stamp", a, b, "REAL DATA", text="2019", line="NUCLEAR THREAT INITIATIVE REVIEW", color=WHITE, source="NTI, 2019")
a, b = b, S("p08")
R("c1-noreport", a, b, [([42.0, 55.0], 2400), ([38.0, 54.0], 1500)], "REAL DATA", highlight=[hl(RUSSIA, AMBER, 0.16)], source="NTI, 2019",
  countryLabels=[cl(RUSSIA, "RUSSIA", AMBER)],
  labels=[L([38.0, 52.6], "NO REPORT OF A NUCLEAR ONE DEPLOYED", W("p07", "report"), YELLOW), L([38.0, 50.6], "IT CAN CARRY ONE", W("p07", "carrying"), WHITE)])
a, b = S("p08"), W("p08", "so")
R("c1-iskander", a, b, [([30.0, 54.0], 2600), ([27.0, 54.0], 1500)], "REAL DATA", highlight=[hl(RUSSIA, AMBER, 0.16)], source="CSIS; Bulletin of the Atomic Scientists",
  countryLabels=[cl(RUSSIA, "RUSSIA", AMBER)],
  labels=[L([30.0, 58.0], "NOT ALONE", a + 0.2, YELLOW), L(LAUNCH, "ISKANDER: FIRED FROM TRUCKS", W("p08", "iskander"), AMBER), L([28.0, 50.5], "EITHER WARHEAD", W("p08", "either"), WHITE)])
a, b = b, W("p08", "western")
G("c1-df26", a, b, [(30, 112, 520), (24, 125, 640)], "REAL DATA", highlight=[{"iso": CHINA, "color": AMBER}], source="CSIS Missile Threat; Pentagon 2025 report",
  markers=[mk([108.0, 33.0], "CHINA: DF-26", W("p08", "df-26"), AMBER, "base", 10), mk([144.8, 13.5], "CAN SWAP WARHEADS", W("p08", "swap"), WHITE)],
  arcs=[arc([108.0, 33.0], [144.8, 13.5], W("p08", "china's"), b - 0.5, AMBER, 0.3)])
a, b = b, S("p09")
G("c1-west", a, b, [(45, -40, 520), (48, -5, 800)], "REAL DATA", highlight=[{"iso": USA, "color": BLUE}], source="Carnegie (Acton, 2020)",
  markers=[mk([-97.0, 37.0], "WESTERN JETS WITH US BOMBS", W("p08", "aircraft"), BLUE), mk([10.0, 50.0], "ALSO FLY CONVENTIONAL", W("p08", "conventional"), WHITE)])
a, b = S("p09"), W("p09", "that")
G("c1-sat", a, b, [(45, 30, 420), (55, 45, 620)], "REAL DATA", highlight=[{"iso": RUSSIA, "color": AMBER}], source="CSIS Missile Threat (SBIRS)",
  markers=[mk([60.0, 5.0], "US SATELLITE SEES HEAT", W("p09", "satellites"), BLUE, "sub", 10), mk(KAPYAR, "ROCKET LAUNCH", W("p09", "launch"), AMBER),
           mk([74.0, 46.5], "ESTIMATED LANDING", W("p09", "land") - 0.6, WHITE, "target", 9)],
  arcs=[arc(KAPYAR, [74.0, 46.5], W("p09", "heat"), b - 0.4, AMBER, 0.3)])
a, b = b, b + 3.6
CARD("c1-inside", "radar", a, b, "REAL DATA", title="DUAL-CAPABLE MISSILE", lines=[{"k": "HEAT", "v": "SEEN"}, {"k": "PATH", "v": "ESTIMATED"}, {"k": "WARHEAD", "v": "UNKNOWN"}], tracks=1, big="INSIDE: ?", bigColor=YELLOW)
a, b = shots[-1]["end"], W("p09", "might")
G("c1-congress", a, b, [(40, -85, 650), (55, 20, 450), (55, 45, 600)], "REAL DATA", highlight=[{"iso": USA, "color": BLUE}, {"iso": RUSSIA, "color": AMBER}], source="Congressional Research Service",
  markers=[mk(WASH, "REPORT TO CONGRESS", W("p09", "report"), BLUE), mk(MOSCOW, "RUSSIA WATCHING", W("p09", "russia"), AMBER)])
a, b = b, S("p10")
R("c1-both", a, b, [([45.0, 56.0], 4200), ([20.0, 55.0], 6000)], "REAL DATA", highlight=[hl(RUSSIA, AMBER, 0.16), hl(USA, BLUE, 0.14)], source="Congressional Research Service",
  countryLabels=[cl(RUSSIA, "RUSSIA", AMBER)],
  labels=[L(MOSCOW, "NUCLEAR OR NOT?", W("p09", "nuclear") , YELLOW), L([10.0, 63.0], "THE PROBLEM WORKS BOTH WAYS", W("p09", "problem"), WHITE)],
  lines=[ln([-5.0, 58.0], MOSCOW, a + 0.4, b - 0.6, BLUE, dashed=True)])
a, b = S("p10"), W("p10", "so")
R("c1-cannot", a, b, [([36.0, 51.0], 1100), ([37.5, 51.5], 1500)], "REAL DATA", highlight=[hl(UKRAINE, TEAL, 0.18), hl(RUSSIA, AMBER, 0.12)], source="Ukrainian Air Force spokesman, November 2023",
  countryLabels=[cl(UKRAINE, "UKRAINE", TEAL)],
  labels=[L([40.0, 53.8], "JET AIRBORNE", a + 0.3, AMBER), L([40.0, 49.6], "MISSILE ON IT? UNKNOWN", W("p10", "missile") - 0.8, YELLOW)],
  ships=[ship([[43.0, 52.0], [39.0, 52.6]], a, b, AMBER)])
a, b = b, S("p11")
R("c1-minutes", a, b, [([25.0, 53.0], 3000), ([22.0, 53.0], 1800)], "REAL DATA", highlight=HLPR, legend=LEG,
  labels=[L([18.0, 56.0], "ONLY MINUTES", W("p10", "minutes"), YELLOW), L([22.0, 50.0], "WHAT ARE THEY SEEING?", W("p10", "seeing"), WHITE)])

# ================================================================== chapter 02: misread in minutes [REAL HISTORY]
a = chapter("c2-card", S("p11"), "CHAPTER 02", "Misread in minutes", "REAL HISTORY")
b = W("p11", "president")
G("c2-norway", a, b, [(66, 15, 1100), (70, 30, 850), (68, 35, 1000)], "REAL HISTORY", highlight=[{"iso": NORWAY, "color": WHITE}, {"iso": RUSSIA, "color": AMBER}], source="National Security Archive; BBC",
  markers=[mk(ANDOYA, None, W("p11", "norway"), WHITE, "base", 10), mk(MOSCOW, "RUSSIAN RADAR", W("p11", "radar") if False else a + 0.2, AMBER), mk([0.0, 64.0], "NORWAY: SCIENCE ROCKET", W("p11", "norway"), WHITE, size=1), mk(BARENTS, "SUBMARINE MISSILE?", W("p11", "submarine"), YELLOW, "target", 10)],
  arcs=[arc(ANDOYA, BARENTS, W("p11", "norway"), b - 0.4, WHITE, 0.3)], **FIX("JAN 1995", "NORWEGIAN SEA"))
a, b = b, W("p11", "within")
R("c2-briefcase", a, b, [([33.0, 55.0], 3200), ([35.0, 55.5], 2400)], "REAL HISTORY", highlight=[hl(RUSSIA, AMBER, 0.16)], source="National Security Archive",
  cities=[mk(MOSCOW, "MOSCOW", color=AMBER, kind="target", size=12)],
  labels=[L([37.6, 54.6], "PRESIDENT'S NUCLEAR BRIEFCASE ON", W("p11", "briefcase"), YELLOW)], **FIX("JAN 1995", "MOSCOW"))
a, b = b, W("p11", "in", 2)
R("c2-away", a, b, [([22.0, 70.0], 1800), ([14.0, 74.0], 3000)], "REAL HISTORY", highlight=[hl(RUSSIA, AMBER, 0.14), hl(NORWAY, WHITE, 0.1)], source="National Security Archive",
  cities=[mk(ANDOYA, "LAUNCH", color=WHITE, kind="base", size=9)],
  lines=[ln(ANDOYA, [20.0, 78.0], a + 0.2, b, WHITE, width=4)],
  labels=[L([24.0, 74.0], "HEADING AWAY", W("p11", "away") - 0.3, YELLOW)])
a, b = b, S("p12")
R("c2-coming", a, b, [([19.8, 53.2], 1100), ([19.6, 52.8], 900)], "SIMULATION", highlight=HLPR, legend=LEG,
  cities=[mk(GZ, "LASK", color=RED, kind="target", size=10)],
  labels=[L(pos(100), "OURS KEEPS COMING", W("p11", "keeps"), RED)], **flight(a, b, 40, 150))
a, b = S("p12"), W("p12", "it")
G("c2-india", a, b, [(28, 60, 850), (30, 73, 1800)], "REAL HISTORY", highlight=[{"iso": INDIA, "color": WHITE}, {"iso": PAKISTAN, "color": YELLOW}], source="BBC; The Diplomat, 2022",
  markers=[mk(SIRSA, "INDIA FIRES BY ACCIDENT", W("p12", "india"), WHITE, "base", 10), mk(CHANNU, "PAKISTAN", W("p12", "pakistan"), YELLOW)],
  arcs=[arc(SIRSA, CHANNU, W("p12", "missile"), b - 0.3, WHITE, 0.25)], **FIX("MARCH 2022", "SOUTH ASIA"))
a, b = b, W("p12", "india", 2)
R("c2-unarmed", a, b, [([73.5, 30.0], 900), ([73.0, 30.2], 600)], "REAL HISTORY", highlight=[hl(INDIA, WHITE, 0.1), hl(PAKISTAN, YELLOW, 0.1)], source="BBC; The Diplomat, 2022",
  countryLabels=[cl(PAKISTAN, "PAKISTAN", YELLOW)],
  cities=[mk(CHANNU, "IMPACT", color=YELLOW, size=10), mk(SIRSA, "LAUNCH", color=WHITE, kind="base", size=9)],
  lines=[ln(SIRSA, CHANNU, a - 1, a, WHITE, dashed=True)],
  labels=[L([74.5, 29.2], "INDIA", a + 0.2, WHITE), L([73.6, 30.9], "UNDER 7 MINUTES", W("p12", "seven"), WHITE), L([73.0, 29.2], "NO WARHEAD, NOBODY HURT", W("p12", "warhead"), YELLOW)])
a, b = b, S("p13")
CARD("c2-two-days", "number", a, W("p12", "our"), "REAL HISTORY", value="2 DAYS", label="BEFORE INDIA SPOKE PUBLICLY", sub="March 2022", color=YELLOW, source="BBC, 2022")
R("c2-less", W("p12", "our"), b, [([20.0, 53.6], 1100), ([19.7, 53.0], 900)], "SIMULATION", highlight=HLPR, legend=LEG,
  cities=[mk(LAUNCH, "OURS: ABOUT 4 MINUTES", color=AMBER, kind="base", size=10), mk(GZ, "LASK", W("p12", "less"), RED, "target", 10)],
  lines=[ln(LAUNCH, GZ, W("p12", "our") + 0.2, b - 0.3, AMBER, dashed=True)])
a, b = S("p13"), W("p13", "polish", 2)
R("c2-przew", a, b, [([21.5, 51.5], 1100), ([23.5, 50.6], 420)], "REAL HISTORY", highlight=[hl(POLAND, BLUE, 0.14), hl(UKRAINE, TEAL, 0.14), hl(RUSSIA, AMBER, 0.14)], source="Polish prosecutors; Kyiv Independent",
  cities=[mk(PRZEW, "PRZEWODOW: 2 KILLED", W("p13", "przewodow"), YELLOW, "target", 11)],
  labels=[L([23.9, 51.1], "EARLY FEARS: RUSSIA", W("p13", "fears"), AMBER)], **FIX("NOV 2022", "EASTERN POLAND"))
a, b = b, W("p13", "there")
R("c2-ukr", a, b, [([24.2, 50.4], 420), ([24.8, 50.2], 620)], "REAL HISTORY", highlight=[hl(POLAND, BLUE, 0.14), hl(UKRAINE, TEAL, 0.2)], source="Polish prosecutors, September 2023",
  countryLabels=[cl(UKRAINE, "UKRAINE", TEAL)], cities=[mk(PRZEW, "PRZEWODOW", color=YELLOW, kind="target", size=11)],
  lines=[ln([25.6, 50.0], PRZEW, W("p13", "ukrainian") - 0.4, W("p13", "missile", 2) + 0.4, TEAL, dashed=True)],
  labels=[L([24.9, 49.7], "A UKRAINIAN AIR DEFENCE MISSILE", W("p13", "ukrainian") - 0.3, TEAL)])
a, b = b, S("p14")
R("c2-four", a, W("p13", "our"), [([23.0, 50.8], 700), ([22.0, 51.5], 1100)], "REAL HISTORY", highlight=[hl(POLAND, BLUE, 0.14), hl(UKRAINE, TEAL, 0.14)], source="Polish prosecutors, September 2023",
  cities=[mk(PRZEW, "PRZEWODOW", color=YELLOW, size=10)], labels=[L([22.6, 51.9], "THERE WAS TIME TO CORRECT IT", a + 0.2, WHITE)])
a = W("p13", "our")
CARD("c2-time", "timeline", a, b, "SIMULATION", title="TIME TO CORRECT A FIRST READING", sub="our story", total=4, unit="MIN",
     segments=[{"from": 0, "to": 4, "label": "ABOUT 4 MINUTES", "color": AMBER}], cursorTo=4)
a, b = S("p14"), W("p14", "parts")
R("c2-range", a, b, [(CHKAL, 1900), ([20.0, 53.2], 1500)], "REAL DATA", highlight=HLPR, legend=LEG, source="CSIS analysis, 2021",
  cities=[mk(CHKAL, "A RELEASE POINT", color=AMBER, kind="base", size=10)],
  rings=[rg(CHKAL, 480, W("p14", "fly"), AMBER, dashed=True)],
  labels=[L([20.4, 50.2], "REACH AFTER RELEASE: 460 TO 500 KM", W("p14", "four"), AMBER)])
a, b = b, W("p14", "so")
R("c2-close", a, b, [([19.8, 53.2], 1100), ([19.6, 53.0], 950)], "REAL DATA", highlight=HLPR, legend=LEG, source="FAS, 2023",
  countryLabels=[cl(POLAND, "POLAND", BLUE)], cities=[mk(GZ, "LASK", color=BLUE, size=10)],
  lines=[ln(KBORDER, GZ, W("p14", "closer"), W("p14", "closer") + 1.2, YELLOW, dashed=True)],
  labels=[L(lerp_pt(KBORDER, GZ, 0.45), "ABOUT 320 KM TO RUSSIA", W("p14", "russian"), YELLOW)])
a, b = b, S("p15")
R("c2-why", a, b, [([22.0, 53.0], 2400), ([19.5, 52.0], 1300)], "REAL DATA", highlight=HLPR, legend=LEG,
  labels=[L([20.0, 53.6], "WHY FIRE ONE THERE?", W("p14", "fire"), YELLOW)])

# ================================================================== chapter 03: the trigger [SIMULATION]
a = chapter("c3-card", S("p15"), "CHAPTER 03", "The trigger", "SIMULATION")
b = W("p15", "russia's")
R("c3-crisis", a, b, [([22.0, 53.0], 2300), ([21.0, 53.5], 1400)], "SIMULATION", highlight=HLPR, legend=LEG,
  countryLabels=[cl(POLAND, "POLAND", BLUE), cl(RUSSIA, "RUSSIA", AMBER)],
  labels=[L([20.0, 56.3], "OUR SCENARIO: A CRISIS", a + 0.1, RED), L([23.5, 50.0], "STRIKES AND AIRSPACE", W("p15", "airspace"), YELLOW), L([18.5, 50.1], "NO DATE", W("p15", "date") - 0.5, WHITE)])
a, b = b, S("p16")
R("c3-choose", a, b, [([22.0, 53.5], 1700), ([20.0, 52.4], 1100)], "SIMULATION", highlight=HLPR, legend=LEG,
  cities=[mk(GZ, "ONE AIR BASE", W("p15", "one"), RED, "target", 13)],
  labels=[L([20.3, 52.6], "A LIMITED STRIKE", W("p15", "limited"), RED)])
a, b = S("p16"), W("p16", "the")
C("c3-base", a, b, [(GZ, 14.0), (GZ, 6.0)], "REAL DATA", outlines=RWY, source="Polish Air Force; DVIDS",
  labels=[L(offp(GZ, -1.6, 1.3), "LASK AIR BASE", W("p16", "base"), BLUE), L(offp(GZ, 1.0, -0.9), "3 KM RUNWAY", W("p16", "base") + 0.9, TEAL), L(offp(GZ, -1.2, -1.6), "POLISH F-16S", W("p16", "f-16s"), WHITE)])
a, b = b, W("p16", "poland", 2)
C("c3-f35", a, b, [(offp(GZ, 0.6, 0), 4.0), (GZ, 9.0)], "REAL DATA", outlines=RWY, source="DVIDS; Notes from Poland; FAS",
  labels=[L(offp(GZ, -0.9, 0.7), "FIRST POLISH F-35S, 2026", W("p16", "f-35s"), BLUE), L(offp(GZ, 1.0, -0.8), "US AIR FORCE DETACHMENT", W("p16", "american"), BLUE)])
a, b = b, S("p17")
R("c3-nonukes", a, b, [([19.5, 52.0], 1100), ([19.2, 52.0], 800)], "REAL DATA", highlight=[hl(POLAND, BLUE, 0.2)], source="PBS / AP, June 2026",
  countryLabels=[cl(POLAND, "POLAND", BLUE)], cities=[mk(GZ, "LASK", color=BLUE, size=10)],
  labels=[L([19.2, 50.4], "NO US NUCLEAR WEAPONS IN POLAND", W("p16", "nuclear"), YELLOW)])
a, b = S("p17"), W("p17", "the", 2)
R("c3-lodz", a, b, [([19.3, 51.7], 750), ([19.3, 51.7], 720)], "REAL DATA", highlight=[hl(POLAND, BLUE, 0.1)], source="Polish city population data",
  cities=[mk(GZ, "AIR BASE", color=BLUE, kind="target", size=10), mk(LODZ, "LODZ: ABOUT 640,000", W("p17", "six"), WHITE, size=11)],
  lines=[ln(GZ, LODZ, W("p17", "lies"), W("p17", "lies") + 1.2, YELLOW, dashed=True)],
  labels=[L(lerp_pt(GZ, LODZ, 0.5), "ABOUT 30 KM", W("p17", "thirty"), YELLOW)])
a, b = b, S("p18")
C("c3-town", a, b, [(offp(GZ, -1.6, 2.2), 14.0), (offp(GZ, -2.0, 2.6), 9.0)], "REAL DATA", source="Polish city population data",
  sites=[{"at": LASK, "color": WHITE}, {"at": GZ, "color": BLUE}],
  labels=[L(LASK, "LASK TOWN: ABOUT 17,000", W("p17", "seventeen"), WHITE), L(GZ, "AIR BASE", a + 0.2, BLUE)])
a, b = S("p18"), W("p18", "russia", 1)
R("c3-chkal", a, b, [([20.6, 54.4], 1000), (CHKAL, 320)], "SIMULATION", highlight=HLPR, legend=LEG,
  cities=[mk(CHKAL, "CHKALOVSK AIRFIELD", W("p18", "chkalovsk"), AMBER, "base", 12)],
  labels=[L([20.5, 55.15], "KALININGRAD REGION, RUSSIA", W("p18", "kaliningrad"), AMBER), L([20.4, 54.45], "WE PLACE THE JET HERE", a + 0.3, RED)])
a, b = b, W("p18", "from")
R("c3-moved", a, b, [([22.0, 54.5], 1100), ([20.5, 54.7], 600)], "REAL DATA", highlight=HLPR, legend=LEG, source="Reuters and Russian defence ministry reporting, 2022",
  cities=[mk(CHKAL, "CHKALOVSK", color=AMBER, kind="base", size=11)],
  labels=[L([20.4, 55.2], "KINZHAL JETS MOVED IN, 2022", W("p18", "moved"), AMBER), L([20.4, 54.1], "THERE NOW? NOT ESTABLISHED", W("p18", "established"), YELLOW), L([22.3, 54.75], "OUR CHOICE", W("p18", "choice"), RED)],
  ships=[ship([[24.5, 55.6], CHKAL], a + 0.2, W("p18", "whether"), AMBER)])
a, b = b, S("p19")
R("c3-reach", a, b, [([20.2, 53.4], 1200), ([20.0, 53.0], 1500)], "SIMULATION", highlight=HLPR, legend=LEG,
  cities=[mk(CHKAL, "JET", color=AMBER, kind="base", size=10), mk(GZ, "LASK: ABOUT 360 KM", W("p18", "base"), RED, "target", 11)],
  rings=[rg(CHKAL, 480, W("p18", "reach"), AMBER, dashed=True)], lines=[ln(LAUNCH, GZ, W("p18", "within"), W("p18", "within") + 1.4, AMBER, dashed=True)],
  labels=[L([20.4, 50.3], "WITHIN ITS OWN REACH", W("p18", "reach"), WHITE)])
a, b = S("p19"), W("p19", "russia's")
R("c3-step", a, b, [([20.0, 53.0], 1500), ([21.0, 54.6], 800)], "SIMULATION", highlight=HLPR, legend=LEG,
  cities=[mk(CHKAL, "CHKALOVSK", color=AMBER, kind="base", size=10)],
  labels=[L([21.0, 55.4], "NUCLEAR ENDING: ONE MORE STEP", a + 0.2, RED), L([21.0, 53.8], "TAKEN EARLIER", W("p19", "earlier") - 0.3, YELLOW)])
a, b = b, W("p19", "in", 2)
R("c3-storage", a, b, [([28.0, 55.0], 2200), ([23.0, 54.9], 1200), ([21.4, 54.7], 800)], "REAL DATA", highlight=HLPR,
  cities=[mk([18.65, 54.35], "GDANSK", color=MUTED, size=4), mk([20.51, 54.71], "KALININGRAD", color=MUTED, size=4), mk(VILNIUS, "VILNIUS", color=MUTED, size=4)], source="Bulletin of the Atomic Scientists, 2026",
  labels=[L([23.5, 56.6], "SHORTER-RANGE WARHEADS: IN STORAGE", W("p19", "warheads"), AMBER), L([23.5, 54.3], "APART FROM THEIR MISSILES", W("p19", "apart"), YELLOW),
          L([21.6, 54.6], "SUSPECTED STORAGE SITE", W("p19", "suspected"), AMBER)])
a, b = b, S("p20")
R("c3-fetch", a, b, [([21.0, 54.7], 480), ([20.7, 54.75], 340)], "SIMULATION", highlight=HLPR, legend=LEG,
  cities=[mk(CHKAL, "JET", color=AMBER, kind="base", size=11), mk([21.8, 54.6], "STORE: SPOT NOT REAL", a + 0.1, WHITE, "ring", 11)],
  lines=[ln([21.8, 54.6], CHKAL, W("p19", "orders"), W("p19", "fitted") + 0.3, RED, width=4)],
  labels=[L([20.9, 54.3], "ASSUMED: WARHEAD FITTED", W("p19", "fitted"), RED)])
a, b = S("p20"), W("p20", "an")
R("c3-watch", a, b, [([16.0, 53.8], 2000), ([12.6, 52.9], 1500)], "SIMULATION", highlight=HLPR, legend=LEG,
  cities=[mk(CHKAL, "CHKALOVSK", color=AMBER, kind="base", size=10), mk(BRUSSELS, "WATCHERS", color=BLUE)],
  labels=[L([20.6, 55.4], "MOVEMENT SEEN?", W("p20", "movement"), YELLOW), L([17.0, 52.5], "OR MISSED?", W("p20", "not") - 0.8, WHITE)])
a, b = b, W("p20", "in", 1)
CARD("c3-acton", "stamp", a, a + 4.0, "REAL DATA", text="BEFORE LAUNCH", line="CARNEGIE ANALYST: CONFUSION MAY BE MORE DANGEROUS THEN", color=YELLOW, source="J. Acton, Carnegie, 2020")
R("c3-longer", a + 4.0, b, [([19.5, 54.0], 1900), ([20.2, 54.4], 900)], "REAL DATA", highlight=HLPR, source="J. Acton, Carnegie, 2020",
  cities=[mk(CHKAL, "BEFORE LAUNCH", color=AMBER, kind="base", size=10)],
  labels=[L([20.4, 55.5], "MORE DANGEROUS THAN AFTER", W("p20", "dangerous"), YELLOW), L([20.4, 53.4], "PARTLY BECAUSE IT LASTS LONGER", W("p20", "lasts"), WHITE)])
a, b = b, S("p21")
R("c3-roll", a, b, [(CHKAL, 420), (CHKAL, 190)], "SIMULATION", highlight=HLPR, legend=LEG,
  cities=[mk(CHKAL, "JET (SIM)", color=AMBER, kind="base", size=12)],
  labels=[L([20.4, 55.05], "NO CLEAR ANSWER", W("p20", "nobody"), YELLOW), L([20.4, 54.5], "THE JET STARTS TO ROLL", W("p20", "roll") - 0.5, RED)],
  ships=[ship([CHKAL, [19.9, 54.8]], W("p20", "jet") , b, AMBER, t=W("p20", "jet"))])

# ================================================================== chapter 04: four minutes [SIMULATION]
TR = W("p23", "minute")
T0 = S("p21")
a = chapter("c4-card", T0, "CHAPTER 04", "Four minutes", "SIMULATION")


def count(a):
    return {"clock": "T-" + mmss(600 * (TR - a) / (TR - T0)), "clockLabel": "TO RELEASE (SIM)", "clockRate": round(600 / (TR - T0), 2)}


b = W("p21", "poland")
R("c4-takeoff", a, b, [(CHKAL, 260), ([20.0, 54.5], 700)], "SIMULATION", highlight=HLPR, legend=LEG, **count(a),
  cities=[mk(CHKAL, "05:20 TAKE-OFF", W("p21", "takes"), AMBER, "base", 12)],
  ships=[ship([CHKAL, [21.4, 54.75]], W("p21", "takes"), b, AMBER, "MIG-31K", t=W("p21", "takes"))])
a, b = b, S("p22")
R("c4-see", a, b, [([12.8, 53.2], 1700), ([12.8, 53.0], 1450)], "SIMULATION", highlight=HLPR, legend=LEG, **count(a),
  cities=[mk(WARSAW, "THEY SEE A JET", W("p21", "see"), BLUE), mk(BRUSSELS, "NATO", color=BLUE)],
  labels=[L([20.8, 55.4], "NOT A WARHEAD", W("p21", "warhead"), YELLOW)],
  ships=[ship([[21.4, 54.75], [21.0, 54.3]], a, b, AMBER, "JET")])
a, b = S("p22"), W("p22", "many")
CARD("c4-ten", "number", a, b, "SIMULATION", value="10 MIN", label="JET IN THE AIR, NOTHING CERTAIN", sub="our choice", color=YELLOW, **count(a))
a, b = b, S("p23")
R("c4-warning", a, b, [([21.0, 54.3], 800), ([20.2, 54.4], 520), ([20.6, 54.7], 700)], "SIMULATION", highlight=HLPR, legend=LEG, **count(a),
  labels=[L([20.8, 55.3], "MANY REAL TAKE-OFFS: NO LAUNCH", W("p22", "take-offs"), WHITE), L([20.6, 53.7], "A WARNING, NOT AN ATTACK", W("p22", "warning"), YELLOW)],
  ships=[ship([[21.0, 54.3], [19.9, 54.9], LAUNCH], a, b, AMBER, "JET")])
a, b = S("p23"), W("p23", "lask")
R("c4-release", a, b, [(LAUNCH, 500), (LAUNCH, 260), ([20.4, 54.45], 340)], "SIMULATION", highlight=HLPR, legend=LEG, **TP(0, a, b, 20),
  cities=[mk(LAUNCH, "RELEASE", W("p23", "minute"), AMBER, "base", 11)],
  labels=[L([20.6, 54.98], "MINUTE ZERO", W("p23", "zero"), YELLOW), L(offp(LAUNCH, -45, -25), "MOTOR LIGHTS", W("p23", "motor"), WHITE)],
  lines=[ln(LAUNCH, pos(30), W("p23", "drops"), b, AMBER, width=4)],
  ships=[ship([LAUNCH, pos(30)], W("p23", "drops"), b, AMBER, "KINZHAL", t=W("p23", "drops"))])
a, b = b, S("p24")
R("c4-distance", a, b, [([20.0, 53.2], 800), ([19.8, 53.1], 950)], "SIMULATION", highlight=HLPR, legend=LEG, **TP(20, a, b, 60),
  cities=[mk(GZ, "LASK", color=RED, kind="target", size=11), mk(WARSAW, "WARSAW", a + 0.6)],
  lines=[ln(LAUNCH, GZ, a, a + 1.2, MUTED, dashed=True, width=2), ln(LAUNCH, pos(60), a, b, AMBER, width=4)],
  labels=[L(lerp_pt(LAUNCH, GZ, 0.55), "ABOUT 360 KM, SOUTH-SOUTH-WEST", W("p23", "three"), YELLOW)],
  ships=[ship([pos(20), pos(60)], a, b, AMBER)])
a, b = S("p24"), W("p24", "it")
CARD("c4-radar1", "radar", a, b, "SIMULATION", title="TRACK: MINUTE ONE", lines=[{"k": "OBJECT", "v": "MISSILE"}, {"k": "SOURCE", "v": "SIM SENSORS"}, {"k": "WARHEAD", "v": "UNKNOWN"}], tracks=1, big="MISSILE", bigColor=AMBER, **TP(60, a, b, 80))
a, b = b, S("p25")
G("c4-ballistic", a, b, [(54, 10, 2200), (52.5, 20, 3600)], "SIMULATION", highlight=[{"iso": POLAND, "color": BLUE}, {"iso": RUSSIA, "color": AMBER}], **TP(80, a, b, 120),
  markers=[mk(LAUNCH, "BALLISTIC PATH", a + 0.2, AMBER, "base", 9), mk(GZ, "CENTRAL POLAND", W("p24", "central"), YELLOW, "target", 10)],
  arcs=[arc(LAUNCH, GZ, a + 0.3, b - 0.3, AMBER, 0.45, 4)])
a, b = S("p25"), W("p25", "a", 1)
R("c4-min2", a, b, [([20.2, 53.4], 1100), ([19.6, 52.7], 800)], "SIMULATION", highlight=HLPR, legend=LEG, **TP(120, a, b, 145),
  cities=[mk(GZ, "LIKELY TARGET: LASK", W("p25", "target"), RED, "target", 12), mk(LODZ, "LODZ", a + 0.4)],
  labels=[L(pos(100), "TRACK IS CLEARER", W("p25", "clearer"), WHITE)], **flight(a, b, 120, 145))
a, b = b, S("p26")
R("c4-two-lines", a, b, [([19.9, 53.1], 900), ([19.7, 53.0], 740)], "SIMULATION", highlight=HLPR, **TP(145, a, b, 180),
  cities=[mk(LAUNCH, "RELEASE", color=AMBER, kind="base", size=9), mk(GZ, "LASK", color=RED, kind="target", size=10)],
  labels=[L(offp(pos(90), -80, 0), "CONVENTIONAL?", W("p25", "conventional"), ORANGE), L(offp(pos(120), 90, 0), "NUCLEAR?", W("p25", "nuclear"), RED), L(offp(pos(185), 100, -10), "SAME LINE ON THE MAP", W("p25", "same"), YELLOW)],
  **flight(a, b, 145, 180))
a, b = S("p26"), W("p26", "a", 1)
R("c4-noanswer", a, b, [([21.0, 53.5], 1500), ([20.0, 52.8], 800)], "SIMULATION", highlight=HLPR, legend=LEG, **TP(180, a, b, 195),
  cities=[mk(GZ, "LASK", color=RED, kind="target", size=10)],
  labels=[L([22.3, 55.0], "NO ANSWER SENT BACK (ASSUMED)", W("p26", "answer"), YELLOW)], **flight(a, b, 180, 195))
a, b = b, S("p27")
R("c4-guess", a, b, [([19.6, 52.6], 1100), ([19.5, 52.3], 900)], "SIMULATION", highlight=HLPR, **TP(195, a, b, 205),
  cities=[mk(GZ, "LASK", color=RED, kind="target", size=12)],
  labels=[L(offp(GZ, 40, 35), "A GUESS ABOUT THE WARHEAD", W("p26", "guess"), YELLOW)], **flight(a, b, 195, 205))
a, b = S("p27"), W("p27", "in", 1)
CARD("c4-2024", "stamp", a, b, "REAL HISTORY", text="NOVEMBER 2024", line="WARNINGS CAN BE SENT", color=WHITE, source="Meduza; US officials")
a, b = b, W("p27", "in", 2)
G("c4-notice", a, b, [(52, 40, 900), (58, -20, 440), (48, -40, 500)], "REAL HISTORY", highlight=[{"iso": RUSSIA, "color": AMBER}, {"iso": UKRAINE, "color": TEAL}, {"iso": USA, "color": BLUE}], source="Meduza; US officials, November 2024",
  markers=[mk(KAPYAR, "NEW MISSILE, NO NUCLEAR PAYLOAD", W("p27", "missile"), AMBER, "base", 9), mk(DNIPRO, "DNIPRO", W("p27", "ukraine"), TEAL), mk(WASH, "30 MINUTES' NOTICE", W("p27", "thirty"), YELLOW, "target", 11)],
  arcs=[arc(KAPYAR, DNIPRO, W("p27", "firing"), W("p27", "firing") + 1.6, AMBER, 0.35)])
a, b = b, S("p28")
R("c4-nonotice", a, b, [([19.6, 52.7], 1150), ([19.5, 52.4], 900)], "SIMULATION", highlight=HLPR, **TP(205, a, b, 215),
  cities=[mk(GZ, "LASK", color=RED, kind="target", size=12)], labels=[L(offp(GZ, -55, 40), "NO NOTICE COMES", W("p27", "notice", 2), RED)], **flight(a, b, 205, 215))
a, b = S("p28"), W("p28", "we")
CARD("c4-flight", "number", a, a + 4.0, "SIMULATION", value="ABOUT 4 MIN", label="RELEASE TO IMPACT, IN OUR MODEL", sub="a simple estimate", color=AMBER)
R("c4-quicker", a + 4.0, b, [([19.9, 53.1], 820), ([20.2, 53.6], 1100)], "SIMULATION", highlight=HLPR, legend=LEG,
  cities=[mk(LAUNCH, "RELEASE", color=AMBER, kind="base", size=9), mk(GZ, "LASK", color=RED, kind="target", size=10)],
  labels=[L(pos(120), "A REAL KINZHAL COULD BE QUICKER", W("p28", "real"), WHITE)], lines=[ln(LAUNCH, GZ, a + 4.1, b - 0.4, AMBER, dashed=True)])
a, b = b, W("p28", "patriot")
C("c4-nointercept", a, b, [(GZ, 16.0), (GZ, 8.0)], "SIMULATION", outlines=RWY,
  labels=[L(offp(GZ, -2.0, 1.5), "NO INTERCEPTOR SHOWN", W("p28", "interceptor"), YELLOW), L(offp(GZ, 1.6, -1.4), "OUR CHOICE", W("p28", "choice"), WHITE)])
a, b = b, S("p29")
R("c4-patriot", a, b, [([33.0, 51.0], 1600), ([33.0, 51.0], 1200)], "REAL DATA", highlight=[hl(UKRAINE, TEAL, 0.18), hl(RUSSIA, AMBER, 0.16)], countryLabels=[cl(UKRAINE, "UKRAINE", TEAL)], source="Kyiv Independent; May 2023",
  cities=[mk(KYIV, "KYIV", color=TEAL, kind="target", size=11)], labels=[L([30.5, 49.2], "PATRIOTS HAVE SHOT KINZHALS DOWN", W("p28", "shot"), TEAL)])

# ------------------------------------------------------------ ending one: conventional (no flash, no rings, no crater)
a = S("p29")
b = W("p29", "five")
CARD("e1-card", "stamp", a, b, "SIMULATION", text="ENDING ONE", line="CONVENTIONAL WARHEAD (SIMULATED)", color=ORANGE)
a, b = b, W("p29", "a", 1)
R("e1-arrive", a, b, [([19.4, 52.5], 900), ([19.3, 52.0], 750)], "SIMULATION", highlight=HLPR, **FIX("05:34"),
  cities=[mk(GZ, "LASK AIR BASE", color=ORANGE, kind="target", size=11)], **flight(a, b, 225, FLIGHT_S))
a, b = b, W("p29", "its")
C("e1-hit", a, b, [(GZ, 4.0), (GZ, 6.0)], "SIMULATION", outlines=RWY, **FIX("05:34"),
  sites=[{"at": GZ, "color": ORANGE, "t": W("p29", "strikes")}],
  labels=[L(offp(GZ, -0.7, 0.5), "ENDING ONE: CONVENTIONAL (SIM)", a + 0.2, ORANGE), L(offp(GZ, 0.5, -0.45), "IMPACT ON THE BASE", W("p29", "strikes"), ORANGE)])
a, b = b, W("p29", "only")
C("e1-local", a, b, [(offp(GZ, 0.3, 0), 3.0), (GZ, 8.0), (GZ, 10.0)], "SIMULATION", outlines=RWY, **FIX("05:34"), sites=[{"at": GZ, "color": ORANGE}],
  labels=[L(offp(GZ, -0.9, 0.7), "WARHEAD SECTION: ABOUT 480 KG", W("p29", "weighs"), WHITE), L(offp(GZ, 1.4, -1.2), "DAMAGE STAYS LOCAL (OUR CHOICE)", W("p29", "damage"), ORANGE)])
a, b = b, S("p30")
R("e1-know", a, b, [([19.3, 52.0], 450), ([19.8, 52.3], 900)], "SIMULATION", highlight=HLPR, legend=LEG, **FIX("05:34"),
  cities=[mk(GZ, "LASK", color=ORANGE, kind="target", size=11), mk(WARSAW, "NOW THEY KNOW", W("p29", "know"), BLUE)])

# ------------------------------------------------------------ ending two: nuclear
a, b = S("p30"), W("p30", "wind")
CARD("e2-card", "stamp", a, b, "SIMULATION", text="ENDING TWO", line="NUCLEAR WARHEAD (SIMULATED)", color=RED)
a, b = b, W("p30", "same", 1)
R("e2-rewind", a, b, [([19.6, 52.8], 900), ([20.1, 53.6], 800)], "SIMULATION", highlight=HLPR, **FIX("05:30"),
  cities=[mk(LAUNCH, "BACK TO 05:30", W("p30", "five"), YELLOW, "base", 11)],
  lines=[ln(GZ, LAUNCH, a + 0.1, b - 0.2, MUTED, dashed=True)])
a, b = b, W("p30", "at", 1)
R("e2-same", a, b, [([19.9, 53.4], 950), ([19.6, 53.0], 850)], "SIMULATION", highlight=HLPR, legend=LEG, **TP(0, a, b, 225),
  labels=[L(LAUNCH, "SAME JET", a + 0.2, AMBER), L(pos(90), "SAME RELEASE", W("p30", "release"), AMBER), L(pos(170), "SAME LINE", W("p30", "line"), AMBER)],
  cities=[mk(GZ, "LASK", color=RED, kind="target", size=11)], **flight(a, b, 0, 225))
a, b = b, W("p30", "white") + 0.05
R("e2-final", a, b, [([19.4, 52.5], 900), ([19.3, 52.0], 750)], "SIMULATION", highlight=HLPR, **FIX("05:34"),
  cities=[mk(GZ, "LASK AIR BASE", color=RED, kind="target", size=12)], **flight(a, b, 228, FLIGHT_S))
a, b = b, W("p31", "not")
C("e2-flash", a, b, [(GZ, 8.0), (GZ, 14.0)], "SIMULATION", flash=a + 0.05, outlines=FIREBALL, **FIX("05:34"),
  rings=[ring("p5", a + 0.6)], labels=[L(offp(GZ, -2.2, 1.6), "ENDING TWO: NUCLEAR (SIM)", a + 0.6, RED)])
a, b = b, W("p31", "in", 1)
G("e2-track", a, b, [(52, 20, 2800), (53, 19, 2000)], "SIMULATION", highlight=[{"iso": POLAND, "color": BLUE}, {"iso": RUSSIA, "color": AMBER}], **FIX("05:34"),
  markers=[mk(GZ, "COULD ANYONE TELL?", a, YELLOW, "target", 10), mk(LAUNCH, "NOT FROM THE TRACK", W("p31", "not"), WHITE)],
  arcs=[arc(LAUNCH, GZ, a + 0.2, b - 0.3, AMBER, 0.4, 4)])
a, b = b, S("p32")
C("e2-answer", a, b, [(GZ, 6.0), (GZ, 3.5), (GZ, 5.0)], "SIMULATION", outlines=FIREBALL, **FIX("05:34"),
  labels=[L(offp(GZ, -0.9, 0.7), "THE ANSWER ARRIVES WITH THE BLAST", W("p31", "answer"), RED), L(offp(GZ, 0.8, -0.8), "WHAT DOES ONE WARHEAD DO?", W("p31", "what"), YELLOW)])

# ================================================================== chapter 05: one warhead, ring by ring [SIMULATION]
a = chapter("c5-card", S("p32"), "CHAPTER 05", "One warhead, ring by ring", "SIMULATION")
b = W("p32", "no")
C("c5-yield", a, b, [(GZ, 9.0), (GZ, 5.0)], "SIMULATION", outlines=RWY,
  sites=[{"at": GZ, "color": RED}],
  labels=[L(offp(GZ, -1.0, 0.8), "10 KILOTONS (ASSUMED)", W("p32", "ten"), RED), L(offp(GZ, 1.0, -0.8), "AIR BURST", W("p32", "bursts"), WHITE)])
a, b = b, W("p32", "and", 2)
CARD("c5-bars", "bars", a, a + 4.2, "SIMULATION", title="NUCLEAR KINZHAL YIELD", sub="no official figure; open estimates", bars=[{"label": "LOW ESTIMATE", "value": 5, "display": "5 KT", "color": MUTED}, {"label": "OUR CHOICE", "value": 10, "display": "10 KT", "color": RED}, {"label": "HIGH ESTIMATE", "value": 50, "display": "50 KT", "color": MUTED}], source="Open estimates; FAS gives none")
C("c5-limited", a + 4.2, S("p33"), [(GZ, 4.0), (GZ, 8.0)], "SIMULATION", outlines=RWY, sites=[{"at": GZ, "color": RED}],
  labels=[L(offp(GZ, -0.9, 0.7), "NEAR THE LOW END", W("p32", "chose"), YELLOW), L(offp(GZ, 0.9, -0.7), "FOR A LIMITED STRIKE", W("p32", "limited"), WHITE)])
CK = FIX("05:34", "RING BY RING (SIM)")
a, b = S("p33"), S("p34")
C("c5-fire", a, b, [(GZ, 3.2), (GZ, 1.6)], "SIMULATION", flash=W("p33", "fireball"), outlines=FIREBALL, **CK,
  labels=[L(offp(GZ, 0, -0.27), "FIREBALL: ABOUT 300 M ACROSS", W("p33", "about"), WHITE)])
a, b = b, S("p35")
C("c5-p20", a, b, [(GZ, 1.8), (GZ, 2.6)], "SIMULATION", rings=[ring("p20", W("p34", "about"))], outlines=FIREBALL, **CK,
  labels=[L(offp(GZ, -0.4, -0.35), "REINFORCED CONCRETE DESTROYED", W("p34", "reinforced"), ORANGE)])
a, b = b, W("p35", "inside")
C("c5-p5", a, b, [(GZ, 3.0), (GZ, 6.6)], "SIMULATION", rings=[ring("p20", a - 2), ring("p5", W("p35", "reaches"))], **CK,
  labels=[L(offp(GZ, -1.8, 1.3), "NEARLY 7 SQUARE KM", W("p35", "seven"), RED)])
a, b = b, W("p35", "the", 3)
C("c5-homes", a, b, [(GZ, 7.6), (offp(GZ, 0.4, 0.3), 5.6)], "SIMULATION", rings=[ring("p5", a - 2)], **CK,
  labels=[L(offp(GZ, 1.3, -1.2), "MOST HOMES WOULD COLLAPSE", W("p35", "collapse"), RED)])
a, b = b, S("p36")
C("c5-runway", a, b, [(GZ, 7.0), (GZ, 4.4)], "SIMULATION", rings=[ring("p5", a - 2)], outlines=RWY, **CK,
  labels=[L(offp(GZ, -0.9, 0.55), "RUNWAY: 3 KM", W("p35", "runway"), TEAL), L(offp(GZ, 0.6, -0.85), "BURST OVER ITS MIDDLE", W("p35", "middle"), WHITE), L(offp(GZ, 0.9, 0.75), "ROUGHLY ALL INSIDE", W("p35", "inside"), RED)])
a, b = b, W("p36", "anyone")
C("c5-burns", a, b, [(GZ, 5.0), (GZ, 7.6)], "SIMULATION", rings=[ring("p5", a - 2), ring("b", W("p36", "about"))], outlines=RWY, **CK,
  labels=[L(offp(GZ, -1.9, 1.3), "THIRD-DEGREE BURNS", W("p36", "burns"), AMBER)])
a, b = b, S("p37")
C("c5-outdoors", a, b, [(GZ, 9.0), (GZ, 5.6)], "SIMULATION", rings=[ring("p5", a - 2), ring("b", a - 2)], outlines=RWY, **CK,
  labels=[L(offp(GZ, 1.4, -1.1), "OUTDOORS ON THE BASE", W("p36", "base") - 0.5, WHITE), L(offp(GZ, -1.3, -1.2), "HEAT AS WELL AS BLAST", W("p36", "heat"), YELLOW)])
a, b = b, S("p38")
C("c5-windows", a, b, [(GZ, 8.0), (GZ, 18.0)], "SIMULATION", rings=[ring("p5", a - 2), ring("b", a - 2), ring("p1", W("p37", "reaches"))], **CK,
  labels=[L(offp(GZ, -3.4, 2.6), "WINDOWS SHATTER", W("p37", "windows"), YELLOW), L(offp(GZ, 3.6, -2.8), "FLYING GLASS INJURES", W("p37", "glass"), WHITE)])
a, b = b, W("p38", "homes")
CTR = offp(GZ, -1.2, 1.6)
C("c5-town", a, b, [(CTR, 19.0), (offp(GZ, -1.8, 2.4), 13.0)], "SIMULATION", rings=[ring("p5", a - 2), ring("p1", a - 2)], **CK,
  sites=[{"at": LASK, "color": WHITE, "t": W("p38", "centre")}],
  labels=[L(LASK, "LASK CENTRE: OVER 5 KM", W("p38", "centre"), WHITE), L(offp(GZ, -0.5, -2.4), "THE RING STOPS SHORT", W("p38", "stops"), YELLOW)])
a, b = b, W("p38", "lodz")
C("c5-villages", a, b, [(GZ, 9.0), (GZ, 12.0)], "SIMULATION", rings=[ring("p5", a - 2), ring("p1", a - 2)], **CK,
  labels=[L(offp(GZ, -2.4, 1.7), "NEARER HOMES AND VILLAGES", W("p38", "villages"), WHITE), L(offp(GZ, 2.4, -1.9), "NOT COUNTED", W("p38", "counted") - 0.6, YELLOW)])
a, b = b, S("p39")
R("c5-lodz", a, b, [([19.3, 51.7], 780), ([19.4, 51.75], 720), ([19.2, 51.7], 750)], "SIMULATION", highlight=[hl(POLAND, BLUE, 0.1)], **CK,
  cities=[mk(GZ, "BASE", color=RED, kind="target", size=9), mk(LODZ, "LODZ: FAR OUTSIDE EVERY RING", a + 0.2, TEAL, size=11)],
  labels=[L(lerp_pt(GZ, LODZ, 0.5), "ABOUT 30 KM AWAY", W("p38", "outside"), YELLOW)],
  lines=[ln(GZ, LODZ, W("p38", "far"), W("p38", "far") + 1.0, TEAL, dashed=True)],
  rings=[rg(GZ, round(FX["psi1_km"], 1), a, YELLOW)])
a, b = S("p39"), W("p39", "no", 1)
CARD("c5-split", "split", a, a + 4.2, "SIMULATION",
     left={"title": "AIR BURST", "sub": "used here: little local fallout", "color": RED, "kind": "airburst"},
     right={"title": "GROUND BURST", "sub": "far more fallout: not used", "color": MUTED, "kind": "groundburst"})
a, b = shots[-1]["end"], W("p39", "our")
C("c5-noplume", a, b, [(GZ, 14.0), (GZ, 24.0)], "SIMULATION", rings=[ring("p5", a - 2), ring("p1", a - 2)], **CK,
  labels=[L(offp(GZ, -4.0, 3.0), "NO FALLOUT PLUME ON THIS MAP", W("p39", "plume"), YELLOW)])
a, b = b, W("p39", "we", 2)
CARD("c5-notmodel", "radar", a, a + 4.2, "SIMULATION", title="NOT MODELLED", lines=[{"k": "PROMPT RADIATION", "v": "NOT DRAWN"}, {"k": "EM PULSE", "v": "NOT DRAWN"}], tracks=0, big="NOT ESTIMATED", bigColor=MUTED)
C("c5-neither", a + 4.2, b, [(GZ, 9.0), (GZ, 6.0)], "SIMULATION", rings=[ring("p5", a - 2)], **CK,
  labels=[L(offp(GZ, -1.6, 1.2), "SO WE DRAW NEITHER", a + 4.3, WHITE)])
a, b = b, S("p40")
C("c5-notoll", a, b, [(GZ, 10.0), (GZ, 18.0)], "SIMULATION", rings=[ring("p5", a - 2), ring("p1", a - 2)], **CK,
  labels=[L(offp(GZ, -3.0, 2.2), "NO DEATH TOLL GIVEN", W("p39", "death"), YELLOW), L(offp(GZ, 2.6, -2.4), "NO PUBLISHED STUDY OF THIS STRIKE", W("p39", "study"), WHITE)])

# ================================================================== chapter 06: the day after [SIMULATION]
a = chapter("c6-card", S("p40"), "CHAPTER 06", "The day after", "SIMULATION")
b = S("p41")
G("c6-gps", a, b, [(35, -30, 430), (48, 5, 600), (52, 19, 900)], "REAL DATA", highlight=[{"iso": USA, "color": BLUE}, {"iso": POLAND, "color": BLUE}], source="NNSA; Sandia National Laboratories",
  markers=[mk(GZ, "NOW EVERYONE KNOWS", a + 0.1, YELLOW, "target", 11), mk([-20.0, 40.0], "US SENSORS ON GPS SATELLITES", W("p40", "gps"), BLUE, "sub", 11), mk(GZ, "PLACE, TIME, YIELD", W("p40", "place"), YELLOW, "dot", 4)],
  arcs=[arc([-20.0, 40.0], GZ, W("p40", "built"), W("p40", "built") + 2.0, BLUE, 0.3)])
a, b = S("p41"), W("p41", "we")
C("c6-base", a, b, [(GZ, 11.0), (GZ, 6.0), (GZ, 8.0)], "SIMULATION", rings=[ring("p20", a - 2), ring("p5", a - 2)], outlines=RWY, **FIX("DAY 1", "SIMULATION"),
  labels=[L(offp(GZ, -1.2, 0.9), "BASE OUT OF USE", W("p41", "out"), RED), L(offp(GZ, 1.0, -0.9), "AIRCRAFT AND HANGARS", W("p41", "aircraft"), WHITE), L(offp(GZ, -1.2, -1.4), "RUNWAY: OUT OF THE FIGHT", W("p41", "runway"), WHITE)])
a, b = b, S("p42")
R("c6-airspace", a, b, [([19.5, 51.8], 700), ([19.5, 51.9], 950)], "SIMULATION", highlight=[hl(POLAND, BLUE, 0.14)], **FIX("DAY 1", "SIMULATION"),
  cities=[mk(GZ, "LASK", color=RED, kind="target", size=10), mk(WARSAW, "WARSAW", a + 0.5)],
  zones=[zn(circ(GZ, 150), W("p41", "airspace"), YELLOW, fill=0.1)],
  labels=[L([19.2, 50.2], "CIVIL FLIGHTS CLOSED (ASSUMED)", W("p41", "closes"), YELLOW)])
a, b = S("p42"), W("p42", "with")
R("c6-wind", a, b, [([19.2, 51.6], 760), ([19.3, 51.7], 720)], "SIMULATION", highlight=[hl(POLAND, BLUE, 0.1)], **FIX("DAY 1", "SIMULATION"),
  cities=[mk(GZ, "BASE", color=RED, kind="target", size=10), mk(LODZ, "LODZ", color=TEAL, size=11)],
  lines=[ln([18.85, 51.36], [19.12, 51.52], W("p42", "south-westerly"), W("p42", "south-westerly") + 1.2, WHITE, width=5),
         ln(GZ, LODZ, W("p42", "carries"), W("p42", "lodz"), MUTED, dashed=True, width=6)],
  labels=[L([18.85, 51.3], "WIND FROM THE SOUTH-WEST", W("p42", "wind"), WHITE), L(lerp_pt(GZ, LODZ, 0.5), "SMOKE", W("p42", "smoke"), MUTED)])
a, b = b, S("p43")
C("c6-smoke", a, b, [(GZ, 24.0), (offp(GZ, 3.0, 3.0), 30.0)], "SIMULATION", rings=[ring("p5", a - 2), ring("p1", a - 2)], **FIX("DAY 1", "SIMULATION"),
  labels=[L(offp(GZ, 5.0, 4.6), "SMOKE ON THE HORIZON", W("p42", "smoke", 2), WHITE), L(offp(GZ, -5.0, -4.0), "NOT A FALLOUT ZONE", W("p42", "fallout"), YELLOW)])
a, b = S("p43"), W("p43", "poland")
G("c6-capitals", a, b, [(50, 0, 1100), (52, 10, 1500)], "SIMULATION", highlight=[{"iso": POLAND, "color": BLUE}], **FIX("DAY 1", "SIMULATION"),
  markers=[mk(LONDON, "LONDON", a + 0.2, BLUE), mk(PARIS, "PARIS", a + 0.4, BLUE), mk(BERLIN, "BERLIN", a + 0.6, BLUE), mk(ROME, "ROME", a + 0.8, BLUE),
           mk(WARSAW, "WARSAW", a + 1.0, YELLOW, size=10)])
a, b = b, W("p43", "each")
R("c6-article", a, b,  [([14.0, 51.0], 2600), ([13.0, 52.0], 2000), ([8.0, 51.0], 2900)], "SIMULATION", highlight=[hl(POLAND, BLUE, 0.3)], **FIX("DAY 1", "SIMULATION"), source="North Atlantic Treaty, Articles 4 and 5", ctx=False,
  cities=[mk(WARSAW, "WARSAW", color=YELLOW, size=10), mk(BRUSSELS, "NATO HQ", color=BLUE, size=10)],
  lines=[ln(WARSAW, BRUSSELS, W("p43", "calls"), W("p43", "calls") + 1.4, BLUE, width=4)],
  labels=[L([12.0, 55.5], "ARTICLE 4: CONSULTATIONS", W("p43", "four"), WHITE), L([19.0, 48.5], "ARTICLE 5: ATTACK ON ONE", W("p43", "five"), YELLOW), L([9.0, 47.4], "IS AN ATTACK ON ALL", W("p43", "all") - 0.4, YELLOW)])
a, b = b, S("p44")
G("c6-each", a, b, [(50, -40, 480), (52, 0, 700)], "SIMULATION", highlight=[{"iso": USA, "color": BLUE}, {"iso": "124", "color": BLUE}, {"iso": "826", "color": BLUE}], **FIX("DAY 1", "SIMULATION"),
  markers=[mk(WASH, "EACH ALLY DECIDES", W("p43", "each") + 0.3, YELLOW, size=10), mk(OTTAWA, "OTTAWA", a + 0.3, BLUE), mk(LONDON, "WHAT ACTION?", W("p43", "action"), BLUE)])
a, b = S("p44"), W("p44", "our")
R("c6-planners", a, b,  [([4.5, 50.9], 2400), ([8.0, 51.0], 1900), ([10.0, 51.5], 2200)], "SIMULATION", highlight=[hl(POLAND, BLUE, 0.2), hl(RUSSIA, AMBER, 0.14)], **FIX("DAY 1", "SIMULATION"), ctx=False,
  cities=[mk(BRUSSELS, "NATO NUCLEAR PLANNERS", a + 0.2, BLUE, "target", 11)],
  labels=[L([0.5, 53.6], "A NUCLEAR REPLY?", W("p44", "nuclear", 2), RED), L([11.0, 49.0], "A CONVENTIONAL REPLY?", W("p44", "conventional"), ORANGE), L([1.0, 48.2], "DIPLOMACY?", W("p44", "diplomacy"), TEAL)])
a, b = b, S("p45")
CARD("c6-stop", "stamp", a, b if b - a <= 4.0 else a + 4.0, "SIMULATION", text="NO CHOICE SHOWN", line="OUR STORY STOPS BEFORE ANYONE DECIDES", color=YELLOW)
a, b = shots[-1]["end"], W("p45", "it", 1)
C("c6-other", a, b, [(GZ, 12.0), (GZ, 5.0)], "SIMULATION", outlines=RWY, **FIX("ENDING ONE", "SIMULATION"),
  sites=[{"at": GZ, "color": ORANGE}],
  labels=[L(offp(GZ, -1.0, 0.8), "OTHER ENDING: CONVENTIONAL", W("p45", "other"), ORANGE), L(offp(GZ, 1.0, -0.9), "SAME BASE HIT", W("p45", "hit"), WHITE), L(offp(GZ, -1.0, -1.5), "SAME TREATY QUESTION", W("p45", "question"), YELLOW)])
a, b = b, W("p45", "the", 5)
R("c6-grave", a, b, [([20.0, 52.0], 1500), ([19.5, 52.0], 1000)], "SIMULATION", highlight=[hl(POLAND, BLUE, 0.25), hl(RUSSIA, AMBER, 0.14)], **FIX("ENDING ONE", "SIMULATION"),
  cities=[mk(GZ, "ATTACK ON AN ALLY", color=ORANGE, kind="target", size=11)],
  labels=[L([20.0, 54.0], "GRAVE, BUT NOT NUCLEAR", W("p45", "nuclear"), ORANGE), L([20.0, 49.6], "THRESHOLD NOT CROSSED", W("p45", "crossed") - 0.8, WHITE)])
a, b = b, S("p46")
G("c6-answer", a, b, [(52, 12, 1600), (52, -10, 900)], "SIMULATION", highlight=[{"iso": POLAND, "color": BLUE}], **FIX("ENDING ONE", "SIMULATION"),
  markers=[mk(BRUSSELS, "ALLIES MUST ANSWER", W("p45", "answer"), YELLOW, size=11), mk(GZ, "THEY KNOW WHAT HIT THEM", W("p45", "know"), WHITE)])
a, b = S("p46"), W("p46", "russia")
R("c6-reverse", a, b, [([14.0, 53.0], 1800), ([26.0, 55.0], 3200)], "SIMULATION", highlight=HLPR, legend=LEG, ctx=False, **FIX("HYPOTHETICAL", "SIMULATION"),
  cities=[mk([10.0, 50.8], "ALLIES", color=BLUE, size=10), mk(WARSAW, "WARSAW", color=MUTED, size=4), mk([20.51, 54.71], "KALININGRAD", color=MUTED, size=4)],
  labels=[L([22.0, 57.0], "THE OTHER WAY ROUND", W("p46", "other"), YELLOW), L([20.0, 49.0], "IF: A BALLISTIC REPLY", W("p46", "ballistic") - 0.8, BLUE)],
  lines=[ln(WARSAW, [33.0, 55.5], W("p46", "replied"), b - 0.2, BLUE, dashed=True, width=4)])
a, b = b, W("p46", "as", 1)
G("c6-same-q", a, b, [(56, 45, 800), (55, 30, 1300)], "SIMULATION", highlight=[{"iso": RUSSIA, "color": AMBER}], **FIX("HYPOTHETICAL", "SIMULATION"),
  markers=[mk(MOSCOW, "IS IT NUCLEAR?", W("p46", "face") - 0.3, YELLOW, "target", 12)],
  arcs=[arc(WARSAW, [35.0, 55.5], a, b - 0.3, BLUE, 0.4, 4)])
a, b = b, W("p46", "reliable")
R("c6-doctrine", a, b, [([45.0, 57.0], 5500), ([40.0, 56.0], 3600)], "REAL DATA", highlight=[hl(RUSSIA, AMBER, 0.18)], source="Arms Control Association, 2024",
  cities=[mk(MOSCOW, "RUSSIAN DOCTRINE", W("p46", "russian"), AMBER, size=11)],
  labels=[L([42.0, 63.0], "AS REPORTED IN 2024", W("p46", "arms"), WHITE)])
a, b = b, S("p47")
R("c6-grounds", a, b, [([40.0, 56.0], 3400), ([37.6, 55.75], 4600), ([40.0, 57.0], 3800)], "REAL DATA", highlight=[hl(RUSSIA, AMBER, 0.18)], source="Arms Control Association, 2024",
  cities=[mk(MOSCOW, "MOSCOW", color=AMBER, size=11)],
  labels=[L([45.0, 63.0], "RELIABLE REPORT OF A BALLISTIC LAUNCH", a + 0.2, WHITE), L([42.0, 52.0], "CAN BE GROUNDS FOR NUCLEAR USE", W("p46", "grounds"), RED), L([42.0, 48.5], "NOT AUTOMATIC", W("p46", "automatically") - 0.4, YELLOW)])
a, b = S("p47"), W("p47", "somewhere")
R("c6-ukraine", a, b, [([33.0, 49.0], 1300), ([32.0, 49.0], 2000)], "REAL DATA", highlight=[hl(UKRAINE, TEAL, 0.3), hl(RUSSIA, AMBER, 0.14)], source="Kyiv Post; Ukrainska Pravda",
  countryLabels=[cl(UKRAINE, "UKRAINE", TEAL)],
  labels=[L([31.0, 46.3], "ALERT FOR THE WHOLE COUNTRY", W("p47", "whole"), YELLOW)],
  ships=[ship([[42.0, 52.0], [39.0, 52.8]], W("p47", "mig-31k") - 2.0, b, AMBER, "MIG-31K")])
a, b = b, S("p48")
R("c6-shelter", a, b, [([32.0, 50.0], 1800), ([31.5, 50.3], 1400)], "REAL DATA", highlight=[hl(UKRAINE, TEAL, 0.2), hl(RUSSIA, AMBER, 0.16)], source="Kyiv Post; Ukrainian Air Force",
  cities=[mk(KYIV, "PEOPLE GO TO SHELTER", W("p47", "people"), TEAL, "target", 11)],
  labels=[L([30.5, 49.7], "WHAT IS COMING?", W("p47", "coming") - 0.3, YELLOW), L([30.5, 51.2], "OR IS ANYTHING?", W("p47", "anything"), WHITE)])

add(id="end", type="endslate", start=round(S("p48"), 3), end=END, tag="", title="The warhead that fails", line="A dud in a Baltic bog. Does it still count as nuclear?")

# ------------------------------------------------------------ Shorts only (vertical cut): per-shot overrides, the long video ignores them
BY = {s["id"]: s for s in shots}


def short(sid, **kw):
    BY[sid].setdefault("short", {}).update(kw)


def vmap(sid, cam, **kw):
    """swap a shot for a region map in the Short; times in kw are shot-local"""
    sh = BY[sid]
    ks = keys_for(sh["start"], sh["end"], cam)
    short(sid, type="region", view={"center": ks[0]["center"], "widthKm": ks[0]["widthKm"]}, camera=ks, highlight=HLPR, **kw)


def dur(sid):
    return round(BY[sid]["end"] - BY[sid]["start"], 2)


short("open-same", camera=keys_for(BY["open-same"]["start"], BY["open-same"]["end"], [([19.8, 52.3], 750), ([19.9, 52.3], 820)]),
      view={"center": [19.8, 52.3], "widthKm": 750})
for sid in ("open-south", "c4-distance"):   # edge plates read as places inside Poland on a vertical frame
    short(sid, cities=[c for c in BY[sid]["cities"] if c.get("label") not in ("VILNIUS", "KALININGRAD")])

# s3 opens on the named target
rel = BY["c4-release"]
rel_keys = [(rel["start"], [19.8, 53.0], 950), (rel["start"] + 4.3, [20.0, 52.75], 750), (rel["end"], [20.1, 52.7], 650)]
short("c4-release", view={"center": [19.8, 53.0], "widthKm": 950}, camera=keys_for(rel["start"], rel["end"], rel_keys),
      cities=[mk(GZ, "LASK AIR BASE", color=RED, kind="target", size=12), mk(LAUNCH, "RELEASE", color=AMBER, kind="base", size=11)])
vmap("c4-radar1", [([19.9, 53.2], 850), ([19.7, 53.0], 750)], legend=LEG,
     cities=[mk(LAUNCH, "RELEASE", color=AMBER, kind="base", size=9), mk(GZ, "LASK", color=RED, kind="target", size=11)],
     lines=[ln(LAUNCH, pos(60), 0, 0.05, AMBER, width=4), ln(pos(60), pos(80), 0, dur("c4-radar1"), AMBER, width=4)],
     ships=[ship([pos(60), pos(80)], 0, dur("c4-radar1"), AMBER)],
     labels=[L(offp(pos(60), -110, 0), "SENSORS: A MISSILE", color=AMBER), L(offp(pos(200), 100, 0), "WARHEAD: UNKNOWN", 1.2, YELLOW)],
     title=None, tracks=None, big=None, bigColor=None)

# s2 opens on the named target, not a stamp on black
vmap("e1-card", [([19.5, 52.8], 1000), ([19.4, 52.5], 900)], **FIX("05:34"),
     cities=[mk(GZ, "LASK AIR BASE", color=ORANGE, kind="target", size=12)],
     lines=[ln(LAUNCH, pos(222), 0, 0.05, AMBER, width=4), ln(pos(222), pos(225), 0, dur("e1-card"), AMBER, width=4)],
     ships=[ship([pos(222), pos(225)], 0, dur("e1-card"), AMBER)],
     labels=[L([19.5, 53.5], "ENDING ONE: CONVENTIONAL (SIM)", color=ORANGE)], text=None, line=None, color=None)
# a larger impact marker so ending one reads on a phone (a site marker, not a damage ring)
SPOT = [{"points": circ(GZ, 0.12), "color": ORANGE}] * 2
short("e1-hit", outlines=RWY + [dict(o) for o in SPOT], sites=[{"at": GZ, "color": ORANGE, "t": round(W("p29", "strikes") - BY["e1-hit"]["start"], 2)}])
# the dot for "NOW THEY KNOW" goes on the base, not on an arbitrary point; e1-local's marker appears once the shot is wide enough
short("e1-local", outlines=RWY + [dict(o) for o in SPOT])
short("e1-know", view={"center": [19.3, 52.0], "widthKm": 700},
      camera=keys_for(BY["e1-know"]["start"], BY["e1-know"]["end"], [([19.3, 52.0], 700), ([19.8, 52.3], 900)]),
      cities=[mk(GZ, "LASK: NOW THEY KNOW", color=ORANGE, kind="target", size=12)])
short("e2-flash", rings=[])
for sid, names in (("e2-rewind", ("VILNIUS",)), ("open-same", ("GDANSK",))):   # border plate; plate under the closing pill
    short(sid, cities=[c for c in BY[sid]["cities"] if c.get("label") not in names])
# a 360 km track is invisible on a globe: the Short keeps the map
vmap("e2-track", [([19.5, 52.8], 1000), ([19.5, 52.6], 850)], **FIX("05:34"),
     cities=[mk(GZ, "COULD ANYONE TELL?", color=YELLOW, kind="target", size=11)],
     lines=[ln(LAUNCH, GZ, 0, dur("e2-track") - 0.3, AMBER, width=5)],
     labels=[L(offp(pos(90), -130, 0), "NOT FROM THE TRACK", round(W("p31", "not") - BY["e2-track"]["start"], 2), WHITE)],
     markers=None, arcs=None, sun=None)
short("e2-answer", labels=BY["e2-answer"]["labels"][:1])   # "what does it do" would end the Short on a cliffhanger

# ------------------------------------------------------------------ output
shots.sort(key=lambda s: s["start"])
booms = sorted(round(s["start"] + s["flashT"], 2) for s in shots if s.get("flashT") is not None)
b0 = round(min(FLASH_T - 0.3, W("p01", "simulation") - 0.3), 2)
episode = {"slug": EP.name, "fps": 60, "width": 1920, "height": 1080, "durationSeconds": END,
           "banner": {"start": b0, "end": round(b0 + 3.5, 2)},
           "musicPlan": [
               {"src": "bed_tense.mp3", "from": 0, "to": S("p05") + 1, "loop": [3, 92], "gain_db": -14},
               {"src": "bed.mp3", "from": S("p05") - 1, "to": S("p15") + 1, "loop": [2, 174], "gain_db": -17},
               {"src": "bed_tense.mp3", "from": S("p15") - 1, "to": END, "loop": [3, 92], "gain_db": -14},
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
