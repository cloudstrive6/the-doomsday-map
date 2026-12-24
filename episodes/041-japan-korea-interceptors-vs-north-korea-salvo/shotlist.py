"""Director pass for episode 041: the interceptors against the salvo (Japan, South Korea, North Korea).
Cold open: the flash on Busan under the banner, then 27 minutes back to the launch.
The salvo count is the spine: every site battle draws one chevron per missile and one per interceptor, with the tally as
labels that match script.md (68 / 136 / 104, 44 / 80 / 24, 110 of 112). Intercepted missiles (including the two nuclear
ones for Iwakuni and Sasebo) end in flight: no impact is drawn. Interceptor counts are labelled as assumptions.
Colours: North Korea amber, South Korea, Japan and the US blue, red only for the nuclear strike and SIMULATION.
"""
import json
import math
from pathlib import Path

EP = Path(__file__).parent
timing = json.load(open(EP / "narration" / "timing.json", encoding="utf-8"))
sc = json.load(open(EP / "scenario.computed.json", encoding="utf-8"))
WORDS = json.load(open(EP / "narration" / "words.json", encoding="utf-8"))
U = {u["id"]: u for u in timing["units"]}
RED, AMBER, ORANGE, WHITE, YELLOW, BLUE, MUTED, VIOLET = (
    "#FF3B3B", "#F2B01E", "#FF7A1A", "#FFFFFF", "#FFD23F", "#6EA8FF", "#8FA0B5", "#C77DFF")
SUN = sc["sun"]
ST = next(s for s in sc["strikes"] if s["id"] == "w2-busan-nuclear")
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
GZ = [ST["target_lon"], ST["target_lat"]]          # Busan naval base
SEOUL = [126.99, 37.532]
HUMPH = [127.031, 36.962]
SASEBO = [129.715, 33.16]
IWAKUNI = [132.236, 34.146]
YOKOSUKA = [139.667, 35.292]
TOKYO = [139.75, 35.68]
AOMORI = [140.74, 40.82]
PYONG = [125.75, 39.03]
JONGJU = [125.21, 39.7]
SEONGJU = [128.28, 35.92]
L_HW = [125.8, 38.55]                              # launch areas, all simulated
L_KW = [127.4, 38.75]
L_HG = [127.6, 39.9]
STATION = [129.0414, 35.1151]
HAEUNDAE = [129.1604, 35.1587]
ISRAEL = [34.9, 31.4]
TEHRAN = [51.39, 35.69]
WASH = [-77.04, 38.9]
NK, SK, JP, US, IR, IL = "408", "410", "392", "840", "364", "376"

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


def ship(path, t0, t1, color=AMBER, label=None, size=12, sunk=None, kind="pla"):
    d = {"path": path, "t0": t0, "t1": t1, "t": t0, "kind": kind, "color": color, "size": size}
    if label:
        d["label"] = label
    if sunk is not None:
        d["sunkAt"] = sunk
    return d


def hl(iso, color, a=0.14):
    r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
    return {"iso": iso, "color": color, "fill": f"rgba({r},{g},{b},{a})"}


def cl(iso, text, color):
    return {"iso": iso, "text": text, "color": color}


HN = [hl(NK, AMBER, 0.2), hl(SK, BLUE, 0.16), hl(JP, BLUE, 0.16)]
GHN = [{"iso": NK, "color": AMBER}, {"iso": SK, "color": BLUE}, {"iso": JP, "color": BLUE}]
LEG = [{"text": "NORTH KOREA", "color": AMBER}, {"text": "SOUTH KOREA, JAPAN, US", "color": BLUE}]
BLEG = [{"text": "MISSILES", "color": AMBER}, {"text": "INTERCEPTORS", "color": BLUE}]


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
                    if it.pop("mark", False):
                        pass
                    elif it["t"] > b - 1.6 and key != "ships":   # never reveal in the last moments of a shot
                        if it["t"] > b - 0.8:
                            print(f"LATE {key} {it.get('text') or it.get('label')} {it['t']:.1f} in {a:.1f}-{b:.1f}")
                        it["t"] = max(a, b - 1.6)
                    it["t"] = rel(it["t"])
                    if it["t"] <= 0.02:
                        del it["t"]
                if "until" in it:
                    it["until"] = rel(it["until"])
                if "sunkAt" in it:
                    it["sunkAt"] = rel(it["sunkAt"])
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
    """cam: [(center, widthKm) or (abs time, center, widthKm)]; untimed views are spread evenly over the shot"""
    if len(cam[0]) == 3:
        return [{"t": round(t - a, 2), "center": c, "widthKm": w} for t, c, w in cam]
    n = len(cam) - 1
    return [{"t": round((b - a) * i / n, 2), "center": c, "widthKm": w} for i, (c, w) in enumerate(cam)]


def R(sid, a, b, cam, tag="SIMULATION", **kw):
    ks = keys_for(a, b, cam)
    if kw.get("ships"):
        marks = []
        for sh in kw["ships"]:
            if sh.pop("_ring", False):
                marks.append(dict(mk(sh["path"][-1], None, min(sh["sunkAt"], b - 0.8), WHITE, "ring", 11), mark=True))
            elif sh.get("sunkAt") is not None and sh["color"] == AMBER and sh["sunkAt"] < b - 0.3:
                marks.append(dict(mk(sh["path"][-1], None, sh["sunkAt"], MUTED, "ring", 4), mark=True))
            if sh.pop("_hit", False):
                marks.append(dict(mk(sh["path"][-1], None, min(sh["t1"], b - 1.0), ORANGE, "target", 17), mark=True))
        if marks:
            kw["cities"] = list(kw.get("cities", [])) + marks
    add(id=sid, type="region", start=round(a, 3), end=round(b, 3), tag=tag,
        view={"center": ks[0]["center"], "widthKm": ks[0]["widthKm"]}, camera=ks, **localise(kw, a, b))


def C(sid, a, b, cam, tag="SIMULATION", rings=(), flash=None, **kw):
    ks = keys_for(a, b, cam)
    rs = [dict(r, t=round(max(-2.0, r["t"] - a), 2)) for r in rings]
    sh = dict(id=sid, type="city", start=round(a, 3), end=round(b, 3), tag=tag, city="busan", gz=GZ,
              view={"center": ks[0]["center"], "widthKm": ks[0]["widthKm"]}, camera=ks, rings=rs, **localise(kw, a, b))
    if flash is not None:
        sh["flashT"] = round(flash - a, 2)
    add(**sh)


def G(sid, a, b, cam, tag="SIMULATION", **kw):
    n = len(cam) - 1
    ks = [{"t": round((b - a) * i / n, 2), "lat": la, "lon": lo, "scale": s} for i, (la, lo, s) in enumerate(cam)]
    add(id=sid, type="globe", start=round(a, 3), end=round(b, 3), tag=tag, sun=SUN, camera=ks, **localise(kw, a, b))


def CARD(sid, kind, a, b, tag="SIMULATION", **kw):
    assert b - a <= 6.3, (sid, b - a)
    add(id=sid, type=kind, start=round(a, 3), end=round(b, 3), tag=tag, **kw)


def chapter(sid, a, kicker, title, tag, d=3.2):
    CARD(sid, "chapter", a, a + d, tag, kicker=kicker, title=title)
    return round(a + d, 3)


def CK(clock, rate=1):
    return {"clock": clock, "clockLabel": "KOREA AND JAPAN TIME (SIM)", "clockRate": rate}


def ring(key, t):
    d = {"fb": {"km": round(FX["fireball_km"], 2), "label": "FIREBALL", "color": WHITE, "angle": 300},
         "p20": {"km": round(FX["psi20_km"], 1), "label": "HEAVY BLAST", "color": ORANGE, "angle": 55},
         "p5": {"km": round(FX["psi5_km"], 1), "label": "HOMES COLLAPSE", "color": RED, "angle": 40},
         "b": {"km": round(FX["thermal3_km"], 1), "label": "BURNS", "color": AMBER, "angle": 140},
         "p1": {"km": round(FX["psi1_km"], 1), "label": "WINDOWS BREAK", "color": YELLOW, "angle": 25}}[key]
    return dict(d, t=t)


# ------------------------------------------------------------------ salvo drawing: one chevron per missile, per interceptor
def battle(launch, target, n, two, t0, t1, width_km, miss=None, leak=None, ints=True, miss_t=None, sep=0.0, lead=2.2):
    """n missiles from `launch` toward `target`, launched at t0 and met about t1. `two` missiles get two interceptors,
    the rest one. `leak` is the index that reaches the target; `miss` the index whose single interceptor misses."""
    k = math.cos(math.radians(target[1])) * 111.32
    dx, dy = (target[0] - launch[0]) * k, (target[1] - launch[1]) * 111.0
    dist = math.hypot(dx, dy)
    px, py = -dy / dist, dx / dist
    gap = width_km * 0.4 / max(n - 1, 1)
    out = []
    for i in range(n):
        u = (i - (n - 1) / 2) * gap
        start = offp(launch, px * u * 0.35, py * u * 0.35)
        f = 0.60 + 0.07 * (i % 3)
        meet = offp(launch, dx * f + px * u, dy * f + py * u)
        launched = t0 + 0.07 * i
        hit = t1 + 0.09 * i
        if i == miss:
            hit = miss_t
            meet = offp(launch, dx * 0.55 + px * u * 0.5, dy * 0.55 + py * u * 0.5)
            out.append(ship([start, meet, offp(launch, dx * 0.87, dy * 0.87)], launched, hit + 1.2, RED, "NUCLEAR (SIM)", 24))
        elif i == leak:
            d = ship([start, meet, target], launched, hit + 1.2, AMBER, None, 22)
            d["_hit"] = True
            out.append(d)
        else:
            out.append(ship([start, meet], launched, hit, AMBER, None, 16, sunk=hit))
        if not ints:
            continue
        shots_here = 2 if i < two else 1
        for j in range(shots_here):
            base = offp(target, px * u * 0.25 + (j - 0.5) * 8 * width_km / 700, py * u * 0.25)
            go = max(t0 + 0.6, hit - lead) + 0.2 * j
            if i == miss:
                past = offp(meet, px * width_km * 0.035 - dx / dist * 25, py * width_km * 0.035 - dy / dist * 25)
                out.append(ship([base, past], hit - 2.2, hit + 0.5, BLUE, "MISS", 13, kind="us"))
            else:
                end = offp(meet, px * (j - 0.5) * sep * width_km, py * (j - 0.5) * sep * width_km) if shots_here == 2 else meet
                out.append(ship([base, end], go, hit, BLUE, None, 14 if sep else 11, sunk=hit, kind="us"))
    return out


