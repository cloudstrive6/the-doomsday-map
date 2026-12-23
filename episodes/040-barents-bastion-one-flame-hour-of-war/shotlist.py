"""Director pass for episode 040: the Barents bastion, one simulated 10 kt sea-launched missile on Evenes.
Cold open: the flash on Evenes inside 4 s under the banner, then 54 minutes back to the launch.
The missile's route is not modelled: no line is ever drawn from the launch to Evenes (distance is a ring around the
launch point; the launch itself is a short stub heading west).
Colours: Russia amber, Norway, NATO and the US blue, red only for the strike and SIMULATION, white and yellow text.
"""
import json
import math
from pathlib import Path

EP = Path(__file__).parent
timing = json.load(open(EP / "narration" / "timing.json", encoding="utf-8"))
sc = json.load(open(EP / "scenario.computed.json", encoding="utf-8"))
WORDS = json.load(open(EP / "narration" / "words.json", encoding="utf-8"))
U = {u["id"]: u for u in timing["units"]}
RED, AMBER, ORANGE, WHITE, YELLOW, BLUE, MUTED = "#FF3B3B", "#F2B01E", "#FF7A1A", "#FFFFFF", "#FFD23F", "#6EA8FF", "#8FA0B5"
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


def offp(c, dx, dy):
    return [round(c[0] + dx / (111.32 * math.cos(math.radians(c[1]))), 5), round(c[1] + dy / 111.0, 5)]


# ------------------------------------------------------------------ places [lon, lat]
GZ = [ST["target_lon"], ST["target_lat"]]             # Evenes Air Station
LAUNCH = [ST["launch_lon"], ST["launch_lat"]]         # attack submarine (location simulated)
VILLAGE = [16.69913, 68.45888]
NARVIK = [17.427, 68.438]
HARSTAD = [16.542, 68.799]
TROMSO = [18.956, 69.649]
BODO = [14.4, 67.28]
KIRKENES = [30.05, 69.73]
ANDOYA = [16.14, 69.29]
VARDO = [31.13, 70.37]
NCAPE = [25.78, 71.17]
BEARIS = [19.05, 74.44]
GADZ = [33.32, 69.25]
SEVMO = [33.42, 69.07]
OLENYA = [33.47, 68.15]
MURMANSK = [33.08, 68.97]
KILDIN = [33.78, 69.65]
LOSSIE = [-3.34, 57.71]
OSLO = [10.75, 59.91]
MOSCOW = [37.6, 55.75]
BRUSSELS = [4.35, 50.85]
LONDON = [-0.12, 51.5]
WASH = [-77.04, 38.9]
OTTAWA = [-75.7, 45.42]
BERLIN = [13.4, 52.52]
# Ofoten coast for the Narvik and Harstad shots: land derived from the OpenStreetMap water polygons of evenes-wide
# (Natural Earth is too coarse at this scale and put Harstad in the sea; the raw city map was too dim to read)
LAND = [{"points": p, "color": BLUE} for p in json.load(open(EP / "land_ofoten.json", encoding="utf-8"))["land"]]
NORWAY, RUSSIA, SWEDEN, FINLAND, UK, USA, CANADA, GERMANY, FRANCE, POLAND, DENMARK, ICELAND = (
    "578", "643", "752", "246", "826", "840", "124", "276", "250", "616", "208", "352")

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


def rg(at, km, t, color=WHITE, label=None, dashed=False):
    d = {"at": at, "km": km, "color": color, "t": t, "dashed": dashed}
    if label:
        d["label"] = label
    return d


def zn(points, t, color=AMBER, label=None, fill=0.12, pulse=True):
    d = {"points": points, "color": color, "t": t, "fillOpacity": fill, "strokeWidth": 2.4, "solid": True, "pulse": pulse}
    if label:
        d["label"] = label
    return d


def ship(path, t0, t1, color=AMBER, label=None, size=15, t=None, kind="pla"):
    d = {"path": path, "t0": t0, "t1": t1, "kind": kind, "color": color, "size": size}
    if label:
        d["label"] = label
    if t is not None:
        d["t"] = t
    return d


def plane(path, t0, t1, label=None, t=None, color=BLUE):
    return ship(path, t0, t1, color, label, 17, t, "ally")


def hl(iso, color, a=0.14):
    r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
    return {"iso": iso, "color": color, "fill": f"rgba({r},{g},{b},{a})"}


def cl(iso, text, color):
    return {"iso": iso, "text": text, "color": color}


HN = [hl(NORWAY, BLUE, 0.18), hl(RUSSIA, AMBER, 0.18)]
LEG = [{"text": "RUSSIA", "color": AMBER}, {"text": "NORWAY AND NATO", "color": BLUE}]
RU_NO = [cl(RUSSIA, "RUSSIA", AMBER), cl(NORWAY, "NORWAY", BLUE)]
BASTION = [[24.0, 70.9], [27.0, 73.6], [36.0, 75.0], [46.0, 73.6], [46.0, 69.8], [38.0, 69.0], [33.5, 69.6], [28.0, 71.2]]


def localise(kw, a, b):
    def rel(t):
        return round(max(0.0, t - a), 2)

    out = {}
    for key, items in kw.items():
        if key in ("labels", "cities", "sites", "rings", "zones", "markers", "ships", "flashes"):
            res = []
            for it in items:
                it = dict(it)
                if "t" in it:
                    if it["t"] > b - 1.6 and key != "flashes":  # never reveal in the last moments of a shot
                        if it["t"] > b - 0.6:
                            print(f"LATE {key} {it.get('text') or it.get('label')} {it['t']:.1f} in {a:.1f}-{b:.1f}")
                        it["t"] = max(a, b - 1.6)
                    it["t"] = rel(it["t"])
                    if it["t"] <= 0.02 and key != "flashes":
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


def C(sid, a, b, cam, tag, rings=(), flash=None, city="evenes", **kw):
    ks = keys_for(a, b, cam)
    rs = []
    for r in rings:
        r = dict(r)
        r["t"] = round(max(-2.0, r["t"] - a), 2)
        rs.append(r)
    sh = dict(id=sid, type="city", start=round(a, 3), end=round(b, 3), tag=tag, city=city, gz=GZ,
              view={"center": ks[0]["center"], "widthKm": ks[0]["widthKm"]}, camera=ks, rings=rs, **localise(kw, a, b))
    if flash is not None:
        sh["flashT"] = round(flash - a, 2)
    add(**sh)


def G(sid, a, b, cam, tag, **kw):
    n = len(cam) - 1
    ks = [{"t": round((b - a) * i / n, 2), "lat": la, "lon": lo, "scale": s} for i, (la, lo, s) in enumerate(cam)]
    add(id=sid, type="globe", start=round(a, 3), end=round(b, 3), tag=tag, sun=SUN, camera=ks, **localise(kw, a, b))


def CARD(sid, kind, a, b, tag, **kw):
    assert b - a <= 6.3, (sid, b - a)
    add(id=sid, type=kind, start=round(a, 3), end=round(b, 3), tag=tag, **kw)


def chapter(sid, a, kicker, title, tag, d=3.4):
    CARD(sid, "chapter", a, a + d, tag, kicker=kicker, title=title)
    return round(a + d, 3)


def CK(clock, rate=1):
    return {"clock": clock, "clockLabel": "NORWAY TIME (SIM)", "clockRate": rate}


def ring(key, t):
    d = {"fb": {"km": round(FX["fireball_km"], 2), "label": "FIREBALL", "color": WHITE, "angle": 300},
         "p20": {"km": round(FX["psi20_km"], 1), "label": "HEAVY BLAST", "color": ORANGE, "angle": 55},
         "p5": {"km": round(FX["psi5_km"], 1), "label": "HOMES COLLAPSE", "color": RED, "angle": 40},
         "b": {"km": round(FX["thermal3_km"], 1), "label": "BURNS", "color": AMBER, "angle": 140},
         "p1": {"km": round(FX["psi1_km"], 1), "label": "WINDOWS BREAK", "color": YELLOW, "angle": 25}}[key]
    return dict(d, t=t)


BASE = L(offp(GZ, -0.2, 0.5), "EVENES AIR STATION", color=BLUE)
END = round(max(w["end"] for w in WORDS) + 10, 2)

# ================================================================== cold open
FL = W("p01", "bursts")
R("open-in", 0.0, FL, [([18.5, 68.9], 900), ([16.9, 68.55], 300)], "SIMULATION", highlight=HN, **CK("06:04", 0),
  countryLabels=[cl(NORWAY, "NORWAY", BLUE)],
  cities=[mk(GZ, "EVENES AIR BASE", color=BLUE, kind="target", size=12), mk(NARVIK, "NARVIK", 0.9, MUTED),
          mk(HARSTAD, "HARSTAD", 1.8, MUTED), mk(TROMSO, "TROMSO", 0.0, MUTED)])
a, b = FL, S("p02")
C("open-flash", a, b, [(a, GZ, 7.0), (a + 2.6, GZ, 11.0), (b, offp(GZ, 0.3, -0.4), 17.0)], "SIMULATION", flash=a + 0.05,
  rings=[ring("p5", a + 0.6), ring("p1", a + 2.0)], **CK("06:04", 0),
  labels=[L(offp(GZ, -0.6, 0.4), "SUBMARINE HUNTERS' BASE", W("p01", "submarine"), BLUE),
          L(offp(GZ, 0.2, -2.6), "IT HAS NOT HAPPENED", W("p01", "not") - 0.4, YELLOW)])
a, b = S("p02"), W("p02", "under")
G("open-back", a, b, [(62, 5, 900), (70, 28, 1500)], "SIMULATION", highlight=[{"iso": RUSSIA, "color": AMBER}, {"iso": NORWAY, "color": BLUE}],
  markers=[mk(GZ, "54 MINUTES EARLIER", a + 0.3, YELLOW, "target", 11)], **CK("05:10", 0))
a, b = b, S("p03")
FIRE = W("p02", "fires")
R("open-launch", a, b, [([28.0, 70.0], 1500), ([31.0, 70.6], 1000)], "SIMULATION", highlight=HN, legend=LEG, **CK("05:10"),
  countryLabels=[cl(RUSSIA, "RUSSIA", AMBER)],
  labels=[L(offp(LAUNCH, 0, 45), "BARENTS SEA", a + 0.1, WHITE),
          L(offp(LAUNCH, 0, -38), "ATTACK SUBMARINE (SIM)", W("p02", "russian"), AMBER),
          L(offp(LAUNCH, -120, 85), "ONE MISSILE, WESTWARD", W("p02", "west") - 0.6, YELLOW)],
  cities=[mk(LAUNCH, None, None, AMBER, "sub", 13)],
  ships=[ship([LAUNCH, offp(LAUNCH, -150, 0)], FIRE, b + 1.5, AMBER, None, 14, FIRE)])
