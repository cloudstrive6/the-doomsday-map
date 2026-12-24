"""Director pass for episode 042: Castle Bravo's 15 megatons over the port of Rotterdam.
Cold open: the flash on the port under the banner. Then 1954 at Bikini, the boat and Rongelap, then the same yield at
Rotterdam, ring by ring, and the day after with the published 1954 footprint laid over the modern map.
No launch, flight path or aircraft is ever drawn (the scenario's weapon class is a placeholder). The only fallout shapes
are the simplified 1954 outlines from research.md C4; no plume is computed.
Colours: Marshall Islanders, Japan and Dutch/German places teal or white, the US blue, 1954 fallout amber (outer) and
orange (96 hour belt), red only for the strike and SIMULATION.
"""
import json
import math
from pathlib import Path

EP = Path(__file__).parent
timing = json.load(open(EP / "narration" / "timing.json", encoding="utf-8"))
sc = json.load(open(EP / "scenario.computed.json", encoding="utf-8"))
WORDS = json.load(open(EP / "narration" / "words.json", encoding="utf-8"))
U = {u["id"]: u for u in timing["units"]}
RED, AMBER, ORANGE, WHITE, YELLOW, BLUE, MUTED, TEAL = (
    "#FF3B3B", "#F2B01E", "#FF7A1A", "#FFFFFF", "#FFD23F", "#6EA8FF", "#8FA0B5", "#3DD6C6")
SUN = sc["sun"]
ST = sc["strikes"][0]
FX = ST["effects"]


def S(pid):
    return U[pid]["start"]


def W(pid, word, nth=1):
    word = word.strip(".,;:?!\"'").lower()
    hits = [w for w in WORDS if w["unit"] == pid and w["word"].strip(".,;:?!\"'").lower() == word]
    if len(hits) >= nth:
        return round(hits[nth - 1]["start"] - 0.15, 3)
    raise SystemExit(f"W: no word {word!r} #{nth} in {pid}")


def off(c, dx, dy):
    """c moved dx km east, dy km north"""
    return [round(c[0] + dx / (111.32 * math.cos(math.radians(c[1]))), 5), round(c[1] + dy / 111.0, 5)]


# ------------------------------------------------------------------ places [lon, lat]
GZ = [ST["target_lon"], ST["target_lat"]]
HOEK, BRIELLE, MAASSLUIS, ROZENBURG, HELLEVOET = [4.123, 51.978], [4.163, 51.901], [4.252, 51.923], [4.249, 51.904], [4.133, 51.833]
SCHIEDAM, DELFT, CENTRE, HAGUE = [4.398, 51.920], [4.357, 52.012], [4.479, 51.922], [4.301, 52.076]
DORDRECHT, GOUDA, AMSTERDAM, GRONINGEN = [4.690, 51.813], [4.711, 52.012], [4.904, 52.368], [6.567, 53.219]
VLISSINGEN, ANTWERP, GELSEN, COLOGNE = [3.573, 51.443], [4.402, 51.220], [7.086, 51.517], [6.985, 50.853]
BRAVO = [165.275, 11.697]                  # Bravo shot point on the reef, approximate
BIK, RONGELAP, UTIRIK = [165.40, 11.60], [166.85, 11.31], [169.85, 11.23]
BOAT = [166.60, 11.90]                      # Daigo Fukuryu Maru, position approximate
YAIZU, HIROSHIMA, ALAMOS = [138.32, 34.87], [132.455, 34.394], [-106.30, 35.88]
NL, DE, BE, US, JP, MH = "528", "276", "056", "840", "392", "584"

OUTER = [[3.766,51.766],[3.751,51.911],[3.949,52.156],[4.353,52.484],[4.941,52.871],[5.679,53.289],[6.521,53.706],[7.412,54.092],[8.288,54.422],[9.086,54.673],[9.743,54.832],[10.208,54.888],[10.447,54.842],[10.44,54.698],[10.192,54.465],[9.724,54.157],[9.076,53.795],[8.296,53.399],[7.443,52.994],[6.574,52.608],[5.747,52.266],[5.014,51.994],[4.417,51.811],[3.993,51.732]]
INNER = [[4.1,51.94],[4.085,52.016],[4.174,52.139],[4.362,52.302],[4.638,52.493],[4.984,52.698],[5.378,52.903],[5.794,53.093],[6.202,53.256],[6.573,53.381],[6.882,53.459],[7.104,53.486],[7.225,53.461],[7.235,53.385],[7.135,53.263],[6.932,53.105],[6.643,52.92],[6.287,52.719],[5.89,52.517],[5.479,52.327],[5.083,52.162],[4.726,52.033],[4.431,51.949],[4.218,51.917]]


def ellipse(c, a_km, b_km, tilt=0.0, n=36):
    t = math.radians(tilt)
    pts = []
    for i in range(n):
        u = -2 * math.pi * i / n
        x, y = a_km * math.cos(u), b_km * math.sin(u)
        pts.append(off(c, x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t)))
    return pts


def footprint(src, bearing, length, width, upwind=30, n=24):
    """simplified smooth outline from the published length and greatest width, along `bearing`"""
    br = math.radians(bearing)
    ax, ay, px, py = math.sin(br), math.cos(br), math.cos(br), -math.sin(br)
    left, right = [], []
    for i in range(n + 1):
        u = i / n
        d = -upwind + (length + upwind) * u
        h = width / 2 * max(0.0, math.sin(math.pi * u ** 0.85)) ** 0.7
        left.append(off(src, ax * d + px * h, ay * d + py * h))
        right.append(off(src, ax * d - px * h, ay * d - py * h))
    return left + right[::-1]


def atoll(c, a, b, label=None, tilt=0, color=TEAL, t=None):
    z = {"points": ellipse(c, a, b, tilt), "color": color, "solid": True, "fillOpacity": 0.14}
    if label:
        z["label"] = label
    if t is not None:
        z["t"] = t
    return z


def zone(pts, color, t=None, op=0.2):
    z = {"points": pts, "color": color, "solid": True, "fillOpacity": op, "strokeWidth": 2.4}
    if t is not None:
        z["t"] = t
    return z


shots = []


def add(**k):
    shots.append(k)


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


def ln(p0, p1, t0, t1, color=WHITE, dashed=False, width=3):
    return {"from": p0, "to": p1, "color": color, "dashed": dashed, "t0": t0, "t1": t1, "width": width}


def hl(iso, color, a=0.14):
    r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
    return {"iso": iso, "color": color, "fill": f"rgba({r},{g},{b},{a})"}


def localise(kw, a, b):
    """labels, markers, lines etc. are written in absolute seconds; shots want shot-local seconds"""
    def rel(t):
        return round(max(0.0, t - a), 2)

    out = {}
    for key, items in kw.items():
        if key in ("labels", "cities", "sites", "zones", "markers", "ships", "rings"):
            res = []
            for it in items:
                it = dict(it)
                if "t" in it:
                    if it["t"] > b - 1.4 and key != "ships":   # never reveal in the last moments of a shot
                        if it["t"] > b - 0.6:
                            print(f"LATE {key} {it.get('text') or it.get('label')} {it['t']:.1f} in {a:.1f}-{b:.1f}")
                        it["t"] = max(a, b - 1.4)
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
    """cam: [(center, widthKm)] spread evenly, or [(abs time, center, widthKm)]"""
    if len(cam[0]) == 3:
        return [{"t": round(max(0, t - a), 2), "center": c, "widthKm": w} for t, c, w in cam]
    n = len(cam) - 1
    return [{"t": round((b - a) * i / n, 2), "center": c, "widthKm": w} for i, (c, w) in enumerate(cam)]


def R(sid, a, b, cam, tag="SIMULATION", **kw):
    ks = keys_for(a, b, cam)
    add(id=sid, type="region", start=round(a, 3), end=round(b, 3), tag=tag,
        view={"center": ks[0]["center"], "widthKm": ks[0]["widthKm"]}, camera=ks, **localise(kw, a, b))


def C(sid, a, b, cam, tag="SIMULATION", city="rotterdam", gz=GZ, rings=(), flash=None, **kw):
    ks = keys_for(a, b, cam)
    rs = [dict(r, t=round(max(-2.0, r["t"] - a), 2)) for r in rings]
    sh = dict(id=sid, type="city", start=round(a, 3), end=round(b, 3), tag=tag, city=city, gz=gz,
              view={"center": ks[0]["center"], "widthKm": ks[0]["widthKm"]}, camera=ks, rings=rs, **localise(kw, a, b))
    if flash is not None:
        sh["flashT"] = round(flash - a, 2)
    add(**sh)


def CARD(sid, kind, a, b, tag, **kw):
    assert b - a <= 6.05, (sid, b - a)
    add(id=sid, type=kind, start=round(a, 3), end=round(b, 3), tag=tag, **kw)


def chapter(sid, a, kicker, title, tag, d=3.0):
    CARD(sid, "chapter", a, a + d, tag, kicker=kicker, title=title)
    return round(a + d, 3)


def CK(clock, rate=1):
    return {"clock": clock, "clockLabel": "ROTTERDAM (SIM)", "clockRate": rate}


RING = {"fb": (FX["fireball_km"], "FIREBALL", WHITE, 300), "p5": (FX["psi5_km"], "HOMES COLLAPSE", RED, 62),
        "b": (FX["thermal3_km"], "BURNS", ORANGE, 118), "p1": (FX["psi1_km"], "WINDOWS BREAK", YELLOW, 245)}


def ring(key, t, angle=None, label=None):
    km, lab, col, ang = RING[key]
    return {"km": round(km, 1) if km < 5 else round(km), "label": label or lab, "color": col,
            "t": t, "angle": ang if angle is None else angle}


PAC = [hl(MH, TEAL)]
# real island outlines from the OpenStreetMap tiles (holes in the ocean polygons)
def islands(slug):
    d = json.load(open(EP.parents[1] / "video" / "public" / "city" / f"{slug}.json", encoding="utf-8"))
    out, seen = [], set()
    for r in d["water"]:
        if sum(r[i - 1][0] * r[i][1] - r[i][0] * r[i - 1][1] for i in range(len(r))) > 0 and str(r[0]) not in seen:
            seen.add(str(r[0]))
            out.append({"points": r, "color": TEAL})
    return out


ISLANDS, RONG_ISLANDS = islands("bikini-atoll"), islands("rongelap-atoll")
# the reef rim: a smooth closed curve through the real islands and the shot point (simplified), drawn as a 1.2 km band
REEF_PTS = [BRAVO, [165.291, 11.703], [165.37, 11.697], [165.47, 11.672], [165.542, 11.625], [165.565, 11.565], [165.555, 11.522],
            [165.45, 11.497], [165.35, 11.498], [165.262, 11.522], [165.228, 11.573], [165.232, 11.642]]


def smooth(p, n=8):
    out = []
    for i in range(len(p)):
        p0, p1, p2, p3 = p[i - 1], p[i], p[(i + 1) % len(p)], p[(i + 2) % len(p)]
        for j in range(n):
            u = j / n
            out.append([round(0.5 * (2 * p1[k] + (p2[k] - p0[k]) * u + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * u * u
                                     + (3 * p1[k] - p0[k] - 3 * p2[k] + p3[k]) * u ** 3), 5) for k in (0, 1)])
    return out


def shrink(p, km):
    return [off(q, (BIK[0] - q[0]) * 109 / d * km, (BIK[1] - q[1]) * 111 / d * km)
            for q in p for d in [math.hypot((BIK[0] - q[0]) * 109, (BIK[1] - q[1]) * 111)]]