def duel(meet, t0, hit, view_km, n):
    """one missile from the north and two interceptors from the south that end `0.07 * view_km` apart and stay on screen"""
    m = ship([offp(meet, -0.05 * view_km, 0.26 * view_km), meet], t0, hit, AMBER, None, 18, sunk=hit)
    m["_ring"] = True
    out = [m]
    for j in (-1, 1):
        out.append(ship([offp(meet, j * 0.13 * view_km, -0.19 * view_km), offp(meet, j * 0.035 * view_km, -0.02 * view_km)],
                        max(t0 + 0.3, hit - 2.6) + 0.15 * n, hit, BLUE, None, 18, kind="us"))
    return out


END = round(max(w["end"] for w in WORDS) + 10, 2)

# ================================================================== cold open
FL = W("p01", "gets")
R("open-in", 0.0, FL, [([128.8, 35.5], 600), ([129.1, 35.15], 240)], highlight=HN, **CK("03:06", 0),
  cities=[mk(GZ, "BUSAN NAVAL BASE", color=BLUE, kind="target", size=12), mk([128.6, 35.87], "DAEGU", 0.7, MUTED)],
  labels=[L([129.5, 34.75], "KOREA STRAIT", 1.4, MUTED)],
  ships=[ship([[128.55, 35.95], GZ], 0.0, FL, RED, None, 18)])
C("open-flash", FL, S("p02"), [(FL, GZ, 8.0), (FL + 2.6, GZ, 11.0), (S("p02"), offp(GZ, -1.0, 0.4), 16.0)], flash=FL + 0.05,
  rings=[ring("p5", FL + 0.7), ring("p1", FL + 2.0)], **CK("03:07", 0),
  labels=[L(offp(GZ, 0.0, -0.4), "BUSAN, 03:07 (SIM)", FL + 0.6, YELLOW), L(offp(GZ, 0.0, -3.2), "IT HAS NOT HAPPENED", W("p01", "not"), YELLOW)])
a, b = S("p02"), S("p03")
R("open-unused", a, b, [([131.0, 36.0], 1700), ([130.0, 36.0], 1400)], highlight=HN, legend=LEG, **CK("END OF NIGHT", 0),
  cities=[mk(HUMPH, "HUMPHREYS: 8 UNFIRED", W("p02", "twenty-four"), BLUE, "base", 10),
          mk(YOKOSUKA, "YOKOSUKA: 8", W("p02", "unfired"), BLUE, "base", 10),
          mk(SASEBO, "SASEBO: 4", W("p02", "interceptors"), BLUE, "base", 10),
          mk(IWAKUNI, "IWAKUNI: 4", W("p02", "interceptors") + 0.4, BLUE, "base", 10),
          mk(GZ, "BUSAN: WHY HERE?", W("p02", "why"), RED, "target", 13)])
a, b = b, W("p03", "in")
G("open-back", a, b, [(36, 120, 900), (38, 128, 1500)], highlight=GHN, **CK("02:40", 0),
  markers=[mk(GZ, "27 MINUTES EARLIER", a + 0.3, YELLOW, "target", 11)])
a, b = b, S("p04")
FIRE = W("p03", "open")
R("open-fire", a, b, [([129.0, 37.6], 1300), ([129.5, 37.2], 1700)], highlight=HN, legend=LEG, **CK("02:40"),
  countryLabels=[cl(NK, "NORTH KOREA", AMBER)],
  labels=[L([126.2, 36.0], "SOUTH KOREA", W("p03", "south"), BLUE), L([136.5, 36.2], "JAPAN", W("p03", "japan"), BLUE)],
  ships=battle(L_HW, SEOUL, 6, 0, FIRE, b + 1.0, 900, ints=False) + battle(L_HG, IWAKUNI, 6, 0, FIRE + 0.6, b + 4, 900, ints=False))
a, b = b, W("p04", "a")
R("open-mix", a, b, [([128.5, 37.3], 900), ([128.7, 36.7], 1200)], highlight=HN, legend=BLEG, **CK("02:41"),
  labels=[L([131.3, 38.3], "MOST: ORDINARY EXPLOSIVES", W("p04", "ordinary"), WHITE),
          L([124.5, 36.0], "SOME: DECOYS", W("p04", "decoys") - 0.3, MUTED)],
  ships=battle(L_HW, SEOUL, 10, 0, a - 1, b + 3, 700, ints=False) + battle(L_KW, GZ, 8, 0, a - 0.5, b + 5, 700, ints=False))
a, b = b, S("p05")
R("open-which", a, b, [([128.7, 37.5], 1200), ([128.8, 37.0], 800)], highlight=HN, legend=BLEG, **CK("02:42"),
  labels=[L([131.2, 37.6], "A FEW: NUCLEAR", a + 0.2, RED), L([125.6, 35.4], "WHICH ONES? UNKNOWN", W("p04", "nobody") - 0.4, YELLOW)],
  ships=battle(L_HW, SEOUL, 9, 0, a - 3, b + 3, 600, ints=False) + battle(L_KW, GZ, 9, 0, a - 3, b + 3, 600, ints=False))

# ================================================================== chapter 01: the shield
a = chapter("c1-card", S("p05"), "CHAPTER 01", "The shield", "REAL DATA", 2.4)
b = S("p06")
EAST = [135.2, 39.2]
R("c1-dec9", a, b, [([128.0, 39.0], 700), ([130.5, 39.0], 1500), ([131.5, 38.8], 1700)], "REAL DATA", highlight=HN, legend=LEG,
  caption="PATHS ILLUSTRATIVE", source="Al Jazeera, 2026-12-09",
  cities=[mk(PYONG, None, W("p05", "pyongyang") - 1.0, AMBER, "base", 11)],
  labels=[L([127.5, 42.0], "9 DECEMBER 2026", a + 0.1, WHITE), L([125.75, 38.3], "PYONGYANG AREA", W("p05", "pyongyang") - 1.0, AMBER), L([132.5, 40.4], "MORE THAN 800 KM", W("p05", "eight"), YELLOW)],
  lines=[ln(PYONG, EAST, W("p05", "rose"), W("p05", "kilometres") + 0.4, AMBER, width=4),
         ln(PYONG, [132.0, 39.8], W("p05", "rose") + 0.5, W("p05", "eight"), AMBER, width=2)])
a, b = b, S("p07")
R("c1-dec10", a, b, [([129.0, 39.0], 1300), ([126.0, 39.2], 800)], "REAL DATA", highlight=HN, caption="PATHS ILLUSTRATIVE",
  source="Al Jazeera; The Defense Post",
  labels=[L([131.0, 40.8], "10 DECEMBER: AGAIN", a + 0.1, WHITE), L([123.6, 38.2], "16 DECEMBER: WESTERN SEA", W("p06", "western") - 0.4, YELLOW)],
  lines=[ln(PYONG, [131.5, 39.4], a + 0.2, a + 1.6, AMBER), ln(JONGJU, [123.6, 39.0], W("p06", "fired", 2), W("p06", "sea") + 0.3, AMBER, width=4)])
a, b = b, S("p08")
R("c1-japan", a, b, [([133.0, 37.5], 1800), ([136.0, 36.0], 2600)], "REAL DATA", highlight=HN, legend=LEG, source="Euronews, 2026-12-23",
  countryLabels=[cl(JP, "JAPAN", BLUE)],
  labels=[L([133.0, 41.5], "23 DECEMBER 2026", a + 0.1, WHITE), L([141.0, 33.0], "ALL OF JAPAN NAMED AS TARGET", W("p07", "archipelago"), YELLOW)],
  lines=[ln(PYONG, TOKYO, W("p07", "ministry"), W("p07", "japanese"), AMBER, dashed=True)])
a, b = b, W("p08", "when")
C("c1-flashback", a, b, [(GZ, 9.0), (GZ, 14.0)], rings=[ring("p5", a - 2), ring("p1", a - 2)], **CK("03:07", 0),
  labels=[L(offp(GZ, 0.0, -0.5), "OUR OPENING FLASH", a + 0.2, YELLOW), L(offp(GZ, -0.5, 2.6), "ONE QUESTION", W("p08", "question"), WHITE)])
a, b = b, S("p09")
R("c1-shots", a, b, [([129.0, 36.4], 900), ([129.1, 35.9], 600)], highlight=HN, legend=BLEG,
  cities=[mk(GZ, "BUSAN", None, BLUE, "base", 10)],
  labels=[L([131.0, 36.6], "HOW MANY SHOTS?", W("p08", "how"), YELLOW)],
  ships=battle(L_KW, GZ, 5, 5, a, b + 0.8, 600, sep=0.045, lead=b - a))
a, b = b, S("p10")
AEGIS = [[134.0, 36.9], [135.8, 37.3]]
R("c1-layers", a, b, [([133.5, 37.0], 1900), ([134.8, 37.0], 1500), ([133.2, 35.0], 1500)], "REAL DATA", highlight=HN,
  caption="POSITIONS ILLUSTRATIVE", source="Brookings, 2025; Japan MOD", countryLabels=[cl(JP, "JAPAN", BLUE)],
  ships=[ship([AEGIS[0], offp(AEGIS[0], 90, 30)], a + 0.1, b + 4, BLUE, None, 16, kind="us"),
         ship([AEGIS[1], offp(AEGIS[1], 90, 30)], a + 0.4, b + 4, BLUE, None, 16, kind="us")],
  labels=[L([134.4, 36.9], "AEGIS: SM-3", W("p09", "aegis"), BLUE), L([133.6, 37.8], "UPPER LAYER: IN SPACE", W("p09", "high"), WHITE), L([137.8, 33.6], "LOWER LAYER: PATRIOT", W("p09", "patriot"), BLUE)],
  rings=[rg(TOKYO, 60, W("p09", "land"), BLUE), rg(SASEBO, 60, W("p09", "cover"), BLUE), rg([135.5, 34.7], 60, W("p09", "last"), BLUE)])