a, b = S("p03"), S("p04")
C("open-target", a, b, [(a, offp(GZ, 1.0, -0.5), 15.0), (a + 3.0, GZ, 9.0), (b, offp(GZ, -0.3, 0.2), 6.0)], "SIMULATION", **CK("05:10"),
  labels=[BASE, L(offp(GZ, 0.0, -0.45), "SHARED RUNWAY", W("p03", "shares"), WHITE),
          L(offp(GZ, 0.5, -1.1), "CIVILIAN AIRPORT", W("p03", "civilian"), YELLOW)])
a, b = S("p04"), W("p04", "and")
R("open-why", a, b, [([22.0, 66.0], 3400), ([20.0, 68.0], 2200)], "SIMULATION", highlight=HN, countryLabels=RU_NO,
  cities=[mk(GZ, "ONE AIRFIELD", W("p04", "airfield") - 0.6, YELLOW, "target", 12)],
  labels=[L([29.0, 63.0], "THE NUCLEAR LINE", W("p04", "nuclear"), RED)])
a, b = b, S("p05")
G("open-reply", a, b, [(58, 5, 700), (55, -25, 560)], "SIMULATION",
  highlight=[{"iso": i, "color": BLUE} for i in (NORWAY, USA, CANADA, UK, GERMANY, FRANCE, POLAND, DENMARK, ICELAND)],
  markers=[mk(GZ, "WHAT CAN NATO DO?", W("p04", "alliance") - 0.3, YELLOW, "target", 11)])

# ================================================================== chapter 01: the bastion [REAL DATA]
a = chapter("c1-card", S("p05"), "CHAPTER 01", "The bastion", "REAL DATA")
b = S("p06") - 0.1
R("c1-kola", a, b, [([28.0, 70.5], 1900), ([33.0, 70.0], 1500)], "REAL DATA", highlight=HN, caption="POSITIONS ILLUSTRATIVE", countryLabels=[cl(RUSSIA, "RUSSIA", AMBER)],
  source="Barents Observer, 2026-10-15",
  labels=[L([35.5, 66.9], "KOLA PENINSULA", W("p05", "kola"), AMBER), L([22.0, 72.5], "14 OCTOBER 2026", a + 0.1, WHITE)],
  ships=[plane([[20.0, 70.5], [31.0, 70.9]], W("p05", "four"), b + 2, "NATO AIRCRAFT", W("p05", "four")),
         plane([[24.0, 72.2], [36.0, 71.4]], W("p05", "nato"), b + 3, None, W("p05", "nato")),
         plane([[40.0, 72.0], [34.0, 70.6]], W("p05", "surveillance"), b + 3, None, W("p05", "surveillance")),
         plane([[18.0, 71.8], [27.0, 71.5]], W("p05", "aircraft"), b + 3, None, W("p05", "aircraft"))])
a, b = b, W("p06", "a")
R("c1-patrol", a, b, [([24.0, 72.0], 1500), ([34.0, 72.0], 1150)], "REAL DATA", highlight=HN, legend=LEG, caption="POSITIONS ILLUSTRATIVE", source="Barents Observer, 2026-10-15",
  labels=[L([37.0, 74.3], "BARENTS SEA", W("p06", "barents"), WHITE), L([29.0, 71.4], "JOB: HUNTING SUBMARINES", W("p06", "hunting"), YELLOW)],
  ships=[plane([[20.0, 70.6], [31.0, 72.6]], a, b + 2, "NORWEGIAN P-8"),
         plane([[18.0, 72.8], [32.0, 73.6]], W("p06", "british"), b + 4, "BRITISH P-8", W("p06", "british"))])
a, b = b, S("p07")
R("c1-scramble", a, b, [([24.0, 70.3], 1500), ([22.0, 70.6], 1500)], "REAL DATA", highlight=HN, legend=LEG, caption="POSITIONS ILLUSTRATIVE", source="Barents Observer, 2026-10-15",
  cities=[mk(GZ, "EVENES", W("p06", "evenes"), BLUE, "base", 11)],
  ships=[ship([[34.0, 72.5], [27.0, 72.0]], a, b + 2, AMBER, "RUSSIAN SU-24", 17),
         plane([GZ, [24.5, 71.3]], W("p06", "scrambled"), b + 1.5, "F-35S", W("p06", "f-35"))])
a, b = S("p07"), W("p07", "it")
C("c1-runway", a, b, [(GZ, 6.0), (offp(GZ, 0.4, 0), 9.0)], "REAL DATA", source="OpenStreetMap",
  labels=[BASE, L(offp(GZ, 0.0, -0.8), "THE RUNWAY IN THE OPENING FLASH", a + 0.5, YELLOW)])
a, b = b, S("p08")
C("c1-home", a, b, [(a, offp(GZ, -1.5, 1.0), 20.0), (a + 3.2, offp(GZ, -0.2, 0.2), 10.0), (b, GZ, 7.0)], "REAL DATA", source="Norwegian Armed Forces; Wikipedia",
  labels=[BASE, L(offp(GZ, 0.2, -0.5), "5 P-8A POSEIDONS", W("p07", "five"), YELLOW),
          L(offp(GZ, 0.8, -1.2), "BUILT TO HUNT SUBMARINES", W("p07", "jets"), WHITE)])
a, b = S("p08"), S("p09")
R("c1-sono", a, b, [([14.0, 69.7], 900), ([13.5, 69.9], 650)], "REAL DATA", caption="POSITIONS ILLUSTRATIVE", source="Airforce Technology; Boeing",
  labels=[L([10.0, 71.2], "NORWEGIAN SEA", a + 0.1, MUTED), L([9.6, 69.8], "SONOBUOYS", W("p08", "sonobuoys"), YELLOW),
          L([11.8, 70.0], "MICROPHONES AND SONAR", W("p08", "microphones"), WHITE),
          L([10.6, 69.55], "LISTENING BELOW", W("p08", "listen"), WHITE)],
  cities=[mk([10.0, 70.5], None, W("p08", "sonobuoys"), YELLOW, "ring", 9), mk([11.0, 70.3], None, W("p08", "sonobuoys") + 0.4, YELLOW, "ring", 9),
          mk([12.0, 70.6], None, W("p08", "sonobuoys") + 0.8, YELLOW, "ring", 9), mk([11.3, 70.8], None, W("p08", "sonobuoys") + 1.2, YELLOW, "ring", 9)],
  ships=[plane([[8.0, 70.8], [14.5, 70.55]], a, b, "P-8")])
a, b = S("p09"), W("p09", "the", 2)
R("c1-listen", a, b, [([30.0, 70.5], 2600), ([33.0, 71.0], 2000)], "REAL DATA", highlight=HN, countryLabels=RU_NO, source="CRS R49487; RAND",
  labels=[L([36.0, 73.0], "WHAT IS DOWN THERE?", a + 0.2, YELLOW), L([36.0, 70.8], "RUSSIAN SUBMARINES", W("p09", "listens"), AMBER), L([30.0, 68.0], "RUSSIA HAS A NAME FOR IT", W("p09", "calls") - 0.2, WHITE)])
a, b = b, W("p09", "behind")
R("c1-bastion", a, b, [([28.0, 71.5], 2300), ([35.0, 72.0], 1700)], "REAL DATA", highlight=HN, countryLabels=RU_NO, caption="OUTLINE APPROXIMATE", source="CRS R49487; RAND",
  zones=[zn(BASTION, a + 0.3, AMBER)],
  labels=[L([36.0, 73.6], "THE BASTION", a + 0.5, AMBER), L([36.0, 71.8], "PROTECTED HOME WATERS", W("p09", "protected"), WHITE)],
  ships=[ship([GADZ, [37.0, 72.6]], W("p09", "keep"), b + 6, AMBER, "MISSILE SUBMARINE", 15, W("p09", "missile"))])
a, b = b, S("p10")
R("c1-layers", a, b, [([33.0, 72.0], 1500), ([35.0, 71.8], 1950)], "REAL DATA", highlight=HN, caption="POSITIONS ILLUSTRATIVE", source="CRS R49487; RAND",
  zones=[zn(BASTION, a - 1, AMBER, None, 0.08, False)],
  labels=[L([28.0, 72.2], "SURFACE SHIPS", W("p09", "ships"), WHITE), L([41.5, 73.6], "ATTACK SUBMARINES", W("p09", "attack"), WHITE),
          L([42.0, 70.6], "AIRCRAFT", W("p09", "aircraft"), WHITE), L([32.0, 68.2], "COASTAL MISSILES", W("p09", "coastal"), WHITE)],
  ships=[ship([[26.0, 71.6], [30.0, 73.4]], a, b + 3, AMBER, None, 15, W("p09", "ships")),
         ship([[44.0, 73.0], [40.0, 74.3]], a, b + 3, AMBER, None, 15, W("p09", "attack")),
         ship([[44.0, 70.6], [34.0, 71.4]], W("p09", "aircraft"), b + 2, AMBER, None, 17, W("p09", "aircraft"))],
  cities=[mk([35.8, 68.9], None, W("p09", "coastal"), AMBER, "base", 11), mk([33.5, 69.3], None, W("p09", "coastal") + 0.3, AMBER, "base", 11)])
a, b = S("p10"), S("p11")
R("c1-intel", a, b, [([33.0, 69.4], 500), ([34.5, 70.0], 850)], "REAL DATA", highlight=HN, countryLabels=[], source="Norwegian Intelligence Service, Focus 2026",
  cities=[mk(MURMANSK, "MURMANSK", a + 0.1, MUTED), mk(GADZ, "GADZHIYEVO SUB BASE", W("p10", "northern"), AMBER, "base", 11),
          mk(SEVMO, "SEVEROMORSK", W("p10", "fleet's"), AMBER)],
  labels=[L([31.0, 70.9], "NORTHERN FLEET", W("p10", "northern"), AMBER),
          L([37.0, 70.1], "FIRST TASK: GUARD ITS SUBS", W("p10", "protect"), YELLOW)])