RIM = smooth(REEF_PTS)
OUT_RIM, IN_RIM = shrink(RIM, -0.6), shrink(RIM, 0.6)
SEAM = len(RIM) // 2                         # the band's closing seam sits on the far side from the shot point
OUT_RIM, IN_RIM = OUT_RIM[SEAM:] + OUT_RIM[:SEAM + 1], IN_RIM[SEAM:] + IN_RIM[:SEAM + 1]
LAGOON = [{"points": shrink(RIM, 0.6), "color": "#1F5660"}, {"points": OUT_RIM + IN_RIM[::-1], "color": "#4FA9A0"}]
WIDE_N, WIDE_S = [6.529, 53.709], [7.403, 52.976]     # cross line at the widest point of the outer outline
CAP54 = "1954, PACIFIC: SIMPLIFIED OUTLINE, NOT A FORECAST"
END = round(max(w["end"] for w in WORDS) + 10, 2)

# ================================================================== cold open: payoff first
FL = W("p01", "fifteen-megaton")
C("open-in", 0.0, FL, [([4.2, 51.95], 62), (GZ, 34)], **CK("06:45", 0),
  labels=[L(GZ, "PORT OF ROTTERDAM", 0.0, WHITE), L(CENTRE, "ROTTERDAM", 0.0, TEAL), L(HAGUE, "THE HAGUE", 1.6, TEAL)])
b = S("p02")
C("open-flash", FL, b, [(FL, GZ, 34.0), (FL + 2.6, GZ, 46.0), (FL + 4.6, off(GZ, 3, 1), 68.0), (b, off(GZ, 6, 2), 80.0)],
  flash=FL + 0.08, rings=[ring("fb", FL + 0.3), ring("p5", FL + 1.6), ring("p1", FL + 5.4, 200)], **CK("06:45", 0),
  labels=[L(off(GZ, 0, -5), "15 MEGATONS (SIMULATED)", FL + 1.0, YELLOW), L(off(GZ, 0, -9.5), "IT HAS NOT HAPPENED", W("p01", "not"), WHITE)])

a, b = b, W("p02", "about")
C("open-1954", a, b, [(off(BIK, 0, 1), 70), (off(BIK, -2, 1), 60)], "REAL HISTORY", city="bikini-atoll", gz=BRAVO, outlines=LAGOON + ISLANDS,
  flash=a + 0.6, sites=[{"at": BRAVO, "color": YELLOW}],
  labels=[L(off(BIK, -2, 2), "BIKINI ATOLL", a + 0.2, TEAL), L(off(BIK, -2, -4), "A REAL TEST, 1954", W("p02", "nineteen"), WHITE)])
a, b = b, b + 3.9
CARD("open-planned", "number", a, a + 3.9, "REAL HISTORY", value="6 \u2192 15", label="MEGATONS: PLANNED, THEN GOT", color=BLUE,
     source="National Security Archive; US DOE")
a, b = b, S("p03")
b = S("p03")
C("open-why", a, b, [(off(GZ, 4, 1), 75), (off(GZ, 2, 0), 56)], **CK("06:45", 0), rings=[ring("fb", a - 2), ring("p5", a - 2)],
  labels=[L(off(GZ, 0, -5), "WHY SO BIG?", a, YELLOW)])

a, b = b, W("p03", "ships")
C("open-before", a, b, [(off(GZ, -3, 0), 30), (off(GZ, 2, 0), 40)], **CK("T-03:00"),
  labels=[L(off(GZ, 0, 3), "THREE MINUTES EARLIER", a + 0.1, YELLOW), L(off(GZ, -5, -2), "NOT YET FULL DAYLIGHT", W("p03", "daylight") - 0.3, MUTED)])
a, b = b, W("p03", "to")
C("open-quays", a, b, [([4.04, 51.955], 16), ([4.12, 51.94], 14), ([4.17, 51.935], 13)], **CK("T-02:55"),
  labels=[L([4.03, 51.955], "SHIPS AT THE QUAYS", a + 0.1, WHITE), L([4.04, 51.94], "CRANES", W("p03", "cranes"), WHITE),
          L([4.163, 51.942], "STORAGE TANKS", W("p03", "storage"), WHITE), L([4.153, 51.914], "STACKED CONTAINERS", W("p03", "stacked"), WHITE)])
a, b = b, S("p04")
C("open-east", a, b, [(a, [4.3, 51.95], 48), (W("p03", "northeast"), [4.3, 52.0], 60), (b, [4.3, 52.02], 52)], **CK("T-02:47"),
  labels=[L(CENTRE, "ROTTERDAM: THE CITY", W("p03", "city") - 0.6, TEAL), L(GZ, "PORT", a + 0.1, WHITE), L(HAGUE, "THE HAGUE", W("p03", "hague") - 0.8, TEAL)])

# ================================================================== chapter 01: 1954
a = chapter("c1-card", S("p04"), "CHAPTER 01", "The morning it ran over", "REAL HISTORY")
b = W("p04", "the", 3)
add(id="c1-pacific", type="globe", start=round(a, 3), end=round(b, 3), tag="REAL HISTORY", sun={"lat": 0, "lon": 175},
    camera=[{"t": 0, "lat": 26, "lon": -178, "scale": 470}, {"t": round(b - a, 2), "lat": 16, "lon": 170, "scale": 760}],
    highlight=[{"iso": US, "color": BLUE}, {"iso": JP, "color": WHITE}],
    markers=[mk([-118, 36], "UNITED STATES", 0.1, BLUE), mk([138.5, 36], "JAPAN", 0.3, WHITE),
             mk(BIK, "BIKINI, MARSHALL ISLANDS", 0.6, TEAL, "target", 9),
             mk([175, 2], "1 MARCH 1954, 06:45", round(W("p04", "quarter") - 0.2 - a, 2), YELLOW, "dot", 0)])
a, b = b, S("p05")
C("c1-reef", a, b, [(a, off(BIK, 0, 1), 70), (W("p04", "device") - 0.5, off(BIK, 0, 1), 62), (b, off(BRAVO, 3, -1), 24)], "REAL HISTORY", city="bikini-atoll", gz=BRAVO, outlines=LAGOON + ISLANDS,
  sites=[{"at": BRAVO, "color": YELLOW}],
  source="OpenStreetMap; Glasstone and Dolan, ch. 9",
  labels=[L(off(BRAVO, 0.6, 0.9), "TEST: CASTLE BRAVO", a + 0.1, YELLOW), L(off(BRAVO, 0.6, -1.5), "ABOUT 2 M ABOVE A CORAL REEF", W("p04", "two") - 0.2, WHITE)])
a, b = b, W("p05", "this")
R("c1-fires", a, W("p05", "this"), [(BIK, 420), (BIK, 340)], "REAL HISTORY", zones=[atoll(BIK, 22, 12)],
  burst={"at": BIK, "t": round(W("p05", "fires") - a, 2), "km": 5, "fade": 9},
  labels=[L(off(BIK, 0, -60), "BIKINI, IT FIRES", W("p05", "fires") + 0.4, YELLOW)])
a, b = b, W("p05", "roughly")
C("c1-behind", a, b, [(off(GZ, 2, 0), 40), (off(GZ, 4, 1), 56)], "SIMULATION", rings=[ring("fb", a - 2)], **CK("06:45", 0),
  labels=[L(off(GZ, 0, -5), "THE SAME FLASH, ROTTERDAM", a + 0.2, YELLOW), L(off(GZ, 0, -8.5), "ABOUT 15 MEGATONS", W("p05", "fifteen"), WHITE)])
a, b = b, W("p05", "it", 2)
CARD("c1-thousand", "number", a, b, "REAL DATA", value="1,000x", label="THE HIROSHIMA BOMB, ROUGHLY", color=YELLOW,
     sub="15 megatons against about 15 kilotons", source="US DOE; National Security Archive")
a, b = b, S("p06")
add(id="c1-largest", type="globe", start=round(a, 3), end=round(b, 3), tag="REAL DATA", sun=SUN,
    camera=[{"t": 0, "lat": 25, "lon": -135, "scale": 480}, {"t": round(b - a, 2), "lat": 14, "lon": 170, "scale": 900}],
    highlight=[{"iso": US, "color": BLUE}], source="US DOE; National Security Archive",
    markers=[mk([-98, 39], "UNITED STATES", 0.2, BLUE), mk(BIK, "LARGEST US TEST", round(W("p05", "largest") - a, 2), YELLOW, "target", 9),
             mk(BIK, "FIRED IN 1954", round(W("p05", "united") + 0.4 - a, 2), WHITE, "dot", 0)])

a, b = b, W("p06", "some")
CARD("c1-six", "number", a, b, "REAL HISTORY", value="~6 MT", label="WHAT THE PLAN WAS FOR", color=BLUE,
     source="National Security Archive; Brookings")
a, b = b, W("p06", "blast")
C("c1-higher", a, b, [(off(BIK, 0, 1), 72), (off(BIK, 3, 1), 58), (off(BIK, 1, 1), 64)], "REAL HISTORY", city="bikini-atoll", gz=BRAVO,
  outlines=LAGOON + ISLANDS, source="National Security Archive",
  labels=[L(off(BIK, -5, 4), "SOME DESIGNERS KNEW", a + 0.1, WHITE), L(off(BIK, -5, 0), "IT COULD RUN FAR HIGHER", W("p06", "higher") - 0.6, YELLOW),
          L(off(BIK, -5, -4), "PLAN AROUND: SIX", W("p06", "six", 1) - 0.2, WHITE)])
a, b = b, S("p07")
C("c1-crater", a - 0.001, b, [(BRAVO, 16), (BRAVO, 9)], "REAL HISTORY", city="bikini-atoll", gz=BRAVO, outlines=LAGOON + ISLANDS,
  rings=[{"km": 1.0, "label": "CRATER RADIUS", "color": AMBER, "t": W("p06", "crater") - 0.2, "angle": 215}], source="Brookings; Glasstone and Dolan",
  labels=[L(off(BRAVO, 0, -2.0), "A CRATER ABOUT 2 KM WIDE", W("p06", "two") - 0.2, YELLOW)])

# wind
a, b = b, W("p07", "instead")
R("c1-north", a - 0.001, b, [([166.1, 12.3], 800), ([166.0, 12.6], 680)], "REAL HISTORY", highlight=PAC,
  zones=[atoll(BIK, 22, 12), atoll(RONGELAP, 23, 19)],
  lines=[ln(BIK, off(BIK, 0, 175), W("p07", "cloud") - 0.4, W("p07", "north") + 0.8, MUTED, True, 4)],
  labels=[L(off(BIK, -30, -25), "BIKINI", a + 0.2, TEAL), L(off(RONGELAP, 30, -35), "RONGELAP", a + 0.6, TEAL), L([167.7, 11.9], "MARSHALL ISLANDS", None, MUTED),
          L(off(BIK, 0, 190), "PLAN: NORTH, OPEN OCEAN", W("p07", "north") - 0.2, WHITE)])
a, b = b, W("p07", "even")
R("c1-east", a, b, [([166.6, 11.7], 800), ([167.3, 11.5], 620)], "REAL HISTORY", highlight=PAC,
  zones=[atoll(BIK, 22, 12), atoll(RONGELAP, 23, 19)],
  lines=[ln(BIK, off(RONGELAP, 90, -10), a + 0.1, a + 1.6, AMBER, False, 6)],
  labels=[L(off(BIK, 0, 45), "IT WENT EAST", a + 0.1, AMBER), L(off(RONGELAP, 0, 45), "ATOLLS WHERE PEOPLE LIVED", W("p07", "atolls"), TEAL)])