a, b = b, S("p11")
R("c1-korea", a, b, [([127.7, 36.6], 800), ([127.6, 36.8], 560)], "REAL DATA", highlight=HN, caption="POSITIONS ILLUSTRATIVE",
  source="Korea Times; Wikipedia, M-SAM", countryLabels=[],
  labels=[L([127.7, 38.0], "SOUTH KOREA", a + 0.1, BLUE), L([127.5, 37.15], "PATRIOT", W("p10", "patriot"), WHITE),
          L([128.6, 35.4], "CHEONGUNG-II", W("p10", "cheongung-ii"), WHITE), L([127.4, 36.4], "FOR MISSILES COMING IN LOW", W("p10", "missiles"), YELLOW)],
  rings=[rg(SEOUL, 40, W("p10", "patriot"), BLUE), rg([128.6, 35.87], 40, W("p10", "cheongung-ii"), BLUE)])
a, b = b, W("p11", "in")
R("c1-thaad", a, b, [([128.0, 36.2], 700), ([128.3, 35.9], 420)], "REAL DATA", highlight=HN, source="Arms Control Association",
  caption="ONE US THAAD BATTERY",
  cities=[mk(SEONGJU, "THAAD: SEONGJU", W("p11", "thaad"), BLUE, "base", 12), mk(GZ, "BUSAN", None, MUTED)],
  rings=[rg(SEONGJU, 120, W("p11", "watches"), BLUE, "HIGHER UP", True)])
a, b = b, S("p12")
G("c1-mideast", a, b, [(34, 115, 800), (30, 75, 620)], "REAL DATA", source="ACA; UPI, 2026",
  highlight=[{"iso": SK, "color": BLUE}, {"iso": IR, "color": VIOLET}],
  markers=[mk(SEONGJU, "SOUTH KOREA", a + 0.1, BLUE, "base", 9), mk([47.0, 29.0], "MIDDLE EAST", W("p11", "middle") - 0.4, YELLOW, "target", 11)],
  arcs=[{"from": SEONGJU, "to": [47.0, 29.0], "t0": W("p11", "reportedly") - 0.5, "t1": W("p11", "east"), "color": BLUE, "width": 3, "loft": 0.2}])
a, b = b, W("p12", "in")
R("c1-secret", a, b, [([132.0, 36.5], 1700), ([131.0, 36.0], 2100)], "REAL DATA", highlight=HN,
  countryLabels=[cl(JP, "JAPAN", BLUE)],
  labels=[L([127.8, 35.8], "STOCKS: SECRET", W("p12", "secret"), YELLOW), L([137.0, 34.0], "STOCKS: SECRET", W("p12", "secret") + 0.4, YELLOW)])
a, b = b, W("p12", "it")
CARD("c1-sixty", "number", a, b + 0.3, "REAL DATA", value="60%", label="OF THE INTERCEPTORS JAPAN SAID IT NEEDED", color=YELLOW,
     sub="Japan's defence ministry, 2022, reportedly", source="Japan Today, 2022; IISS, 2026")
a, b = b + 0.3, W("p13", "one")
R("c1-count", a, b, [([130.0, 36.0], 1500), ([129.5, 36.3], 1100)], "REAL DATA", highlight=HN,
  labels=[L([129.5, 37.8], "WHAT WE CAN COUNT: CAPACITY", W("p13", "capacity"), YELLOW)])
a, b = b, W("p13", "a", 1)
CARD("c1-twelve", "number", a, b, "REAL DATA", value="12", label="UP TO, IN ONE PATRIOT LAUNCHER", color=BLUE,
     sub="newest interceptor (PAC-3 MSE). Capacity, not stock", source="GlobalSecurity; The Military Database")
a, b = b, W("p13", "that")
CARD("c1-cheongung", "bars", a, b, "REAL DATA", title="CHEONGUNG-II: ROOM FOR", sub="capacity, not stock",
     bars=[{"label": "ONE LAUNCHER", "value": 8, "display": "8", "color": BLUE},
           {"label": "USUAL BATTERY: 4 LAUNCHERS", "value": 32, "display": "32", "color": BLUE}], source="Wikipedia, M-SAM")
a, b = b, S("p14")
CARD("c1-rack", "stamp", a, b, "REAL DATA", text="CAPACITY", line="NOT PROOF THAT EVERY RACK IS FULL", color=WHITE)
a, b = b, W("p14", "what")
TC = [129.0, 35.65]
T1, T2 = offp(TC, -55, 0), offp(TC, 55, 0)
H1 = W("p14", "two") + 0.6
H2 = W("p14", "costs") + 0.6
R("c1-two", a, b, [(TC, 340), (TC, 290)], "REAL DATA", highlight=HN, legend=BLEG, source="United24; Business Insider",
  cities=[mk(GZ, "BUSAN", None, MUTED, "base", 10)],
  labels=[L(offp(TC, 0, 66), "USUALLY 2 PER MISSILE", W("p14", "two"), YELLOW), L(offp(T1, 0, -16), "1 MISSILE, 2 SHOTS", H1, BLUE),
          L(offp(T2, 0, -16), "1 MISSILE, 2 SHOTS", H2, BLUE)],
  ships=duel(T1, a, H1, 300, 0) + duel(T2, W("p14", "every") - 0.4, H2, 300, 0))
a, b = b, S("p15")
R("c1-dozen", a, b, [([128.5, 37.0], 700), ([128.5, 36.6], 1000)], "REAL DATA", highlight=HN, legend=BLEG,
  labels=[L([131.0, 37.6], "BY THE DOZEN?", W("p14", "dozen") - 0.5, YELLOW)],
  ships=battle(L_KW, GZ, 14, 0, a - 1.5, b + 2, 600, ints=False))

# ================================================================== chapter 02: the salvo test
a = chapter("c2-card", S("p15"), "CHAPTER 02", "The salvo test", "REAL HISTORY")
b = S("p16")
R("c2-2022", a, b, [([134.0, 39.5], 1900), ([141.0, 40.0], 2000), ([146.0, 39.5], 2800)], "REAL HISTORY", highlight=HN,
  caption="PATH ILLUSTRATIVE", source="SBS; Nippon.com",
  labels=[L([134.0, 44.0], "OCTOBER 2022", a + 0.1, WHITE), L([143.0, 37.5], "NO INTERCEPTION REPORTED", W("p15", "interception") - 0.4, WHITE),
          L([150.0, 43.0], "ONE MISSILE", W("p15", "single"), YELLOW)],
  cities=[mk(AOMORI, "SIRENS", W("p15", "sirens") - 0.4, YELLOW, "target", 12)],
  lines=[ln([127.0, 40.3], AOMORI, a + 0.2, W("p15", "northern"), AMBER, width=4), ln(AOMORI, [163.0, 34.0], W("p15", "northern"), W("p15", "japan") + 0.8, AMBER, width=4)])
ME = [hl(IR, VIOLET, 0.22), hl(IL, BLUE, 0.35)]
a, b = b, S("p17")
R("c2-2024", a, b, [([45.0, 32.5], 3000), ([43.0, 32.0], 2400)], "REAL HISTORY", highlight=ME, source="Wikipedia; CSIS",
  countryLabels=[cl(IR, "IRAN", VIOLET)],
  labels=[L([45.0, 39.5], "APRIL 2024", a + 0.1, WHITE), L([43.0, 27.5], "DRONES AND CRUISE MISSILES", W("p16", "drones"), WHITE),
          L([44.0, 35.8], "120+ BALLISTIC MISSILES", W("p16", "hundred"), VIOLET)],
  cities=[mk(ISRAEL, "ISRAEL", W("p16", "israel") - 0.6, BLUE, "target", 11)],
  lines=[ln([50.5, 34.5], ISRAEL, W("p16", "drones"), W("p16", "drones") + 2.5, VIOLET),
         ln([48.5, 33.0], ISRAEL, W("p16", "cruise"), W("p16", "cruise") + 2.2, VIOLET),
         ln([47.5, 35.5], ISRAEL, W("p16", "hundred"), W("p16", "israel"), VIOLET)])
a, b = b, W("p17", "a", 2)
R("c2-leak", a, b, [([36.0, 31.6], 800), ([34.9, 31.0], 420)], "REAL HISTORY", highlight=ME, source="Wikipedia; CSIS",
  caption="IMPACT POINTS ILLUSTRATIVE",
  labels=[L([35.0, 32.7], "MOST WERE STOPPED", W("p17", "most"), BLUE), L([34.6, 29.8], "9 STRUCK TWO AIR BASES", W("p17", "nine"), YELLOW),
          L([36.3, 30.5], "MINOR DAMAGE", W("p17", "minor"), WHITE)],
  cities=[mk([35.0, 31.2], None, W("p17", "struck"), ORANGE, "target", 10), mk([34.75, 30.65], None, W("p17", "two"), ORANGE, "target", 10)])
a, b = b, S("p18")
CARD("c2-stamp", "stamp", a, b, "REAL HISTORY", text="IT CAN LEAK", line="EVEN A STRONG SHIELD", color=YELLOW)
a, b = b, W("p18", "over")
CARD("c2-550", "bars", a, b, "REAL HISTORY", title="IRAN'S BALLISTIC MISSILES AT ISRAEL",
     bars=[{"label": "APRIL 2024", "value": 120, "display": "120+", "color": MUTED},
           {"label": "JUNE 2025", "value": 550, "display": "550+", "color": VIOLET}], source="Wikipedia, Twelve-Day War")