a, b = S("p11"), W("p11", "there")
R("c1-gap", a, b, [([17.0, 71.8], 1900), ([22.0, 72.8], 1100)], "REAL DATA", highlight=HN, source="Distance computed; RAND RR4381",
  cities=[mk(NCAPE, "NORTH CAPE", W("p11", "north"), WHITE), mk(BEARIS, "BEAR ISLAND", W("p11", "bear"), WHITE)],
  lines=[ln(NCAPE, BEARIS, W("p11", "passage"), W("p11", "passage") + 1.0, YELLOW, None, True)],
  labels=[L([24.8, 72.8], "ABOUT 430 KM", W("p11", "four"), YELLOW), L([17.0, 72.9], "THE BEAR GAP", W("p11", "gap") - 0.3, YELLOW)])
a, b = b, S("p12")
R("c1-deep", a, b, [([22.0, 72.8], 1100), ([14.0, 72.5], 1700)], "REAL DATA", highlight=HN, source="Wikipedia, Barents Sea; Barents Observer",
  cities=[mk(NCAPE, "NORTH CAPE", None, MUTED), mk(BEARIS, "BEAR ISLAND", None, MUTED)],
  lines=[ln(NCAPE, BEARIS, a - 1, a, YELLOW, None, True)],
  labels=[L([31.0, 73.3], "SHALLOW BARENTS SEA", W("p11", "shallow"), WHITE),
          L([4.0, 72.3], "DEEP NORWEGIAN SEA", W("p11", "deep") - 0.4, BLUE)])
a, b = S("p12"), W("p12", "the", 1)
b = W("p12", "kola") - 0.3
G("c1-matters", a, b, [(66, 30, 800), (69, 34, 1500)], "REAL DATA", highlight=[{"iso": RUSSIA, "color": AMBER}], source="CRS R49487",
  markers=[mk(MOSCOW, "MOSCOW", W("p12", "moscow") - 0.6, AMBER, "base", 10), mk(GADZ, "KOLA", a + 0.3, YELLOW, "target", 11)])
a, b = b, S("p13")
CARD("c1-two-thirds", "bars", a, b, "REAL DATA", title="SEA-BASED NUKES: ABOUT 2 IN 3",
     bars=[{"label": "BASED ON THE KOLA PENINSULA", "value": 2, "display": "ABOUT TWO THIRDS", "color": AMBER},
           {"label": "ELSEWHERE", "value": 1, "display": "THE REST", "color": MUTED}], source="CRS R49487; RCI Eye on the Arctic")
a, b = S("p13"), W("p13", "each")
R("c1-seven", a, b, [([33.3, 69.3], 700), ([33.6, 70.2], 1000)], "REAL DATA", highlight=HN, caption="POSITIONS ILLUSTRATIVE", source="Bulletin, 2026; CRS R49487",
  cities=[mk(GADZ, "GADZHIYEVO", None, AMBER, "base", 11)],
  labels=[L([28.0, 71.6], "ABOUT 7 MISSILE SUBMARINES", W("p13", "seven"), AMBER)],
  ships=[ship([offp(GADZ, 30 * i, 0), [29.0 + 1.9 * i, 70.6 + 0.12 * (i % 2)]], W("p13", "seven") + 0.25 * i, b + 2, AMBER, None, 15,
              W("p13", "seven") + 0.25 * i) for i in range(7)])
a, b = b, S("p14")
CARD("c1-sixteen", "number", a, a + 3.2, "REAL DATA", value="16", label="MISSILES PER SUBMARINE", color=AMBER, source="Bulletin, 2026; RCI")
R("c1-warheads", a + 3.2, b, [([36.0, 70.4], 900), ([34.0, 70.0], 600)], "REAL DATA", highlight=HN, source="Bulletin, 2026; RCI",
  cities=[mk([34.0, 70.3], None, None, AMBER, "sub", 16)],
  labels=[L([34.0, 70.85], "ONE SUBMARINE, 16 MISSILES", a + 3.3, AMBER),
          L([34.0, 69.85], "SEVERAL WARHEADS EACH", W("p13", "several"), YELLOW)])
a, b = S("p14"), W("p14", "what")
R("c1-close", a, b, [([30.0, 72.0], 1900), ([32.0, 72.3], 1200)], "REAL DATA", highlight=HN, legend=LEG, caption="POSITIONS ILLUSTRATIVE", source="Barents Observer, 2026-10-15",
  ships=[plane([[22.0, 71.0], [31.0, 72.2]], a, b + 2, "HUNTERS"),
         ship([[40.0, 73.8], [33.5, 72.6]], a, b + 2, AMBER, "HUNTED")],
  labels=[L([31.0, 74.2], "EVERY DAY", W("p14", "every"), YELLOW)])
a, b = b, S("p15")
G("c1-wrong", a, b, [(72, 33, 1700), (68, 30, 1100)], "SIMULATION", highlight=[{"iso": RUSSIA, "color": AMBER}, {"iso": NORWAY, "color": BLUE}],
  markers=[mk([34.0, 72.5], "WHAT IF IT GOES WRONG?", a + 0.2, YELLOW, "target", 12)])

# ================================================================== chapter 02: close contact [REAL HISTORY]
a = chapter("c2-card", S("p15"), "CHAPTER 02", "Close contact", "REAL HISTORY")
b = S("p16")
HIT = W("p15", "collided")
MEET = [33.9, 69.75]
R("c2-kildin", a, b, [([33.5, 69.3], 800), ([33.9, 69.6], 330)], "REAL HISTORY", highlight=HN, caption="POSITIONS ILLUSTRATIVE", source="Miasnikov, MIPT; Black Vault",
  cities=[mk([34.15, 69.33], "KILDIN ISLAND", W("p15", "kildin"), WHITE),
          mk(MEET, None, HIT + 0.2, YELLOW, "target", 13)],
  labels=[L([33.0, 70.15], "FEBRUARY 1992", a + 0.1, WHITE), L([35.3, 69.95], "COLLISION", HIT, YELLOW)],
  ships=[ship([[32.6, 70.0], MEET], a, HIT, BLUE, "USS BATON ROUGE", 16, W("p15", "american"), "us"),
         ship([[35.3, 69.7], MEET], a, HIT, AMBER, "RUSSIAN ATTACK SUB", 16, W("p15", "russian"))])
a, b = S("p16"), W("p16", "in")
R("c2-dispute", a, b, [([34.5, 69.8], 450), ([34.0, 69.9], 650)], "REAL HISTORY", highlight=HN, source="Miasnikov, MIPT; Wikipedia",
  cities=[mk(MEET, "NOBODY HURT", a + 0.2, WHITE, "target", 12), mk(MURMANSK, "MURMANSK", None, MUTED)],
  labels=[L([31.6, 70.5], "US: INTERNATIONAL WATERS", W("p16", "disputed"), BLUE),
          L([36.2, 69.2], "RUSSIA: OUR WATERS", W("p16", "whose"), AMBER)])
a, b = b, S("p17")
R("c2-ourstory", a, b, [([35.0, 72.0], 1900), ([36.0, 72.4], 1300)], "SIMULATION", highlight=HN,
  zones=[zn(BASTION, a - 1, AMBER, None, 0.07, False)],
  cities=[mk([37.0, 72.8], "A COLLISION?", W("p16", "collision"), YELLOW, "target", 12)],
  labels=[L([37.0, 74.3], "ONE POSSIBLE CAUSE", W("p16", "possible"), WHITE),
          L([37.0, 71.3], "NOBODY CAN SETTLE IT", W("p16", "settle") - 0.5, WHITE)])
a, b = S("p17"), W("p17", "it")
R("c2-grayling", a, b, [([35.0, 70.0], 900), ([36.0, 70.2], 620)], "REAL HISTORY", highlight=HN, caption="POSITIONS ILLUSTRATIVE", source="Wikipedia, USS Grayling; National Interest",
  labels=[L([34.0, 71.0], "MARCH 1993", a + 0.1, WHITE)],
  ships=[ship([[35.0, 70.25], [37.4, 70.45]], a, b + 3, AMBER, "RUSSIAN MISSILE SUB", 17, W("p17", "russian")),
         ship([[33.2, 70.1], [36.6, 70.42]], a, b + 1, BLUE, "USS GRAYLING", 16, W("p17", "grayling"), "us")])
a, b = b, S("p18")
HIT2 = W("p17", "hit")
M2 = [36.9, 70.42]
R("c2-hit", a, b, [([35.5, 69.9], 700), ([34.5, 69.6], 900)], "REAL HISTORY", highlight=HN, caption="POSITIONS ILLUSTRATIVE", source="Wikipedia, USS Grayling; National Interest",
  cities=[mk(M2, None, HIT2, YELLOW, "target", 13), mk(MURMANSK, "MURMANSK", None, MUTED)],
  labels=[L([36.9, 70.85], "CONTACT LOST", W("p17", "lost"), WHITE), L(offp(M2, 0, -28), "THEN A COLLISION", HIT2, YELLOW),
          L([33.0, 69.6], "BOTH GOT HOME", W("p17", "both"), WHITE)],
  ships=[ship([[36.4, 70.4], M2], a, HIT2, BLUE, None, 16, None, "us"), ship([[37.4, 70.45], M2], a, HIT2, AMBER, None, 17)])
a, b = S("p18"), W("p18", "our")
CARD("c2-sixteen", "number", a, b, "REAL HISTORY", value="16", label="NUCLEAR MISSILES IT WAS BUILT TO CARRY", color=AMBER,
     sub="what was aboard that day is not established", source="Wikipedia; National Interest")
a, b = b, S("p19")
R("c2-ask", a, b, [([33.0, 69.5], 1900), ([37.0, 71.5], 1300)], "SIMULATION", highlight=HN, countryLabels=[cl(RUSSIA, "RUSSIA", AMBER)],
  cities=[mk(MOSCOW, "MOSCOW", None, AMBER, "base"), mk([38.0, 72.3], "?", W("p18", "conclude"), YELLOW, "target", 14)],
  labels=[L([38.0, 73.5], "A BOAT THAT NEVER COMES HOME", W("p18", "boat"), YELLOW)])