a, b = b, S("p08")
C("c1-crew", a, b, [(off(BIK, 5, -1), 52), (off(BIK, 8, -2), 44)], "REAL HISTORY", city="bikini-atoll", gz=BRAVO, outlines=LAGOON + ISLANDS,
  source="US DOE; Wikipedia", sites=[{"at": [165.5575, 11.522], "color": WHITE}],
  labels=[L([165.5575, 11.527], "FIRING CREW ON THE ATOLL", a + 0.2, WHITE), L([165.5575, 11.507], "SHELTERED INDOORS", W("p07", "shelter"), AMBER)])
a, b = b, S("p09")
R("c1-downwind", a, b, [([167.2, 11.3], 620), ([167.6, 11.25], 750)], "REAL HISTORY", highlight=PAC,
  zones=[atoll(BIK, 22, 12), atoll(RONGELAP, 23, 19), atoll(UTIRIK, 16, 12)],
  lines=[ln(BIK, off(UTIRIK, -40, 10), a + 0.3, a + 3.0, AMBER, True, 4)],
  labels=[L(off(BIK, 0, -28), "BIKINI", None, TEAL), L(off(RONGELAP, 0, -28), "RONGELAP", a + 0.3, TEAL), L(off(UTIRIK, 0, -28), "UTIRIK", a + 0.9, TEAL),
          L([167.6, 9.9], "MARSHALL ISLANDS", None, MUTED),
          L(off(BIK, 0, 80), "HOW BIG?", a + 0.1, WHITE), L(off(RONGELAP, 60, -85), "WHO WAS DOWNWIND?", W("p08", "who") - 0.3, YELLOW)])

# ================================================================== chapter 02: the white ash
a = chapter("c2-card", S("p09"), "CHAPTER 02", "The white ash", "REAL HISTORY")
b = W("p09", "it")
R("c2-boat", a, b, [(a, [166.2, 11.8], 700), (W("p09", "fishing"), [166.3, 11.8], 480), (b, [166.4, 11.85], 440)], "REAL HISTORY",
  highlight=PAC, zones=[atoll(BIK, 22, 12)], source="Japan Times; Science History Institute",
  ships=[{"path": [off(BOAT, 70, 25), BOAT], "t0": a, "t1": a + 6, "kind": "cargo", "color": WHITE, "size": 18}],
  labels=[L(off(BIK, -10, -30), "BIKINI", a + 0.1, TEAL), L(off(BOAT, 10, 38), "DAIGO FUKURYU MARU", a + 0.9, WHITE),
          L(off(BOAT, 10, 66), "LUCKY DRAGON NO. 5", W("p09", "lucky"), YELLOW), L(off(BOAT, 0, -35), "23 MEN ABOARD", W("p09", "twenty-three"), WHITE)],
  cities=[mk(BOAT, None, W("p09", "fishing"), WHITE, "ring", 9)])
a, b = b, S("p10")
R("c2-ash", a, b, [([166.0, 11.75], 420), ([166.35, 11.85], 300)], "REAL HISTORY", zones=[atoll(BIK, 22, 12),
  zone(ellipse(BOAT, 34, 24), AMBER, W("p09", "white"), 0.22)], source="Brookings; Japan Times",
  lines=[ln(BIK, BOAT, W("p09", "hundred") - 0.6, W("p09", "blast"), WHITE, True, 2)],
  cities=[mk(BOAT, None, None, WHITE, "ring", 9)],
  labels=[L(off(BOAT, 0, 28), "DAIGO FUKURYU MARU", a + 0.2, WHITE), L(off(BIK, 66, 48), "WELL OVER 100 KM", W("p09", "hundred") - 0.3, WHITE), L(off(BOAT, 0, -36), "WHITE ASH ON THE DECK", W("p09", "white"), AMBER),
          L(off(BOAT, 0, -52), "FOR SEVERAL HOURS", W("p09", "several"), WHITE)])
a, b = b, W("p10", "one")
R("c2-home", a, b, [([152.5, 23.8], 7200), ([152.0, 24.4], 6700)], "REAL HISTORY", highlight=[hl(JP, TEAL, 0.2)],
  lines=[ln(BOAT, YAIZU, a + 0.2, b - 0.8, WHITE, True, 4)], source="Science History Institute; Wikipedia",
  cities=[mk(BOAT, None, None, AMBER, "ring", 8), mk(YAIZU, "YAIZU, HOME PORT", W("p10", "port") - 0.4, TEAL, "target", 10)],
  labels=[L([162.0, 17.0], "TWO WEEKS LATER", W("p10", "two"), YELLOW)])
a, b = b, W("p10", "news")
R("c2-death", a, b, [([138.6, 35.2], 1100), ([138.4, 34.9], 560), ([138.4, 34.9], 460)], "REAL HISTORY", highlight=[hl(JP, TEAL, 0.14)],
  cities=[mk(YAIZU, "YAIZU", None, TEAL, "target", 10)], source="Science History Institute; Wikipedia",
  labels=[L(off(YAIZU, 0, 70), "ONE MAN DIED THAT SEPTEMBER", a + 0.2, WHITE), L(off(YAIZU, 0, -45), "JAPAN: RADIATION", W("p10", "radiation") - 0.5, AMBER),
          L(off(YAIZU, 0, -75), "EXACT CAUSE DEBATED", W("p10", "debated") - 0.8, MUTED)])
a, b = b, S("p11")
R("c2-alarm", a, b, [([138.0, 36.0], 1600), ([137.5, 36.5], 2400)], "REAL HISTORY", highlight=[hl(JP, TEAL, 0.2)],
  countryLabels=[{"iso": JP, "text": "JAPAN", "color": TEAL}],
  cities=[mk(YAIZU, "THE CREW", a + 0.1, WHITE), mk([139.75, 35.68], "CONTAMINATED TUNA", W("p10", "tuna") - 0.5, AMBER, "target", 10)],
  labels=[L([136.0, 40.5], "A NATIONAL ALARM", W("p10", "national") - 0.4, YELLOW)])

ROUT, RIN = footprint(BIK, 100, 530, 100), footprint(BIK, 100, 270, 55, 0)
a, b = b, W("p11", "four")
R("c2-rongelap", a, b, [([165.9, 11.5], 520), ([166.4, 11.4], 430)], "REAL HISTORY", highlight=PAC,
  zones=[atoll(BIK, 22, 12), atoll(RONGELAP, 23, 19)],
  lines=[ln(BIK, RONGELAP, a + 0.2, a + 2.2, WHITE, True, 3)], source="National Security Archive; Glasstone and Dolan",
  labels=[L(off(BIK, 0, -35), "BIKINI", a + 0.1, TEAL), L(off(BIK, 85, 25), "ABOUT 180 KM", a + 0.9, WHITE),
          L(off(RONGELAP, 0, 40), "RONGELAP ATOLL", W("p11", "rongelap") - 0.3, YELLOW)])
a, b = b, W("p11", "people")
R("c2-fallout", a, b, [([166.3, 11.3], 620), ([166.8, 11.25], 340)], "REAL HISTORY", highlight=PAC,
  zones=[atoll(BIK, 22, 12), atoll(RONGELAP, 23, 19), zone(ROUT, AMBER, W("p11", "fallout") - 0.3, 0.14)], caption=CAP54,
  source="Glasstone and Dolan, ch. 9",
  labels=[L(off(RONGELAP, 0, 45), "4 TO 6 HOURS LATER", a + 0.1, YELLOW), L(off(RONGELAP, 0, -45), "FALLOUT BEGINS TO FALL", W("p11", "fallout"), AMBER)])
a, b = b, S("p12")
R("c2-snow", a, b, [([166.85, 11.29], 200), ([166.86, 11.31], 150)], "REAL HISTORY", zones=[atoll(RONGELAP, 23, 19)],
  source="National Security Archive",
  labels=[L(off(RONGELAP, 0, 30), "RONGELAP", a + 0.1, TEAL), L(off(RONGELAP, 0, -28), "FALLING LIKE SNOW", W("p11", "falling") - 0.3, WHITE),
          L(off(RONGELAP, 0, -40), "CHILDREN PLAYED IN IT", W("p11", "children"), AMBER)])
a, b = b, W("p12", "the", 2)
R("c2-moved", a, b, [([167.1, 10.9], 540), ([167.55, 10.8], 710)], "REAL HISTORY", highlight=PAC,
  zones=[atoll(BIK, 22, 12), atoll(RONGELAP, 23, 19), atoll(UTIRIK, 16, 12)], source="US DOE; Glasstone and Dolan",
  lines=[ln(RONGELAP, [167.35, 10.1], W("p12", "moved"), W("p12", "after") + 1.0, WHITE, True, 4)],
  labels=[L(off(RONGELAP, 0, 55), "MOVED ABOUT 2 DAYS LATER", a + 0.1, YELLOW), L(off(UTIRIK, -20, 40), "UTIRIK: ALSO MOVED", W("p12", "utirik"), WHITE),
          L(off(BIK, 0, -30), "BIKINI", None, TEAL), L(off(RONGELAP, -40, -30), "RONGELAP", a + 0.6, TEAL), L(off(UTIRIK, 0, -30), "UTIRIK", a + 1.2, TEAL),
          L([169.0, 10.2], "MARSHALL ISLANDS", None, MUTED)])
a, b = b, S("p13")
CARD("c2-return", "text", a, W("p12", "were", 2), "REAL HISTORY", lines=["1954 MOVED \u00b7 1957 HOME \u00b7 1985 LEFT AGAIN"], size=96, color=WHITE)
R("c2-left", W("p12", "were", 2), b, [([166.9, 11.2], 170), ([167.0, 11.15], 250)], "REAL HISTORY", zones=[atoll(RONGELAP, 23, 19)],
  highlight=PAC, source="Wikipedia, Rongelap Atoll; Greenpeace",
  lines=[ln(RONGELAP, [167.3, 10.5], W("p12", "left"), W("p12", "eighty-five") + 0.6, WHITE, True, 4)],
  labels=[L(off(RONGELAP, 0, 34), "STILL WORRIED", W("p12", "worried") - 0.3, AMBER), L(off(RONGELAP, 0, -34), "1985: THEY LEFT AGAIN", W("p12", "left"), YELLOW)])
a, b = b, W("p13", "now")
R("c2-surface", a, b, [([167.7, 11.2], 740), ([167.9, 11.2], 820)], "REAL HISTORY", highlight=PAC,
  zones=[atoll(BIK, 22, 12), zone(ROUT, AMBER, None, 0.14)], caption=CAP54,
  labels=[L(off(BIK, 0, 90), "ONE SURFACE BURST", a + 0.2, WHITE), L(off(BIK, 0, -100), "A REEF, AN OPEN OCEAN", W("p13", "reef") - 0.2, TEAL),
          L(off(BIK, -15, -28), "BIKINI", None, TEAL), L([168.6, 10.0], "MARSHALL ISLANDS", None, MUTED)])
a, b = b, S("p14")
R("c2-coast", a, b, [([4.0, 52.2], 900), ([4.2, 52.0], 260)], "SIMULATION", highlight=[hl(NL, TEAL)],
  cities=[mk(CENTRE, "ROTTERDAM", a + 0.3, TEAL), mk(HAGUE, "THE HAGUE", W("p13", "towns"), TEAL), mk(AMSTERDAM, "AMSTERDAM", W("p13", "cities"), TEAL)],
  labels=[L([3.3, 52.5], "THE SAME YIELD, A BUSY COAST", a + 0.2, YELLOW)])