a, b = b, S("p19")
R("c2-12days", a, b, [([44.0, 32.5], 2600), ([41.0, 32.0], 2000)], "REAL HISTORY", highlight=ME, source="Wikipedia, Twelve-Day War",
  labels=[L([44.0, 38.0], "OVER 12 DAYS", a + 0.1, WHITE)], cities=[mk(ISRAEL, "ISRAEL", None, BLUE, "target", 11)],
  lines=[ln([50.5, 34.5], ISRAEL, a, a + 1.5, VIOLET), ln([48.5, 33.0], ISRAEL, a + 0.5, a + 2.0, VIOLET)])
a, b = b, W("p19", "a", 2)
CARD("c2-spent", "bars", a, a + 6.0, "REAL HISTORY", title="US INTERCEPTORS FIRED", sub="June 2025, reportedly",
     bars=[{"label": "THAAD", "value": 100, "display": "MORE THAN 100", "color": BLUE},
           {"label": "SM-3", "value": 80, "display": "ABOUT 80", "color": BLUE}], source="TWZ; Military Times citing CSIS")
R("c2-eats", a + 6.0, S("p20"), [([37.0, 31.5], 1800), ([35.5, 31.5], 1100)], "REAL HISTORY", highlight=ME, source="Military Times; CSIS",
  labels=[L([35.0, 33.4], "A LONG FIGHT EATS THE STOCK", W("p19", "long"), YELLOW)],
  cities=[mk(ISRAEL, "ISRAEL", None, BLUE, "target", 11)],
  lines=[ln([42.0, 33.5], ISRAEL, a + 6.2, a + 8.0, VIOLET), ln([42.0, 30.0], ISRAEL, a + 8.6, a + 10.2, VIOLET)])
a, b = S("p20"), W("p20", "so")
R("c2-times", a, b, [(a, [127.8, 38.0], 900), (a + 3.2, [127.4, 38.0], 600), (W("p20", "japan"), [127.4, 38.0], 600), (b, [132.5, 36.8], 1800)],
  highlight=HN, legend=LEG, source="Scenario engine estimate",
  labels=[L([128.0, 39.6], "FAR LESS TIME", W("p20", "less"), WHITE), L([126.4, 36.7], "SEOUL: ABOUT 3 MIN", W("p20", "seoul"), YELLOW),
          L([133.0, 32.6], "JAPAN: ABOUT 6 MIN", W("p20", "japan"), YELLOW)],
  cities=[mk(SEOUL, None, None, BLUE, "target", 10), mk(IWAKUNI, None, None, BLUE, "base", 10)],
  lines=[ln(L_HW, SEOUL, W("p20", "reaches"), W("p20", "three") + 0.8, AMBER, width=4),
         ln(L_HG, IWAKUNI, W("p20", "japan"), W("p20", "six") + 0.8, AMBER, width=4)])
a, b = b, S("p21")
R("c2-why", a, b, [([127.0, 39.5], 900), ([126.5, 39.3], 650)], highlight=HN, countryLabels=[cl(NK, "NORTH KOREA", AMBER)],
  cities=[mk(PYONG, "PYONGYANG", a + 0.2, AMBER, "base", 11)],
  labels=[L([126.8, 40.6], "FIRE A GREAT MANY AT ONCE?", W("p20", "fire"), YELLOW)])

# ================================================================== chapter 03: the order
a = chapter("c3-card", S("p21"), "CHAPTER 03", "The order", "SIMULATION")
b = S("p22")
STRK = [[126.3, 39.3], [127.3, 39.9], [125.5, 38.6], [128.4, 40.3]]
R("c3-strikes", a, b, [([127.3, 38.8], 1000), ([126.8, 39.4], 650)], highlight=HN, legend=LEG, countryLabels=[],
  cities=[mk(p, None, W("p21", "allied") + 0.35 * i, ORANGE, "target", 11) for i, p in enumerate(STRK)],
  labels=[L([129.8, 40.4], "ALLIED CONVENTIONAL STRIKES", W("p21", "conventional"), ORANGE),
          L([124.4, 38.2], "NO DATE", W("p21", "date") - 0.3, WHITE),
          L([129.3, 38.4], "WHO STARTED IT: WE DO NOT SAY", W("p21", "say"), WHITE)])
a, b = b, W("p22", "including")
CARD("c3-law", "text", a, b, "REAL DATA", lines=["NORTH KOREA'S LAW, 2022:", "nuclear first use allowed"], size=60,
     source="Arms Control Association; Al Jazeera")
a, b = b, S("p23")
R("c3-imminent", a, b, [([126.5, 39.2], 800), ([125.9, 39.1], 450)], "REAL DATA", highlight=HN, source="ACA, 2022-10",
  cities=[mk(PYONG, "LEADERSHIP", W("p22", "leadership"), AMBER, "target", 12)],
  labels=[L([126.4, 40.1], "ATTACK JUDGED IMMINENT", W("p22", "judged"), YELLOW)])
a, b = b, S("p24")
R("c3-decides", a, b, [(PYONG, 700), (PYONG, 500)], highlight=HN,
  cities=[mk(PYONG, "PYONGYANG", None, AMBER, "target", 12)],
  labels=[L(offp(PYONG, 0, 40), "THE MOMENT HAS COME (SIM)", a + 1.2, YELLOW)])
a, b = b, W("p24", "one")
CARD("c3-68", "isotype", a, b, headline="68", label="MISSILES FIRED", total=68, filled=68, per="one missile", cols=17, color=AMBER, sub="simulation")
a, b = b, W("p24", "we")
CARD("c3-mix", "bars", a, b, title="THE FIRST 68", sub="simulation choice",
     bars=[{"label": "CONVENTIONAL", "value": 47, "display": "47", "color": AMBER},
           {"label": "DECOYS", "value": 20, "display": "20", "color": MUTED},
           {"label": "NUCLEAR", "value": 1, "display": "1", "color": RED}])
a, b = b, S("p25")
R("c3-decoys", a, b, [([127.0, 39.0], 700), ([127.3, 39.2], 950)], highlight=HN, legend=BLEG,
  labels=[L([125.0, 40.6], "DECOYS FOR THESE: UNCONFIRMED", W("p24", "confirmation"), WHITE),
          L([129.8, 37.6], "IN OUR STORY: 20 (OUR CHOICE)", W("p24", "choice") - 0.8, YELLOW)],
  ships=battle(L_HG, GZ, 10, 0, a, b + 8, 450, ints=False) + battle(L_HW, SEOUL, 6, 0, a + 1.0, b + 4, 350, ints=False))
a, b = b, W("p25", "japan")
R("c3-kn23", a, b, [([127.6, 37.2], 900), ([127.6, 36.8], 700)], "REAL DATA", highlight=HN, legend=LEG, source="CSIS Missile Threat; Defense Express",
  cities=[mk(SEOUL, "SEOUL", None, BLUE, "base", 10), mk(GZ, "BUSAN", None, BLUE, "base", 10)],
  labels=[L([125.0, 39.6], "KN-23", W("p25", "kn-23s"), AMBER), L([130.3, 38.5], "FLIES LOW", W("p25", "low") - 0.3, WHITE),
          L([130.3, 37.6], "CAN MANOEUVRE", W("p25", "manoeuvre") - 0.3, WHITE), L([130.3, 36.7], "PULLS UP AT THE END", W("p25", "pull"), WHITE)],
  lines=[ln(L_HW, SEOUL, a + 0.4, a + 2.4, AMBER, width=4), ln(L_KW, GZ, a + 1.4, a + 4.5, AMBER, width=4)])
a, b = b, S("p26")
R("c3-nodong", a, b, [([133.0, 37.0], 1700), ([133.5, 36.5], 2300)], "REAL DATA", highlight=HN, legend=LEG, source="CSIS Missile Threat, Nodong",
  labels=[L([131.0, 41.0], "NODONG: OLDER, LONGER REACH", W("p25", "nodong"), AMBER), L([138.0, 32.0], "ABOUT 1,200 TO 1,500 KM", W("p25", "longer"), AMBER)],
  cities=[mk(TOKYO, "TOKYO", None, BLUE, "base", 9)],
  rings=[rg(L_HG, 1300, W("p25", "longer") - 0.4, AMBER, None, True)])
a, b = b, S("p27")
R("c3-sort", a, b, [([128.3, 36.8], 900), ([128.3, 36.6], 600)], highlight=HN, legend=BLEG,
  labels=[L([131.0, 37.5], "WHICH IS NUCLEAR?", a + 1.2, WHITE), L([128.3, 34.9], "TREAT EVERY ONE AS IF IT IS", W("p26", "treats"), YELLOW)],
  ships=battle(L_KW, GZ, 9, 0, a - 1.2, b + 3, 450, ints=False))
a, b = b, W("p27", "that")
CARD("c3-240", "number", a, b, value="240", label="INTERCEPTORS, READY TO FIRE", color=BLUE, sub="our assumption, not anyone's real stock")
a, b = b, S("p28")
R("c3-korea", a, b, [(a, [129.0, 36.4], 1300), (W("p27", "south") + 0.5, [128.3, 36.4], 900), (W("p27", "humphreys"), [127.8, 36.5], 700), (b, [128.0, 36.2], 800)],
  highlight=HN, caption="INTERCEPTOR COUNTS ARE OUR ASSUMPTION",
  labels=[L([131.3, 37.8], "NOT ANYONE'S REAL STOCK", W("p27", "not"), YELLOW), L([130.6, 37.0], "SOUTH KOREA'S SIDE: 160", W("p27", "hundred", 2), BLUE)],
  cities=[mk(SEOUL, "SEOUL: 64", W("p27", "seoul") - 0.8, BLUE, "base", 12),
          mk(HUMPH, "HUMPHREYS AND OSAN: 64", W("p27", "humphreys"), BLUE, "base", 12),
          mk(GZ, "BUSAN: 32", W("p27", "thirty-two"), BLUE, "base", 12)])