a, b = S("p19"), W("p19", "russian")
ROCKET = W("p19", "rose")
G("c2-rocket", a, b, [(68, 15, 1500), (73, 18, 1900)], "REAL HISTORY", source="Smithsonian; National Museum of Nuclear Science",
  markers=[mk(ANDOYA, "ANDOYA, JANUARY 1995", a + 0.2, WHITE, "base", 11), mk([15.5, 78.4], "NEAR SPITSBERGEN", ROCKET + 2.2, MUTED)],
  arcs=[arc for arc in [{"from": ANDOYA, "to": [15.5, 78.4], "t0": ROCKET, "t1": ROCKET + 2.4, "color": WHITE, "width": 3, "loft": 0.25}]])
a, b = b, S("p20")
R("c2-radar", a, b, [([28.0, 70.0], 3600), ([30.0, 64.5], 4200)], "REAL HISTORY", highlight=HN, countryLabels=[cl(RUSSIA, "RUSSIA", AMBER)],
  source="Smithsonian; National Museum of Nuclear Science",
  cities=[mk(ANDOYA, "ROCKET: ANDOYA", None, WHITE), mk(MOSCOW, "RUSSIAN RADAR ALARM", W("p19", "radar"), AMBER, "target", 12)],
  labels=[L([33.0, 72.5], "A SUBMARINE MISSILE?", W("p19", "submarine-launched") - 0.5, YELLOW)])
a, b = S("p20"), W("p20", "the")
CARD("c2-date", "stamp", a, a + 2.6, "REAL HISTORY", text="25 JANUARY 1995", line="A RESEARCH ROCKET")
R("c2-briefcase", a + 2.6, b, [([36.0, 60.0], 4800), ([36.0, 59.0], 3600)], "REAL HISTORY", highlight=hl and [hl(RUSSIA, AMBER, 0.2)],
  source="Smithsonian; National Museum of Nuclear Science",
  cities=[mk(MOSCOW, "MOSCOW", None, AMBER, "target", 12)],
  labels=[L([37.6, 57.6], "NUCLEAR BRIEFCASE ACTIVATED", W("p20", "briefcase"), AMBER),
          L([37.6, 54.2], "AS REPORTED", W("p20", "reported"), MUTED)])
a, b = b, W("p20", "our")
CARD("c2-minutes", "stamp", a, b, "REAL HISTORY", text="MINUTES", line="THE ALARM PASSED", color=WHITE)
a, b = b, S("p21")
CARD("c2-vs", "bars", a, b, "SIMULATION", title="MINUTES TO DECIDE",
     bars=[{"label": "1995 ALARM", "value": 8, "display": "PASSED WITHIN MINUTES", "color": MUTED},
           {"label": "OUR MISSILE (SIM)", "value": 54, "display": "ABOUT 54", "color": AMBER}])
a, b = S("p21"), S("p22")
G("c2-purpose", a, b, [(60, 25, 800), (70, 30, 1600)], "REAL HISTORY", highlight=[{"iso": RUSSIA, "color": AMBER}, {"iso": NORWAY, "color": BLUE}],
  markers=[mk([33.0, 72.0], "ON PURPOSE?", W("p21", "purpose") - 1.2, YELLOW, "target", 12),
           mk([24.0, 69.0], "UP HERE", W("p21", "up") - 0.6, WHITE)])

# ================================================================== chapter 03: the hunt goes wrong [SIMULATION]
a = chapter("c3-card", S("p22"), "CHAPTER 03", "The hunt goes wrong", "SIMULATION")
b = W("p22", "it", 1)
R("c3-war", a, b, [([22.0, 58.0], 5200), ([26.0, 62.0], 3800)], "SIMULATION", legend=LEG, highlight=HN, countryLabels=RU_NO,
  labels=[L([4.0, 66.0], "A SHORT CONVENTIONAL WAR", W("p22", "conventional"), WHITE),
          L([22.0, 52.0], "IT BEGAN ELSEWHERE", W("p22", "somewhere"), YELLOW)])
a, b = b, W("p22", "we")
R("c3-kola", a, b, [([30.0, 68.8], 1700), ([34.0, 68.8], 900)], "SIMULATION", highlight=HN, countryLabels=[cl(RUSSIA, "RUSSIA", AMBER)],
  cities=[mk(OLENYA, None, W("p22", "strikes"), ORANGE, "target", 13),
          mk(SEVMO, None, W("p22", "hit"), ORANGE, "target", 13), mk([31.3, 69.4], None, W("p22", "military"), ORANGE, "target", 13)],
  labels=[L([33.0, 70.7], "THE WAR REACHES THE NORTH", a + 0.2, WHITE),
          L([35.5, 67.2], "CONVENTIONAL STRIKES", W("p22", "strikes"), ORANGE)])
a, b = b, S("p23")
CARD("c3-nodate", "stamp", a, b, "SIMULATION", text="NO DATE", line="AND NO SAYING WHO BEGAN IT")
a, b = S("p23"), W("p23", "our")
CARD("c3-rand", "text", a, a + 5.6, "SIMULATION", lines=["RAND, 2026:", "A crisis limited to the High North", "might not push Russia to escalate."], size=54,
     source="RAND RRA3446-1 (one study)")
R("c3-limit", a + 5.6, b, [([24.0, 68.5], 2600), ([26.0, 69.5], 2000)], "SIMULATION", legend=LEG, highlight=HN, countryLabels=RU_NO,
  labels=[L([22.0, 73.5], "THE HIGH NORTH", a + 5.7, WHITE), L([22.0, 65.0], "REAL STUDIES: A LIMIT", W("p23", "reluctant"), MUTED)])
a, b = b, S("p24")
G("c3-changed", a, b, [(62, 20, 700), (50, 30, 520)], "SIMULATION", highlight=[{"iso": RUSSIA, "color": AMBER}, {"iso": NORWAY, "color": BLUE}],
  markers=[mk([30.0, 57.0], "BALANCE HAS CHANGED", W("p23", "balance"), YELLOW, "target", 11)])
a, b = S("p24"), W("p24", "then")
R("c3-track", a, b, [([30.0, 72.0], 1900), ([35.0, 72.4], 1300)], "SIMULATION", highlight=HN, legend=LEG,
  zones=[zn(BASTION, a - 1, AMBER, None, 0.07, False)],
  ships=[plane([[20.0, 71.2], [31.0, 72.6]], a, b + 3, "NATO AIRCRAFT"), ship([[22.0, 73.6], [32.0, 73.4]], a, b + 3, BLUE, "NATO SUBMARINE", 15, W("p24", "submarines"), "us"),
         ship([[41.0, 72.4], [37.0, 73.2]], a, b + 6, AMBER, "RUSSIAN BOATS", 15)])
SIL = W("p24", "silent")
a, b = b, S("p25")
R("c3-silent", a, b, [([34.0, 71.4], 1700), ([35.0, 71.6], 1250)], "SIMULATION", legend=LEG, highlight=HN,
  zones=[zn(BASTION, a - 1, AMBER, None, 0.07, False)],
  cities=[mk([38.0, 73.0], None, a, AMBER, "sub", 16), mk([38.0, 73.0], None, SIL, YELLOW, "ring", 22)],
  labels=[L([38.0, 73.75], "ONE MISSILE SUBMARINE", W("p24", "one"), AMBER), L([38.0, 72.35], "SILENT", SIL, YELLOW),
          L([38.0, 71.6], "COLLISION OR EXPLOSION?", W("p24", "collision") - 0.3, WHITE)])
a, b = S("p25"), W("p25", "its")
R("c3-cause", a, b, [([37.0, 64.5], 4900), ([37.0, 64.0], 4500)], "SIMULATION", highlight=HN, countryLabels=[cl(RUSSIA, "RUSSIA", AMBER)],
  cities=[mk([38.0, 73.0], "CAUSE: UNKNOWN", a + 0.2, WHITE, "ring", 14), mk(MOSCOW, "MOSCOW'S CONCLUSION", W("p25", "moscow"), AMBER, "target", 12)],
  lines=[ln([38.0, 73.0], MOSCOW, W("p25", "moscow"), W("p25", "moscow") + 1.2, MUTED, None, True)])
a, b = b, W("p25", "seen")
CARD("c3-hunted", "text", a, b, "SIMULATION", lines=["\"Our most protected weapons", "are being hunted.\""], size=64, color=AMBER, source="Simulated reasoning, not a quote")
a, b = b, S("p26")
R("c3-failing", a, b, [([36.0, 71.0], 1900), ([35.0, 69.4], 1300)], "SIMULATION", legend=LEG, highlight=HN,
  zones=[zn(BASTION, a - 1, AMBER, None, 0.1, True)],
  cities=[mk(OLENYA, None, W("p25", "peninsula"), ORANGE, "target", 13), mk(SEVMO, None, W("p25", "under"), ORANGE, "target", 13)],
  labels=[L([38.0, 73.2], "BASTION FAILING?", W("p25", "failing"), YELLOW), L([37.0, 67.0], "KOLA UNDER FIRE", W("p25", "under") - 0.3, ORANGE)])
a, b = S("p26"), W("p26", "russia's")
CARD("c3-late2024", "stamp", a, b, "REAL DATA", text="LATE 2024", line="RUSSIA'S PUBLISHED DOCTRINE")
a, b = b, S("p27")
CARD("c3-doctrine", "text", a, a + 5.8, "REAL DATA", lines=["Nuclear use allowed against", "a conventional attack that creates", "a \"critical threat\"."], size=58,
     source="Arms Control Today; Carnegie, 2024")
R("c3-threat", a + 5.8, b, [([45.0, 60.0], 5600), ([40.0, 62.0], 4000)], "REAL DATA", highlight=hl and [hl(RUSSIA, AMBER, 0.24)],
  countryLabels=[cl(RUSSIA, "RUSSIA", AMBER)], source="Arms Control Today; Carnegie, 2024",
  labels=[L([60.0, 68.0], "SOVEREIGNTY", W("p26", "sovereignty"), WHITE), L([55.0, 54.0], "TERRITORY", W("p26", "territory"), WHITE)])
a, b = S("p27"), W("p27", "in")
CARD("c3-nosubs", "stamp", a, b, "REAL DATA", text="NOT NAMED", line="SUBMARINES ARE NOT IN THE TEXT", color=WHITE)
a, b = b, S("p28")
R("c3-meets", a, b, [([36.0, 70.5], 2000), ([33.0, 69.0], 1200)], "SIMULATION", legend=LEG, highlight=HN,
  zones=[zn(BASTION, a - 1, AMBER, None, 0.08, False)],
  cities=[mk(MOSCOW, "MOSCOW", None, AMBER, "base"), mk([38.0, 73.0], "SUBMARINE LOST", W("p27", "losing"), YELLOW, "ring", 16),
          mk(MURMANSK, "KOLA UNDER ATTACK", W("p27", "kola"), ORANGE, "target", 12)],
  labels=[L([31.0, 71.3], "THE TEST IS MET (SIM)", W("p27", "meets"), RED)])