# ================================================================== chapter 03: the same yield
a = chapter("c3-card", S("p14"), "CHAPTER 03", "The same yield, a different shore", "SIMULATION")
b = W("p14", "we")
C("c3-zero", a, b, [(a, [4.3, 51.93], 80), (a + 5.0, [4.2, 51.94], 45), (a + 10.0, GZ, 30), (b, GZ, 17)], **CK("06:42", 0),
  labels=[L(off(GZ, 0, 6), "ONE EXPLOSION, 15 MEGATONS", W("p14", "fifteen"), YELLOW), L(off(GZ, 0, -2.6), "ON THE SURFACE", W("p14", "surface"), WHITE),
          L(GZ, "EUROPOORT (SIMULATED)", W("p14", "europoort") - 0.3, WHITE)], sites=[{"at": GZ, "color": RED, "t": W("p14", "goes")}])
a, b = b, S("p15")
C("c3-match", a, b - 3.6, [(off(BRAVO, 4, -1), 30), (off(BRAVO, 3, -1), 22)], "REAL HISTORY", city="bikini-atoll", gz=BRAVO, outlines=LAGOON + ISLANDS,
  sites=[{"at": BRAVO, "color": YELLOW}],
  labels=[L(off(BRAVO, 0.6, 0.9), "BRAVO: FIRED AT THE SURFACE", a + 0.2, WHITE), L(off(BRAVO, 0.6, -1.5), "06:45 LOCAL", a + 1.6, YELLOW)])
C("c3-hour", b - 3.6, b, [(GZ, 14), (GZ, 20)], **CK("06:43", 0),
  labels=[L(off(GZ, 0, 1.5), "OUR BURST: SURFACE", b - 3.5, WHITE), L(off(GZ, 0, -1.8), "OUR HOUR: 06:45", W("p14", "same") - 0.1, YELLOW)])
a, b = b, W("p15", "there")
CARD("c3-yield", "stamp", a, b, "SIMULATION", text="1954 YIELD", line="NOT A MODERN WARHEAD", color=WHITE)
a, b = b, S("p16")
C("c3-nolaunch", a, b, [(a, GZ, 26), (W("p15", "we"), GZ, 40), (b, GZ, 30)], **CK("06:43", 0), sites=[{"at": GZ, "color": RED}],
  labels=[L(off(GZ, 0, 4), "NO LAUNCH", a + 0.1, WHITE), L(off(GZ, 0, -3), "NO FLIGHT PATH", W("p15", "flight") - 0.2, WHITE),
          L(off(GZ, 0, -7), "ONLY WHAT THE ENERGY DOES", W("p15", "energy") - 0.3, YELLOW)])
PORT = "Port of Rotterdam; trans.info"
a, b = b, W("p16", "in")
C("c3-around", a, b, [([4.2, 51.93], 34), ([4.12, 51.94], 46)], "REAL DATA", source=PORT,
  labels=[L([4.03, 51.955], "MAASVLAKTE", a + 0.3, WHITE), L([4.2, 51.90], "EUROPE'S LARGEST PORT", a + 1.0, TEAL)])
a, b = b, W("p16", "and")
CARD("c3-tonnes", "number", a, b, "REAL DATA", value="~428M", label="TONNES OF CARGO IN 2025", color=TEAL, source=PORT)
a, b = b, S("p17")
C("c3-boxes", a - 0.001, b, [([4.05, 51.955], 14), ([4.0, 51.95], 22)], "REAL DATA", source=PORT,
  labels=[L([4.03, 51.962], "14 MILLION+ CONTAINERS IN 2025", a, YELLOW), L([4.03, 51.944], "COUNTED AS 20-FOOT UNITS (TEU)", W("p16", "standard"), WHITE)])
a, b = b, W("p17", "about")
C("c3-crude", a - 0.001, b, [([4.2, 51.90], 30), ([4.14, 51.93], 17)], "REAL DATA", source="Port of Rotterdam, crude oil",
  labels=[L([4.15, 51.935], "ABOUT 100M TONNES OF CRUDE A YEAR", a + 0.3, AMBER)])
a, b = b, S("p18")
R("c3-flows", a, b, [(a, [4.6, 51.6], 320), (W("p17", "vlissingen"), [4.8, 51.45], 480), (b, [5.3, 51.4], 620)], "REAL DATA",
  highlight=[hl(NL, TEAL), hl(DE, WHITE, 0.05), hl(BE, WHITE, 0.05)], source="Port of Rotterdam; Reuters",
  caption="ROUTES ILLUSTRATIVE",
  cities=[mk(GZ, "ROTTERDAM: ABOUT HALF REFINED", a + 0.3, AMBER, "target", 9), mk(VLISSINGEN, "VLISSINGEN", W("p17", "vlissingen"), WHITE),
          mk(ANTWERP, "ANTWERP", W("p17", "antwerp"), WHITE), mk(GELSEN, "GERMANY, BY PIPELINE", W("p17", "pipeline"), YELLOW),
          mk(COLOGNE, "NEAR COLOGNE", W("p17", "germany"), WHITE)],
  lines=[ln(GZ, VLISSINGEN, W("p17", "rest"), W("p17", "vlissingen") + 0.5, AMBER, True, 3), ln(GZ, ANTWERP, W("p17", "rest") + 0.5, W("p17", "antwerp") + 0.5, AMBER, True, 3),
         ln(GZ, GELSEN, W("p17", "by"), W("p17", "germany") + 0.3, AMBER, False, 4), ln(GZ, COLOGNE, W("p17", "by"), W("p17", "germany") + 0.3, AMBER, False, 4)],
  labels=[L([5.7, 52.3], "NETHERLANDS", None, MUTED), L([7.6, 51.95], "GERMANY", None, MUTED), L([4.9, 50.75], "BELGIUM", None, MUTED)])
a, b = b, S("p19")
chapter_start = chapter("c4-card", a, "CHAPTER 04", "The first hour", "SIMULATION", 2.4)
a = chapter_start
C("c4-begins", a, b, [(GZ, 26), (GZ, 18)], **CK("T+00:00"), sites=[{"at": GZ, "color": RED}],
  labels=[L(off(GZ, 0, 2), "06:45", a + 0.1, YELLOW), L(off(GZ, 0, -2.4), "FIRST: NOT SOUND", W("p18", "first") - 0.1, WHITE)])

# ================================================================== the first hour
a, b = b, W("p19", "the", 3)
C("c4-light", a, b, [(a, GZ, 30), (W("p19", "for"), GZ, 42), (b, off(GZ, 3, 0), 62)], flash=W("p19", "light") - 0.1, **CK("T+00:00"),
  rings=[ring("fb", W("p19", "light") + 0.3)],
  labels=[L(off(GZ, 0, -5), "THE LIGHT", W("p19", "light") + 0.4, YELLOW), L(off(GZ, 0, 8), "WITH A CLEAR VIEW: AT ONCE", W("p19", "clear") - 0.2, WHITE),
          L(off(GZ, 0, -9), "AND THE HEAT", W("p19", "heat") - 0.3, ORANGE)])
a, b = b, S("p20")
C("c4-blast", a, b, [(off(GZ, 3, 0), 55), (off(GZ, 3, 0), 40)], rings=[ring("fb", a - 2), ring("p5", a + 0.5, 62, "BLAST WAVE")], **CK("T+00:10"),
  labels=[L(off(GZ, 0, -6), "SLOWER THAN THE LIGHT", a + 0.6, WHITE), L(off(GZ, 0, -9.5), "ACROSS WATER AND FLAT GROUND", W("p19", "water") - 0.3, TEAL)])
a, b = b, W("p20", "soil")
C("c4-fireball", a, b, [(a, GZ, 24), (W("p20", "surface"), GZ, 15), (b, GZ, 18)], rings=[ring("fb", a + 0.6)], **CK("T+00:30"),
  source="Scenario engine estimate",
  labels=[L(off(GZ, 0, -1.0), "ABOUT 7 KM ACROSS", W("p20", "seven") - 0.2, YELLOW), L(off(GZ, 0, -2.6), "IT TOUCHES THE GROUND", W("p20", "touches") - 0.2, WHITE)])
a, b = b, S("p21")
CARD("c4-surface", "split", a, a + 5.6, "SIMULATION", left={"title": "IN THE AIR: LITTLE DRAWN UP", "sub": "", "color": MUTED, "kind": "airburst"},
     right={"title": "SURFACE: SOIL AND WATER GO UP", "sub": "", "color": AMBER, "kind": "groundburst"})
C("c4-heavy", a + 5.6, b, [(GZ, 12), (off(GZ, 0, 0), 22)], rings=[ring("fb", a - 2)], **CK("T+00:50"),
  labels=[L(off(GZ, 0, -1.8), "HEAVY LOCAL FALLOUT", W("p20", "heavy") - 0.3, AMBER), L(off(GZ, 0, 2), "IT CARRIES RADIOACTIVITY DOWN", a + 5.7, WHITE)])
a, b = b, W("p21", "it", 2)
C("c4-channels", a, b, [(GZ, 16), (off(GZ, 6, -1), 30)], rings=[ring("fb", a - 2), ring("p5", a + 0.2, 62, "BLAST")], **CK("T+00:20"),
  labels=[L([4.14, 51.925], "CHANNELS", W("p21", "channels") - 0.3, TEAL), L([4.16, 51.945], "TANK FARMS", W("p21", "tank") - 0.3, WHITE)])
a, b = b, S("p22")
C("c4-towns", a, b, [(off(GZ, 6, 0), 38), (off(GZ, 12, 0), 60)], rings=[ring("fb", a - 2), ring("p5", a - 2, 62, "BLAST")], **CK("T+00:40"),
  labels=[L(MAASSLUIS, "TOWNS ON BOTH SIDES", a + 0.2, TEAL), L(off(BRIELLE, 0, -1), "BRIELLE", a + 1.0, TEAL),
          L(CENTRE, "ROTTERDAM: CITY EDGE", W("p21", "edge") - 0.3, YELLOW)])
a, b = b, W("p22", "the")
C("c4-guide", a, b, [(a, CENTRE, 30), (a + 4.0, off(CENTRE, -2, 0), 20), (b, off(CENTRE, -2, 0), 17)], "REAL DATA", **CK("T+02:00"), source="Ready.gov",
  labels=[L(off(CENTRE, 0, 3), "US GOVERNMENT GUIDANCE", a + 0.2, BLUE), L(off(CENTRE, 0, -1.6), "10 MINUTES OR MORE", W("p22", "ten") - 0.3, YELLOW),
          L(off(CENTRE, 0, -3.2), "BEFORE FALLOUT ARRIVES", W("p22", "fallout") - 0.4, WHITE)])
a, b = b, W("p22", "brick")
CARD("c4-inside", "text", a, b, "REAL DATA", lines=["GET INSIDE. STAY INSIDE. STAY TUNED."], size=88, color=WHITE, source="Ready.gov")
a, b = b, S("p23")
C("c4-brick", a, b, [([4.47, 51.92], 9), ([4.48, 51.92], 6)], "REAL DATA", source="Ready.gov", **CK("T+04:00"),
  labels=[L([4.47, 51.928], "BRICK OR CONCRETE", a + 0.1, YELLOW), L([4.47, 51.92], "A BASEMENT", W("p22", "basement") - 0.3, WHITE),
          L([4.47, 51.912], "OR THE MIDDLE OF A BUILDING", W("p22", "middle") - 0.4, WHITE)])