a, b = b, S("p29")
R("c3-japan", a, b, [([133.5, 35.5], 1500), ([134.5, 35.2], 1250)], highlight=HN, caption="INTERCEPTOR COUNTS ARE OUR ASSUMPTION",
  countryLabels=[cl(JP, "JAPAN", BLUE)],
  labels=[L([134.0, 37.6], "JAPAN'S SIDE: 80", a + 0.2, BLUE)],
  cities=[mk(SASEBO, "SASEBO: 24", W("p28", "sasebo"), BLUE, "base", 12), mk(YOKOSUKA, "YOKOSUKA: 32", W("p28", "yokosuka"), BLUE, "base", 12),
          mk(IWAKUNI, "IWAKUNI: 24", W("p28", "iwakuni") - 0.3, BLUE, "base", 12)])
a, b = b, W("p29", "and", 2)
R("c3-leftout", a, b, [([128.3, 36.3], 800), ([128.5, 36.0], 1100)], highlight=HN,
  cities=[mk(SEONGJU, "THAAD: NOT COUNTED", W("p29", "thaad"), MUTED, "base", 12)],
  ships=[ship([[130.6, 36.6], [130.9, 37.0]], W("p29", "south"), b + 4, MUTED, "WARSHIPS: NOT COUNTED", 16, kind="us")])
a, b = b, W("p30", "paper")
R("c3-cover", a, b, [([130.0, 36.0], 1200), ([130.5, 35.8], 1500)], highlight=HN,
  cities=[mk(SEOUL, None, None, BLUE, "base", 9), mk(GZ, None, None, BLUE, "base", 9), mk(SASEBO, None, None, BLUE, "base", 9), mk(IWAKUNI, None, None, BLUE, "base", 9)],
  rings=[rg(SEOUL, 45, W("p29", "defend"), BLUE), rg(GZ, 45, W("p29", "ground"), BLUE), rg(SASEBO, 45, W("p29", "launcher"), BLUE), rg(IWAKUNI, 45, W("p29", "covers"), BLUE)],
  labels=[L([132.6, 37.3], "COVERS ONLY ITS OWN GROUND", W("p29", "only"), WHITE), L([132.0, 33.0], "SPARES HERE CANNOT SAVE KOREA", W("p29", "spare"), YELLOW)])
a, b = b, S("p31")
CARD("c3-paper", "bars", a, b, title="ON PAPER", sub="simulation",
     bars=[{"label": "INTERCEPTORS (ASSUMED)", "value": 240, "display": "240", "color": BLUE},
           {"label": "MISSILES", "value": 68, "display": "68", "color": AMBER}])

# ================================================================== chapter 04: two waves
a = chapter("c4-card", S("p31"), "CHAPTER 04", "Two waves", "SIMULATION", 2.6)
b = S("p32")
R("c4-lift", a, b, [([129.5, 37.5], 1500), ([130.5, 37.0], 2000)], highlight=HN, legend=BLEG, **CK("02:40"),
  labels=[L([134.0, 40.8], "WAVE ONE: 68", a + 0.1, YELLOW)],
  ships=battle(L_HW, SEOUL, 10, 0, a, b + 2, 800, ints=False) + battle(L_HG, IWAKUNI, 10, 0, a + 0.5, b + 8, 900, ints=False))
IN_B = offp(GZ, -75, 170)
SEO_V = [([126.5, 37.9], 420), ([126.55, 37.95], 340)]
a, b = b, S("p33")
MEET = W("p32", "stop")
R("c4-seoul", a, b, [(a, [126.6, 38.0], 500), (a + 4.0, [126.5, 37.95], 380), (b, [126.55, 37.9], 330)], highlight=HN, legend=BLEG, **CK("02:43"),
  cities=[mk(SEOUL, "SEOUL", None, BLUE, "target", 12)],
  labels=[L([127.75, 38.35], "20 MISSILES", W("p32", "twenty"), AMBER), L([127.95, 37.8], "40 INTERCEPTORS", W("p32", "forty"), BLUE),
          L([125.55, 37.3], "ALL 20 STOPPED", W("p32", "stop"), WHITE), L([127.8, 37.15], "SEOUL: 24 LEFT", W("p32", "twenty-four"), YELLOW)],
  ships=battle(L_HW, SEOUL, 20, 20, W("p32", "twenty"), MEET - 1.2, 330))
a, b = b, S("p34")
R("c4-humph", a, b, [(a, [126.6, 37.7], 520), (a + 5.0, [126.6, 37.5], 430), (b, [126.7, 37.4], 390)], highlight=HN, legend=BLEG, **CK("02:43"),
  cities=[mk(HUMPH, "HUMPHREYS AND OSAN", None, BLUE, "target", 12)],
  labels=[L([128.1, 38.1], "20 MISSILES", W("p33", "twenty"), AMBER), L([128.2, 37.4], "40 INTERCEPTORS", W("p33", "forty"), BLUE),
          L([125.6, 36.75], "1 CONVENTIONAL HIT", W("p33", "gets") - 0.3, ORANGE), L([128.1, 36.6], "HUMPHREYS: 24 LEFT", W("p33", "twenty-four"), YELLOW)],
  ships=battle(L_HW, HUMPH, 20, 20, a + 0.2, W("p33", "go"), 370, leak=13))
a, b = b, S("p35")
R("c4-busan", a, b, [(a, [128.6, 36.6], 700), (a + 4.5, [128.8, 35.9], 480), (b, [128.9, 35.7], 400)], highlight=HN, legend=BLEG, **CK("02:45"),
  cities=[mk(GZ, "BUSAN", None, BLUE, "target", 12)],
  labels=[L([130.2, 36.4], "8 MISSILES", W("p34", "eight"), AMBER), L([130.3, 35.75], "16 INTERCEPTORS", W("p34", "sixteen"), BLUE),
          L([127.8, 35.2], "ALL 8 STOPPED", W("p34", "stopped") - 0.4, WHITE), L([130.1, 35.0], "BUSAN: 16 LEFT", W("p34", "sixteen", 2), YELLOW)],
  ships=battle(IN_B, GZ, 8, 8, a + 0.2, W("p34", "meet"), 380))
a, b = b, W("p35", "nobody")
NUKE_MEET = [131.4, 35.6]
japan = (battle(L_HG, SASEBO, 6, 6, a + 0.2, W("p35", "stopped") - 1.0, 500) + battle(L_HG, IWAKUNI, 5, 5, a + 0.4, W("p35", "stopped") - 0.8, 450)
         + battle(L_HG, YOKOSUKA, 8, 8, a + 0.6, W("p35", "stopped") - 0.6, 600))
japan += [ship([L_HG, NUKE_MEET], W("p35", "twenty"), W("p35", "destroyed"), AMBER, None, 15, sunk=W("p35", "destroyed")),
          ship([IWAKUNI, NUKE_MEET], W("p35", "including"), W("p35", "destroyed"), BLUE, None, 11, sunk=W("p35", "destroyed"), kind="us"),
          ship([offp(IWAKUNI, 25, 0), NUKE_MEET], W("p35", "including") + 0.2, W("p35", "destroyed"), BLUE, None, 11, sunk=W("p35", "destroyed"), kind="us")]
R("c4-japanwave", a, b, [(a, [133.5, 37.0], 1700), (a + 4.5, [133.5, 36.6], 1400), (b, [131.6, 34.7], 900)], highlight=HN, legend=BLEG, **CK("02:46"),
  cities=[mk(SASEBO, "SASEBO", None, BLUE, "base", 10), mk(IWAKUNI, "IWAKUNI", None, BLUE, "target", 10), mk(YOKOSUKA, "YOKOSUKA", None, BLUE, "base", 10)],
  labels=[L([131.8, 36.7], "20 AT JAPAN'S BASES", W("p35", "twenty"), AMBER), L([134.8, 33.0], "ALL STOPPED", W("p35", "stopped"), WHITE),
          L(offp(NUKE_MEET, 30, 40), "NUCLEAR ONE: DESTROYED", W("p35", "destroyed") - 0.3, YELLOW)],
  ships=japan)
a, b = b, S("p36")
R("c4-nobody", a, b, [([131.8, 34.9], 600), ([131.8, 34.9], 540)], highlight=HN, **CK("02:47"),
  cities=[mk(IWAKUNI, "IWAKUNI", None, BLUE, "target", 11), mk(NUKE_MEET, None, None, MUTED, "ring", 12)],
  labels=[L(offp(NUKE_MEET, 0, -16), "NOBODY LEARNS WHAT IT CARRIED", a + 0.3, YELLOW)])
a, b = b, W("p36", "one", 2)
CARD("c4-leak", "isotype", a, b, headline="1 LEAK IN 68", label="FIRST WAVE: 67 STOPPED", total=68, filled=67, per="one missile", cols=17, color=BLUE, sub="simulation")
a, b = b, W("p36", "and")
SC = [128.9, 36.0]
R("c4-study", a, b, [(SC, 420), (SC, 360)], "REAL DATA", highlight=HN, legend=BLEG, source="FRS study (Kim and Kim)",
  labels=[L(offp(SC, 0, 80), "2 SHOTS AT EVERY MISSILE", W("p36", "two"), BLUE), L(offp(SC, 0, -34), "EACH WORKS 9 IN 10 (ASSUMED)", W("p36", "nine"), WHITE)],
  cities=[mk(GZ, "BUSAN", None, MUTED, "base", 10)],
  ships=[sh for k in range(3) for sh in duel(offp(SC, 100 * (k - 1), 0), a + 0.2 * k, W("p36", "two") + 0.6 + 0.5 * k, 360, k)])
a, b = b, S("p37")
CARD("c4-even", "number", a, b, "REAL DATA", value="50%", label="CHANCE OF STOPPING ALL 68: ONLY ABOUT EVEN", color=YELLOW,
     sub="one study's arithmetic", source="FRS, North Korean Short Range Systems")