a, b = S("p28"), W("p28", "on")
CARD("c3-one", "number", a, b, "SIMULATION", value="1", label="LOW-YIELD WARHEAD", color=RED, sub="simulation choice")
a, b = b, W("p28", "the", 1)
R("c3-notcity", a, b, [([20.0, 63.0], 3200), ([16.0, 66.0], 2000)], "SIMULATION", highlight=HN, countryLabels=[cl(NORWAY, "NORWAY", BLUE)],
  cities=[mk(OSLO, "NOT A CITY", W("p28", "city") - 0.3, MUTED, "dot", 11), mk(GZ, "A BASE", W("p28", "base") + 0.1, YELLOW, "target", 13)],
  labels=[L([4.0, 72.0], "A SIGNAL TO STOP", W("p28", "signal"), WHITE)])
a, b = b, S("p29")
C("c3-pick", a, b, [(offp(GZ, 0, 0), 30.0), (offp(GZ, 0, 0), 11.0)], "SIMULATION",
  labels=[BASE, L(offp(GZ, 0.0, -1.3), "THE TARGET (SIM)", W("p28", "evenes"), RED),
          L(offp(GZ, 0.6, -3.0), "NORWAY'S HUNTERS", W("p28", "norway's"), WHITE)])
a, b = S("p29"), W("p29", "and")
RK = W("p29", "five")
R("c3-isk", a, b, [([30.0, 69.0], 2400), ([26.0, 69.0], 1900)], "SIMULATION", highlight=HN, source="CSIS Missile Threat",
  cities=[mk(GADZ, "KOLA BASES", None, AMBER, "base", 11), mk(OLENYA, None, None, AMBER, "base", 9), mk(GZ, "EVENES", None, BLUE, "target", 11)],
  rings=[rg(GADZ, 500, RK, AMBER, "ISKANDER: ABOUT 500 KM"), rg(OLENYA, 500, RK + 0.4, AMBER)],
  labels=[L([36.0, 73.4], "GROUND-LAUNCHED", W("p29", "ground-launched"), WHITE)])
a, b = b, S("p30")
R("c3-short", a, b, [([24.0, 69.2], 1600), ([21.0, 68.9], 1100)], "SIMULATION", highlight=HN, source="CSIS; distances computed",
  cities=[mk(GADZ, "GADZHIYEVO", None, AMBER, "base", 11), mk(GZ, "EVENES", None, BLUE, "target", 11)],
  rings=[rg(GADZ, 500, a - 2, AMBER)],
  labels=[L([22.0, 71.0], "EVENES IS FARTHER", W("p29", "farther"), YELLOW), L([24.0, 66.7], "ABOUT 670 KM AWAY", W("p29", "farther") + 0.8, WHITE)])
a, b = S("p30"), W("p30", "in")
CARD("c3-ranges", "bars", a, a + 5.6, "REAL DATA", title="CAN IT REACH EVENES?", sub="kilometres",
     bars=[{"label": "ISKANDER", "value": 500, "display": "ABOUT 500", "color": MUTED},
           {"label": "KOLA TO EVENES", "value": 670, "display": "ABOUT 670", "color": BLUE},
           {"label": "KALIBR (REPORTED)", "value": 1500, "display": "AT LEAST 1,500", "color": AMBER}],
     source="CSIS Missile Threat")
R("c3-reach", a + 5.6, b, [([33.0, 70.0], 3300), ([30.0, 70.0], 4200)], "REAL DATA", highlight=HN, source="CSIS; Bulletin, 2026",
  cities=[mk(LAUNCH, "SUBMARINE (SIM)", None, AMBER, "sub", 12), mk(GZ, "EVENES", None, BLUE, "target", 11)],
  rings=[rg(LAUNCH, 1500, a + 5.8, AMBER, "KALIBR: 1,500 KM OR MORE", True)],
  labels=[L([31.0, 62.0], "POSSIBLY NUCLEAR", W("p30", "nuclear"), YELLOW)])
a, b = b, S("p31")
R("c3-this", a, b, [([31.0, 70.0], 1500), ([33.0, 70.4], 1100)], "SIMULATION", highlight=HN,
  cities=[mk(LAUNCH, "ATTACK SUBMARINE (SIM)", None, AMBER, "sub", 14)],
  labels=[L(offp(LAUNCH, 0, 60), "IN OUR SIMULATION: NUCLEAR", a + 0.2, RED)])
a, b = S("p31"), W("p31", "how")
R("c3-order", a, b, [([36.0, 64.0], 3900), ([36.0, 63.5], 3700)], "SIMULATION", highlight=HN,
  zones=[zn(BASTION, a - 1, AMBER, None, 0.08, False)],
  cities=[mk(MOSCOW, "MOSCOW", None, AMBER, "base"), mk(LAUNCH, "ATTACK SUBMARINE", W("p31", "attack"), AMBER, "sub", 14)],
  lines=[ln(MOSCOW, LAUNCH, W("p31", "order"), W("p31", "order") + 1.4, YELLOW, None, True)],
  labels=[L([36.0, 71.8], "INSIDE THE BASTION", W("p31", "bastion"), WHITE), L([27.0, 72.0], "MEANT TO GUARD", W("p31", "guard"), YELLOW), L([37.0, 63.0], "THE ORDER", W("p31", "order"), YELLOW)])
a, b = b, S("p32")
G("c3-how", a, b, [(68, 30, 1100), (70, 18, 1700)], "SIMULATION", highlight=[{"iso": RUSSIA, "color": AMBER}, {"iso": NORWAY, "color": BLUE}],
  markers=[mk(GZ, "HOW LONG?", a + 0.3, YELLOW, "target", 12), mk([22.0, 74.0], "DOES ANYONE KNOW?", W("p31", "anyone"), WHITE)])

# ================================================================== chapter 04: one hour
a = chapter("c4-card", S("p32"), "CHAPTER 04", "One hour", "SIMULATION")
b = S("p33")
LEAVE = W("p32", "leaves")
G("c4-dark", a, b, [(72, 40, 1800), (70, 26, 1300)], "SIMULATION", highlight=[{"iso": RUSSIA, "color": AMBER}, {"iso": NORWAY, "color": BLUE}], **CK("05:10"),
  markers=[mk(LAUNCH, "MISSILE AWAY", LEAVE, YELLOW, "target", 12), mk([20.0, 76.0], "POLAR NIGHT", W("p32", "winter"), WHITE)])
a, b = S("p33"), W("p33", "that")
R("c4-distance", a, b, [([27.0, 70.0], 2000), ([26.0, 70.2], 2300)], "SIMULATION", highlight=HN, **CK("05:11"),
  cities=[mk(LAUNCH, "LAUNCH (SIM)", None, AMBER, "sub", 12), mk(GZ, "EVENES", None, BLUE, "target", 11)],
  rings=[rg(LAUNCH, 760, W("p33", "seven") - 0.4, YELLOW, None, True)],
  labels=[L([35.0, 65.5], "ABOUT 760 KM", W("p33", "seven"), YELLOW)])
a, b = b, S("p34")
R("c4-notroute", a, b, [([26.0, 70.2], 2300), ([22.0, 70.0], 1700)], "SIMULATION", highlight=HN, **CK("05:11"),
  cities=[mk(LAUNCH, "LAUNCH (SIM)", None, AMBER, "sub", 12), mk(GZ, "EVENES", None, BLUE, "target", 11)],
  rings=[rg(LAUNCH, 760, a - 2, YELLOW, None, True)],
  labels=[L([24.0, 74.2], "A DISTANCE, NOT A PATH", W("p33", "measure"), WHITE),
          L([24.0, 66.5], "ROUTE NOT MODELLED", W("p33", "model"), YELLOW)])
a, b = S("p34"), W("p34", "a")
CARD("c4-time", "number", a, b, "SIMULATION", value="54 MIN", label="CRUISE MISSILE IN FLIGHT", color=AMBER, **CK("05:12"))
a, b = b, S("p35")
R("c4-ballistic", a, b, [([20.0, 68.0], 1500), ([22.0, 69.0], 2300)], "SIMULATION", highlight=HN, **CK("05:13"),
  cities=[mk(GZ, "EVENES", None, BLUE, "target", 11)],
  labels=[L([22.0, 72.0], "BALLISTIC: FAR QUICKER", W("p34", "ballistic"), WHITE),
          L([22.0, 66.0], "TIME, BUT NO CERTAINTY", W("p34", "certainty") - 0.8, YELLOW)])
a, b = S("p35"), W("p35", "in")
CARD("c4-what", "radar", a, b, "SIMULATION", title="WHAT IS IN THE AIR?", lines=[{"k": "FAMILY", "v": "KALIBR"}, {"k": "WARHEAD", "v": "POSSIBLY NUCLEAR"}], tracks=1,
     big="NUCLEAR?", bigColor=YELLOW, **CK("05:16"))
a, b = b, S("p36")
C("c4-nobody", a, b, [(offp(GZ, -0.5, 0), 40.0), (GZ, 18.0)], "SIMULATION", **CK("05:20"),
  labels=[BASE, L(offp(GZ, 0.0, -2.4), "NUCLEAR OR NOT? NOBODY KNOWS", W("p35", "nobody"), YELLOW)])
a, b = S("p36"), W("p36", "we")
R("c4-vardo", a, b, [([30.0, 70.3], 900), ([31.0, 70.6], 600)], "REAL DATA", highlight=HN, source="Wikipedia, GLOBUS; Barents Observer",
  cities=[mk(VARDO, "VARDO RADAR", W("p36", "vardo"), BLUE, "base", 12), mk(KIRKENES, "KIRKENES", None, MUTED)],
  labels=[L([31.0, 71.5], "WATCHES SPACE", W("p36", "space"), WHITE), L([29.0, 71.0], "AND ARCTIC AIRSPACE", W("p36", "arctic"), WHITE)])