a, b = b, W("p23", "near")
C("c4-dutch", a, b, [(a, HAGUE, 40), (W("p23", "close"), HAGUE, 24), (b, HAGUE, 19)], "REAL DATA", **CK("T+05:00"),
  source="Think Ahead (Dutch government); Rijksoverheid",
  labels=[L(off(HAGUE, 0, 4), "DUTCH ADVICE: REACTOR ACCIDENTS", a + 0.2, TEAL), L(off(HAGUE, 0, 1), "CLOSE WINDOWS AND DOORS", W("p23", "close"), WHITE),
          L(off(HAGUE, 0, -2), "VENTILATION OFF", W("p23", "switch"), WHITE), L(off(HAGUE, 0, -5), "NL-ALERT AND REGIONAL RADIO", W("p23", "national") - 0.3, WHITE)])
a, b = b, S("p24")
C("c4-silent", a, b, [(GZ, 22), (GZ, 15)], rings=[ring("fb", a - 2)], **CK("T+06:00"),
  labels=[L(off(GZ, 0, -5.2), "NEAR GROUND ZERO: ASSUME NONE", a + 0.3, YELLOW)])
a, b = b, W("p24", "why")
C("c4-cloud", a, b, [(a, off(GZ, 12, 0), 112), (W("p24", "before"), off(GZ, 9, 0), 92), (b, off(GZ, 6, 0), 76)], **CK("T+09:00"),
  sites=[{"at": GZ, "color": AMBER}],
  labels=[L(GZ, "CLOUD STILL CLIMBING", a + 0.3, AMBER), L(off(GZ, 0, -14), "ONE QUESTION STILL OPEN", W("p24", "question") - 0.3, YELLOW)])
a, b = b, S("p25")
CARD("c4-why", "text", a, b, "SIMULATION", lines=["WHY WAS BRAVO SO MUCH BIGGER?"], size=104, color=YELLOW)

# ================================================================== the missing megatons
a = chapter("m-card", S("p25"), "WHY SO BIG", "The missing megatons", "REAL HISTORY", 2.6)
b = W("p25", "and")
b = S("p26")
CARD("m-answer", "stamp", a, W("p25", "and"), "REAL HISTORY", text="LITHIUM", line="THE ANSWER FOR DECADES", color=WHITE)
CARD("m-mix", "number", W("p25", "and"), W("p25", "rest") - 0.15, "REAL HISTORY", value="~40%", label="LITHIUM 6: THE PART COUNTED ON", color=BLUE,
     source="National Security Archive; Wikipedia")
CARD("m-seven", "stamp", W("p25", "rest") - 0.15, b, "REAL HISTORY", text="LITHIUM 7", line="EXPECTED TO DO FAR LESS", color=MUTED)
a, b = b, S("p26")
a, b = b, W("p26", "los")
CARD("m-tritium", "text", a, b - 5.0, "REAL HISTORY", lines=["THE STORY: LITHIUM 7 ALSO MADE TRITIUM"], size=104, color=WHITE)
C("m-reef", b - 5.0, b, [(off(BIK, 17, 0), 30), (off(BIK, 13, 1), 24)], "REAL HISTORY", city="bikini-atoll", gz=BRAVO, outlines=LAGOON + ISLANDS,
  labels=[L(off(BIK, 9, 2.5), "TRITIUM: A FUSION FUEL", b - 4.9, AMBER), L(off(BIK, 9, -1.5), "ENERGY NOBODY HAD BUDGETED", W("p26", "added") - 0.2, YELLOW),
          L([0.0, 0.0], "BIKINI")],
  source="National Security Archive")
a, b = b, S("p27")
R("m-alamos", a, b, [([-103.0, 36.5], 3000), (ALAMOS, 1100)], "REAL HISTORY", highlight=[hl(US, BLUE, 0.12)],
  cities=[mk(ALAMOS, "LOS ALAMOS DESIGNERS", a + 0.2, BLUE, "target", 11), mk([-106.65, 35.08], "ALBUQUERQUE", a + 0.6, MUTED), mk([-105.94, 35.69], "SANTA FE", a + 3.0, MUTED)],
  labels=[L(off(ALAMOS, -140, -120), "NEW MEXICO", a + 0.1, MUTED), L(off(ALAMOS, 0, -200), "AND MANY HISTORIES REPEATED IT", W("p26", "many") - 0.3, WHITE)])
a, b = b, W("p27", "their") - 0.6
CARD("m-false", "stamp", a, b, "REAL HISTORY", text="2024: FALSE", line="SAID TWO LOS ALAMOS SCIENTISTS", color=BLUE)
a, b = b, W("p27", "as")
R("m-calc", a, b, [(ALAMOS, 900), (ALAMOS, 500)], "REAL HISTORY", highlight=[hl(US, BLUE, 0.12)], source="Bates and Chadwick, 2024",
  cities=[mk(ALAMOS, "LOS ALAMOS", None, BLUE, "target", 11), mk([-106.65, 35.08], "ALBUQUERQUE", None, MUTED), mk([-105.94, 35.69], "SANTA FE", None, MUTED)],
  rings=[{"at": ALAMOS, "km": 100, "color": BLUE, "t": 1.0}],
  labels=[L(off(ALAMOS, -175, 0), "NEW MEXICO", None, MUTED), L(off(ALAMOS, 0, 90), "NEW CALCULATIONS", a + 0.2, WHITE), L(off(ALAMOS, 0, -90), "LITHIUM 7: NOT A BIG CONTRIBUTOR", W("p27", "lithium") - 0.2, YELLOW)])
a, b = b, S("p28")
CARD("m-never", "text", a, b, "REAL HISTORY", lines=["THE REAL REASON MAY NEVER BE FULLY UNDERSTOOD"], size=104, color=WHITE,
     source="Bates and Chadwick, 2024")
a, b = b, W("p28", "what")
C("m-measured", a, b, [(off(BIK, 0, 1), 70), (off(BIK, 1, 1), 60)], "REAL HISTORY", city="bikini-atoll", gz=BRAVO, outlines=LAGOON + ISLANDS,
  sites=[{"at": BRAVO, "color": YELLOW}],
  labels=[L(off(BIK, -5, 2), "YIELD: MEASURED", a + 0.3, WHITE), L(off(BIK, -5, -4), "CAUSE: ARGUED OVER", W("p28", "cause"), YELLOW)])
a, b = b, S("p29")
C("m-ahead", a, b, [(off(GZ, 4, 0), 80), (GZ, 50)], **CK("06:45", 0), sites=[{"at": GZ, "color": RED}],
  labels=[L(off(GZ, 0, -5), "FROM ROTTERDAM", a + 0.2, WHITE), L(off(GZ, 0, -10), "RING BY RING", W("p28", "ring") - 0.1, YELLOW)])

# ================================================================== ring by ring
a = chapter("c5-card", S("p29"), "CHAPTER 05", "One explosion, ring by ring", "SIMULATION", 2.4)
b = S("p30")
C("c5-model", a, b, [(off(GZ, 9, 0), 150), (off(GZ, 9, 0), 155)], rings=[ring("fb", a), ring("p5", a + 1.2), ring("b", a + 2.4), ring("p1", a + 3.6)],
  **CK("06:45", 0), source="Scenario engine estimate",
  labels=[L(off(GZ, -48, 22), "SCALED FAR UPWARD", W("p29", "stretched") - 0.2, WHITE), L(off(GZ, -48, -22), "EVERY DISTANCE APPROXIMATE", W("p29", "treat"), YELLOW)])
EST = "Scenario engine estimate"
a, b = b, S("p31")
C("c5-fireball", a, b, [(a, GZ, 13), (W("p30", "three"), GZ, 18), (W("p30", "hoek"), GZ, 22), (b, off(GZ, 0, 1), 19)], rings=[ring("fb", a + 0.3)],
  **CK("06:45", 0), source=EST, sites=[{"at": HOEK, "color": TEAL, "t": W("p30", "hoek")}],
  labels=[L(off(GZ, 0, -1.2), "ABOUT 3.5 KM EVERY WAY", W("p30", "half") - 0.3, WHITE), L(HOEK, "HOEK VAN HOLLAND", W("p30", "hoek"), TEAL),
          L(off(HOEK, 0, 1.0), "ABOUT 5 KM: JUST OUTSIDE", W("p30", "five") - 0.2, YELLOW)])
a, b = b, S("p32")
C("c5-homes", a, b, [(a, GZ, 40), (a + 5.0, GZ, 56), (W("p31", "that"), [4.17, 51.92], 46), (b, [4.17, 51.90], 50)],
  rings=[ring("fb", a - 2), ring("p5", a + 0.3)], **CK("06:45", 0), source=EST,
  sites=[{"at": p, "color": TEAL, "t": t} for p, t in ((HOEK, W("p31", "hoek")), (BRIELLE, W("p31", "brielle")), (MAASSLUIS, W("p31", "maassluis")),
                                                     (ROZENBURG, W("p31", "rozenburg")), (HELLEVOET, W("p31", "hellevoetsluis")))],
  labels=[L(off(GZ, -9, 6), "MOST HOMES COLLAPSE", W("p31", "collapse") - 0.3, RED), L(HOEK, "HOEK VAN HOLLAND", W("p31", "hoek"), TEAL),
          L(BRIELLE, "BRIELLE", W("p31", "brielle"), TEAL), L(off(MAASSLUIS, 0, 1), "MAASSLUIS", W("p31", "maassluis"), TEAL),
          L(off(ROZENBURG, 0, -0.5), "ROZENBURG", W("p31", "rozenburg"), TEAL), L(HELLEVOET, "HELLEVOETSLUIS", W("p31", "hellevoetsluis") - 0.2, TEAL)])
a, b = b, S("p33")
C("c5-port", a, b, [(a, [4.22, 51.93], 50), (W("p32", "eastern"), [4.3, 51.92], 66), (b, [4.22, 51.93], 54)],
  rings=[ring("fb", a - 2), ring("p5", a - 2)], **CK("06:45", 0), source="Port of Rotterdam; " + EST,
  sites=[{"at": [4.43, 51.89], "color": WHITE, "t": W("p32", "eastern")}],
  labels=[L([4.14, 51.965], "PORT: OVER 40 KM LONG", a + 0.6, WHITE), L([4.43, 51.89], "EASTERN END: OUTSIDE", W("p32", "eastern"), TEAL),
          L([4.12, 51.875], "NOT THE WHOLE PORT", W("p32", "not") - 0.2, YELLOW)])
a, b = b, S("p34")
C("c5-centre", a, b, [(a, off(GZ, 12, 0), 52), (a + 4.0, off(GZ, 13, 0), 72), (b, off(GZ, 13, 0), 60)],
  rings=[ring("p5", a - 2)], **CK("06:45", 0), source=EST, sites=[{"at": CENTRE, "color": TEAL}],
  labels=[L(CENTRE, "ROTTERDAM CENTRE", a + 0.2, TEAL), L(off(CENTRE, 0, -3.5), "ABOUT 26 KM", W("p33", "twenty-six"), WHITE),
          L(off(CENTRE, 0, -7), "NOT OUTSIDE WHAT COMES NEXT", W("p33", "not") - 0.2, YELLOW)])