a, b = b, W("p37", "no")
CARD("c4-generous", "stamp", a, b, "REAL DATA", text="9 IN 10", line="GENEROUS, AND AN ASSUMPTION", color=WHITE)
a, b = b, S("p38")
R("c4-norate", a, b, [([126.8, 39.2], 800), ([127.2, 39.0], 1100)], "REAL DATA", highlight=HN,
  countryLabels=[cl(NK, "NORTH KOREA", AMBER)],
  labels=[L([127.0, 41.3], "NO MEASURED RATE AGAINST THESE", a + 0.6, YELLOW)])
a, b = b, W("p38", "one", 2)
CARD("c4-cost", "number", a, b, value="136", label="INTERCEPTORS SPENT ON WAVE ONE", color=BLUE, sub="of 240 (our assumption)")
a, b = b, S("p39")
SITES = [(SEOUL, "SEOUL"), (HUMPH, "HUMPHREYS"), (GZ, "BUSAN"), (SASEBO, "SASEBO"), (IWAKUNI, "IWAKUNI"), (YOKOSUKA, "YOKOSUKA")]
R("c4-left", a, b, [([133.0, 36.3], 1600), ([132.5, 36.0], 1900)], highlight=HN, caption="104 LEFT (ASSUMED STOCKS)", **CK("02:50"),
  cities=[mk(p, f"{n}: {v}", a + 0.25 * i, BLUE, "base", 11) for i, ((p, n), v) in enumerate(zip(SITES, [24, 24, 16, 12, 12, 16]))],
  labels=[L([134.0, 39.3], "IS THE NIGHT OVER?", W("p38", "whether") - 0.6, YELLOW)])
a, b = b, W("p39", "a", 2)
R("c4-reload", a, b, [([127.5, 36.8], 700), ([127.2, 37.3], 480)], "REAL DATA", highlight=HN, source="US Air Forces Central (one source)", **CK("02:52"),
  cities=[mk(SEOUL, "SEOUL", None, BLUE, "base", 11), mk(HUMPH, "HUMPHREYS", None, BLUE, "base", 10)],
  labels=[L([128.8, 38.2], "CAN THEY BE REFILLED?", a + 0.2, WHITE), L([125.6, 37.2], "PATRIOT RELOAD: ABOUT 1 HOUR", W("p39", "reloading"), YELLOW)])
a, b = b, W("p39", "some")
R("c4-port", a, b, [([130.0, 34.8], 900), ([129.9, 34.2], 700)], "REAL DATA", highlight=HN, source="USNI Proceedings, 2026", **CK("02:53"),
  cities=[mk(SASEBO, "PORT", a + 0.2, BLUE, "base", 12)],
  ships=[ship([[131.8, 35.1], offp(SASEBO, 25, 40)], a, b + 1, BLUE, "WARSHIP: BACK TO PORT", 18, kind="us")])
a, b = b, S("p40")
R("c4-spares", a, b, [([127.6, 37.0], 700), ([127.2, 37.4], 430)], highlight=HN, **CK("02:55"),
  cities=[mk(SEOUL, "SEOUL: ONLY 24", W("p39", "seoul"), YELLOW, "target", 13), mk(HUMPH, "HUMPHREYS: 24", None, BLUE, "base", 10)],
  labels=[L([128.6, 38.0], "SOME SITES HOLD SPARES", a + 0.1, WHITE)])
a, b = b, S("p41")
R("c4-wave2", a, b, [(a, [128.0, 39.0], 900), (W("p40", "forty-four") + 1.5, [130.0, 37.5], 1500), (b, [131.0, 36.8], 1900)], highlight=HN, legend=BLEG, **CK("03:02"),
  labels=[L([125.5, 41.3], "WAVE TWO: 44", W("p40", "forty-four"), YELLOW), L([135.5, 40.6], "30 CONVENTIONAL", W("p40", "thirty"), WHITE),
          L([136.0, 39.4], "12 DECOYS", W("p40", "twelve"), MUTED), L([135.5, 38.2], "2 NUCLEAR", W("p40", "two", 2), RED)],
  ships=battle(L_HW, SEOUL, 8, 0, W("p40", "forty-four"), b + 3, 700, ints=False) + battle(L_KW, GZ, 8, 0, W("p40", "leave"), b + 5, 700, ints=False)
        + battle(L_HG, SASEBO, 7, 0, W("p40", "ground"), b + 8, 800, ints=False))
a, b = b, S("p42")
R("c4-seoul2", a, b, [(a, [126.6, 38.0], 480), (a + 4.5, [126.5, 37.9], 370), (b, [126.55, 37.85], 320)], highlight=HN, legend=BLEG, **CK("03:05"),
  cities=[mk(SEOUL, "SEOUL", None, BLUE, "target", 12)],
  labels=[L([127.75, 38.3], "12 MISSILES", W("p41", "twelve"), AMBER), L([127.95, 37.75], "24 INTERCEPTORS", W("p41", "twenty-four"), BLUE),
          L([125.6, 37.3], "ALL 12 STOPPED", W("p41", "stopped") - 0.3, WHITE), L([127.8, 37.15], "SEOUL: 0 LEFT", W("p41", "nothing"), RED)],
  ships=battle(L_HW, SEOUL, 12, 12, a + 0.2, W("p41", "enough"), 320))
a, b = b, S("p43")
R("c4-humph2", a, b, [([126.7, 37.6], 450), ([126.8, 37.4], 370)], highlight=HN, legend=BLEG, **CK("03:05"),
  cities=[mk(HUMPH, "HUMPHREYS AND OSAN", None, BLUE, "target", 12)],
  labels=[L([128.0, 38.0], "8 MISSILES, 16 SHOTS", a + 0.2, WHITE), L([128.0, 36.7], "HUMPHREYS: 8 LEFT", W("p42", "keeps"), YELLOW)],
  ships=battle(L_HW, HUMPH, 8, 8, a - 1.0, a + 1.8, 340))