a, b = b, S("p37")
R("c4-catch", a, b, [([31.0, 70.6], 600), ([25.0, 70.0], 1700)], "SIMULATION", highlight=HN, **CK("05:28"),
  cities=[mk(VARDO, "VARDO", None, BLUE, "base", 12), mk(LAUNCH, "LAUNCH (SIM)", a + 0.6, AMBER, "sub", 11)],
  labels=[L([25.0, 73.0], "WHAT IT WOULD CATCH: UNKNOWN", a + 0.2, YELLOW)])
a, b = S("p37"), S("p38")
C("c4-defences", a, b, [(offp(GZ, 0.6, -0.4), 8.0), (GZ, 12.0)], "SIMULATION", **CK("05:30"),
  labels=[BASE, L(offp(GZ, 0.0, -0.8), "OWN AIR DEFENCES", a + 0.2, WHITE),
          L(offp(GZ, 0.0, -1.9), "IN OUR STORY: IT GETS THROUGH", W("p37", "missile"), RED)])
a, b = S("p38"), W("p38", "moscow")
G("c4-half", a, b, [(70, 30, 1200), (72, 10, 1650)], "SIMULATION", highlight=[{"iso": RUSSIA, "color": AMBER}, {"iso": NORWAY, "color": BLUE}], **CK("05:40"),
  markers=[mk(GZ, "EVENES: 24 MINUTES AWAY", W("p38", "half"), YELLOW, "target", 12)])
a, b = b, S("p39")
R("c4-silent", a, b, [([30.0, 62.0], 4500), ([33.0, 64.3], 4600)], "SIMULATION", highlight=HN, countryLabels=[cl(RUSSIA, "RUSSIA", AMBER)], **CK("05:40"),
  cities=[mk(MOSCOW, "MOSCOW: SILENT", a + 0.2, AMBER, "base", 11), mk([38.0, 73.0], "SUBMARINE: SILENT", W("p38", "submarine"), YELLOW, "ring", 16)],
  labels=[L([14.0, 54.0], "WAR GOES ON ELSEWHERE", W("p38", "war"), WHITE)])
a, b = S("p39"), W("p39", "evenes")
R("c4-six", a, b, [([22.0, 69.5], 1500), ([17.5, 68.6], 700)], "SIMULATION", highlight=HN, **CK("06:00"),
  cities=[mk(GZ, None, None, BLUE, "target", 12), mk(TROMSO, "TROMSO", None, MUTED), mk(GZ, "EVENES: MINUTES LEFT", W("p39", "minutes"), YELLOW, "ring", 14)])
a, b = b, S("p40")
C("c4-civil", a, b, [(offp(GZ, 1.2, -0.8), 14.0), (GZ, 7.0)], "SIMULATION", **CK("06:01"),
  labels=[BASE, L(offp(GZ, 0.4, -0.7), "CIVILIAN TERMINAL TOO", W("p39", "civilian"), YELLOW),
          L(offp(GZ, -0.3, -1.6), "WHO IS THERE? WE DO NOT GUESS", W("p39", "guess"), WHITE)])
FL2 = W("p40", "flash")
C("c4-before", S("p40"), FL2, [(GZ, 7.0), (GZ, 6.0)], "SIMULATION", **CK("06:04", 0), labels=[BASE])
a, b = FL2, W("p40", "in", 1)
C("c4-flash", a, b, [(GZ, 7.0), (GZ, 13.0)], "SIMULATION", flash=a + 0.08, **CK("06:04", 0),
  rings=[ring("fb", a + 0.6)], labels=[L(offp(GZ, 0.0, -1.3), "06:04, OVER THE AIRFIELD", a + 0.8, YELLOW)])
a, b = b, W("p40", "we")
R("c4-member", a, b, [([14.0, 64.0], 3600), ([15.0, 66.0], 2400)], "SIMULATION", legend=LEG, highlight=[hl(NORWAY, BLUE, 0.3), hl(RUSSIA, AMBER, 0.18)],
  countryLabels=RU_NO, **CK("06:04", 0),
  cities=[mk(GZ, None, None, RED, "target", 14)],
  labels=[L([2.0, 70.0], "A NATO MEMBER", W("p40", "nato"), BLUE), L([2.0, 68.4], "FIRST NUCLEAR USE HERE (SIM)", W("p40", "weapon"), RED)])
a, b = b, S("p41")
CARD("c4-yield", "number", a, b, "SIMULATION", value="10 KT", label="AIR BURST", sub="our assumption", color=RED, **CK("06:04", 0))
a, b = S("p41"), S("p42")
C("c4-reach", a, b, [(GZ, 9.0), (GZ, 18.0)], "SIMULATION", **CK("06:04", 0),
  labels=[BASE, L(offp(GZ, 0.0, -2.0), "HOW FAR DOES IT REACH?", W("p41", "reach") - 0.8, YELLOW)])

# ================================================================== chapter 05: ring by ring
a = chapter("c5-card", S("p42"), "CHAPTER 05", "Ring by ring", "SIMULATION", 1.8)
b = S("p43")
SM = CK("06:04", 0)
FBO = [{"points": [offp(GZ, FX["fireball_km"] * math.cos(i / 48 * 2 * math.pi), FX["fireball_km"] * math.sin(i / 48 * 2 * math.pi)) for i in range(48)], "color": RED}]
C("c5-fireball", a, b, [(GZ, 2.6), (GZ, 3.6)], "SIMULATION", outlines=FBO, **SM, source="Scenario engine estimate",
  rings=[ring("fb", W("p42", "fireball") + 0.1)], labels=[L(offp(GZ, 0.0, -0.4), "ABOUT 300 M ACROSS", W("p42", "three"), WHITE)])
a, b = S("p43"), W("p43", "very")
C("c5-heavy", a, b, [(a, GZ, 6.0), (a + 4.0, GZ, 6.0), (b, GZ, 3.0)], "SIMULATION", **SM, source="Scenario engine estimate",
  rings=[ring("fb", a - 2), ring("p20", W("p43", "heaviest"))],
  labels=[L(offp(GZ, 0.0, 0.7), "RING BY RING, OUTWARD", W("p43", "outward"), MUTED), L(offp(GZ, 0.0, -0.55), "300 M FROM THE CENTRE", W("p43", "three"), ORANGE)])
a, b = b, S("p44")
C("c5-stand", a, b, [(GZ, 2.2), (offp(GZ, 0.2, -0.1), 3.6)], "SIMULATION", **SM,
  rings=[ring("fb", a - 2), ring("p20", a - 2)], labels=[L(offp(GZ, 0.0, -0.5), "LITTLE LEFT STANDING", W("p43", "expected") - 0.5, ORANGE)])
a, b = S("p44"), W("p44", "inside")
C("c5-five", a, b, [(GZ, 3.5), (GZ, 8.5)], "SIMULATION", **SM, source="Scenario engine estimate",
  rings=[ring("p20", a - 2), ring("p5", W("p44", "one") - 0.4)],
  labels=[L(offp(GZ, 0.0, -1.9), "ABOUT 1.5 KM", W("p44", "one"), WHITE), L(offp(GZ, -1.8, 1.0), "ABOUT 7 SQ KM", W("p44", "seven"), YELLOW)])
a, b = b, S("p45")
C("c5-homes", a, b, [(offp(GZ, 0.6, -0.4), 8.0), (GZ, 10.0)], "SIMULATION", **SM,
  rings=[ring("p5", a - 2)], labels=[L(offp(GZ, 0.0, -0.7), "MOST HOMES WOULD COLLAPSE", W("p44", "residential"), RED)])
a, b = S("p45"), W("p45", "norway's")
C("c5-runway", a, b, [(offp(GZ, 0, 0), 8.0), (offp(GZ, 0.3, 0), 4.5)], "SIMULATION", **SM, source="OpenStreetMap",
  rings=[ring("p5", a - 2)], labels=[L(offp(GZ, -0.1, 0.35), "RUNWAY", W("p45", "runway"), WHITE), L(offp(GZ, 0.5, -0.4), "AIRPORT", W("p45", "airport"), WHITE)])
a, b = b, S("p46")
C("c5-share", a, b, [(offp(GZ, -0.4, 0.2), 4.5), (GZ, 9.0)], "SIMULATION", **SM,
  rings=[ring("p5", a - 2)],
  labels=[L(offp(GZ, -0.5, 0.45), "SUBMARINE HUNTERS", W("p45", "submarine"), BLUE), L(offp(GZ, 0.4, -0.5), "CIVILIAN TERMINAL", W("p45", "civilian"), YELLOW)])
a, b = S("p46"), W("p46", "anyone")
C("c5-burns", a, b, [(GZ, 11.0), (GZ, 8.0)], "SIMULATION", **SM, source="Scenario engine estimate",
  rings=[ring("p5", a - 2), ring("b", W("p46", "one") - 0.3)],
  labels=[L(offp(GZ, 0.0, -2.0), "ABOUT 1.6 KM", W("p46", "one"), AMBER), L(offp(GZ, 0.0, -2.7), "THIRD-DEGREE BURNS", W("p46", "exposed"), AMBER)])
a, b = b, S("p47")
C("c5-outdoors", a, b, [(offp(GZ, -0.5, 0.3), 7.0), (GZ, 9.5)], "SIMULATION", **SM,
  rings=[ring("p5", a - 2), ring("b", a - 2)], labels=[L(offp(GZ, 0.0, -0.8), "OUTDOORS: HEAT AND BLAST", a + 0.5, WHITE)])
a, b = S("p47"), S("p48")
C("c5-windows", a, b, [(GZ, 9.0), (GZ, 17.0)], "SIMULATION", **SM, source="Scenario engine estimate",
  rings=[ring("p5", a - 2), ring("b", a - 2), ring("p1", W("p47", "almost") - 0.5)],
  labels=[L(offp(GZ, -3.0, -2.2), "ALMOST 4 KM", W("p47", "four"), YELLOW), L(offp(GZ, 3.2, -2.4), "FLYING GLASS", W("p47", "glass"), WHITE)])
a, b = S("p48"), S("p49")
C("c5-village", a, b, [(offp(VILLAGE, -0.5, 1.6), 14.0), (offp(VILLAGE, -0.2, 0.6), 8.0)], "SIMULATION", **SM,
  rings=[ring("p1", a - 2)], sites=[{"at": VILLAGE, "color": YELLOW, "t": a}],
  labels=[L(offp(VILLAGE, 0.9, 0.0), "EVENES VILLAGE", a + 0.2, YELLOW), L(offp(VILLAGE, 0.3, -0.8), "ABOUT 3.7 KM FROM CENTRE", W("p48", "three"), WHITE),
          L(offp(VILLAGE, -1.6, 0.6), "EDGE OF THE WINDOW RING", W("p48", "edge"), YELLOW)])