WIDE = off(GZ, 6, 0)
a, b = b, S("p35")
C("c5-burns", a, b, [(a, off(GZ, 6, 0), 90), (a + 5.0, off(GZ, 4, 0), 146), (W("p34", "it"), off(GZ, 4, 0), 146), (b, off(GZ, 2, 2), 128)],
  rings=[ring("fb", a - 2), ring("p5", a - 2), ring("b", a + 0.4)], **CK("06:45", 0), source=EST,
  labels=[L(off(GZ, -34, 16), "THIRD DEGREE BURNS", W("p34", "third") - 0.2, ORANGE), L(off(GZ, -34, 8), "TO SKIN IN SIGHT OF IT", W("p34", "direct"), WHITE),
          L(off(GZ, -34, -10), "THE LEAST CERTAIN RING", W("p34", "least") - 0.3, YELLOW), L(off(GZ, -34, -18), "HAZE, CLOUD, WALLS BLOCK", W("p34", "haze") - 0.2, MUTED)])
a, b = b, W("p35", "a")
C("c5-inside", a, b, [(a, off(GZ, 16, 4), 80), (W("p35", "the", 2), off(GZ, 14, 6), 72), (b, off(GZ, 13, 8), 62)],
  rings=[ring("b", a - 2)], **CK("06:45", 0), source=EST,
  sites=[{"at": p, "color": TEAL, "t": t} for p, t in ((SCHIEDAM, W("p35", "schiedam")), (DELFT, W("p35", "delft")),
                                                     (CENTRE, W("p35", "centre")), (HAGUE, W("p35", "hague")))],
  labels=[L(SCHIEDAM, "SCHIEDAM", W("p35", "schiedam"), TEAL), L(DELFT, "DELFT", W("p35", "delft"), TEAL),
          L(off(CENTRE, 1, -3), "ROTTERDAM CENTRE", W("p35", "centre"), TEAL), L(HAGUE, "THE HAGUE", W("p35", "hague"), TEAL),
          L(off(HAGUE, -3, -4), "ABOUT 21 KM", W("p35", "twenty-one"), WHITE)])
a, b = b, S("p36")
C("c5-indoors", a, b, [(off(CENTRE, 0, 0), 12), (off(CENTRE, 0, 0), 7)], "SIMULATION", **CK("06:45", 0),
  labels=[L(off(CENTRE, 0, 1.2), "INDOORS, AWAY FROM THE WINDOW", a + 0.2, TEAL), L(off(CENTRE, 0, -1.2), "OR ON THE STREET", W("p35", "street") - 1.0, ORANGE)])
a, b = b, S("p37")
C("c5-windows", a, b, [(a, off(GZ, 9, 0), 146), (a + 4.0, off(GZ, 9, 0), 158), (b, off(GZ, 9, 0), 158)],
  rings=[ring("p5", a - 2), ring("b", a - 2), ring("p1", a + 0.3)], **CK("06:45", 0), source=EST,
  labels=[L(off(GZ, -48, 12), "WINDOWS BREAK", W("p36", "windows") - 0.2, YELLOW), L(off(GZ, -48, 2), "FLYING GLASS INJURES", W("p36", "glass") - 0.3, WHITE)])
a, b = b, W("p37", "amsterdam")
C("c5-beyond", a, b, [(off(GZ, 24, 0), 135), (off(GZ, 28, 0), 112)], rings=[ring("p1", a - 2)], **CK("06:45", 0), source=EST,
  sites=[{"at": DORDRECHT, "color": WHITE, "t": W("p37", "dordrecht")}, {"at": GOUDA, "color": WHITE, "t": W("p37", "gouda")}],
  labels=[L(DORDRECHT, "DORDRECHT", W("p37", "dordrecht"), TEAL), L(GOUDA, "GOUDA", W("p37", "gouda"), TEAL),
          L(off(GOUDA, -2, -8), "ABOUT 43 KM: BEYOND", W("p37", "forty-three") - 0.2, WHITE)])
a, b = b, S("p38")
R("c5-ams", a, b, [(a, [4.5, 52.03], 200), (W("p37", "that"), [4.55, 52.08], 232), (b, [4.6, 52.07], 215)], highlight=[hl(NL, TEAL)], **CK("06:45", 0),
  source=EST, rings=[{"at": GZ, "km": round(FX["psi1_km"]), "color": YELLOW, "dashed": False, "t": a}, {"at": GZ, "km": round(FX["thermal3_km"]), "color": ORANGE, "t": a}],
  cities=[mk(GZ, "GROUND ZERO", None, RED, "target", 8), mk(AMSTERDAM, "AMSTERDAM", a + 0.2, TEAL, "target", 9)],
  lines=[ln(GZ, AMSTERDAM, a + 0.4, a + 2.6, WHITE, True, 2)],
  labels=[L([4.95, 52.14], "ABOUT 72 KM", W("p37", "seventy-two") - 0.2, WHITE), L([4.9, 52.47], "OUTSIDE EVERY RING", W("p37", "outside") - 0.2, WHITE),
          L([3.9, 52.4], "NOT OUT OF REACH", W("p37", "does") - 0.1, YELLOW)])
a, b = b, S("p39")
C("c5-notoll", a, b, [(off(GZ, 6, 0), 90), (GZ, 60)], rings=[ring("fb", a - 2), ring("p5", a - 2)], **CK("06:45", 0),
  labels=[L(off(GZ, 0, -6), "NO DEATH TOLL", a + 0.2, WHITE), L(off(GZ, 0, -11), "NO STUDY SUPPLIES ONE", W("p38", "published") - 0.2, YELLOW)])

# ================================================================== the day after
a = chapter("c6-card", S("p39"), "CHAPTER 06", "The day after", "SIMULATION", 2.4)
b = W("p39", "over", 2)
R("c6-bikini", a, b, [([166.1, 11.9], 800), ([165.8, 11.8], 560)], "REAL HISTORY", zones=[atoll(BIK, 22, 12), atoll(RONGELAP, 23, 19)],
  highlight=PAC, lines=[ln(BIK, off(BIK, 0, 115), a, a + 1.5, MUTED, True, 4)],
  labels=[L(off(BIK, 0, 125), "PLANNED: ABOUT 6 MT", a + 0.1, WHITE), L(off(BIK, 0, -65), "CLOUD OVER EMPTY OCEAN", W("p39", "empty") - 0.3, WHITE),
          L(off(BIK, -15, -28), "BIKINI", None, TEAL), L(off(RONGELAP, 0, -30), "RONGELAP", None, TEAL), L([166.4, 10.75], "MARSHALL ISLANDS", None, MUTED)])
NLV = [hl(NL, TEAL, 0.12), hl(DE, WHITE, 0.04)]
a, b = b, W("p39", "we")
R("c6-known", a, b, [([4.5, 52.0], 260), ([5.0, 52.3], 420)], highlight=NLV,
  cities=[mk(GZ, "ROTTERDAM: YIELD KNOWN", a + 0.2, RED, "target", 9)],
  labels=[L([4.9, 52.6], "THE WIND DECIDES WHO", W("p39", "wind") - 0.2, YELLOW),
          L([5.6, 51.9], "NETHERLANDS", None, MUTED), L([6.9, 51.5], "GERMANY", None, MUTED)])
a, b = b, S("p40")
R("c6-wind", a, b, [([5.2, 52.4], 420), ([5.6, 52.6], 560)], highlight=NLV, source="KNMI",
  lines=[ln(off(GZ, -64, -54), GZ, a + 0.1, a + 1.2, WHITE, False, 6), ln(GZ, off(GZ, 125, 105), a + 1.0, a + 3.0, WHITE, False, 6),
         ln(off(GZ, 125, 105), off(GZ, 95, 100), a + 3.0, a + 3.3, WHITE, False, 6), ln(off(GZ, 125, 105), off(GZ, 113, 77), a + 3.0, a + 3.3, WHITE, False, 6)],
  cities=[mk(GZ, None, None, RED, "target", 9)],
  labels=[L(off(GZ, 55, -35), "WIND FROM THE SOUTHWEST (SIM)", a + 0.3, WHITE), L([5.9, 52.5], "THE MOST COMMON HERE", W("p39", "most") - 0.2, TEAL),
          L([5.7, 51.7], "NETHERLANDS", None, MUTED), L([7.3, 51.9], "GERMANY", None, MUTED)])
MAPCAP = "SIMPLIFIED OUTLINE, 1954 PACIFIC, NOT A FORECAST"
LG1 = [{"text": "CONTAMINATED AREA, 1954", "color": AMBER}]
LG2 = [{"text": "CONTAMINATED AREA, 1954", "color": AMBER}, {"text": "96 HOUR DOSE, UNSHELTERED, 1954", "color": ORANGE}]
a, b = b, W("p40", "it")
R("c6-lay", a, b, [([5.3, 52.1], 640), ([6.9, 52.9], 1050)], highlight=NLV, legend=LG1, caption=MAPCAP,
  zones=[zone(OUTER, AMBER, W("p40", "outer") - 0.3, 0.2)], cities=[mk(GZ, "GROUND ZERO", None, RED, "target", 8)],
  labels=[L([6.4, 54.1], "THE 1954 OUTER FOOTPRINT", W("p40", "outer"), AMBER), L([8.6, 52.6], "POINTING NORTHEAST", W("p40", "pointing"), WHITE),
          L([9.6, 52.0], "GERMANY", None, MUTED), L([5.6, 51.75], "NETHERLANDS", None, MUTED)])
a, b = b, S("p41")
R("c6-size", a, b, [([6.9, 52.9], 1050), ([7.1, 53.0], 990)], highlight=NLV, legend=LG1, caption=MAPCAP, source="Glasstone and Dolan, ch. 9",
  zones=[zone(OUTER, AMBER, None, 0.2)], cities=[mk(GZ, "ROTTERDAM", None, RED, "target", 8)],
  lines=[ln(GZ, [10.42, 54.83], a + 0.1, a + 2.0, WHITE, True, 3), ln(WIDE_N, WIDE_S, W("p40", "hundred", 2) - 0.4, W("p40", "hundred", 2) + 0.4, YELLOW, False, 5)],
  labels=[L([6.15, 52.9], "ABOUT 530 KM LONG", W("p40", "five") - 0.2, WHITE), L(WIDE_N, "UP TO ABOUT 100 KM WIDE", W("p40", "hundred", 2) - 0.4, YELLOW),
          L([9.0, 52.9], "NOT A FORECAST", W("p40", "not") - 0.2, WHITE), L([9.6, 52.2], "GERMANY", None, MUTED), L([5.6, 51.75], "NETHERLANDS", None, MUTED)])
a, b = b, W("p41", "in", 1)
R("c6-reach", a, b, [(a, [5.3, 52.0], 640), (W("p41", "amsterdam"), [5.8, 52.3], 750), (W("p41", "into"), [6.8, 52.9], 1000), (b, [7.0, 53.0], 1050)],
  highlight=NLV, legend=LG1, caption=MAPCAP, zones=[zone(OUTER, AMBER, None, 0.2)],
  cities=[mk(GZ, None, None, RED, "target", 8), mk(HAGUE, "THE HAGUE", W("p41", "hague") - 0.4, TEAL), mk(AMSTERDAM, "AMSTERDAM", W("p41", "amsterdam"), TEAL),
          mk(GRONINGEN, "GRONINGEN", W("p41", "groningen"), TEAL), mk([9.43, 54.79], "DANISH BORDER", W("p41", "danish") - 0.2, WHITE)],
  labels=[L(off(GZ, -62, 0), "ROTTERDAM", None, RED), L([8.3, 52.9], "NORTHERN GERMANY", W("p41", "northern"), WHITE), L([5.9, 51.8], "NETHERLANDS", None, MUTED)])