a, b = b, S("p44")
NEED = [offp(GZ, -84 + 24 * (i % 8), 45 + 22 * (i // 8)) for i in range(16)]
R("c4-need", a, b, [([128.9, 36.0], 600), ([128.9, 35.7], 420)], highlight=HN, legend=BLEG, **CK("03:05"),
  cities=[mk(GZ, "BUSAN", None, BLUE, "target", 12)],
  labels=[L([127.6, 35.3], "16 INTERCEPTORS", W("p43", "sixteen"), BLUE), L([130.2, 36.6], "12 MISSILES COMING", W("p43", "twelve"), AMBER),
          L([130.3, 35.3], "2 EACH NEEDS 24", W("p43", "twenty-four"), RED)],
  ships=[ship([p, offp(p, 0, 3)], a + 0.3 + 0.06 * i, b, BLUE, None, 10, kind="us") for i, p in enumerate(NEED)]
        + battle(IN_B, GZ, 12, 0, W("p43", "twelve") - 0.5, b + 2.5, 330, ints=False))
a, b = b, S("p45")
MT = W("p44", "misses")
R("c4-miss", a, b, [(a, [128.8, 36.0], 620), (a + 5.0, [128.9, 35.8], 500), (W("p44", "single"), [128.8, 35.8], 430), (b, [128.9, 35.6], 360)],
  highlight=HN, legend=BLEG, **CK("03:06"),
  cities=[mk(GZ, "BUSAN", None, BLUE, "target", 12)],
  labels=[L([130.1, 36.5], "4 MISSILES: 2 SHOTS EACH", W("p44", "four"), BLUE, until=W("p44", "nuclear")),
          L([130.1, 36.15], "8 MISSILES: 1 SHOT EACH", W("p44", "eight"), WHITE, until=W("p44", "nuclear")),
          L([130.1, 35.8], "THE NUCLEAR ONE: ONE SHOT", W("p44", "nuclear"), RED)],
  ships=battle(IN_B, GZ, 12, 4, a + 0.2, W("p44", "shots"), 340, miss=7, miss_t=W("p44", "misses")))
a, b = b, W("p45", "what")
R("c4-elsewhere", a, b, [([130.5, 36.2], 1100), ([132.5, 36.0], 1600)], highlight=HN, caption="INTERCEPTORS LEFT UNUSED THAT NIGHT", **CK("03:06"),
  cities=[mk(GZ, "BUSAN: GETS THROUGH", a + 0.2, RED, "target", 13), mk(HUMPH, "HUMPHREYS: 8", W("p45", "existed") - 0.3, BLUE, "base", 11),
          mk(SASEBO, "SASEBO", W("p45", "other"), BLUE, "base", 11), mk(IWAKUNI, "IWAKUNI", W("p45", "other") + 0.2, BLUE, "base", 11),
          mk(YOKOSUKA, "YOKOSUKA", W("p45", "sites"), BLUE, "base", 11)])
a, b = b, S("p46")
C("c4-harbour", a, b, [(offp(GZ, -0.6, 0.2), 14.0), (GZ, 9.0)], **CK("03:06"),
  labels=[L(offp(GZ, 0.0, -0.4), "BUSAN HARBOUR", a + 0.2, WHITE)])

# ================================================================== chapter 05: ring by ring
SM = CK("03:07", 0)
a = chapter("c5-card", S("p46"), "CHAPTER 05", "Ring by ring", "SIMULATION", 2.2)
b = S("p47")
BURST = W("p46", "bursts")
C("c5-burst", a, b, [(a, GZ, 7.0), (BURST, GZ, 7.0), (b, GZ, 12.0)], flash=BURST, **SM,
  labels=[L(offp(GZ, 0.0, -0.9), "BUSAN NAVAL BASE", W("p46", "naval"), BLUE), L(offp(GZ, 0.0, -2.2), "HQ, US NAVAL FORCES KOREA", W("p46", "headquarters"), WHITE)])
a, b = b, W("p47", "warhead")
CARD("c5-yield", "number", a, b, value="10 KT", label="AIR BURST", sub="our assumption: South Korea's military estimate", color=RED,
     source="Asia Business Daily; Wikipedia, Hwasan-31", **SM)
a, b = b, S("p48")
C("c5-unconfirmed", a, b, [(GZ, 12.0), (offp(GZ, 0.4, 0), 6.0)], **SM,
  labels=[L(offp(GZ, 0.0, 0.8), "ON A MISSILE: NOT CONFIRMED", W("p47", "fitted"), YELLOW), L(offp(GZ, 0.0, -0.8), "YIELD: NOT CONFIRMED", W("p47", "yield"), WHITE)])
FBO = [{"points": [offp(GZ, FX["fireball_km"] * math.cos(i / 48 * 2 * math.pi), FX["fireball_km"] * math.sin(i / 48 * 2 * math.pi)) for i in range(48)], "color": RED}]
a, b = b, S("p49")
C("c5-fireball", a, b, [(GZ, 2.4), (GZ, 3.2)], outlines=FBO, **SM, source="Scenario engine estimate",
  rings=[ring("fb", a + 0.3)], labels=[L(offp(GZ, 0.0, -0.45), "ABOUT 300 M ACROSS", W("p48", "three"), WHITE)])
a, b = b, S("p50")
C("c5-heavy", a, b, [(a, GZ, 3.2), (a + 3.5, GZ, 4.5), (b, offp(GZ, 0.2, -0.1), 2.4)], **SM, source="Scenario engine estimate",
  rings=[ring("fb", a - 2), ring("p20", W("p49", "three") - 0.3)],
  labels=[L(offp(GZ, 0.0, -0.55), "300 M FROM THE CENTRE", W("p49", "centre"), ORANGE), L(offp(GZ, 0.0, 0.55), "LITTLE LEFT STANDING", W("p49", "little"), WHITE)])
a, b = b, S("p51")
C("c5-five", a, b, [(a, GZ, 3.5), (a + 4.0, GZ, 8.5), (b, offp(GZ, 0.3, 0.2), 6.5)], **SM, source="Scenario engine estimate",
  rings=[ring("p20", a - 2), ring("p5", W("p50", "one") - 0.3)],
  labels=[L(offp(GZ, 0.0, -1.9), "ABOUT 1.5 KM", W("p50", "kilometres"), WHITE), L(offp(GZ, -1.8, 1.0), "ABOUT 7 SQ KM", W("p50", "seven"), YELLOW),
          L(offp(GZ, 0.6, -0.8), "MOST HOMES WOULD COLLAPSE", W("p50", "residential"), RED)])
a, b = b, S("p52")
C("c5-burns", a, b, [(a, GZ, 7.0), (a + 4.0, GZ, 10.0), (b, offp(GZ, -0.4, 0.2), 8.0)], **SM, source="Scenario engine estimate",
  rings=[ring("p5", a - 2), ring("b", W("p51", "one") - 0.4)],
  labels=[L(offp(GZ, 0.0, -2.0), "ABOUT 1.6 KM", W("p51", "one"), AMBER), L(offp(GZ, 0.0, -2.7), "THIRD-DEGREE BURNS", W("p51", "third-degree"), AMBER)])
a, b = b, S("p53")
C("c5-windows", a, b, [(GZ, 9.0), (GZ, 17.0)], **SM, source="Scenario engine estimate",
  rings=[ring("p5", a - 2), ring("b", a - 2), ring("p1", W("p52", "stretches") - 0.3)],
  labels=[L(offp(GZ, -3.0, -2.2), "ALMOST 4 KM", W("p52", "four"), YELLOW), L(offp(GZ, 3.2, -2.4), "FLYING GLASS", W("p52", "glass"), WHITE)])
a, b = b, S("p54")
C("c5-city", a, b, [(a, offp(GZ, -1.0, 0.0), 17.0), (a + 4.0, offp(GZ, -5.0, 2.0), 26.0), (b, offp(GZ, -5.0, 2.0), 26.0)], **SM, source="Distances computed",
  rings=[ring("p1", a - 2)], sites=[{"at": STATION, "color": WHITE, "t": W("p53", "station") - 0.3}, {"at": HAEUNDAE, "color": WHITE, "t": W("p53", "haeundae")}],
  labels=[L(offp(GZ, 0.0, -3.0), "BUSAN IS NOT DESTROYED", a + 0.3, YELLOW), L(STATION, "CENTRAL STATION: 7 KM", W("p53", "seven"), WHITE),
          L(HAEUNDAE, "HAEUNDAE BEACH: 8 KM", W("p53", "eight"), WHITE), L(offp(GZ, 0.0, -0.6), "A HARBOUR DISTRICT", W("p53", "wrecks"), RED)])
a, b = b, S("p55")
R("c5-fallout", a, b, [([129.1, 35.15], 500), ([129.3, 35.1], 750)], **SM, highlight=HN,
  cities=[mk(GZ, "BUSAN", None, RED, "target", 12)],
  labels=[L([130.2, 35.9], "AIR BURST: LITTLE FALLOUT", W("p54", "little"), YELLOW), L([128.1, 34.4], "NO DEATH TOLL: NO STUDY", W("p54", "death"), WHITE)])
a, b = b, S("p56")
G("c5-night", a, b, [(35, 129, 2600), (37, 132, 1200)], highlight=GHN, **SM,
  markers=[mk(GZ, "THE NIGHT GOES ON", a + 0.1, WHITE, "target", 11)])

# ================================================================== chapter 06: the day after
a = chapter("c6-card", S("p56"), "CHAPTER 06", "The day after", "SIMULATION", 2.4)
b = W("p56", "of")
R("c6-why", a, b, [([129.0, 35.8], 700), ([129.1, 35.4], 450)], highlight=HN,
  cities=[mk(GZ, "WHY HERE?", a + 0.1, YELLOW, "target", 13)],
  labels=[L([129.1, 36.4], "BY MORNING, THE COUNT", W("p56", "morning"), WHITE)])
a, b = b, S("p57")
CARD("c6-110", "isotype", a, b, headline="110 OF 112", label="MISSILES AND DECOYS STOPPED", total=112, filled=110, per="one missile or decoy", cols=16, color=BLUE, sub="simulation")
a, b = b, W("p57", "sixteen")
NS = [132.5, 34.8]
R("c6-japan", a, b, [([132.0, 36.0], 1600), ([131.0, 34.8], 900)], highlight=HN, legend=BLEG,
  cities=[mk(SASEBO, "SASEBO", None, BLUE, "target", 12), mk(IWAKUNI, "IWAKUNI", None, BLUE, "base", 10)],
  labels=[L([133.8, 36.7], "JAPAN: SECOND WAVE ALL STOPPED", W("p57", "stopped"), WHITE),
          L([129.0, 33.7], "SASEBO NUCLEAR: STOPPED", W("p57", "nuclear") - 0.2, YELLOW)],
  ships=battle(L_HG, SASEBO, 4, 4, a, W("p57", "including") + 0.6, 450))
a, b = b, S("p58")
R("c6-unused", a, b, [([133.0, 35.8], 1500), ([132.0, 36.0], 1700)], highlight=HN, caption="UNUSED: 16 IN JAPAN, 8 AT HUMPHREYS",
  cities=[mk(SASEBO, "SASEBO: 4", a + 0.1, BLUE, "base", 12), mk(IWAKUNI, "IWAKUNI: 4", a + 0.4, BLUE, "base", 12),
          mk(YOKOSUKA, "YOKOSUKA: 8", a + 0.7, BLUE, "base", 12), mk(HUMPH, "HUMPHREYS: 8", W("p57", "eight") - 0.2, BLUE, "base", 12)])
a, b = b, W("p58", "the")
C("c6-dark", a, b, [(offp(GZ, -0.8, 0.4), 16.0), (GZ, 9.0)], rings=[ring("p5", a - 2)],
  labels=[L(offp(GZ, 0.0, -0.5), "THE HARBOUR GOES DARK", a + 0.3, RED)])
a, b = b, W("p58", "and")
CARD("c6-teu", "number", a, b, "REAL DATA", value="25M", label="CONTAINER UNITS THROUGH BUSAN, 2025", sub="nearly 25 million (TEU)", color=YELLOW,
     source="Kuehne+Nagel; Korea.net")
a, b = b, S("p59")
R("c6-ships", a, b, [(a, [129.5, 34.8], 1100), (W("p58", "in"), [130.0, 34.6], 700), (b, [130.3, 34.2], 1000)], highlight=HN,
  cities=[mk(GZ, "BUSAN", None, RED, "target", 13)],
  labels=[L([127.5, 33.4], "WORLD NO. 2 TRANSSHIPMENT HUB", W("p58", "second-busiest") - 0.3, WHITE),
          L([132.0, 35.6], "SHIPS TURN AWAY", W("p58", "turn") - 0.4, YELLOW)],
  ships=[ship([[131.8, 33.8], [129.9, 34.7], [131.6, 35.2]], a, b + 1, WHITE, None, 15, kind="cargo"),
         ship([[126.6, 33.4], [128.7, 34.6], [127.2, 33.5]], a + 0.5, b + 1, WHITE, None, 15, kind="cargo"),
         ship([[130.6, 32.9], [129.4, 34.5], [131.2, 34.3]], a + 1.0, b + 1, WHITE, None, 15, kind="cargo")])
a, b = b, S("p60")
R("c6-wind", a, b, [([129.3, 35.0], 600), ([129.8, 34.6], 800)], highlight=HN,
  cities=[mk(GZ, "BUSAN", None, RED, "target", 12)],
  lines=[ln(GZ, offp(GZ, 110, -100), W("p59", "wind"), W("p59", "carries") + 1.0, WHITE, width=5)],
  labels=[L([128.2, 36.1], "WIND FROM NORTH-WEST (SIM)", W("p59", "north-west") - 0.4, WHITE),
          L([130.3, 33.8], "OUT TO THE KOREA STRAIT", W("p59", "korea") - 0.3, YELLOW)])
a, b = b, W("p60", "japan")
R("c6-empty", a, b, [([128.0, 36.4], 800), ([128.0, 36.3], 600)], highlight=HN,
  cities=[mk(SEOUL, "SEOUL: EMPTY", W("p60", "seoul"), YELLOW, "target", 12), mk(GZ, "BUSAN: EMPTY", W("p60", "busan"), YELLOW, "target", 12)],
  labels=[L([130.0, 37.4], "REFILLING STORES: SLOWER", W("p60", "refilling"), WHITE)])
a, b = b, W("p60", "by")
CARD("c6-thirty", "number", a, b, "REAL DATA", value="30", label="PATRIOT INTERCEPTORS JAPAN BUILDS A YEAR", sub="about", color=BLUE,
     source="Defense Express (IISS); Japan Times")
a, b = b, S("p61")
G("c6-2029", a, b, [(35, -95, 700), (36, -100, 850), (30, -130, 600)], "REAL DATA", source="PBS/AP; CSIS, Last Rounds",
  highlight=[{"iso": US, "color": BLUE}],
  markers=[mk([-98.0, 38.0], "US PATRIOT STOCKS", a + 0.2, BLUE, "base", 10), mk([-145.0, 22.0], "SPENT AGAINST IRAN", W("p60", "spent"), WHITE, "dot", 0),
           mk([-150.0, 5.0], "REFILLED BY 2029 (ONE ESTIMATE)", W("p60", "until"), YELLOW, "dot", 0)])
a, b = b, W("p61", "in")
R("c6-unknown", a, b, [([127.0, 39.5], 900), ([126.8, 39.4], 700)], highlight=HN, countryLabels=[cl(NK, "NORTH KOREA", AMBER)],
  labels=[L([127.2, 41.2], "HOW MANY MISSILES LEFT?", W("p61", "many"), YELLOW)])
a, b = b, W("p61", "this")
CARD("c6-250", "number", a, b - 2.0, "REAL DATA", value="250", label="NEW TACTICAL LAUNCHERS, NORTH KOREA'S CLAIM", sub="August 2024, unverified", color=AMBER,
     source="Al Jazeera; Korea Times")
R("c6-front", b - 2.0, b, [([127.5, 38.3], 600), ([127.3, 38.5], 500)], "REAL DATA", highlight=HN,
  labels=[L([127.3, 39.0], "SENT TO FRONT-LINE UNITS", b - 1.9, AMBER)])
a, b = b, W("p61", "the", 1)
CARD("c6-112", "isotype", a, b, headline="112", label="MISSILES AND DECOYS USED SO FAR", total=112, filled=112, per="one missile or decoy", cols=16, color=AMBER, sub="simulation")
a, b = b, S("p62")
R("c6-start", a, b, [([127.3, 39.5], 1200), ([127.0, 39.6], 800)], highlight=HN, countryLabels=[cl(NK, "NORTH KOREA", AMBER)],
  labels=[L([127.0, 41.3], "MOST OF THEM?", W("p61", "most"), WHITE), L([127.2, 37.3], "OR ONLY THE START?", W("p61", "only"), YELLOW)])
a, b = b, W("p62", "the")
G("c6-capitals", a, b, [(40, 160, 560), (42, 190, 480)], highlight=GHN + [{"iso": US, "color": BLUE}],
  markers=[mk(SEOUL, "SEOUL", W("p62", "seoul"), WHITE, "base", 9), mk(TOKYO, "TOKYO", W("p62", "tokyo"), WHITE, "base", 9),
           mk(WASH, "WASHINGTON", W("p62", "washington"), WHITE, "base", 9)])
a, b = b, S("p63")
G("c6-treaty", a, b, [(38, 165, 620), (45, -170, 520), (40, 140, 800)], "REAL DATA",
  highlight=[{"iso": SK, "color": BLUE}, {"iso": US, "color": BLUE}],
  caption="Each to act \"in accordance with its constitutional processes\"", source="US-ROK Mutual Defense Treaty, 1953",
  markers=[mk(SEOUL, "SOUTH KOREA", a + 0.1, BLUE, "base", 9), mk([-122.0, 40.0], "UNITED STATES", W("p62", "american"), BLUE, "base", 9)],
  arcs=[{"from": [-122.0, 40.0], "to": SEOUL, "t0": W("p62", "treaty"), "t1": W("p62", "treaty") + 2.0, "color": BLUE, "width": 3, "loft": 0.2}])
a, b = b, W("p63", "three")
R("c6-noorder", a, b, [([128.0, 37.5], 1500), ([128.0, 37.8], 1100)], highlight=HN,
  labels=[L([128.0, 37.0], "NO ORDER FOR A NUCLEAR REPLY", a + 0.9, YELLOW)])
a, b = b, W("p63", "our")
R("c6-paths", a, b, [([127.5, 39.0], 1400), ([127.5, 39.3], 1100)], highlight=HN, legend=LEG,
  labels=[L([123.8, 40.8], "1. CONVENTIONAL STRIKES", W("p63", "conventional"), WHITE),
          L([131.5, 40.0], "2. LIMITED NUCLEAR ANSWER", W("p63", "limited"), WHITE),
          L([127.8, 36.0], "3. HALT AND TALKS", W("p63", "halt") - 0.2, BLUE)])
a, b = b, S("p64")
G("c6-none", a, b, [(36, 128, 1000), (34, 135, 1400)], highlight=GHN,
  markers=[mk(SEOUL, "WE CHOOSE NONE", a + 0.1, YELLOW, "target", 12)])
a, b = b, W("p64", "elsewhere")
C("c6-end", a, b, [(GZ, 8.0), (GZ, 14.0)], rings=[ring("p5", a - 2), ring("p1", a - 2)],
  labels=[L(offp(GZ, 0.0, -0.6), "STILL DARK", W("p64", "harbour"), RED)])
a, b = b, S("p65")
R("c6-wait", a, b, [([131.0, 36.0], 1900), ([132.5, 36.0], 1600)], highlight=HN, caption="24 INTERCEPTORS STILL WAIT",
  cities=[mk(GZ, "BUSAN", None, RED, "target", 13), mk(HUMPH, "HUMPHREYS: 8", a + 0.1, BLUE, "base", 12), mk(SASEBO, "SASEBO: 4", a + 0.5, BLUE, "base", 12),
          mk(IWAKUNI, "IWAKUNI: 4", a + 0.9, BLUE, "base", 12), mk(YOKOSUKA, "YOKOSUKA: 8", a + 1.3, BLUE, "base", 12)])
add(id="end", type="endslate", start=round(S("p65"), 3), end=END, tag="", title="Castle Bravo on a modern map",
    line="Two and a half times its design, over a port city")

# ------------------------------------------------------------------ output
shots.sort(key=lambda s: s["start"])
# ------------------------------------------------------------------ Shorts-only overrides (the long video ignores "short")
# s3: the dark isotype, number and stamp cards become maps in the Short (near-empty vertical frames).
next(s for s in shots if s["id"] == "c4-leak")["short"] = {
    "type": "region", "view": {"center": [127.6, 36.6], "widthKm": 760}, "zoomTo": {"center": [127.5, 36.7], "widthKm": 660},
    "highlight": HN,
    "cities": [mk(SEOUL, "SEOUL", color=BLUE), mk(HUMPH, "1 CONVENTIONAL HIT", color=ORANGE, kind="target", size=12),
               mk(GZ, "BUSAN", color=BLUE)],
    "labels": [L([127.6, 35.9], "WAVE ONE: 1 LEAK IN 68", color=YELLOW)]}
def vmap(sid, labels):
    """a moving Korea map carrying a card's number as labels"""
    next(s for s in shots if s["id"] == sid)["short"] = {
        "type": "region", "view": {"center": [127.6, 37.0], "widthKm": 860}, "zoomTo": {"center": [127.4, 37.4], "widthKm": 660},
        "highlight": HN, "countryLabels": [cl(NK, "NORTH KOREA", AMBER)],
        "cities": [mk(SEOUL, "SEOUL", color=BLUE), mk(GZ, "BUSAN", color=BLUE)], "labels": labels}


vmap("c4-even", [L([127.6, 38.1], "STOP ALL 68: ABOUT 50%", color=YELLOW), L([127.6, 37.0], "ONE STUDY'S ARITHMETIC", 1.6, WHITE)])
vmap("c4-generous", [L([127.6, 38.1], "9 IN 10 PER SHOT", color=WHITE), L([127.6, 37.0], "GENEROUS, AND AN ASSUMPTION", 1.2, YELLOW)])
# s1 opens on c4-seoul2: the missiles are already in flight at frame 0 (s2 opens on an almost identical Seoul map)
seoul2 = next(s for s in shots if s["id"] == "c4-seoul2")
seoul2["short"] = {"ships": [dict(x, t=-2.5, t0=-2.5) if x["color"] == AMBER else x for x in seoul2["ships"]]}

booms = sorted(round(s["start"] + s["flashT"], 2) for s in shots if s.get("flashT") is not None)
b0 = round(min(FL - 0.3, W("p01", "simulation") - 0.3), 2)
episode = {"slug": EP.name, "fps": 60, "width": 1920, "height": 1080, "durationSeconds": END,
           "narration": f"episodes/{EP.name}/narration.wav",
           "banner": {"start": b0, "end": round(b0 + 3.5, 2)},
           "musicPlan": [
               {"src": "bed_tense.mp3", "from": 0, "to": S("p05") + 1, "loop": [3, 92], "gain_db": -14},
               {"src": "bed.mp3", "from": S("p05") - 1, "to": S("p21") + 1, "loop": [2, 174], "gain_db": -17},
               {"src": "bed_tense.mp3", "from": S("p21") - 1, "to": END, "loop": [3, 92], "gain_db": -14},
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
    flag += "  <-- SHORT" if dur < 1.2 else ""
    flag += "  <-- LONG" if dur > (8 if s["start"] < 90 else 15) and s["type"] != "endslate" else ""
    print(f"{s['id']:16} {s['type']:9} {s['start']:7.1f} {s['end']:7.1f} {dur:5.1f}{flag}")
    prev = s["end"]
print(len(shots), "shots,", END, "s")