a, b = S("p49"), S("p50")
C("c5-towns", a, b, [(a, offp(GZ, 3.0, 12.0), 135.0), (a + 2.6, offp(GZ, 3.0, 13.0), 122.0), (b, offp(GZ, 3.0, 13.0), 122.0)], "SIMULATION", city="evenes-wide", outlines=LAND, **SM,
  rings=[dict(ring("p1", a - 2), label="OUTER RING", angle=250)], source="OpenStreetMap",
  sites=[{"at": NARVIK, "color": WHITE, "t": a + 0.2}, {"at": HARSTAD, "color": WHITE, "t": W("p49", "harstad")}],
  labels=[L(NARVIK, "NARVIK", a + 0.2, WHITE), L(HARSTAD, "HARSTAD", W("p49", "harstad"), WHITE),
          L(offp(NARVIK, -4, -6.0), "ABOUT 30 KM OR MORE", W("p49", "thirty"), YELLOW),
          L(offp(HARSTAD, 0, -6.0), "OUTSIDE EVERY RING", W("p49", "outside"), YELLOW)])
a, b = S("p50"), W("p50", "we")
R("c5-fallout", a, b, [([17.0, 68.6], 700), ([17.6, 68.8], 1000)], "SIMULATION", highlight=HN, **SM,
  cities=[mk(GZ, "EVENES", None, BLUE, "target", 12), mk(TROMSO, "TROMSO", None, MUTED), mk(BODO, "BODO", None, MUTED)],
  labels=[L([14.5, 69.6], "AIR BURST", a + 0.2, WHITE), L([18.5, 67.5], "LITTLE LOCAL FALLOUT", W("p50", "little"), YELLOW)])
a, b = b, S("p51")
CARD("c5-notoll", "stamp", a, b, "SIMULATION", text="NO DEATH TOLL", line="NO PUBLISHED STUDY COVERS THIS STRIKE", color=WHITE, **SM)
a, b = S("p51"), S("p52")
G("c5-beyond", a, b, [(68, 18, 2600), (62, 10, 650)], "SIMULATION", highlight=[{"iso": NORWAY, "color": BLUE}, {"iso": RUSSIA, "color": AMBER}], **SM,
  markers=[mk(GZ, "THE RINGS STOP HERE", a + 0.2, WHITE, "target", 11), mk(OSLO, "OSLO", W("p51", "consequences") - 0.3, YELLOW, "ring", 14)], caption="CONSEQUENCES GO FURTHER")

# ================================================================== chapter 06: the day after
a = chapter("c6-card", S("p52"), "CHAPTER 06", "The day after", "SIMULATION", 2.0)
b = W("p52", "in")
R("c6-why", a, b, [([20.0, 68.0], 2600), ([18.0, 68.5], 1900)], "SIMULATION", legend=LEG, highlight=HN, countryLabels=RU_NO,
  cities=[mk(GZ, "ONE AIRFIELD: WHY?", a + 0.2, YELLOW, "target", 12)])
a, b = b, W("p52", "evenes")
R("c6-hunt", a, b, [([24.0, 71.5], 2000), ([22.0, 70.8], 1500)], "SIMULATION", highlight=HN, legend=LEG,
  cities=[mk(GZ, "EVENES", None, RED, "target", 12)],
  labels=[L([28.0, 73.3], "MOSCOW WANTED THE HUNT OVER", W("p52", "hunt") - 0.6, AMBER),
          L([22.0, 66.3], "AT THIS BASE, IT IS (SIM)", W("p52", "base") - 0.3, WHITE)],
  ships=[plane([GZ, [23.0, 71.0]], a, W("p52", "stop"), "PATROLS")])
a, b = b, S("p53")
C("c6-dark", a, b, [(GZ, 20.0), (GZ, 9.0)], "SIMULATION",
  labels=[BASE, L(offp(GZ, 0.0, -0.9), "EVENES IS DARK", a + 0.4, RED)])
a, b = S("p53"), W("p53", "the", 2)
C("c6-flights", a, b, [(a, offp(GZ, 3.0, 12.0), 122.0), (b, offp(GZ, 0.0, 13.0), 135.0)], "SIMULATION", city="evenes-wide", outlines=LAND, source="OpenStreetMap",
  sites=[{"at": GZ, "color": RED, "t": a}, {"at": NARVIK, "color": WHITE, "t": W("p53", "narvik") - 0.3}, {"at": HARSTAD, "color": WHITE, "t": W("p53", "harstad")}],
  labels=[L(offp(GZ, 0.0, -5.0), "CIVILIAN FLIGHTS STOPPED", a + 0.3, YELLOW), L(NARVIK, "NARVIK", W("p53", "narvik") - 0.3, WHITE),
          L(HARSTAD, "HARSTAD", W("p53", "harstad"), WHITE)])
a, b = b, W("p53", "now")
CARD("c6-pax", "number", a, b, "REAL DATA", value="760,000", label="PASSENGERS IN 2018", sub="Harstad/Narvik airport", color=YELLOW,
     source="Wikipedia, Harstad/Narvik Airport (one source)")
a, b = b, S("p54")
R("c6-routes", a, b, [([14.0, 66.0], 2400), ([15.0, 64.0], 3200)], "SIMULATION", highlight=HN,
  cities=[mk(GZ, "EVENES: NO ROUTES", a + 0.1, RED, "target", 13), mk(OSLO, "OSLO", None, MUTED), mk(TROMSO, "TROMSO", None, MUTED), mk(BODO, "BODO", None, MUTED)])
a, b = S("p54"), W("p54", "in", 1)
CARD("c6-watch", "stamp", a, b, "SIMULATION", text="THE WATCH MOVES", line="SIMULATED", color=BLUE)
a, b = b, W("p54", "it")
R("c6-lossie", a, b, [([4.0, 64.0], 3000), ([6.0, 63.5], 2800)], "SIMULATION", highlight=[hl(NORWAY, BLUE, 0.14), hl(UK, BLUE, 0.2)],
  countryLabels=[cl(NORWAY, "NORWAY", BLUE), cl(UK, "UK", BLUE)], source="Wikipedia, RAF Lossiemouth",
  cities=[mk(LOSSIE, "LOSSIEMOUTH: P-8 BASE", W("p54", "lossiemouth"), BLUE, "base", 12), mk(GZ, "EVENES: CLOSED", None, RED, "target", 11)],
  ships=[plane([LOSSIE, [8.0, 67.0]], W("p54", "patrols"), b + 2, "ALLIED PATROL", W("p54", "patrols"))])
a, b = b, S("p55")
R("c6-distance", a, b, [([6.0, 63.5], 2500), ([8.0, 64.0], 2900)], "SIMULATION", highlight=[hl(NORWAY, BLUE, 0.14), hl(UK, BLUE, 0.2)],
  cities=[mk(LOSSIE, "LOSSIEMOUTH", None, BLUE, "base", 12), mk(GZ, "EVENES", None, RED, "target", 11)],
  lines=[ln(LOSSIE, GZ, a + 0.1, a + 1.4, YELLOW, None, True)],
  labels=[L([11.0, 62.2], "ABOUT 1,500 KM", a + 0.4, YELLOW)])
a, b = S("p55"), W("p55", "we", 2)
R("c6-wind", a, b, [([17.5, 68.8], 520), ([19.0, 69.2], 700)], "SIMULATION", highlight=HN,
  cities=[mk(GZ, "EVENES", None, RED, "target", 12), mk(TROMSO, "TROMSO", None, MUTED), mk(NARVIK, "NARVIK", None, MUTED)],
  lines=[ln(GZ, offp(GZ, 90, 80), W("p55", "wind"), W("p55", "wind") + 1.4, WHITE, None, False, 5)],
  labels=[L(offp(GZ, -70, -50), "WIND FROM SOUTH-WEST (SIM)", W("p55", "south-west") - 0.4, WHITE),
          L(offp(GZ, 110, 105), "LITTLE FALLOUT, NORTH-EAST", W("p55", "north-east") - 0.5, YELLOW)])
a, b = b, S("p56")
CARD("c6-nozone", "stamp", a, b, "SIMULATION", text="NO DANGER ZONE", line="WE DRAW NONE", color=WHITE)
SEA = [[20.0, 70.8], [20.0, 75.0], [34.0, 76.0], [45.0, 73.0], [42.0, 69.8], [31.0, 70.8]]
a, b = S("p56"), W("p56", "norway")
STOP = W("p56", "stops")
R("c6-sea", a, b, [([28.0, 71.5], 2300), ([30.0, 72.5], 1700)], "SIMULATION", highlight=HN, countryLabels=RU_NO,
  zones=[zn(SEA, W("p56", "unsafe") - 0.4, YELLOW, None, 0.1)],
  labels=[L([31.0, 74.6], "BARENTS: DECLARED UNSAFE", W("p56", "unsafe"), YELLOW), L([31.0, 72.0], "FISHING STOPS", STOP, WHITE)],
  ships=[ship([[24.0 + 4 * i, 74.0 - 0.5 * i], [25.5 + 4 * i, 72.6 - 0.3 * i]], a, STOP, WHITE, None, 14, None, "cargo") for i in range(4)])
a, b = b, W("p56", "with")
R("c6-shared", a, b, [([30.0, 72.5], 1700), ([32.0, 71.5], 1200)], "REAL DATA", highlight=HN, countryLabels=RU_NO, source="ArcticToday; NordiskPost",
  zones=[zn(SEA, a - 1, YELLOW, None, 0.06, False)],
  labels=[L([31.0, 73.0], "SHARED COD FISHERY", W("p56", "cod"), WHITE)])
a, b = b, S("p57")
CARD("c6-cod", "number", a, b, "REAL DATA", value="325,000", label="TONNES OF COD: 2027 QUOTA", color=YELLOW, source="ArcticToday; NordiskPost")
a, b = S("p57"), W("p57", "europe")
R("c6-gas", a, b, [([10.0, 60.0], 2600), ([10.0, 56.0], 3300)], "SIMULATION", highlight=[hl(NORWAY, BLUE, 0.28), hl(GERMANY, BLUE, 0.1), hl(UK, BLUE, 0.1)],
  countryLabels=[cl(NORWAY, "NORWAY", BLUE)],
  labels=[L([-4.0, 66.0], "GAS KEEPS FLOWING (SIM)", W("p57", "flowing"), WHITE)])