a, b = b, S("p42")
R("c6-inside", a, b, [([6.7, 52.9], 960), ([5.8, 52.5], 700), ([5.6, 52.4], 640)], highlight=NLV, legend=LG1, caption=MAPCAP,
  source="Glasstone and Dolan, ch. 9", zones=[zone(OUTER, AMBER, None, 0.2)],
  cities=[mk(GZ, "ROTTERDAM", None, RED, "target", 8), mk(AMSTERDAM, "AMSTERDAM", None, TEAL), mk(GRONINGEN, "GRONINGEN", None, TEAL)],
  labels=[L([6.3, 52.3], "IN 1954: LEAVE OR PROTECT", W("p41", "leave") - 0.6, YELLOW), L([6.3, 52.1], "TO AVOID DEATH OR INJURY", W("p41", "death") - 0.3, WHITE),
          L([7.9, 52.0], "GERMANY", None, MUTED), L([5.5, 51.95], "NETHERLANDS", None, MUTED)])
a, b = b, W("p42", "one")
R("c6-inner", a, b, [([5.6, 52.45], 560), ([5.7, 52.45], 500)], highlight=NLV, legend=LG2, caption=MAPCAP,
  zones=[zone(OUTER, AMBER, None, 0.12), zone(INNER, ORANGE, W("p42", "belt") - 0.4, 0.3)],
  cities=[mk(GZ, "ROTTERDAM", None, RED, "target", 8)],
  lines=[ln(GZ, [7.2, 53.43], W("p42", "two") - 0.3, W("p42", "two") + 0.7, WHITE, True, 3)],
  labels=[L([4.6, 52.75], "A NARROWER BELT INSIDE", a + 0.3, ORANGE), L([5.95, 52.83], "ABOUT 270 KM LONG", W("p42", "two") - 0.3, YELLOW),
          L([7.3, 52.3], "GERMANY", None, MUTED), L([5.5, 51.85], "NETHERLANDS", None, MUTED)])
a, b = b, W("p42", "drawn")
R("c6-dose", a, b, [(a, [5.7, 52.2], 500), (a + 6.0, [5.3, 52.15], 420), (b, [5.8, 52.2], 540)], highlight=NLV, legend=LG2, caption=MAPCAP,
  source="Glasstone and Dolan, ch. 9",
  zones=[zone(OUTER, AMBER, None, 0.1), zone(INNER, ORANGE, None, 0.3)], cities=[mk(AMSTERDAM, "AMSTERDAM", None, TEAL), mk(GZ, "ROTTERDAM", None, RED, "target", 8)],
  labels=[L([4.4, 53.15], "ONE OFFICIAL RECONSTRUCTION", a + 0.2, WHITE), L([6.0, 52.6], "LIFE SERIOUSLY THREATENED", W("p42", "threaten") - 0.3, ORANGE),
          L([6.0, 52.43], "IF OUTSIDE, UNPROTECTED", W("p42", "outside") - 0.2, WHITE), L([6.0, 52.26], "FOR FOUR DAYS", W("p42", "four") - 0.2, YELLOW),
          L([7.2, 51.9], "GERMANY", None, MUTED)])
a, b = b, S("p43")
R("c6-drawn", a, b, [([5.6, 52.4], 600), ([6.0, 52.55], 640)], highlight=NLV, legend=LG2, caption=MAPCAP,
  zones=[zone(OUTER, AMBER, None, 0.1), zone(INNER, ORANGE, None, 0.3)],
  cities=[mk(GZ, "ROTTERDAM", None, RED, "target", 8), mk(AMSTERDAM, "PAST AMSTERDAM", a + 0.6, TEAL, "target", 9), mk(GRONINGEN, "AND GRONINGEN", W("p42", "groningen"), TEAL, "target", 9)],
  labels=[L([7.6, 52.3], "GERMANY", None, MUTED), L([5.5, 51.75], "NETHERLANDS", None, MUTED)])
a, b = b, W("p43", "sheltering")
C("c6-empty", a, b, [(a, off(HAGUE, 0, 0), 44), (a + 3.0, HAGUE, 24), (b, HAGUE, 20)], **CK("DAY 1", 0),
  labels=[L(off(HAGUE, 0, 3), "THE HAGUE: 1954 AXIS (MAP ONLY)", a + 0.2, ORANGE), L(off(HAGUE, 0, 0), "STREETS EMPTY", W("p43", "empty") - 0.6, YELLOW),
          L(off(HAGUE, 0, -3), "PEOPLE INDOORS", W("p43", "indoors") - 0.4, WHITE)])
a, b = b, W("p43", "the", 2)
CARD("c6-day", "number", a, b, "REAL DATA", value="24 H", label="SHELTER AT LEAST A DAY", color=YELLOW,
     sub="unless the authorities say otherwise", source="Ready.gov")
a, b = b, S("p44")
C("c6-three", a, b, [(HAGUE, 26), (HAGUE, 18)], "REAL DATA", source="Think Ahead (Dutch government)", **CK("DAY 1", 0),
  labels=[L(off(HAGUE, 0, 2), "DUTCH REACTOR ADVICE", a + 0.2, TEAL), L(off(HAGUE, 0, -2), "UP TO THREE DAYS", W("p43", "three") - 0.3, YELLOW)])
a, b = b, W("p44", "after", 2)
CARD("c6-decay", "number", a, a + 5.6, "REAL DATA", value="1/10", label="DOSE RATE AFTER 7 HOURS, ROUGHLY", color=ORANGE,
     sub="against the rate at one hour", source="Glasstone and Dolan; Ready.gov")
C("c6-time", a + 5.6, b, [(HAGUE, 34), (HAGUE, 24)], "REAL DATA", **CK("T+7 H", 0),
  labels=[L(off(HAGUE, 0, 3), "TIME HELPS", a + 5.7, WHITE), L(off(HAGUE, 0, -3), "7 HOURS: A TENTH", a + 6.3, YELLOW)])
a, b = b, W("p44", "that")
CARD("c6-hundredth", "number", a, b, "REAL DATA", value="1/100", label="AFTER TWO DAYS, ROUGHLY", color=YELLOW,
     sub="of the rate at one hour", source="Glasstone and Dolan")
a, b = b, S("p45")
C("c6-notsafe", a, b, [(HAGUE, 20), (HAGUE, 30)], **CK("T+48 H", 0),
  labels=[L(off(HAGUE, 0, 2), "MUCH LOWER", a + 0.1, WHITE), L(off(HAGUE, 0, -2), "NOT THE SAME AS SAFE", W("p44", "not") - 0.2, YELLOW)])
a, b = b, W("p45", "the", 2)
C("c6-harbour", a, b, [(a, [4.1, 51.95], 58), (W("p45", "we"), [4.05, 51.955], 24), (b, [4.05, 51.955], 19)], **CK("DAY 2", 0),
  labels=[L([4.03, 51.97], "THE HARBOUR CLOSES", a + 0.3, RED), L([4.05, 51.94], "SHIPS STOP (ASSUMED)", W("p45", "ships"), WHITE)])
a, b = b, W("p45", "we", 2)
R("c6-crude", a, b, [(a, [5.4, 51.45], 520), (W("p45", "germany"), [5.55, 51.4], 600), (b, [5.45, 51.45], 540)],
  highlight=[hl(NL, TEAL), hl(DE, WHITE, 0.05)], caption="ROUTES ILLUSTRATIVE, STOPPAGE ASSUMED",
  cities=[mk(GZ, "CONTAINERS DO NOT MOVE", a + 0.2, RED, "target", 9), mk(GELSEN, "BY PIPELINE", W("p45", "germany"), WHITE),
          mk(COLOGNE, "COLOGNE", None, WHITE)],
  lines=[ln(GZ, GELSEN, a + 0.3, a + 1.3, MUTED, True, 4), ln(GZ, COLOGNE, a + 0.3, a + 1.3, MUTED, True, 4)],
  labels=[L(off(GZ, 62, -14), "CRUDE DOES NOT LAND", W("p45", "land") - 0.6, YELLOW),
          L([5.6, 52.2], "NETHERLANDS", None, MUTED), L([8.0, 51.05], "GERMANY", None, MUTED), L([4.7, 50.75], "BELGIUM", None, MUTED)])
a, b = b, S("p46")
C("c6-howlong", a, b, [(a, [4.1, 51.95], 58), (a + 2.0, [4.05, 51.955], 26), (b, [4.05, 51.955], 19)], **CK("DAY 2", 0),
  labels=[L([4.05, 51.95], "HOW LONG? NO PUBLISHED FIGURE", a + 0.3, YELLOW)])
a, b = b, S("p47")
R("c6-waits", a, b, [(a, [3.7, 52.0], 280), (a + 3.0, [3.4, 52.05], 200), (b, [3.4, 52.05], 170)], highlight=[hl(NL, TEAL)], **CK("DAY 2", 0),
  ships=[{"path": [[2.55, 52.12], [3.35, 52.03]], "t0": a, "t1": b - 1.2, "kind": "cargo", "color": WHITE, "size": 20, "label": "NEXT SHIP DUE"}],
  cities=[mk(GZ, "ROTTERDAM", None, RED, "target", 9)],
  labels=[L([3.35, 51.83], "WAITS AT SEA", W("p46", "waits") - 0.4, YELLOW)])
add(id="end", type="endslate", start=round(S("p47"), 3), end=END, tag="", title="Hiroshima's bomb on a modern city",
    line="The 15 kilotons of 1945, over today's Hiroshima")

# ------------------------------------------------------------------ output
for sh in shots:                          # draw the real reef islands on every Pacific map that shows an atoll
    if sh["type"] == "region" and sh.get("zones"):
        first = [z["points"][0] for z in sh["zones"]]
        for centre, isl in ((BIK, ISLANDS), (RONGELAP, RONG_ISLANDS)):
            if any(abs(p[0] - centre[0]) < 0.5 and abs(p[1] - centre[1]) < 0.3 for p in first):
                sh["zones"] = sh["zones"] + [{"points": z["points"], "color": TEAL, "solid": True, "fillOpacity": 0.7} for z in isl]
shots.sort(key=lambda s: s["start"])
for i in range(len(shots) - 1):          # close millisecond seams left by the word-timed cuts
    if abs(shots[i]["end"] - shots[i + 1]["start"]) < 0.01:
        shots[i]["end"] = shots[i + 1]["start"]

# ------------------------------------------------------------------ base-map place names
# The engine prints OpenStreetMap place names under our labels and lets the frame edge slice them. It drops a base name
# when one of the shot's labels contains it, so a label parked far off-frame removes that name. This mirrors the camera
# and label placement of CityMap.tsx to find names that collide with our labels, the HUD or the frame edge.
_CITY = {}


def places(slug):
    if slug not in _CITY:
        _CITY[slug] = json.load(open(EP.parents[1] / "video" / "public" / "city" / f"{slug}.json", encoding="utf-8"))["places"]
    return _CITY[slug]


def view_at(keys, t):
    def ease(u):
        u = min(1.0, max(0.0, u))
        return 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2
    c, w = keys[-1]["center"], keys[-1]["widthKm"]
    if t <= keys[0]["t"]:
        c, w = keys[0]["center"], keys[0]["widthKm"]
    else:
        for a, b in zip(keys, keys[1:]):
            if t <= b["t"]:
                u = ease((t - a["t"]) / max(0.01, b["t"] - a["t"]))
                c = [a["center"][i] + (b["center"][i] - a["center"][i]) * u for i in range(2)]
                w = math.exp(math.log(a["widthKm"]) + (math.log(b["widthKm"]) - math.log(a["widthKm"])) * u)
                break
    pan = w * 0.005 * t
    return [c[0] + pan / (111.2 * max(0.2, math.cos(math.radians(c[1])))), c[1]], w * max(0.8, 1 - 0.014 * t)


def screen(p, c, w):
    """azimuthal equidistant projection on a 1920x1080 frame, as makeProjection in RegionMap.tsx"""
    l0, f0, l, f = map(math.radians, (c[0], c[1], p[0], p[1]))
    cosd = math.sin(f0) * math.sin(f) + math.cos(f0) * math.cos(f) * math.cos(l - l0)
    d = math.acos(max(-1.0, min(1.0, cosd)))
    k = d / math.sin(d) if d > 1e-9 else 1.0
    s = 1920 / (w / 6371.0088)
    return (960 + s * k * math.cos(f) * math.sin(l - l0),
            540 - s * k * (math.cos(f0) * math.sin(f) - math.sin(f0) * math.cos(f) * math.cos(l - l0)))


def hit(a, b, m=8):
    return a[0] < b[2] + m and a[2] > b[0] - m and a[1] < b[3] + m and a[3] > b[1] - m


def our_boxes(sh, c, w, t):
    bottom = 1080 - (176 if sh.get("caption") else 92)

    def box(x, y, text, fs):
        bw, bh = len(text) * (fs * 0.6 + 1.5) + 26, fs * 1.25 + 6
        left = max(72, min(x, 1848 - bw))
        top = max(112, min(y - bh / 2, bottom - bh))
        return (left, top, left + bw, top + bh)

    out = [(0, 0, 330, 90), (1600, 0, 1920, 130)]                     # corner tag and clock
    if sh.get("source"):
        out.append((0, 1005, 60 + len(sh["source"]) * 11, 1080))
    for lab in sh.get("labels", []):
        if lab.get("t", 0) <= t:
            x, y = screen(lab["at"], c, w)
            out.append(box(x + 16, y - 13, lab["text"], 24))
    for i, r in enumerate(sh.get("rings", [])):
        if r["t"] + 0.6 > t:
            continue
        ang = r.get("angle", 40 + i * 26)
        br = math.radians(ang)
        x, y = screen(off(sh["gz"], r["km"] * math.sin(br), r["km"] * math.cos(br)), c, w)
        text = f"{r['label']} · {r['km']} KM"
        if math.sin(br) < 0:
            x -= 36 + len(text) * 15.9
        else:
            x += 20
        out.append(box(x, y - 9, text, 24))
    return out


def mute_names(sh):
    if not sh.get("camera"):
        return []
    dur, muted = sh["end"] - sh["start"], []
    times = [i * 0.25 for i in range(int(dur / 0.25) + 1)] + [dur]
    changed = True
    while changed:
        changed = False
        texts = [l["text"].lower() for l in sh.get("labels", [])] + [m.lower() for m in muted]
        for t in times:
            c, w = view_at(sh["camera"], t)
            names = []
            for p in places(sh["city"]):
                dx = (p["at"][0] - sh["gz"][0]) * 111.32 * math.cos(math.radians(sh["gz"][1]))
                dy = (p["at"][1] - sh["gz"][1]) * 111
                if math.hypot(dx, dy) <= min(3, w * 0.12) or any(p["name"].lower() in x for x in texts):
                    continue
                if p["cls"] in ("city", "town") or w < 25:
                    names.append(p)
            ours = our_boxes(sh, c, w, t)
            for p in names[:40 if w < 25 else 12]:
                x, y = screen(p["at"], c, w)
                if not (1920 * 0.14 <= x <= 1920 * 0.86 and 0 <= y <= 1080):
                    continue
                fs = 24 if p["cls"] == "city" else 19
                half = len(p["name"]) * (fs * 0.6 + 1.5) / 2
                b = (x - half, y - 9, x + half, y - 9 + fs * 1.3)
                if b[1] < 16 or b[3] > 1064 or any(hit(b, o) for o in ours):
                    if p["name"] not in muted:
                        muted.append(p["name"])
                        changed = True
    return muted


ALWAYS = {"open-flash": ["The Hague", "Ouddorp", "Brielle"], "c4-towns": ["The Hague"], "m-ahead": ["Brielle"],
          "c5-model": ["Ouddorp", "'s-Gravenzande", "Hook of Holland"], "c5-windows": ["Ouddorp", "'s-Gravenzande", "Hook of Holland"], "open-before": ["Hook of Holland"]}
for sh in shots:
    if sh["type"] != "city" or sh["city"] != "rotterdam":
        continue
    extra = list(ALWAYS.get(sh["id"], []))
    if any("HOEK VAN HOLLAND" in l["text"] for l in sh.get("labels", [])):
        extra.append("Hook of Holland")
    if extra:
        sh["labels"] = sh.get("labels", []) + [L([0.0, 0.0], n.upper()) for n in extra]
    for n in mute_names(sh):
        sh.setdefault("labels", []).append(L([0.0, 0.0], n.upper()))

# ------------------------------------------------------------------ Shorts-only overrides (the long video ignores "short")
def shot(sid):
    return next(s for s in shots if s["id"] == sid)


def relabel(sh, move=None, drop=(), extra=()):
    """the shot's labels for the vertical cut: move {text: [lon, lat]}, drop by text, add extra"""
    move = move or {}
    out = [dict(l, at=move.get(l["text"], l["at"])) for l in sh.get("labels", []) if l["text"] not in drop]
    return out + list(extra)


def still_cam(sh, center, w0, w1):
    return {"view": {"center": center, "widthKm": w0},
            "camera": [{"t": 0.0, "center": center, "widthKm": w0},
                       {"t": round(sh["end"] - sh["start"], 2), "center": center, "widthKm": w1}]}


# s2 opens here: the dropped chapter card stretches this shot by 3 s, so Bikini must be there and framed from frame 0
sh = shot("c1-pacific")
sh["short"] = {
    "markers": [mk(BIK, "BIKINI ATOLL", -2, TEAL, "target", 14), mk([175, 2], "1 MARCH 1954, 06:45", 4.0, YELLOW, "dot", 0)],
    "camera": [{"t": 0.0, "lat": 10, "lon": 167, "scale": 760},
               {"t": round(sh["end"] - sh["start"] + 3.0, 2), "lat": 11, "lon": 166, "scale": 940}]}

# s2: the vertical globe turns the US mainland out of frame, so its marker would pin to the edge over open ocean
sh = shot("c1-largest")
sh["short"] = {"markers": [m for m in sh["markers"] if m.get("label") != "UNITED STATES"]}

# s1
sh = shot("c5-centre")
sh["short"] = {"labels": relabel(sh, {"ROTTERDAM CENTRE": off(CENTRE, 0, 2.0), "ABOUT 26 KM": off(CENTRE, 0, -1.2),
                                      "NOT OUTSIDE WHAT COMES NEXT": off(CENTRE, 0, -4.2)})}

sh = shot("c5-burns")   # tighter than the long video: the city data ends inside a wider vertical frame
sh["short"] = dict(still_cam(sh, off(GZ, 4, 0), 88, 92),
                   rings=[dict(r, angle=10) if r["label"] == "BURNS" else r for r in sh["rings"]],
                   labels=relabel(sh, {"HAZE, CLOUD, WALLS BLOCK": off(GZ, -12, -14), "THIRD DEGREE BURNS": off(GZ, -12, 16),
                                       "TO SKIN IN SIGHT OF IT": off(GZ, -12, 9), "THE LEAST CERTAIN RING": off(GZ, -12, -7)}))

sh = shot("c5-inside")   # framed further south so the two southern dots sit above the subtitle area, names below them
sh["short"] = dict(still_cam(sh, off(GZ, 14, -3), 84, 82),
                   labels=relabel(sh, {"SCHIEDAM": [4.205, 51.882], "ROTTERDAM CENTRE": [4.73, 51.875],
                                      "ABOUT 21 KM": off(HAGUE, -18, 0)}),
                   rings=[dict(r, angle=80) if r["label"] == "BURNS" else r for r in sh["rings"]])

# s3: no country names (label stacking pushed them off their countries; the outlines show both) and no legend (it sits
# under YouTube's bottom overlay in a vertical frame), so the outlines are named on the map
COUNTRY = ("NETHERLANDS", "GERMANY")
for sid, at54, move in (("c6-known", None, {}), ("c6-lay", None, {}), ("c6-size", [5.6, 54.3], {}),
                        ("c6-reach", [5.0, 54.2], {"NORTHERN GERMANY": [12.0, 51.7]}),
                        ("c6-inside", [5.0, 53.6], {"IN 1954: LEAVE OR PROTECT": [3.0, 53.35], "TO AVOID DEATH OR INJURY": [3.0, 52.95]})):
    sh = shot(sid)
    sh["short"] = {"labels": relabel(sh, move, drop=("NETHERLANDS", "GERMANY"),
                                     extra=[L(at54, "1954 FALLOUT OUTLINE", None, AMBER)] if at54 else []), "legend": None}
# s3 opens on c6-lay: the footprint is there from frame 0
shot("c6-lay")["short"]["zones"] = [zone(OUTER, AMBER, None, 0.2)]

booms = sorted(round(s["start"] + s["flashT"], 2) for s in shots if s.get("flashT") is not None)
booms += sorted(round(s["start"] + s["burst"]["t"], 2) for s in shots if s.get("burst"))
b0 = round(min(FL + 0.08 - 0.3, W("p01", "simulation") - 0.3), 2)
episode = {"slug": EP.name, "fps": 60, "width": 1920, "height": 1080, "durationSeconds": END,
           "narration": f"episodes/{EP.name}/narration.wav",
           "banner": {"start": b0, "end": round(b0 + 3.5, 2), "line": "BUILT FROM PUBLISHED MODELS"},
           "musicPlan": [
               {"src": "bed_tense.mp3", "from": 0, "to": S("p04") + 1, "loop": [3, 92], "gain_db": -14},
               {"src": "bed.mp3", "from": S("p04") - 1, "to": S("p14") + 1, "loop": [2, 174], "gain_db": -17},
               {"src": "bed_tense.mp3", "from": S("p14") - 1, "to": END, "loop": [3, 92], "gain_db": -14},
           ],
           "sfxPlan": [{"src": "impact.mp3", "t": round(s["start"] + 0.15, 2), "gain_db": -9} for s in shots if s["type"] == "chapter"]
                    + [{"src": "whoosh.mp3", "t": round(max(0, s["start"] - 0.4), 2), "gain_db": -14} for s in shots if s["type"] == "stamp"]
                    + [{"src": "boom.mp3", "t": t, "gain_db": -4} for t in booms],
           "attribution": "Maps: Natural Earth (public domain); OpenStreetMap contributors (ODbL) via OpenFreeMap and OpenMapTiles. Imagery: NASA Blue Marble and Black Marble. Narration: AI-generated.",
           "shots": shots}
(EP / "episode.json").write_text(json.dumps(episode, indent=1, ensure_ascii=False), encoding="utf-8")
prev = 0
for s in shots:
    flag = "" if abs(s["start"] - prev) < 0.01 else f"  <-- gap/overlap {s['start'] - prev:+.2f}"
    dur = s["end"] - s["start"]
    flag += "  <-- SHORT" if dur < 1.5 else ""
    flag += "  <-- LONG" if dur > (8 if s["start"] < 90 else 12) and s["type"] != "endslate" else ""
    print(f"{s['id']:16} {s['type']:9} {s['start']:7.1f} {s['end']:7.1f} {dur:5.1f}{flag}")
    prev = s["end"]
print(len(shots), "shots,", END, "s")