a, b = b, W("p57", "more")
R("c6-europe", a, b, [([10.0, 53.0], 3600), ([10.0, 51.0], 2800)], "SIMULATION",
  highlight=[hl(i, BLUE, 0.2) for i in (GERMANY, FRANCE, POLAND, DENMARK)] + [hl(NORWAY, BLUE, 0.32)],
  countryLabels=[cl(NORWAY, "NORWAY", BLUE), cl(GERMANY, "GERMANY", WHITE)],
  labels=[L([-8.0, 50.0], "EUROPE WORRIES", W("p57", "worry"), YELLOW)])
a, b = b, S("p58")
CARD("c6-half", "bars", a, b, "REAL DATA", title="EU PIPELINE GAS IMPORTS", sub="share, 2025",
     bars=[{"label": "NORWAY", "value": 52, "display": "MORE THAN HALF", "color": BLUE},
           {"label": "ALL OTHERS", "value": 48, "display": "THE REST", "color": MUTED}], source="Eurostat; TEPSA")
NATO = [hl(i, BLUE, 0.22) for i in (USA, CANADA, UK, FRANCE, GERMANY, NORWAY, POLAND, DENMARK, ICELAND)]
a, b = S("p58"), W("p58", "article")
G("c6-capitals", a, b, [(55, -10, 620), (52, -30, 500)], "SIMULATION", highlight=[{"iso": i["iso"], "color": BLUE} for i in NATO],
  markers=[mk(BRUSSELS, "BRUSSELS", a + 0.3, WHITE, "base", 9), mk(OSLO, "OSLO", a + 0.8, WHITE, "base", 9),
           mk(WASH, "WASHINGTON", W("p58", "leaders"), WHITE, "base", 9), mk(LONDON, "LONDON", W("p58", "meet") - 0.4, WHITE, "base", 9)])
a, b = b, round(b + 6.2, 3)
CARD("c6-art5", "text", a, b, "REAL DATA", lines=["ARTICLE 5:", "An armed attack on one member", "\"shall be considered an attack", "against them all\"."], size=54,
     source="NATO; Avalon Project, 1949")
a, b = b, S("p59")
R("c6-each", a, b, [([-30.0, 52.0], 9000), ([-27.0, 53.0], 7800)], "REAL DATA", highlight=NATO, source="NATO; Avalon Project, 1949",
  labels=[L([-68.0, 49.0], "US AND CANADA", a + 0.1, BLUE), L([-28.0, 50.0], "EACH MEMBER ACTS", a + 0.2, WHITE), L([-28.0, 42.0], "\"AS IT DEEMS NECESSARY\"", W("p58", "such"), YELLOW)])
a, b = S("p59"), W("p59", "a", 2)
b = W("p59", "the")
R("c6-notauto", a, b, [([10.0, 60.0], 4500), ([20.0, 64.0], 3200)], "SIMULATION", highlight=HN, countryLabels=RU_NO,
  cities=[mk(GZ, None, None, RED, "target", 13)],
  labels=[L([2.0, 72.0], "NOT AN AUTOMATIC NUCLEAR REPLY", a + 0.3, YELLOW)])
a, b = b, W("p59", "our")
CARD("c6-options", "text", a, b, "SIMULATION", lines=["CHOICES, NONE PICKED", "CONVENTIONAL", "LIMITED NUCLEAR", "HALT AND TALKS"], size=64)
a, b = b, S("p60")
G("c6-none", a, b, [(65, 20, 900), (60, 10, 1200)], "SIMULATION", highlight=[{"iso": NORWAY, "color": BLUE}, {"iso": RUSSIA, "color": AMBER}],
  markers=[mk(GZ, "WE PICK NONE", a + 0.1, YELLOW, "target", 12)])
a, b = S("p60"), W("p60", "the")
G("c6-limit", a, b, [(70, -40, 500), (65, -20, 650)], "REAL DATA", highlight=[{"iso": USA, "color": BLUE}, {"iso": RUSSIA, "color": AMBER}],
  source="Arms Control Today; FAS",
  markers=[mk([-100.0, 55.0], "UNITED STATES", W("p60", "american") - 0.2, BLUE, "base", 10), mk([60.0, 65.0], "RUSSIA", W("p60", "russian"), AMBER, "base", 10),
           mk([-30.0, 75.0], "NO TREATY LIMIT", a + 0.3, YELLOW, "target", 11)])
a, b = b, S("p61")
CARD("c6-newstart", "stamp", a, b, "REAL DATA", text="FEBRUARY 2026", line="NEW START EXPIRED", source="Arms Control Today; FAS")
a, b = S("p61"), W("p61", "and", 2)
R("c6-bastion", a, b, [([35.0, 71.0], 2400), ([37.0, 72.5], 1400)], "SIMULATION", highlight=HN,
  zones=[zn(BASTION, a - 1, AMBER, None, 0.1, False)],
  labels=[L([36.0, 73.8], "THE BASTION IS STILL THERE", a + 0.3, AMBER), L([33.0, 71.6], "SOMEWHERE UNDER DARK WATER", W("p61", "somewhere"), WHITE)],
  ships=[ship([[30.0, 72.6], [33.0, 73.2]], a, b + 6, AMBER, None, 14), ship([[42.0, 72.2], [39.0, 71.6]], a, b + 6, AMBER, None, 14)])
a, b = b, S("p62")
C("c6-quiet", a, b, [(GZ, 8.0), (GZ, 18.0)], "SIMULATION", labels=[BASE, L(offp(GZ, 0.0, -0.9), "NO LONGER LISTENING", a + 0.3, YELLOW)])
add(id="end", type="endslate", start=round(S("p62"), 3), end=END, tag="", title="Japan and Korea vs a North Korean salvo",
    line="Can their interceptors stop it?")

# ------------------------------------------------------------------ Shorts-only overrides (vertical cuts in shorts.json)
BY = {s["id"]: s for s in shots}


def vmap(sid, center, km, **kw):
    """Vertical replacement for a card: a region map. The card's own keys are removed."""
    BY[sid]["short"] = dict({k: None for k in ("text", "line", "color", "lines", "size", "title", "tracks", "big", "bigColor")},
                            type="region", view={"center": center, "widthKm": km},
                            camera=[{"t": 0, "center": center, "widthKm": km}], highlight=HN, **kw)


W1 = 341.074   # s1 window start: c4-dark is stretched back over the dropped chapter card
BY["c4-dark"]["short"] = {"markers": [mk(GZ, "TARGET: NORWAY (SIM)", None, RED, "target", 12),
                                     mk(LAUNCH, "MISSILE AWAY", round(LEAVE - W1, 2), YELLOW, "target", 12),
                                     mk([20.0, 76.0], "POLAR NIGHT", round(W("p32", "winter") - W1, 2), WHITE)]}
vmap("c4-what", [27.0, 69.5], 1900, source=None,
     cities=[mk(LAUNCH, "LAUNCH (SIM)", None, AMBER, "sub", 14), mk(GZ, "EVENES", None, BLUE, "target", 13)],
     labels=[L([27.0, 74.5], "KALIBR FAMILY", color=WHITE), L([27.0, 65.5], "WARHEAD: POSSIBLY NUCLEAR", 1.2, YELLOW),
             L([27.0, 63.5], "NUCLEAR OR NOT?", 3.0, YELLOW)])
BY["c4-before"]["short"] = {"labels": [BASE, L(offp(GZ, 0.0, -1.3), "THE MISSILE ARRIVES (SIM)", color=YELLOW)]}
BY["c4-member"]["short"] = {"legend": None}
# s2 drops the chapter card c5-card: hold c4-reach until c5-fireball starts (Short-relative), no black gap
BY["c4-reach"]["short"] = {"end": round(BY["c5-fireball"]["start"] - S("p40"), 3)}
# Moscow is outside the vertical crop and its label was clamped onto the Kola coast: drop it in the Short
BY["c3-meets"]["short"] = {"legend": None, "cities": [c for c in BY["c3-meets"]["cities"] if c.get("label") != "MOSCOW"]}
# s3 opens here: the silent submarine is on screen from frame 0
BY["c3-cause"]["short"] = {"cities": [mk([38.0, 73.0], "SUBMARINE SILENT", None, YELLOW, "ring", 16)]
                                     + [c for c in BY["c3-cause"]["cities"] if c.get("label") != "CAUSE: UNKNOWN"],
                           "labels": [L([38.0, 70.0], "CAUSE: UNKNOWN", 1.2, WHITE)]}
vmap("c3-late2024", [45.0, 60.0], 5200, countryLabels=[cl(RUSSIA, "RUSSIA", AMBER)],
     labels=[L([45.0, 70.0], "LATE 2024", color=RED), L([45.0, 53.0], "PUBLISHED NUCLEAR DOCTRINE", color=WHITE)])
vmap("c3-doctrine", [45.0, 60.0], 5200, countryLabels=[cl(RUSSIA, "RUSSIA", AMBER)], source="Arms Control Today; Carnegie, 2024",
     labels=[L([45.0, 70.0], "NUCLEAR USE ALLOWED", color=RED), L([45.0, 62.0], "AGAINST CONVENTIONAL ATTACK", 1.4, WHITE),
             L([45.0, 56.0], "IF A \"CRITICAL THREAT\"", 3.4, YELLOW)])

# ------------------------------------------------------------------ output
shots.sort(key=lambda s: s["start"])
booms = sorted(round(s["start"] + s["flashT"], 2) for s in shots if s.get("flashT") is not None)
b0 = round(min(FL - 0.3, W("p01", "simulation") - 0.3), 2)
episode = {"slug": EP.name, "fps": 60, "width": 1920, "height": 1080, "durationSeconds": END,
           "narration": f"episodes/{EP.name}/narration.wav",
           "banner": {"start": b0, "end": round(b0 + 3.5, 2)},
           "musicPlan": [
               {"src": "bed_tense.mp3", "from": 0, "to": S("p05") + 1, "loop": [3, 92], "gain_db": -14},
               {"src": "bed.mp3", "from": S("p05") - 1, "to": S("p22") + 1, "loop": [2, 174], "gain_db": -17},
               {"src": "bed_tense.mp3", "from": S("p22") - 1, "to": END, "loop": [3, 92], "gain_db": -14},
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
