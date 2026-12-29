"""Director pass for episode 048: a full nuclear war on one clock, seen from four places.

The organising device: one running clock (T+, from the first launch) and four places (London, Faslane, Minot, Washington).
Map-led (region and city shots, a recurring "four places" board and one "one clock" strip), so it reads differently
from 008, which was globe-led. Colours: US, Britain, France and NATO blue; Russia amber; red and orange only for strikes,
blast rings and SIMULATION. Blast figures, strike minutes and positions come from scenario.computed.json.
The clock starts at minute zero (p14), never runs backwards, is absent in the Washington replay (chapter 05) and in the
study cards. Silo dots and plumes are illustrative, and are labelled so.

Run from the studio root:  python -m studio shotlist 048
"""
import json
import math
from pathlib import Path

EP = Path(__file__).parent
timing = json.load(open(EP / "narration" / "timing.json", encoding="utf-8"))
sc = json.load(open(EP / "scenario.computed.json", encoding="utf-8"))
WORDS = [w for w in json.load(open(EP / "narration" / "words.json", encoding="utf-8")) if not w["word"].startswith("[")]
U = {u["id"]: u for u in timing["units"]}
ST = {s["id"]: s for s in sc["strikes"]}
SUN = sc["sun"]
RED, AMBER, ORANGE, WHITE, YELLOW, BLUE, MUTED = "#FF3B3B", "#F2B01E", "#FF7A1A", "#FFFFFF", "#FFD23F", "#6EA8FF", "#AAB6C4"


def S(pid):
    return U[pid]["start"]


def W(pid, word, nth=1):
    """0.15 s before the nth spoken occurrence of `word` in paragraph pid."""
    key = word.strip(".,;:?!\"'").lower()
    hits = [w for w in WORDS if w["unit"] == pid and w["word"].strip(".,;:?!\"'").lower() == key]
    if len(hits) >= nth:
        return round(hits[nth - 1]["start"] - 0.15, 3)
    raise SystemExit(f"W: no word {word!r} #{nth} in {pid}")


def at(sid):
    return [ST[sid]["target_lon"], ST[sid]["target_lat"]]


def src(sid):
    return [ST[sid]["launch_lon"], ST[sid]["launch_lat"]]


def off(c, dx, dy):
    """c moved dx km east, dy km north"""
    return [round(c[0] + dx / (111.32 * math.cos(math.radians(c[1]))), 5), round(c[1] + dy / 111.0, 5)]


# ------------------------------------------------------------------ places [lon, lat]
DC, LONDON, FASLANE, MINOT = at("us-washington"), at("uk-london"), at("uk-faslane"), at("us-minot")
MINOT_TOWN = [-101.296, 48.233]
MALMSTROM, WARREN, OFFUTT = at("us-malmstrom"), at("us-warren"), at("us-offutt")
BANGOR, KINGSBAY = at("us-bangor"), at("us-kingsbay")
OLENYA, ILELONGUE = at("us-signal-olenya"), at("fr-ile-longue")
NWSEA, SHIPS = src("trigger-norwegian-sea"), at("trigger-norwegian-sea")
BARENTS = src("uk-london")
USSUB = src("us-signal-olenya")
UKSUB, FRSUB = src("uk-reply-moscow"), src("fr-reply-stpetersburg")
DOMB, UZHUR, NOVOS = src("us-washington"), src("us-bangor"), src("us-warren")
KOZELSK = src("us-offutt")
MOSCOW, STPETE = [37.62, 55.75], [30.33, 59.94]
NYC, CHICAGO = at("city-new-york"), at("city-chicago")
FIELDS = [("MONTANA", MALMSTROM), ("NORTH DAKOTA", MINOT), ("WYOMING", WARREN)]

USA, RUSSIA, UK, FRANCE, GERMANY = "840", "643", "826", "250", "276"


def hl(iso, color):
    fill = {AMBER: "rgba(242,176,30,0.13)", BLUE: "rgba(110,168,255,0.13)"}[color]
    return {"iso": iso, "color": color, "fill": fill}


HL_US, HL_RU, HL_UK, HL_FR = hl(USA, BLUE), hl(RUSSIA, AMBER), hl(UK, BLUE), hl(FRANCE, BLUE)
HL_BOTH = [HL_US, HL_RU]
NATO_ISO = [hl(i, BLUE) for i in (USA, UK, FRANCE, GERMANY, "578", "616", "380", "528", "056", "124")]
NORWAY = "578"
NATO_83 = [hl(i, BLUE) for i in (USA, UK, FRANCE, GERMANY, NORWAY, "380", "528", "056", "124")]
EAST_DE = [[10.9, 54.0], [12.5, 54.45], [14.2, 53.9], [14.4, 52.6], [14.9, 51.0], [13.5, 50.6], [12.1, 50.3], [10.2, 50.6], [10.1, 51.4], [10.9, 52.0], [11.0, 53.0]]
SHAPES = [{"text": "Illustrative shapes", "color": AMBER}]
LEG = [{"text": "Russia", "color": AMBER}, {"text": "US and NATO", "color": BLUE}]

shots = []


# ------------------------------------------------------------------ item helpers (times are absolute here)
def L(p, text, t=None, color=WHITE):
    d = {"at": p, "text": text, "color": color}
    if t is not None:
        d["t"] = t
    return d


def D(p, t=None, color=WHITE, label=None, kind="dot", size=7):
    d = {"at": p, "color": color, "kind": kind, "size": size}
    if label:
        d["label"] = label
    if t is not None:
        d["t"] = t
    return d


def site(p, t=None, color=WHITE):
    d = {"at": p, "color": color}
    if t is not None:
        d["t"] = t
    return d


def arc(a_, b_, t0, t1, color=AMBER, loft=0.16, width=None):
    d = {"from": a_, "to": b_, "t0": t0, "t1": t1, "color": color, "loft": loft}
    if width:
        d["width"] = width
    return d


def line(a_, b_, t0, t1, color=AMBER, width=3, dashed=False):
    return {"from": a_, "to": b_, "t0": t0, "t1": t1, "color": color, "width": width, "dashed": dashed}


def flash(p, t, radius=40):
    return {"at": p, "t": t, "radius": radius}


def localise(kw, a, b, sid):
    out = {}
    for key, v in kw.items():
        if key in ("labels", "cities", "sites", "markers", "flashes", "zones", "arcs", "lines", "ships", "rings") and v:
            res = []
            for it in v:
                it = dict(it)
                for f in ("t", "t0", "t1", "sunkAt", "until"):
                    if f in it:
                        if f in ("t", "t0") and it[f] > b - 1.0 and key != "flashes":
                            print(f"LATE {sid} {key} {it.get('text') or it.get('label') or ''} {it[f]:.1f} in {a:.1f}-{b:.1f}")
                        it[f] = round(it[f] - a, 2)
                if it.get("t") is not None and it["t"] <= 0.02:
                    if key == "rings":
                        it["t"] = -30
                    else:
                        del it["t"]
                res.append(it)
            out[key] = res
        elif key in ("burst", "plume"):
            it = dict(v)
            for f in ("t", "t0", "t1"):
                if f in it:
                    it[f] = round(it[f] - a, 2)
            out[key] = it
        else:
            out[key] = v
    return out


def keys_for(a, b, cam):
    """cam: [(center, widthKm)] spread evenly over the shot, or [(abs time, center, widthKm)]"""
    if len(cam[0]) == 3:
        return [{"t": round(max(0.0, t - a), 2), "center": c, "widthKm": w} for t, c, w in cam]
    n = max(1, len(cam) - 1)
    return [{"t": round((b - a) * i / n, 2), "center": c, "widthKm": w} for i, (c, w) in enumerate(cam)]


def add(sid, kind, a, b, tag, **kw):
    d = {"id": sid, "type": kind, "start": round(a, 3), "end": round(b, 3), "tag": tag}
    d.update(kw)
    shots.append(d)


def R(sid, a, b, cam, tag="SIMULATION", **kw):
    ks = keys_for(a, b, cam)
    add(sid, "region", a, b, tag, view={"center": ks[0]["center"], "widthKm": ks[0]["widthKm"]}, camera=ks, **localise(kw, a, b, sid))


def G(sid, a, b, keys, tag="SIMULATION", **kw):
    """keys: [(lat, lon, scale)] spread evenly, or [(abs t, lat, lon, scale)]"""
    if len(keys[0]) == 3:
        n = len(keys) - 1
        cam = [{"t": round((b - a) * i / n, 2), "lat": k[0], "lon": k[1], "scale": k[2]} for i, k in enumerate(keys)]
    else:
        cam = [{"t": round(max(0.0, k[0] - a), 2), "lat": k[1], "lon": k[2], "scale": k[3]} for k in keys]
    kw.setdefault("highlight", HL_BOTH)
    add(sid, "globe", a, b, tag, camera=cam, sun=SUN, **localise(kw, a, b, sid))


def GS(sid, a, tw, b, keys, cap, **kw):
    """A globe move cut at the spoken word tw: the second half carries the caption (a time or event note that
    belongs to no place on the map). The camera runs straight through the cut."""
    f = (tw - a) / (b - a)
    pos = f * (len(keys) - 1)
    i = min(int(pos), len(keys) - 2)
    u = pos - i
    k0, k1 = keys[i], keys[i + 1]
    mid = (k0[0] + (k1[0] - k0[0]) * u, k0[1] + (k1[1] - k0[1]) * u, k0[2] * (k1[2] / k0[2]) ** u)
    G(sid, a, tw, list(keys[: i + 1]) + [mid], **kw)
    G(sid + "-b", tw, b, [mid] + list(keys[i + 1:]), caption=cap, **kw)


def C(sid, a, b, city, gz, cam, tag="SIMULATION", rings=(), flashT=None, **kw):
    """rings: (abs t, km, label, color, angle). flashT: absolute."""
    ks = keys_for(a, b, cam)
    rs = [{"km": km, "label": lb, "color": col, "t": round(max(-30.0, t - a), 2) if t > a else -30, "angle": ang}
          for t, km, lb, col, ang in rings]
    extra = {}
    if flashT is not None:
        extra["flashT"] = round(flashT - a, 2)
    add(sid, "city", a, b, tag, city=city, gz=gz, view={"center": ks[0]["center"], "widthKm": ks[0]["widthKm"]}, camera=ks,
        rings=rs, **extra, **localise(kw, a, b, sid))


def CARD(sid, kind, a, b, tag, **kw):
    add(sid, kind, a, b, tag, **kw)


def chapter(sid, pid, n, title, tag):
    a = round(S(pid) - 0.6, 3)
    CARD(sid, "chapter", a, a + 3.5, tag, kicker=f"CHAPTER {n:02d}", title=title)
    return a, round(a + 3.5, 3)


# The four places on one map (the recurring board)
BOARD_C = [-48.0, 50.0]


def board(sid, a, b, cam, names, tag="SIMULATION", **kw):
    """names: {"london"|"faslane"|"minot"|"washington": (abs t, text)}"""
    pos = {"london": off(LONDON, 0, -200), "faslane": off(FASLANE, 0, 330), "minot": off(MINOT, 0, 230), "washington": off(DC, 0, -250)}
    pts = {"london": LONDON, "faslane": FASLANE, "minot": MINOT, "washington": DC}
    cities = [D(pts[k], t, WHITE, None, "target", 7) for k, (t, _) in names.items()]
    labels = [L(pos[k], text, t, WHITE) for k, (t, text) in names.items()]
    kw["labels"] = labels + list(kw.get("labels", []))
    kw["cities"] = cities + list(kw.get("cities", []))
    kw.setdefault("highlight", [HL_US, HL_UK])
    R(sid, a, b, cam, tag, **kw)


def teardrop(src_, km_len, km_wid, bearing=90, n=18):
    u = (math.sin(math.radians(bearing)), math.cos(math.radians(bearing)))
    v = (u[1], -u[0])
    top, bot = [], []
    for i in range(n + 1):
        s = i / n
        half = km_wid * 0.5 * math.sin(math.pi * min(1.0, s * 0.82 + 0.12)) ** 0.8
        d = km_len * s
        top.append(off(src_, u[0] * d + v[0] * half, u[1] * d + v[1] * half))
        bot.append(off(src_, u[0] * d - v[0] * half, u[1] * d - v[1] * half))
    return top + bot[::-1]


def zone(pts, t=None, label=None, color=AMBER, op=0.3):
    d = {"points": pts, "color": color, "fillOpacity": op, "pulse": True}
    if t is not None:
        d["t"] = t
    if label:
        d["label"] = label
    return d


# ================================================================== COLD OPEN
FL = round(W("p01", "flash") - 0.1, 3)
G("o-inbound", 0.0, FL, [(48, -58, 900), (41, -74, 2300)], highlight=[HL_US],
  markers=[D(DC, None, RED, "WASHINGTON", "target", 7)],
  arcs=[arc(DOMB, DC, -24.0, FL + 0.05, AMBER, 0.2, 4)], clock="18:52", clockLabel="WASHINGTON · SIMULATED", clockRate=1)
C("o-flash", FL, S("p02"), "washington", DC, [(FL, DC, 9.0), (FL + 2.6, DC, 22.0), (S("p02"), off(DC, -1, 0), 34.0)],
  rings=[(FL + 0.3, 0.86, "Fireball", WHITE, 300), (FL + 2.2, 6.2, "Homes fall", RED, 55)], flashT=FL + 0.1,
  clock="18:52", clockLabel="WASHINGTON · SIMULATED", clockRate=1,
  labels=[L(off(DC, -0.8, 1.2), "THE WHITE HOUSE", FL + 0.9), L(off(DC, 2.6, -0.8), "THE CAPITOL", FL + 3.6),
          L(off(DC, -4.5, -4.5), "IT HAS NOT HAPPENED", W("p01", "not") - 0.2, YELLOW)])

a, b = S("p02"), W("p02", "Nine")
R("o-sub", a, b, [(a, [6.0, 68.0], 3200), (W("p02", "submarine"), [9.0, 68.3], 2000), (b, [9.0, 68.4], 1400)],
  highlight=[HL_RU], cities=[D(NWSEA, None, AMBER, None, "sub", 9)],
  lines=[line(NWSEA, SHIPS, W("p02", "left") - 0.1, b + 0.6, AMBER, 4)],
  labels=[L([6.0, 72.0], "52 MINUTES EARLIER", a + 0.1, YELLOW), L(off(NWSEA, 120, -130), "RUSSIAN SUBMARINE", a, AMBER),
          L([9.0, 63.5], "NORWAY", W("p02", "Norwegian"), MUTED)])
a, b = b, W("p02", "Four")
R("o-burst", a, b, [(a, [8.5, 68.4], 700), (b, [8.0, 68.5], 480)], highlight=[],
  burst={"at": SHIPS, "t": W("p02", "it", 1) - 0.1, "km": 12, "fade": 3},
  ships=[{"path": [off(SHIPS, -20, -8), off(SHIPS, 6, 2)], "t0": a, "t1": b, "kind": "ally"},
         {"path": [off(SHIPS, -28, 8), off(SHIPS, -4, 16)], "t0": a, "t1": b, "kind": "ally"}],
  labels=[L(off(SHIPS, -80, 45), "NINE MINUTES LATER", a + 0.1, YELLOW)])
a, b = b, W("p02", "a", 3)
board("o-board", a, b, [(a, [-20.0, 55.0], 5200), (b, [-18.0, 56.0], 3900)],
      {"london": (W("p02", "London"), "LONDON"), "faslane": (W("p02", "submarine", 2), "FASLANE")},
      labels=[L([-25.0, 63.0], "FOUR PLACES, ONE CLOCK", a + 0.2, YELLOW)])
a, b = b, S("p03")
board("o-all", a, b, [(a, [-30.0, 55.0], 6000), (W("p02", "North"), BOARD_C, 10400), (b, BOARD_C, 11200)],
      {"london": (a, "LONDON"), "faslane": (a, "FASLANE"), "minot": (W("p02", "missile", 2), "MINOT"),
       "washington": (W("p02", "Washington"), "WASHINGTON")})
a, b = b, W("p03", "Watch")
G("o-back", a, b, [(72, -20, 620), (70, 30, 800)],
  markers=[D(NWSEA, None, AMBER, "FIRST MISSILE", "sub", 7)],
  arcs=[arc(NWSEA, SHIPS, a - 1.0, a + 1.5), arc(BARENTS, LONDON, a + 0.6, a + 9.0), arc(DOMB, DC, W("p03", "how"), a + 11.0),
        arc(UZHUR, BANGOR, W("p03", "follows"), a + 12.0), arc(MINOT, MOSCOW, W("p03", "anyone"), a + 13.0, BLUE)])
a, b = b, round(S("p04") - 0.6, 3)
board("o-clocks", a, b, [(BOARD_C, 11000), (BOARD_C, 9800)],
      {"london": (a, "LONDON: ? MIN"), "faslane": (W("p03", "each"), "FASLANE: ? MIN"),
       "minot": (W("p03", "different"), "MINOT: ? MIN"), "washington": (W("p03", "number"), "WASHINGTON: ? MIN")})

# ================================================================== CHAPTER 01 [REAL DATA]
_, a = chapter("c1-card", "p04", 1, "The forces tonight", "REAL DATA")
b = W("p04", "No")
R("p04-uk", a, b, [(a, [0.0, 50.0], 2000), (b, [1.0, 49.5], 1400)], "REAL DATA", highlight=[HL_UK, HL_FR],
  countryLabels=[{"iso": UK, "text": "BRITAIN", "color": BLUE}, {"iso": FRANCE, "text": "FRANCE", "color": BLUE}],
  lines=[line([-0.5, 52.4], [3.0, 47.0], W("p04", "Typhoon"), W("p04", "Typhoon") + 2.5, BLUE, 3, True)],
  labels=[L([-6.0, 52.8], "OCTOBER 2026", a + 0.3, YELLOW), L([4.5, 50.3], "TYPHOONS JOIN A REHEARSAL", W("p04", "joined"))],
  source="UK government, 10 Nov 2026; SOFREP")
a, b = b, S("p05")
R("p04-none", a, b, [(a, [2.0, 47.5], 1700), (b, [-1.0, 50.5], 2100)], "REAL DATA", highlight=[HL_UK, HL_FR],
  countryLabels=[{"iso": UK, "text": "BRITAIN", "color": BLUE}, {"iso": FRANCE, "text": "FRANCE", "color": BLUE}],
  lines=[line([-0.5, 52.4], [3.0, 47.0], a - 3, a - 2, BLUE, 3, True)],
  labels=[L([3.0, 47.0], "NO NUCLEAR WEAPONS ABOARD", a + 0.2, WHITE), L([-2.0, 49.8], "CLOSER TIES: WELCOMED", W("p04", "welcomed"), BLUE)],
  source="UK government, 10 Nov 2026; SOFREP")
a, b = b, W("p05", "Who")
G("p05-real", a, b, [(55, 30, 640), (52, -40, 640), (42, -75, 1700)], "REAL DATA",
  markers=[D(MOSCOW, W("p05", "weapons"), AMBER, "REAL WEAPONS", "target", 7), D(DC, W("p05", "flash"), RED, "WHITE HOUSE", "target", 7)])
a, b = b, S("p06")
board("p05-who", a, b, [(a, [-25.0, 55.0], 10800), (b, [-22.0, 55.0], 11800)],
      {"washington": (a + 0.1, "UNITED STATES"), "london": (W("p05", "fire"), "BRITAIN")}, "REAL DATA",
      highlight=[HL_US, HL_UK, HL_FR, HL_RU],
      cities=[D(MOSCOW, a + 0.5, AMBER, "RUSSIA: READY?", "target", 7), D([2.35, 48.85], W("p05", "not"), BLUE, "FRANCE", "target", 6)])
a, b = b, W("p06", "two")
G("p06-sipri", a, b, [(70, -40, 560), (72, 30, 620)], "REAL DATA", source="SIPRI Yearbook 2026",
  markers=[D([-100.0, 42.0], a + 0.4, BLUE, "UNITED STATES"), D([60.0, 58.0], a + 1.6, AMBER, "RUSSIA"),
           D([18.07, 59.33], W("p06", "Stockholm"), WHITE, "SIPRI, STOCKHOLM")])
a, b = b, W("p06", "warheads")
CARD("p06-count", "number", a, b, "REAL DATA", value="2,100+", countTo=2100, suffix="+", label="on high alert, on ballistic missiles", color=WHITE, source="SIPRI Yearbook 2026")
a, b = b, W("p06", "Independent")
G("p06-alert", a, b, [(80, -60, 560), (82, 0, 560)], "REAL DATA", source="SIPRI Yearbook 2026",
  markers=[D(MINOT, None, BLUE, "US SILOS", "base"), D(UZHUR, W("p06", "ballistic"), AMBER, "RUSSIAN SILOS", "base"),
           D([-122.7, 47.7], W("p06", "nearly"), BLUE, "US SUBMARINES", "sub"), D([33.3, 69.25], W("p06", "American"), AMBER, "RUSSIAN SUBS", "sub")])
a, b = b, W("p06", "each")
R("p06-us", a, b, [(a, [-98.0, 39.0], 6200), (b, [-98.0, 40.0], 4800)], "REAL DATA", highlight=[HL_US],
  source="Bulletin of the Atomic Scientists; SIPRI",
  labels=[L([-98.0, 47.0], "INDEPENDENT EXPERTS", a + 0.2, WHITE), L([-98.0, 38.0], "US: ABOUT 1,800 DEPLOYED", W("p06", "deployed"), BLUE)])
a, b = b, S("p07")
R("p06-ru", a, b, [(a, [80.0, 62.0], 8500), (b, [65.0, 58.0], 6800)], "REAL DATA", highlight=[HL_RU],
  source="Bulletin of the Atomic Scientists; SIPRI",
  labels=[L([90.0, 62.0], "RUSSIA: ABOUT 1,800", a + 0.3, AMBER), L([55.0, 52.0], "SMALLER WEAPONS: EXTRA", W("p06", "counting"), MUTED)])
a, b = b, W("p07", "In")
R("p07-uk", a, b, [(a, [-4.0, 55.5], 1800), (W("p07", "patrol"), [-8.0, 57.0], 1400), (b, [-8.0, 57.0], 1100)], "REAL DATA", highlight=[HL_UK],
  cities=[D(FASLANE, a + 0.4, BLUE, "FASLANE", "base"), D([-13.0, 57.5], W("p07", "patrol"), BLUE, "SUBMARINE (ANYWHERE)", "sub")],
  labels=[L([-4.0, 59.5], "BRITAIN IS DIFFERENT", a + 0.2, YELLOW), L([-9.0, 54.3], "SEVERAL DAYS' NOTICE TO FIRE", W("p07", "several"), WHITE)],
  source="UK government; NATO")
a, b = b, S("p08")
R("p07-fr", a, b, [(a, [2.0, 47.0], 1700), (b, [1.0, 47.5], 1200)], "REAL DATA", highlight=[HL_FR],
  cities=[D([2.35, 48.85], W("p07", "president") - 0.2, BLUE, "PARIS", "target")],
  labels=[L([2.0, 45.5], "THE PRESIDENT ALONE DECIDES", W("p07", "alone") - 0.3, WHITE)], source="French presidency; Arms Control Association")
a, b = b, round(S("p09") - 0.6, 3)
G("p08-ask", a, b, [(75, 0, 700), (80, -60, 850)], "REAL DATA",
  markers=[D(MOSCOW, a + 0.1, AMBER, "MOSCOW"), D(DC, W("p08", "warning"), BLUE, "WASHINGTON")],
  arcs=[arc(DOMB, DC, W("p08", "warning"), b + 6.0, AMBER)], caption="How long does anyone have?")

# ================================================================== CHAPTER 02 [REAL HISTORY]
_, a = chapter("c2-card", "p09", 2, "How close, how fast", "REAL HISTORY")
b = W("p09", "Nothing")
R("p09-able", a, b, [(a, [8.0, 50.0], 4200), (b, [11.0, 51.0], 2800)], "REAL HISTORY", highlight=NATO_83 + [HL_RU],
  labels=[L([4.0, 56.0], "NOVEMBER 1983", a + 0.2, YELLOW), L([8.0, 49.0], "NATO COMMAND EXERCISE", W("p09", "command"), BLUE),
          L([3.0, 45.0], "REHEARSED NUCLEAR RELEASE", W("p09", "release"), WHITE)], source="National Security Archive")
a, b = b, W("p09", "one", 1)
R("p09-fired", a, b, [(a, [18.0, 53.0], 4600), (b, [16.0, 52.0], 3400)], "REAL HISTORY", highlight=NATO_83 + [HL_RU],
  legend=[{"text": "Soviet side", "color": AMBER}, {"text": "NATO", "color": BLUE}],
  zones=[zone(EAST_DE)],
  labels=[L([9.0, 50.0], "NOTHING WAS FIRED", a + 0.2, WHITE), L([22.0, 57.0], "A LATER US AIR FORCE MEMO", W("p09", "later"), MUTED)],
  source="National Security Archive; US Air Force memo")
a, b = b, S("p10")
UNITS = [[12.5, 53.2], [13.0, 52.0], [11.9, 51.4], [13.6, 51.3], [12.2, 53.4]]
R("p09-east", a, b, [(a, [15.0, 52.5], 3200), (W("p09", "load"), [14.0, 52.0], 2300), (b, [14.0, 52.0], 2000)], "REAL HISTORY",
  highlight=NATO_83 + [HL_RU], zones=[zone(EAST_DE)], legend=[{"text": "Soviet units (positions illustrative)", "color": AMBER}],
  cities=[D(q, W("p09", "Soviet") + 0.25 * i, AMBER, None, "base", 7) for i, q in enumerate(UNITS)],
  labels=[L([12.6, 54.3], "EAST GERMANY", a + 0.2, AMBER), L([9.0, 52.3], "SOVIET FIGHTER-BOMBERS", W("p09", "Soviet"), AMBER),
          L([18.0, 51.0], "ONE SQUADRON PER REGIMENT", W("p09", "regiment"), WHITE), L([12.3, 49.6], "READY IN 30 MINUTES", W("p09", "thirty"), YELLOW)],
  source="National Security Archive")
a, b = b, W("p10", "Historians")
R("p10-hold", a, b, [(a, [12.0, 52.0], 3800), (b, [11.0, 51.0], 2700)], "REAL HISTORY", highlight=NATO_83 + [HL_RU],
  zones=[zone(EAST_DE)], legend=[{"text": "Soviet side", "color": AMBER}, {"text": "NATO", "color": BLUE}],
  labels=[L([8.7, 50.1], "US INTELLIGENCE CHIEF", a + 0.3, BLUE), L([8.7, 48.8], "DO NOT RAISE THE ALERT", W("p10", "against"), WHITE)],
  source="National Security Archive")
a, b = b, round(W("p11", "earlier") + 0.21, 3)
GS("p10-disagree", a, W("p10", "story") - 0.2, b, [(52, 20, 900), (60, 40, 700)], "In our story, no one holds still like that.",
   tag="REAL HISTORY", highlight=[HL_RU, hl(GERMANY, BLUE)],
   markers=[D(MOSCOW, a + 0.2, AMBER, "HOW CLOSE? DISPUTED")])
a, b = b, W("p11", "Other")
CARD("p11-radar", "radar", a, b, "REAL HISTORY", title="US WARNING SCREENS, 1979", tracks=14,
     lines=[{"k": "SOURCE", "v": "TEST SOFTWARE"}, {"k": "SHOWS", "v": "SOVIET ATTACK"}], footer="SIMULATED DATA ON LIVE SCREENS",
     source="National Security Archive; NORAD accounts")
a, b = b, S("p12")
R("p11-dropped", a, b, [(a, [-100.0, 45.0], 6500), (W("p11", "clock"), [-95.0, 45.0], 5000), (b, [-95.0, 46.0], 4300)], "REAL HISTORY", highlight=[HL_US],
  cities=[D([-104.8, 38.74], a + 0.2, BLUE, "NORAD", "base")],
  labels=[L([-100.0, 52.0], "OTHER SYSTEMS: NO LAUNCHES", a + 0.4, WHITE), L([-100.0, 41.0], "ALARM DROPPED", W("p11", "dropped"), BLUE),
          L([-90.0, 33.0], "ON OUR CLOCK, THEY AGREE", W("p11", "agree"), YELLOW)], source="National Security Archive")
a, b = b, W("p12", "One")
G("p12-land", a, b, [(75, 20, 640), (78, -70, 760)], "REAL HISTORY",
  markers=[D(DOMB, None, AMBER, "RUSSIAN SILO", "base"), D(DC, a + 1.0, BLUE, "WASHINGTON", "target")],
  arcs=[arc(DOMB, DC, a + 0.1, b + 0.2)], source="Analyst estimates; see description", caption="From a land silo: about 30 minutes")
a, b = b, W("p12", "Analysts")
G("p12-sub", a, b, [(40, -60, 900), (38, -68, 1300)], "REAL HISTORY",
  markers=[D([-58.0, 36.0], a + 0.1, AMBER, "SUBMARINE CLOSE BY", "sub"), D(DC, None, BLUE, "WASHINGTON", "target")],
  caption="From a submarine close by: maybe half that",
  arcs=[arc([-58.0, 36.0], DC, W("p12", "fired"), b, AMBER, 0.08)], source="Analyst estimates; see description")
a, b = b, W("p12", "So")
CARD("p12-bars", "bars", a, b, "REAL HISTORY", title="Minutes to decide", sub="approximate, one missile to Washington",
     bars=[{"label": "Flight, silo in Russia", "value": 30, "display": "~30 min", "color": AMBER},
           {"label": "Flight, submarine close by", "value": 15, "display": "~15 min", "color": AMBER},
           {"label": "President's decision", "value": 10, "display": "under 10 min", "color": BLUE}],
     source="Analyst estimates; see description")
a, b = b, round(S("p13") - 0.6, 3)
R("p12-start", a, b, [(a, [20.0, 62.0], 6000), (b, [15.0, 66.0], 3800)], "REAL HISTORY", highlight=[HL_RU],
  labels=[L([12.0, 67.0], "WHAT STARTS THE CLOCK?", a + 0.1, YELLOW)])

# ================================================================== CHAPTER 03: THE TRIGGER
_, a = chapter("c3-card", "p13", 3, "The trigger", "SIMULATION")
b = W("p13", "Weeks")
R("p13-war", a, b, [(a, [20.0, 55.0], 4600), (b, [24.0, 56.0], 3400)], highlight=NATO_ISO + [HL_RU], legend=LEG,
  countryLabels=[{"iso": RUSSIA, "text": "RUSSIA", "color": AMBER}],
  labels=[L([12.0, 50.0], "CONVENTIONAL WAR (SIM)", a + 0.2, WHITE), L([22.0, 62.0], "CAUSE: NEVER NAMED", W("p13", "never"), MUTED)])
a, b = b, S("p14")
R("p13-ready", a, b, [(a, [-2.0, 52.0], 2600), (W("p13", "submarines"), [-10.0, 52.0], 2900), (b, [-6.0, 53.0], 2200)], highlight=[HL_UK, HL_FR],
  cities=[D(FASLANE, a + 0.2, BLUE, "FASLANE", "base"), D(ILELONGUE, W("p13", "France"), BLUE, "ÎLE LONGUE", "base")],
  labels=[L([-4.0, 59.0], "WEEKS EARLIER, IN THIS STORY", a + 0.3, YELLOW), L([-12.0, 52.0], "SUBMARINE READINESS RAISED", W("p13", "raised"), BLUE),
          L([-10.0, 48.0], "NOT TODAY'S POSTURE", W("p13", "not"), MUTED)])
a, b = b, W("p14", "A", 1)
board("p14-zero", a, b, [(a, BOARD_C, 10400), (b, [-42.0, 52.0], 9200)],
      {"washington": (a + 0.2, "WASHINGTON 18:00"), "london": (W("p14", "eleven"), "LONDON 23:00")},
      highlight=[HL_US, HL_UK, HL_RU], labels=[L([-30.0, 66.0], "MINUTE ZERO", W("p14", "zero"), YELLOW)])
a, b = b, W("p14", "of")
R("p14-fire", a, b, [(a, [20.0, 66.0], 2500), (b, [17.0, 67.0], 2100)], highlight=[HL_RU, hl(NORWAY, BLUE)], legend=LEG,
  cities=[D(NWSEA, a + 0.2, AMBER, "RUSSIAN SUBMARINE", "sub", 11)],
  lines=[line(NWSEA, SHIPS, W("p14", "fires"), W("p14", "fires") + 10.0, AMBER, 5)],
  countryLabels=[{"iso": RUSSIA, "text": "RUSSIA", "color": AMBER}],
  labels=[L([22.0, 63.0], "ONE CRUISE MISSILE", W("p14", "cruise"), WHITE), L([12.0, 63.0], "NORWAY", a + 1.2, BLUE)])
a, b = b, S("p15")
R("p14-family", a, b, [(a, [17.0, 67.5], 2100), (W("p14", "Ours"), [15.0, 68.0], 1900), (b, [13.0, 68.3], 1800)], highlight=[HL_RU, hl(NORWAY, BLUE)], legend=LEG,
  cities=[D(NWSEA, None, AMBER, "RUSSIAN SUBMARINE", "sub", 11)], lines=[line(NWSEA, SHIPS, W("p14", "fires"), W("p14", "fires") + 10.0, AMBER, 5)],
  labels=[L(off(NWSEA, 100, 260), "CAN CARRY A NUCLEAR WARHEAD", W("p14", "able"), WHITE), L(off(SHIPS, 40, -260), "OURS: A SMALL ONE", W("p14", "Ours"), YELLOW)],
  source="Kalibr family: see description")
a, b = b, W("p15", "At")
FLEET = [{"path": [off(SHIPS, -30, -10), off(SHIPS, 4, 0)], "t0": a, "t1": b + 3, "kind": "ally", "size": 16},
         {"path": [off(SHIPS, -38, 14), off(SHIPS, -6, 18)], "t0": a, "t1": b + 3, "kind": "ally", "size": 16},
         {"path": [off(SHIPS, -44, -30), off(SHIPS, -12, -24)], "t0": a, "t1": b + 3, "kind": "ally", "size": 16}]
R("p15-ships", a, b, [(a, [13.0, 68.3], 2000), (b, [11.0, 68.4], 1800)], highlight=[HL_RU, hl(NORWAY, BLUE)], legend=LEG,
  ships=FLEET, cities=[D(SHIPS, None, BLUE, None, "ring", 14)],
  labels=[L(off(SHIPS, -120, 90), "NATO WARSHIPS", a, BLUE), L(off(SHIPS, 0, -200), "FAR OUT AT SEA", W("p15", "far") - 0.6, MUTED)])
a, b = b, S("p16")
FB = W("p15", "bursts")
R("p15-burst", a, b, [(a, [8.1, 68.48], 260), (FB + 2.0, [8.0, 68.5], 215), (b, [8.0, 68.5], 240)], highlight=[],
  ships=[{"path": [off(SHIPS, -26, -9), off(SHIPS, -8, -4)], "t0": a, "t1": b, "kind": "ally", "size": 16},
         {"path": [off(SHIPS, -30, 14), off(SHIPS, -13, 16)], "t0": a, "t1": b, "kind": "ally", "size": 16},
         {"path": [off(SHIPS, -34, -26), off(SHIPS, -15, -22)], "t0": a, "t1": b, "kind": "ally", "size": 16}],
  burst={"at": SHIPS, "t": FB, "km": 3, "fade": 14},
  rings=[{"at": SHIPS, "km": 4, "color": RED, "t": FB + 0.3, "dashed": False}],
  labels=[L(off(SHIPS, -34, -5), "NATO WARSHIPS", a + 0.1, BLUE), L(off(SHIPS, 0, 34), "MINUTE 9", a + 0.1, YELLOW), L(off(SHIPS, 45, 12), "1ST NUCLEAR BURST (SIM)", FB + 0.6, RED),
          L(off(SHIPS, 45, -10), "SEVERE BLAST: 4 KM", FB + 1.4, WHITE), L(off(SHIPS, 0, -38), "FIRST SINCE NAGASAKI", W("p15", "first"), WHITE)])
a, b = b, W("p16", "Its")
G("p16-answer", a, b, [(68, -30, 900), (74, 5, 1100)],
  caption="Minute 18",
  markers=[D(USSUB, a + 0.3, BLUE, "US SUBMARINE", "sub"),
           D(OLENYA, W("p16", "Trident"), BLUE, "TARGET", "target")],
  arcs=[arc(USSUB, OLENYA, W("p16", "answers"), W("p20", "reaches"), BLUE, 0.14, 4)])
a, b = b, S("p17")
R("p16-olenya", a, b, [(a, [30.0, 67.5], 2000), (W("p16", "meant"), [32.0, 68.0], 1100), (b, [28.0, 68.0], 2200)], highlight=[HL_RU],
  cities=[D(OLENYA, W("p16", "Olenya"), BLUE, "OLENYA BOMBER BASE", "target")],
  lines=[line(USSUB, OLENYA, a - 7.0, W("p20", "reaches"), BLUE, 3, True)],
  labels=[L([36.0, 66.5], "KOLA PENINSULA", W("p16", "Kola"), AMBER), L([25.0, 70.3], "ONE ANSWER TO ONE STRIKE", W("p16", "answer"), WHITE)])
a, b = b, W("p17", "Its")
R("p17-russia", a, b, [(a, [30.0, 66.0], 3800), (b, [42.0, 62.0], 5200)], highlight=[HL_RU],
  cities=[D(MOSCOW, a + 0.2, AMBER, "MOSCOW", "target"), D(OLENYA, None, BLUE, None, "target")],
  lines=[line(USSUB, OLENYA, a - 22.0, W("p20", "reaches"), BLUE, 4)],
  labels=[L([14.0, 66.0], "ONE BALLISTIC MISSILE SEEN", W("p17", "ballistic") - 0.1, BLUE), L([30.0, 58.0], "ONE WARHEAD? OR MANY?", W("p17", "carries"), YELLOW)])
a, b = b, S("p18")
GS("p17-doctrine", a, W("p17", "reliable") + 0.2, b, [(62, 50, 900), (58, 80, 720)], "On reliable data. It does not require it.",
   highlight=[HL_RU], source="Russia's 2024 nuclear doctrine; CRS",
   markers=[D(MOSCOW, a + 0.1, AMBER, "DOCTRINE: PERMITS USE")])
a, b = b, W("p18", "Russia")
G("p18-wait", a, b, [(70, 20, 760), (68, 50, 900)], highlight=[HL_RU],
  caption="Minute 24",
  markers=[D(MOSCOW, None, AMBER, "MOSCOW"),
           D(OLENYA, W("p18", "American"), BLUE, "US WARHEAD IN FLIGHT", "target")],
  arcs=[arc(USSUB, OLENYA, a - 29.0, W("p20", "reaches"), BLUE, 0.14, 4)])
a, b = b, W("p18", "So")
G("p18-launch", a, b, [(78, 40, 700), (84, 20, 560), (85, -30, 540)],
  caption="Russia's first wave: our choice, not a prediction",
  arcs=[arc(BARENTS, LONDON, a + 0.1, a + 24.0), arc(BARENTS, FASLANE, a + 0.3, a + 23.0), arc(DOMB, DC, a + 0.6, a + 30.0),
        arc(DOMB, MINOT, a + 0.9, a + 31.0), arc(NOVOS, WARREN, a + 1.2, a + 32.0), arc(UZHUR, MALMSTROM, a + 1.5, a + 30.0),
        arc(KOZELSK, OFFUTT, a + 1.8, a + 31.0)])
a, b = b, round(S("p19") - 0.6, 3)
board("p18-first", a, b, [(BOARD_C, 11000), (BOARD_C, 9800)],
      {"london": (a, "LONDON?"), "faslane": (a, "FASLANE?"), "minot": (a, "MINOT?"), "washington": (a, "WASHINGTON?")},
      highlight=[HL_US, HL_UK, HL_RU])

# ================================================================== CHAPTER 04: MINUTE BY MINUTE
_, a = chapter("c4-card", "p19", 4, "Minute by minute", "SIMULATION")
b = W("p19", "The", 2)
G("p19-launch", a, b, [(74, 30, 800), (86, 10, 640)],
  markers=[D(BARENTS, None, AMBER, "BARENTS SEA", "sub"), D([75.0, 58.0], W("p19", "fields"), AMBER, "MISSILE FIELDS", "base"),
           D(LONDON, W("p19", "Europe"), WHITE, "EUROPE", "target"), D([-100.0, 45.0], W("p19", "America") - 0.4, WHITE, "AMERICA", "target")],
  arcs=[arc(BARENTS, LONDON, a - 6, a + 13), arc(BARENTS, FASLANE, a - 6, a + 12), arc(BARENTS, ILELONGUE, a - 6, a + 14),
        arc(DOMB, DC, a - 8, a + 30), arc(DOMB, MINOT, a - 8, a + 30), arc(NOVOS, WARREN, a - 8, a + 32), arc(UZHUR, MALMSTROM, a - 8, a + 30)])
a, b = b, W("p19", "American", 1)
CARD("p19-flights", "bars", a, b, "SIMULATION", title="Flight time on one clock", sub="minutes, scenario engine estimates",
     bars=[{"label": "Barents Sea to Europe", "value": 13, "display": "11 to 13", "color": AMBER},
           {"label": "Russian silos to America", "value": 28, "display": "25 to 28", "color": AMBER}])
a, b = b, S("p20")
G("p19-long", a, b, [(80, -10, 620), (84, -60, 700)],
  markers=[D([-100.0, 45.0], None, WHITE, "AMERICA", "target"), D([-60.0, 75.0], W("p19", "twenty-five"), YELLOW, "25 TO 28 MINUTES")],
  arcs=[arc(DOMB, DC, a - 18, a + 17), arc(DOMB, MINOT, a - 18, a + 18), arc(NOVOS, WARREN, a - 18, a + 19), arc(UZHUR, MALMSTROM, a - 18, a + 17)])
a, b = b, W("p20", "The", 3)
R("p20-olenya", a, b, [(a, [28.0, 68.0], 2200), (b, [31.0, 68.2], 1300)], highlight=[HL_RU, hl(NORWAY, BLUE)],
  cities=[D(OLENYA, None, BLUE, "OLENYA", "target")], lines=[line(USSUB, OLENYA, a - 30, W("p20", "reaches"), BLUE, 4)],
  burst={"at": OLENYA, "t": W("p20", "reaches"), "km": 16, "fade": 5},
  labels=[L(off(OLENYA, 0, 110), "MINUTE 28 AND A HALF", a + 0.2, YELLOW), L(off(OLENYA, -20, -120), "CHANGES NOTHING", W("p20", "nothing"), WHITE)])
a, b = b, S("p21")
G("p20-wider", a, b, [(82, 30, 620), (88, -40, 560)],
  caption="The wider war is already in the air",
  markers=[D([33.0, 68.0], None, MUTED, "ONE ANSWER")],
  arcs=[arc(BARENTS, LONDON, a - 18, a + 16), arc(BARENTS, FASLANE, a - 18, a + 15), arc(DOMB, DC, a - 18, a + 26),
        arc(DOMB, MINOT, a - 18, a + 25), arc(NOVOS, WARREN, a - 18, a + 27), arc(UZHUR, MALMSTROM, a - 18, a + 25),
        arc(KOZELSK, OFFUTT, a - 18, a + 26)])
a, b = b, W("p21", "The", 2)
C("p21-brief", a, b, "washington", DC, [(a, off(DC, -1.0, -1.0), 16.0), (W("p21", "president"), DC, 7.0), (b, DC, 5.0)],
  sites=[site(DC, None, BLUE), site([-77.009, 38.8899], a + 1.0, MUTED)],
  labels=[L(off(DC, -0.2, 0.7), "MINUTE 33: PRESIDENT BRIEFED", W("p21", "president"), WHITE),
          L(off(DC, -2.0, -1.4), "ONE OFFICER'S TIMELINE", a + 1.2, MUTED), L([-77.009, 38.8899], "THE CAPITOL", a + 1.0, MUTED)],
  source="Bruce Blair, 2019 (one former launch officer)")
a, b = b, S("p22")
R("p21-europe", a, b, [(a, [10.0, 62.0], 4600), (b, [6.0, 57.0], 4000)], highlight=[HL_UK, HL_FR, HL_RU],
  cities=[D(LONDON, None, WHITE, "LONDON", "target"), D(FASLANE, None, WHITE, "FASLANE", "target")],
  lines=[line(BARENTS, LONDON, a - 10, a + 9, AMBER, 4), line(BARENTS, FASLANE, a - 10, a + 8, AMBER, 4)],
  labels=[L([14.0, 60.0], "ABOUT 2 MINUTES OUT", W("p21", "two"), YELLOW)])

# ---- Short 1 (p22 to p23): London is hit first
a, b = S("p22"), W("p22", "So")
R("s1-hook", a, b, [(a, [6.0, 59.5], 4300), (b, [0.0, 57.5], 3100)], highlight=[HL_UK, HL_RU],
  cities=[D(LONDON, None, WHITE, "LONDON", "target", 9), D(FASLANE, None, WHITE, "FASLANE", "target", 9), D(BARENTS, None, AMBER, "BARENTS SEA", "sub", 9)],
  lines=[line(BARENTS, LONDON, a - 11, a + 14, AMBER, 6), line(BARENTS, FASLANE, a - 11, a + 13, AMBER, 6)],
  labels=[L([-17.0, 53.0], "US LAND MISSILES: NOT YET", W("p22", "before"), BLUE)])
a, b = b, W("p22", "Faslane")
R("s1-who", a, b, [(a, [0.0, 56.0], 2400), (b, [-3.0, 54.0], 1700)], highlight=[HL_UK, HL_FR],
  cities=[D(LONDON, None, WHITE, "LONDON", "target"), D(FASLANE, None, WHITE, "FASLANE", "target")],
  lines=[line(BARENTS, LONDON, a - 16, a + 8, AMBER, 5), line(BARENTS, FASLANE, a - 16, a + 7, AMBER, 5)],
  labels=[L([4.0, 57.0], "WHO ANSWERS FOR EUROPE?", a + 0.2, YELLOW), L([3.0, 49.0], "HOW FAST?", W("p22", "fast"), YELLOW)])
a, b = b, W("p22", "is", 2)
R("s1-clyde", a, b, [(a, [-4.6, 56.0], 800), (b, [-4.8, 56.05], 300)], highlight=[HL_UK],
  cities=[D(FASLANE, None, WHITE, "FASLANE", "target", 9), D([-4.25, 55.86], W("p22", "Glasgow") - 0.6, MUTED, "GLASGOW")],
  lines=[line(BARENTS, FASLANE, a - 30, b + 0.1, AMBER, 6)],
  labels=[L(off(FASLANE, 0, 40), "SUBMARINE BASE", W("p22", "submarine"), WHITE)])
a, b = b, W("p22", "and", 2)
FF = W("p22", "struck")
C("s1-faslane", a, b, "faslane", FASLANE, [(a, FASLANE, 9.0), (a + 1.5, FASLANE, 20.0), (b, FASLANE, 26.0)],
  rings=[(FF + 0.2, 0.48, "Fireball", WHITE, 300), (FF + 0.9, 2.5, "Homes fall", RED, 60), (FF + 1.5, 6.8, "Glass breaks", YELLOW, 120)],
  flashT=FF, labels=[L(off(FASLANE, -1.5, 1.2), "FASLANE, MINUTE 35", FF + 0.5, WHITE)])
a, b = b, W("p22", "By")
FL2 = W("p22", "London", 2) + 0.3
C("s1-london", a, b, "london", LONDON, [(a, LONDON, 14.0), (FL2 + 1.5, LONDON, 26.0), (b, LONDON, 34.0)],
  rings=[(FL2 + 0.3, 0.38, "Fireball", WHITE, 300), (FL2 + 0.7, 3.1, "Homes fall", RED, 60), (FL2 + 1.2, 8.5, "Glass breaks", YELLOW, 120)],
  flashT=FL2, labels=[L(off(LONDON, -3.0, 2.0), "LONDON, WITHIN A MINUTE", FL2 + 0.3, WHITE)])
a, b = b, S("p23")
EU = [("VOLKEL", "eu-volkel"), ("BRUSSELS", "eu-brussels"), ("BÜCHEL", "eu-buchel"), ("AVIANO", "eu-aviano")]
R("s1-europe", a, b, [(a, [5.0, 51.0], 1500), (W("p22", "Italy"), [8.0, 48.5], 2100), (b, [7.0, 49.0], 1900)], highlight=[hl(i, BLUE) for i in (GERMANY, "056", "528", "380")],
  cities=[D(at(k), t, RED, n, "target", 7) for (n, k), t in zip(EU, [a + 0.3, W("p22", "Brussels"), a + 2.6, W("p22", "Italy")])],
  labels=[L([11.0, 54.0], "MINUTE 37", a + 0.2, YELLOW)])
a, b = S("p23"), W("p23", "But")
FI = W("p23", "France's") + 0.7
R("s1-brest", a, b, [(a, [-4.0, 48.4], 900), (b, [-4.3, 48.3], 420)], highlight=[HL_FR],
  cities=[D(ILELONGUE, None, WHITE, "ÎLE LONGUE", "target", 9)], burst={"at": ILELONGUE, "t": FI, "km": 7, "fade": 4},
  labels=[L(off(ILELONGUE, 30, 70), "FRENCH SUBMARINE BASE", a + 0.3, WHITE)])
a, b = b, W("p23", "It", 1)
R("s1-rehook", a, b, [(a, [-12.0, 55.0], 4000), (W("p23", "order"), [-12.0, 54.0], 2800), (b, [-14.0, 53.0], 2300)], highlight=[HL_UK],
  cities=[D(UKSUB, a + 0.2, BLUE, "BRITISH SUBMARINE (SIM)", "sub", 9), D(LONDON, None, RED, "LONDON", "target")],
  lines=[line(LONDON, UKSUB, W("p23", "order"), W("p23", "order") + 1.6, WHITE, 2, True)],
  labels=[L([-22.0, 61.0], "READINESS ALREADY RAISED", W("p23", "readiness"), BLUE), L([-12.0, 50.0], "ORDER GIVEN BEFORE LONDON HIT", W("p23", "given"), YELLOW)])
a, b = b, W("p23", "In", 2)
G("s1-fire", a, b, [(58, -20, 900), (62, 0, 700)],
  markers=[D(UKSUB, None, BLUE, "BRITAIN: MINUTE 45", "sub"), D(FRSUB, W("p23", "French"), BLUE, "FRANCE", "sub")],
  arcs=[arc(UKSUB, MOSCOW, W("p23", "fires"), a + 12.0, BLUE, 0.16, 5), arc(FRSUB, STPETE, W("p23", "French"), a + 11.5, BLUE, 0.16, 5)])
a, b = b, S("p24")
G("s1-reward", a, b, [(66, 15, 850), (62, 32, 1250)], highlight=[HL_RU],
  markers=[D(MOSCOW, None, WHITE, "MOSCOW", "target"), D(STPETE, None, WHITE, "ST PETERSBURG", "target")],
  caption="About 12 minutes to Russia",
  arcs=[arc(UKSUB, MOSCOW, a - 4.0, a + 6.0, BLUE, 0.16, 5), arc(FRSUB, STPETE, a - 4.0, a + 5.6, BLUE, 0.16, 5)])

a, b = S("p24"), W("p24", "The")
R("p24-silos", a, b, [(a, [-105.0, 46.0], 2600), (b, [-106.0, 48.0], 3200)], highlight=[HL_US],
  cities=[D(p, None, BLUE, n, "base", 8) for n, p in FIELDS],
  lines=[line(p, off(p, -150, 1500), W("p24", "leave") - 0.4 + i * 0.4, b + 2, BLUE, 4) for i, (_, p) in enumerate(FIELDS)],
  labels=[L([-106.0, 38.0], "MINUTE 46: MISSILES LEAVE", a + 0.3, YELLOW)])
a, b = b, W("p24", "Those")
C("p24-order", a, b, "washington", DC, [(off(DC, 0, 0), 6.0), (off(DC, -1.0, -0.5), 14.0)], sites=[site(DC, None, BLUE)],
  labels=[L(off(DC, 0, 0.7), "ORDER: A FEW MINUTES EARLIER", a + 0.2, WHITE), L(off(DC, 0.4, -1.4), "DECISION: UNDER 10 MINUTES", W("p24", "decision"), YELLOW)],
  source="Bruce Blair, 2019; analyst estimates")
a, b = b, S("p25")
G("p24-pole", a, b, [(70, -100, 800), (86, -60, 640)], markers=[D([-101.0, 70.0], a + 0.2, BLUE, "OVER THE POLE")],
  arcs=[arc(MINOT, UZHUR, a - 4, a + 16, BLUE, 0.2, 4), arc(MALMSTROM, NOVOS, a - 4, a + 17, BLUE, 0.2, 4), arc(WARREN, KOZELSK, a - 4, a + 18, BLUE, 0.2, 4)])

# ---- Short 3 (p25 to p26): the silos
a, b = S("p25"), W("p25", "Will")
G("s3-hook", a, b, [(62, -102, 950), (52, -104, 1500)], highlight=[HL_US],
  markers=[D(p, None, RED, n, "target", 9) for n, p in FIELDS],
  arcs=[arc(DOMB, MINOT, a - 16, a + 9, AMBER, 0.2, 5), arc(NOVOS, WARREN, a - 16, a + 10, AMBER, 0.2, 5), arc(UZHUR, MALMSTROM, a - 16, a + 9.5, AMBER, 0.2, 5)])
a, b = b, W("p25", "Three")
R("s3-inside", a, b, [(a, [-101.0, 43.0], 5600), (b, [-102.0, 43.0], 4900)], highlight=[HL_US],
  cities=[D(p, None, BLUE, n, "base", 9) for n, p in FIELDS],
  labels=[L([-106.0, 42.6], "STILL INSIDE?", a + 0.2, YELLOW)])
a, b = b, W("p25", "Their")


def scatter(c, n=24, rx=130, ry=80, seed=1):
    out = []
    for i in range(n):
        r = math.sqrt((i + 0.5) / n)
        th = i * 2.39996 + seed
        out.append(off(c, rx * r * math.cos(th), ry * r * math.sin(th)))
    return out


SILO_LEG = [{"text": "US silo field (dots illustrative)", "color": BLUE}]
R("s3-fields", a, b, [(a, [-106.0, 45.0], 2500), (W("p25", "one"), [-107.0, 44.8], 2900), (b, [-106.0, 44.8], 2600)], highlight=[HL_US], legend=SILO_LEG,
  cities=[D(q, W("p25", "Montana") + i * 0.02 if n == "MONTANA" else (W("p25", "North") + i * 0.02 if n == "NORTH DAKOTA" else W("p25", "Wyoming") + i * 0.02), BLUE, None, "base", 4)
          for k, (n, p) in enumerate(FIELDS) for i, q in enumerate(scatter(p, seed=k))],
  labels=[L(off(MALMSTROM, 0, 150), "MONTANA: 150", W("p25", "Montana"), RED), L(off(MINOT, 0, 150), "NORTH DAKOTA: 150", W("p25", "North"), RED),
          L(off(WARREN, 0, -150), "WYOMING: 150", W("p25", "Wyoming"), RED), L([-98.0, 42.6], "WARHEADS PER FIELD (SIM)", W("p25", "fifty"), YELLOW)])
a, b = b, S("p26")
G("s3-flight", a, b, [(70, -100, 850), (60, -102, 1100)], highlight=[HL_US],
  markers=[D(MINOT, None, RED, "26 TO 28 MINUTES", "target", 9)],
  arcs=[arc(DOMB, MINOT, a - 22, a + 12, AMBER, 0.2, 5), arc(NOVOS, WARREN, a - 22, a + 13, AMBER, 0.2, 5), arc(UZHUR, MALMSTROM, a - 22, a + 12.5, AMBER, 0.2, 5)])
a, b = S("p26"), W("p26", "At")
C("s3-rehook", a, b, "minot", MINOT, [(a, MINOT, 70.0), (W("p26", "gone"), off(MINOT, 2, -6), 45.0), (b, off(MINOT, 2, -8), 38.0)],
  roadTone=1.8, sites=[site(MINOT, None, BLUE), site(MINOT_TOWN, a + 0.8, WHITE)],
  labels=[L(off(MINOT, -4, 3), "MINOT AIR FORCE BASE", a + 0.3, BLUE), L(MINOT_TOWN, "MINOT", a + 0.8, WHITE),
          L(off(MINOT, -18, -2), "GONE BEFORE THEY ARRIVE", W("p26", "gone"), YELLOW)],
  source="Timeline: Bruce Blair, 2019")
a, b = b, W("p26", "So")
R("s3-minot", a, b, [(a, [-97.0, 49.5], 3000), (W("p26", "warheads"), [-96.0, 50.0], 3400), (b, [-97.0, 49.5], 2900)], highlight=[HL_US], legend=SILO_LEG,
  cities=[D(q, None, BLUE, None, "base", 4) for q in scatter(MINOT, seed=1)],
  lines=[line(MINOT, off(MINOT, -60, 900), W("p26", "leave"), W("p26", "leave") + 2.0, BLUE, 5),
         line(off(MINOT, 500, 1000), MINOT, W("p26", "warheads") - 0.5, W("p26", "land") + 0.3, AMBER, 5)],
  labels=[L(off(MINOT, -520, 250), "LEAVE: MINUTE 46", W("p26", "leave"), BLUE), L(off(MINOT, 520, -120), "LAND: JUST BEFORE 51", W("p26", "land"), AMBER)])
a, b = b, W("p26", "The", 5)
C("s3-empty", a, b, "minot", MINOT, [(off(MINOT, 0, 0), 26.0), (MINOT, 14.0)], roadTone=1.8, sites=[site(MINOT, None, MUTED)],
  labels=[L(off(MINOT, 0, 1.8), "SILOS EMPTY ABOUT 5 MINUTES", W("p26", "empty"), YELLOW)])
a, b = b, S("p27")
FM = a + 0.1
R("s3-burst", a, b, [(a, [-101.36, 48.6], 400), (b, [-101.36, 48.55], 470)], highlight=[HL_US], burst={"at": MINOT, "t": FM, "km": 24, "fade": 9},
  legend=[{"text": "Rings illustrative, not computed", "color": RED}],
  countryLabels=[],
  lines=[line(off(MINOT, 40 * i, 420), off(MINOT, 30 * i, 20 * i), FM - 3, FM, AMBER, 3) for i in (-2, 0, 2)],
  cities=[D(off(MINOT, 0, 0), None, BLUE, "MINOT FIELD", "base", 8)],
  rings=[{"at": q, "km": 7, "color": RED, "t": FM + 0.8 + i * 0.12, "dashed": False} for i, q in enumerate(scatter(MINOT, 14, seed=1))],
  labels=[L(off(MINOT, -130, 70), "GROUND BURSTS", a + 0.2, WHITE), L(off(MINOT, 60, -90), "HEAVY LOCAL FALLOUT", W("p26", "heavy"), ORANGE)])

a, b = S("p27"), W("p27", "Then")
GS("p27-bases", a, W("p27", "forty-nine"), b, [(52, -105, 900), (47, -96, 850)], "Minutes 49 to 51", highlight=[HL_US],
   markers=[D(BANGOR, W("p27", "Bangor"), RED, "BANGOR", "target"), D(KINGSBAY, W("p27", "Kings"), RED, "KINGS BAY", "target"),
            D(OFFUTT, W("p27", "Offutt"), RED, "OFFUTT", "target")],
   flashes=[flash(BANGOR, W("p27", "Bangor") + 0.4), flash(KINGSBAY, W("p27", "Kings") + 0.4), flash(OFFUTT, W("p27", "Offutt") + 0.4),
            flash(MINOT, W("p27", "forty-nine"), 34), flash(MALMSTROM, W("p27", "forty-nine") + 0.4, 34), flash(WARREN, W("p27", "fifty-one"), 34)],
   arcs=[arc(UZHUR, BANGOR, a - 24, W("p27", "Bangor") + 0.4), arc(KOZELSK, KINGSBAY, a - 24, W("p27", "Kings") + 0.4),
         arc(KOZELSK, OFFUTT, a - 24, W("p27", "Offutt") + 0.4)])
FW = W("p27", "reaches")
a, b = b, FW - 0.05
G("p27-incoming", a, b, [(52, -60, 900), (40, -76, 2100)], highlight=[HL_US],
  caption="Minute 51.8", markers=[D(DC, None, RED, "WASHINGTON", "target", 9)],
  arcs=[arc(DOMB, DC, a - 24, FW + 0.1, AMBER, 0.2, 5)])
a, b = b, S("p28")
C("p27-flash", a, b, "washington", DC, [(a, DC, 16.0), (b, DC, 36.0)],
  rings=[(a + 0.3, 0.86, "Fireball", WHITE, 300), (a + 0.9, 6.2, "Homes fall", RED, 55)], flashT=a + 0.05,
  labels=[L(off(DC, -3, 2), "WASHINGTON", a + 0.3, WHITE)])
a, b = S("p28"), W("p28", "Moscow", 1)
R("p28-reply", a, b, [(a, [30.0, 58.0], 3400), (W("p28", "Saint"), [33.0, 57.8], 2300), (b, [33.0, 57.6], 2400)], highlight=[HL_RU],
  cities=[D(STPETE, W("p28", "Saint"), WHITE, "ST PETERSBURG", "target"), D(MOSCOW, W("p28", "Moscow's"), WHITE, "MOSCOW", "target")],
  lines=[line(UKSUB, MOSCOW, a - 8, W("p28", "arrive") + 0.5, BLUE, 4), line(FRSUB, STPETE, a - 8, W("p28", "arrive"), BLUE, 4)],
  labels=[L([24.0, 62.5], "MINUTE 57", a + 0.2, YELLOW), L([26.0, 53.0], "FRENCH AND BRITISH WARHEADS", W("p28", "French"), BLUE)],
  flashes=[])
a, b = b, S("p29")
C("p28-moscow", a, b, "moscow-wide", MOSCOW, [(a, MOSCOW, 80.0), (W("p28", "We"), MOSCOW, 46.0), (b, MOSCOW, 34.0)], roadTone=1.6,
  rings=[(a + 1.0, 3.1, "Command sites", RED, 60)], sites=[site(MOSCOW, None, WHITE)],
  labels=[L(off(MOSCOW, 0, 10), "A RING OF INTERCEPTORS", W("p28", "ringed"), AMBER), L(off(MOSCOW, -9, -6), "WE DO NOT MODEL THEM", W("p28", "model"), WHITE),
          L(off(MOSCOW, 6, -10), "SIMPLIFIED ARRIVAL", W("p28", "simplification") - 0.4, MUTED)],
  source="Arms Control Association: interceptors")

a, b = S("p29"), W("p29", "Their")
R("p29-subs", a, b, [(a, [-20.0, 60.0], 5200), (b, [10.0, 66.0], 5800)], highlight=[HL_RU],
  cities=[D(USSUB, a + 0.2, BLUE, "US SUBMARINES (SIM)", "sub", 9)],
  lines=[line(USSUB, at("us-slbm-gadzhiyevo"), W("p29", "fire"), a + 12, BLUE, 4), line(USSUB, at("us-slbm-plesetsk"), W("p29", "fire") + 0.3, a + 13, BLUE, 4),
         line(USSUB, MOSCOW, W("p29", "fire") + 0.6, a + 14, BLUE, 4)],
  labels=[L([-10.0, 68.0], "MINUTE 60: AGAIN", W("p29", "sixty"), YELLOW)])
a, b = b, S("p30")
RUS = ["us-slbm-gadzhiyevo", "us-slbm-plesetsk", "us-icbm-teykovo", "us-icbm-kozelsk", "us-icbm-tatishchevo", "us-icbm-dombarovsky",
       "us-icbm-novosibirsk", "us-icbm-uzhur", "us-slbm-engels", "us-slbm-vilyuchinsk"]
GS("p29-down", a, W("p29", "between"), b, [(75, 40, 700), (68, 65, 760)], "Minutes 67 to 75", highlight=[HL_RU],
   markers=[D([60.0, 60.0], W("p29", "Russian"), WHITE, "BASES AND MISSILE FIELDS")],
   arcs=[arc(MINOT, at(k), a - 6, W("p29", "between") + 0.25 * i, BLUE, 0.2) for i, k in enumerate(["us-icbm-uzhur", "us-icbm-teykovo", "us-icbm-dombarovsky"])]
        + [arc(MALMSTROM, at("us-icbm-novosibirsk"), a - 6, W("p29", "sixty-seven"), BLUE, 0.2), arc(WARREN, at("us-icbm-kozelsk"), a - 6, W("p29", "sixty-seven") + 0.4, BLUE, 0.2)],
   flashes=[flash(at(k), W("p29", "between") + 0.3 * i, 30) for i, k in enumerate(RUS)])
a, b = S("p30"), W("p30", "New")
G("p30-cities", a, b, [(80, -30, 560), (70, -60, 620), (55, -70, 800)],
  caption="Both sides fire at cities",
  arcs=[arc(src("city-new-york"), NYC, a + 0.4, W("p30", "hit") + 0.1), arc(src("city-stpetersburg"), STPETE, a + 0.8, W("p30", "Saint") + 0.4, BLUE),
        arc(src("city-moscow"), MOSCOW, a + 1.2, W("p30", "Moscow") + 0.4, BLUE), arc(src("city-chicago"), CHICAGO, a + 1.6, W("p30", "Chicago") + 6)],
  source="Glaser, Princeton SGS, 2022 (sequence only)")
FN = W("p30", "hit")
a, b = b, W("p30", "then")
C("p30-newyork", a, b, "new-york", NYC, [(a, NYC, 22.0), (b, NYC, 36.0)], flashT=FN, rings=[(FN + 0.4, 3.1, "Homes fall", RED, 55)],
  labels=[L(off(NYC, -5, 4), "NEW YORK: MINUTE 76", a + 0.2, WHITE)])
a, b = b, W("p30", "Chicago")
R("p30-russia", a, b, [(a, [33.0, 57.8], 2600), (b, [33.5, 57.8], 2100)], highlight=[HL_RU],
  cities=[D(STPETE, None, WHITE, "ST PETERSBURG", "target"), D(MOSCOW, None, WHITE, "MOSCOW", "target")],
  burst={"at": STPETE, "t": W("p30", "Saint") + 0.4, "km": 20, "fade": 3})
a, b = b, S("p31")
FC = W("p30", "Chicago") + 0.3
C("p30-chicago", a, b, "chicago", CHICAGO, [(a, CHICAGO, 22.0), (b, CHICAGO, 40.0)], flashT=a + 0.1, rings=[(a + 0.6, 3.1, "Homes fall", RED, 300)],
  labels=[L(off(CHICAGO, -8, 5), "CHICAGO, LAST: MINUTE 83", a + 0.3, WHITE)])
a, b = S("p31"), W("p31", "far")
CARD("p31-count", "bars", a, b, "SIMULATION", title="About a thousand warheads", sub="our selection, against what is deployed",
     bars=[{"label": "Our simulated war", "value": 1045, "display": "~1,000", "color": RED},
           {"label": "US deployed, about", "value": 1800, "display": "~1,800", "color": BLUE},
           {"label": "Russia deployed, about", "value": 1800, "display": "~1,800", "color": AMBER}],
     source="SIPRI; Bulletin of the Atomic Scientists (deployed)")
a, b = b, round(S("p32") - 0.6, 3)
G("p31-one", a, b, [(60, -40, 600), (50, -65, 900), (42, -77, 1800)], highlight=[HL_US],
  caption="Far fewer than are deployed",
  markers=[D(DC, W("p31", "one"), RED, "JUST ONE", "target", 9)])

# ================================================================== CHAPTER 05: RING BY RING (no clock: this is a replay)
_, a = chapter("c5-card", "p32", 5, "One warhead, ring by ring", "SIMULATION")
b = W("p32", "A", 2)
GS("p32-flight", a, W("p32", "kilometres"), b, [(78, 40, 700), (80, -40, 700), (62, -60, 650)], "About 9,200 km, about 28 minutes",
   markers=[D(DOMB, a + 0.1, AMBER, "SILO FIELD (SIM)", "base"), D(DC, a + 1.0, RED, "WASHINGTON: MINUTE 52", "target")],
   arcs=[arc(DOMB, DC, a + 0.2, b + 0.3, AMBER, 0.2, 5)])
a, b = b, W("p32", "or")
C("p32-plan", a, b, "washington-wide", DC, [(a, DC, 90.0), (b, DC, 60.0)], sites=[site(DC, None, WHITE)],
  labels=[L(off(DC, 0, 6), "A REAL PLAN IS NOT PUBLIC", a + 0.3, WHITE), L(off(DC, 0, -6), "COULD USE MORE WARHEADS", W("p32", "more") - 0.6, AMBER)])
a, b = b, S("p33")
R("p32-near", a, b, [(a, [-68.0, 36.0], 3200), (b, [-72.0, 37.5], 2200)], highlight=[HL_US],
  cities=[D(DC, None, RED, "WASHINGTON", "target", 9), D([-66.0, 33.0], a + 0.2, AMBER, "SUBMARINE CLOSE BY", "sub", 9)],
  lines=[line([-66.0, 33.0], DC, W("p32", "might") - 0.3, b - 0.4, AMBER, 4, True)],
  labels=[L([-66.0, 40.5], "ABOUT HALF THE TIME", W("p32", "half") - 0.2, YELLOW)])

# ---- Short 2 (p33 to p34): one warhead over the White House
FB_R, P5_R, TH_R, P1_R = (0.86, "Fireball", WHITE, 300), (6.2, "Homes fall", RED, 55), (9.5, "Third-degree burns", YELLOW, 250), (16.7, "Glass breaks", "#3ED6C8", 115)


def rg(t, r):
    return (t, r[0], r[1], r[2], r[3])


a, b = S("p33"), W("p33", "How")
C("s2-hook", a, b, "washington", DC, [(a, DC, 5.0), (b, DC, 9.0)], flashT=a + 0.05, rings=[rg(a + 0.25, FB_R)],
  labels=[L(off(DC, -0.8, 0.9), "ONE WARHEAD: WHITE HOUSE", a + 0.6, WHITE)])
a, b = b, W("p33", "The", 3)
C("s2-how", a, b, "washington", DC, [(a, DC, 12.0), (b, DC, 30.0)], rings=[rg(a - 5, FB_R)],
  labels=[L(off(DC, -3, 4), "HOW FAR OUT?", a + 0.2, YELLOW)], sites=[site(DC, None, RED), site([-77.056, 38.871], a + 0.5, WHITE)])
shots[-1]["labels"].append({"at": [-77.056, 38.871], "text": "THE PENTAGON", "color": WHITE, "t": 0.5})
a, b = b, W("p33", "The", 6)
C("s2-yield", a, b, "washington", DC, [(a, DC, 12.0), (W("p33", "SS"), DC, 9.0), (b, DC, 7.0)], rings=[rg(a - 5, FB_R)],
  labels=[L(off(DC, -1.6, 1.4), "750 KILOTONS", W("p33", "kilotons") - 0.6, RED), L(off(DC, 1.4, -1.4), "SS-18 ESTIMATE", W("p33", "SS"), AMBER),
          L(off(DC, 0, 2.2), "BURSTS IN THE AIR", W("p33", "bursts"), WHITE)], source="Bulletin 2026; CSIS Missile Threat")
a, b = b, W("p33", "and", 3)
C("s2-fireball", a, b, "washington", DC, [(a, DC, 7.0), (b, DC, 4.6)], rings=[rg(a + 0.1, FB_R)],
  labels=[L(off(DC, -0.3, -1.0), "FIREBALL: ABOUT 1.7 KM", W("p33", "one", 1) - 0.3, WHITE)])
a, b = b, S("p34")
C("s2-homes", a, b, "washington", DC, [(a, DC, 9.0), (W("p33", "six"), DC, 24.0), (b, DC, 27.0)],
  rings=[rg(a - 5, FB_R), rg(W("p33", "six") - 0.4, P5_R)],
  labels=[L(off(DC, -8, 5), "MOST HOMES COME DOWN", W("p33", "bring"), RED)], sites=[site(DC, None, RED)])
a, b = S("p34"), W("p34", "The", 3)
C("s2-burns", a, b, "washington", DC, [(a, DC, 24.0), (W("p34", "nine"), DC, 38.0), (b, DC, 40.0)],
  rings=[rg(a - 5, P5_R), rg(W("p34", "Heat"), TH_R)], sites=[site(DC, None, RED)],
  labels=[L(off(DC, -9, -5), "BURNS REACH FARTHER", a + 0.3, YELLOW)])
a, b = b, S("p35")
C("s2-glass", a, b, "washington-wide", DC, [(a, DC, 42.0), (W("p34", "windows"), DC, 66.0), (b, DC, 70.0)],
  rings=[rg(a - 5, P5_R), rg(a - 5, TH_R), rg(a + 0.4, P1_R)], sites=[site(DC, None, RED)],
  labels=[L(off(DC, 0, 13), "THE LAST RING", a + 0.2, WHITE), L(off(DC, -16, 8), "WINDOWS STILL BREAK", W("p34", "windows"), "#3ED6C8")])

a, b = S("p35"), W("p35", "These")
CARD("p35-split", "split", a, b, "SIMULATION", left={"title": "Air burst: little fallout", "sub": "", "color": "#3ED6C8", "kind": "airburst"},
     right={"title": "Ground burst: heavy fallout", "sub": "", "color": ORANGE, "kind": "groundburst"})
a, b = b, W("p35", "So")
C("p35-people", a, b, "washington-wide", DC, [(a, DC, 62.0), (W("p35", "We"), off(DC, 2, 1), 44.0), (b, DC, 56.0)],
  rings=[rg(a - 5, FB_R), rg(a - 5, P5_R), rg(a - 5, TH_R), rg(a - 5, P1_R)],
  labels=[L(off(DC, 0, 10), "BLAST AND HEAT, NOT PEOPLE", a + 0.3, WHITE), L(off(DC, 0, -10), "NO DEATH TOLL GIVEN", W("p35", "death"), YELLOW)])
a, b = b, round(S("p36") - 0.6, 3)
G("p35-map", a, b, [(55, -60, 640), (65, -20, 560)], caption="What is left?", markers=[D(DC, a + 0.1, RED, None, "target")],
  flashes=[flash(p, a + 0.2 + i * 0.25, 30) for i, p in enumerate([MINOT, WARREN, MALMSTROM, LONDON, FASLANE])])

# ================================================================== CHAPTER 06: THE DAY AFTER
_, a = chapter("c6-card", "p36", 6, "The day after", "SIMULATION")
b = W("p36", "First")
G("p36-last", a, b, [(70, -100, 600), (78, 20, 620)],
  markers=[D(CHICAGO, a + 0.2, RED, "LAST WARHEAD: MINUTE 83", "target")],
  caption="The map keeps going",
  flashes=[flash(CHICAGO, a + 0.3, 36)])


PL = [(MALMSTROM, 800, 260), (MINOT, 750, 250), (WARREN, 850, 280)]
a, b = b, W("p36", "The", 7)
R("p36-plains", a, b, [(a, [-103.0, 45.0], 2600), (W("p36", "drift"), [-97.0, 44.5], 3200), (b, [-94.0, 44.0], 3600)], legend=SHAPES, highlight=[HL_US],
  zones=[zone(teardrop(p, ln, w), W("p36", "plumes") + i * 0.5) for i, (p, ln, w) in enumerate(PL)],
  cities=[D(p, None, RED, None, "target", 6) for p, _, _ in PL],
  lines=[line([-107.0, 38.0], [-99.0, 38.0], W("p36", "west"), W("p36", "west") + 1.5, WHITE, 3)],
  labels=[L([-103.0, 36.0], "WEST WIND: OUR CHOICE", W("p36", "choice") - 0.6, WHITE), L([-95.0, 40.0], "GREAT PLAINS", W("p36", "Great"), MUTED)])
a, b = b, S("p37")
R("p36-illus", a, b, [(a, [-94.0, 44.0], 3600), (b, [-98.0, 45.0], 2700)], highlight=[HL_US],
  zones=[zone(teardrop(p, ln, w)) for p, ln, w in PL], cities=[D(p, None, RED, None, "target", 6) for p, _, _ in PL],
  labels=[L([-98.0, 49.8], "ILLUSTRATIVE SHAPES ONLY", a + 0.2, YELLOW), L([-98.0, 39.0], "NO DOSES, NO DISTANCES", W("p36", "doses") - 0.3, WHITE)])
a, b = S("p37"), W("p37", "From", 2)
R("p37-bases", a, b, [(a, [-100.0, 40.0], 6000), (b, [-100.0, 41.0], 5000)], legend=SHAPES, highlight=[HL_US],
  zones=[zone(teardrop(BANGOR, 420, 150), a + 0.6), zone(teardrop(KINGSBAY, 420, 150), a + 1.4)],
  cities=[D(BANGOR, None, RED, "BANGOR", "target"), D(KINGSBAY, None, RED, "KINGS BAY", "target")],
  labels=[L([-100.0, 52.0], "SUBMARINE BASES: GROUND BURSTS", a + 0.2, WHITE)])
a, b = b, W("p37", "From", 3)
R("p37-faslane", a, b, [(a, [-4.4, 56.1], 500), (b, [-3.6, 56.0], 420)], legend=SHAPES, highlight=[HL_UK],
  plume={"at": FASLANE, "bearing": 90, "lengthKm": 120, "widthKm": 40, "t0": a + 0.2, "t1": a + 2.6},
  cities=[D(FASLANE, None, RED, "FASLANE", "target"), D([-3.19, 55.95], a + 1.0, MUTED, "EDINBURGH"), D([-4.25, 55.86], a + 0.5, MUTED, "GLASGOW")],
  labels=[L(off(FASLANE, 60, 35), "ILLUSTRATIVE PLUME", a + 0.2, AMBER)])
a, b = b, S("p38")
R("p37-bangor", a, b, [(a, [-122.7, 47.8], 420), (b, [-122.1, 47.75], 320)], legend=SHAPES, highlight=[HL_US],
  plume={"at": BANGOR, "bearing": 90, "lengthKm": 90, "widthKm": 30, "t0": a + 0.2, "t1": a + 2.6},
  cities=[D(BANGOR, None, RED, "BANGOR", "target"), D([-122.33, 47.61], a + 0.6, MUTED, "SEATTLE")],
  labels=[L(off(BANGOR, 45, 25), "OVER PUGET SOUND", W("p37", "moves"), AMBER)])
a, b = S("p38"), W("p38", "In", 2)
C("p38-dc", a, b, "washington-wide", DC, [(a, DC, 70.0), (b, DC, 56.0)], rings=[rg(a - 5, P5_R), rg(a - 5, TH_R), rg(a - 5, P1_R)],
  labels=[L(off(DC, -14, 10), "WASHINGTON: CIRCLES STAY", a + 0.2, WHITE)])
a, b = b, S("p39")
C("p38-london", a, b, "london", LONDON, [(a, LONDON, 12.0), (W("p38", "Far"), LONDON, 26.0), (b, LONDON, 34.0)],
  rings=[(a - 5, 3.1, "Homes fall", RED, 55), (a - 5, 4.2, "Burns", YELLOW, 250), (a - 5, 8.5, "Glass breaks", "#3ED6C8", 115)],
  labels=[L(off(LONDON, -3, 2), "MOST HOMES DOWN", a + 0.4, RED), L(off(LONDON, 6, -4), "BURNS AND BROKEN GLASS", W("p38", "burns"), WHITE)])
a, b = S("p39"), W("p39", "about")
R("p39-other", a, b, [(a, [20.0, 52.0], 5200), (b, [28.0, 54.0], 4000)], highlight=NATO_ISO + [HL_RU],
  labels=[L([10.0, 56.0], "A DIFFERENT, SIMULATED WAR", W("p39", "different"), YELLOW), L([22.0, 47.0], "PRINCETON STUDY", W("p39", "Princeton"), WHITE)],
  source="Glaser, Princeton SGS, 2022")
a, b = b, W("p39", "first")
CARD("p39-deaths", "bars", a, b, "SIMULATION", title="Princeton study, first few hours", sub="its own scenario, not ours",
     bars=[{"label": "Dead, about", "value": 34, "display": "34 million", "color": WHITE},
           {"label": "Injured", "value": 57, "display": "57 million", "color": MUTED}],
     source="Glaser, Princeton SGS, 2022; Arms Control Today")
a, b = b, S("p40")
G("p39-theirs", a, b, [(52, 30, 800), (50, 50, 640)], highlight=[HL_RU],
  caption="Their figure, not ours")
a, b = S("p40"), W("p40", "about", 2)
G("p40-sky", a, b, [(50, -40, 600), (48, 20, 560)],
  markers=[D(LONDON, a + 0.3, WHITE, "WHAT ABOUT THE SKY?"), D([-90.0, 42.0], W("p40", "twenty"), MUTED, "ONE 2019 STUDY"),
           D([60.0, 55.0], W("p40", "full-scale"), MUTED, "A DIFFERENT WAR")])
a, b = b, W("p40", "and", 2)
CARD("p40-smoke", "number", a, b, "SIMULATION", value="150 Mt", countTo=150, suffix=" Mt", label="smoke from burning cities",
     sub="one 2019 study's estimate", color=AMBER, source="Rutgers 2019; Eos")
a, b = b, W("p40", "How")
G("p40-cool", a, b, [(55, 0, 560), (50, 60, 600)], dim=0.55,
  markers=[D([30.0, 55.0], a + 0.2, WHITE, "COOLING: ABOUT 8 TO 10 °C")], source="Rutgers 2019; Eos")
a, b = b, S("p41")
G("p40-unsure", a, b, [(40, -90, 620), (45, -30, 560)], dim=0.4,
  markers=[D([-90.0, 45.0], a + 0.3, YELLOW, "SMOKE: MAJOR UNCERTAINTY")], source="US National Academies, 2025")
a, b = S("p41"), W("p41", "could")
CROP = "#9BD45A"
FIELD_ISO = [{"iso": i, "color": CROP} for i in (USA, "124", RUSSIA, "804", "156", "356", FRANCE, "076", "032", "036")]
GS("p41-fields", a, W("p41", "twenty-two"), b, [(48, -100, 620), (50, -40, 600), (45, 45, 640)], "One 2022 study: a full US and Russia war",
   highlight=FIELD_ISO, source="Xia and others, Nature Food, 2022",
   markers=[D([-98.0, 41.0], a + 0.2, WHITE, "AND THE FIELDS?"), D([33.0, 49.0], W("p41", "full"), WHITE, "MAJOR CROP COUNTRIES")])
a, b = b, W("p41", "with")
CARD("p41-crops", "number", a, b, "SIMULATION", value="90%", countTo=90, suffix="%", label="fall in global crop calories",
     sub="about, within three to four years: one study's model", color=AMBER, source="Xia and others, Nature Food, 2022")
a, b = b, W("p41", "We")
G("p41-hunger", a, b, [(30, 20, 560), (25, 80, 620)], dim=0.35,
  markers=[D([20.0, 8.0], a + 0.3, WHITE, "MORE THAN 5 BILLION AT RISK"), D([80.0, 25.0], W("p41", "hunger") - 0.5, MUTED, "STUDY ESTIMATE")],
  source="Xia and others, Nature Food, 2022")
a, b = b, S("p42")
R("p41-ours", a, b, [(a, [-60.0, 48.0], 9000), (b, [-40.0, 50.0], 7500)], highlight=[HL_US, HL_UK, HL_RU],
  labels=[L([-40.0, 55.0], "OUR WAR: SMOKE NOT CALCULATED", a + 0.2, WHITE)])
a, b = S("p42"), W("p42", "None")
CARD("p42-clock", "number", a, b, "SIMULATION", value="83", countTo=83, label="minutes on one clock", color=RED)
a, b = b, W("p42", "Every")
GS("p42-recall", a, W("p42", "cannot"), b, [(80, 20, 640), (84, -50, 620)], "A missile in flight cannot be recalled",
   arcs=[arc(BARENTS, LONDON, a - 2, a + 7), arc(DOMB, DC, a - 4, a + 9), arc(MINOT, MOSCOW, a - 1, a + 10, BLUE)],
   markers=[D(LONDON, a + 0.1, WHITE, "LONDON", "target"), D(DC, W("p42", "launches") - 0.3, WHITE, "WASHINGTON", "target"), D(MOSCOW, W("p42", "because") - 0.8, WHITE, "MOSCOW", "target")])
a, b = b, W("p42", "Before", 2)
board("p42-choice", a, b, [(a, BOARD_C, 11200), (W("p42", "before"), BOARD_C, 10000), (b, BOARD_C, 9600)],
      {"london": (a, "LONDON"), "faslane": (a, "FASLANE"), "minot": (a, "MINOT"), "washington": (a, "WASHINGTON")},
      highlight=[HL_US, HL_UK, HL_RU],
      labels=[L([-45.0, 62.0], "EVERY CHOICE CAME BEFORE", W("p42", "choice"), YELLOW), L([-45.0, 46.0], "BEFORE ANYTHING LEFT", W("p42", "left") - 0.3, WHITE)])
a, b = b, S("p43")
R("p42-zero", a, b, [(a, [9.0, 68.3], 2200), (b, [9.0, 68.4], 1300)], highlight=[HL_RU],
  cities=[D(NWSEA, a + 0.2, AMBER, "THE FIRST SUBMARINE", "sub", 9)],
  labels=[L([9.0, 66.0], "MINUTE ZERO: STILL WAITING", W("p42", "all") - 0.4, WHITE)])

END = round(max(w["end"] for w in WORDS) + 10, 2)
CARD("end", "endslate", S("p43"), END, "", title="A Baltic capital", line="The first ten minutes after a launch warning.", drift=True)

# ------------------------------------------------------------------ the one clock: story minute against video time
ANCH = [(S("p14"), 0.0), (W("p14", "fires"), 0.0), (W("p15", "At"), 8.7), (W("p15", "bursts"), 9.2), (S("p16") - 0.02, 10.0), (S("p16"), 18.0),
        (W("p16", "eighteen"), 18.0), (S("p17"), 19.0), (W("p18", "twenty-four"), 24.0), (S("p19"), 24.0), (S("p19") + 3.0, 24.0),
        (S("p20"), 28.0), (W("p20", "reaches"), 28.5), (S("p21") - 0.02, 29.0), (S("p21"), 33.0), (S("p22"), 33.6), (W("p22", "struck"), 34.9),
        (W("p22", "London", 2) + 0.3, 35.8), (W("p22", "thirty-seven"), 37.0), (S("p23"), 37.0), (W("p23", "But"), 37.4), (W("p23", "forty-five") - 0.6, 45.0), (W("p23", "In", 2), 45.4),
        (S("p24"), 46.0), (S("p25"), 46.1), (S("p26"), 46.2), (W("p26", "At"), 46.3), (W("p26", "land"), 50.9), (S("p27"), 50.95), (W("p27", "Then"), 51.0),
        (W("p27", "reaches"), 51.8), (S("p28") - 0.02, 51.9), (S("p28"), 57.0), (S("p29") - 0.02, 57.8), (S("p29"), 60.0), (W("p29", "sixty-seven"), 67.0), (S("p30"), 75.0),
        (W("p30", "hit"), 76.5), (W("p30", "Moscow"), 80.5), (W("p30", "Chicago"), 83.0), (S("p32") - 0.6, 83.0),
        # day after
        (S("p36"), 83.0), (W("p36", "First"), 90.0), (S("p37"), 180.0), (S("p38"), 360.0), (S("p39"), 600.0)]


def story(t):
    if t <= ANCH[0][0]:
        return ANCH[0][1]
    for (t0, v0), (t1, v1) in zip(ANCH, ANCH[1:]):
        if t0 <= t <= t1:
            return v0 + (v1 - v0) * (t - t0) / max(0.01, t1 - t0)
    return ANCH[-1][1]


last = 0.0
for s in shots:
    mid_ok = s["type"] in ("globe", "region", "city", "bars")
    in_war = S("p14") - 0.01 <= s["start"] < S("p32") - 0.7
    after = S("p36") - 0.01 <= s["start"] < S("p39") - 0.01
    if not (mid_ok and (in_war or after)):
        continue
    v0 = max(last, story(s["start"]) * 60)
    v1 = max(v0, story(s["end"] - 0.05) * 60)
    d = s["end"] - s["start"]
    rate = math.floor((v1 - v0) / d * 100) / 100
    n = int(v0)
    s["clock"] = f"T+{n // 3600:02d}:{n % 3600 // 60:02d}:{n % 60:02d}" if n >= 3600 else f"T+{n // 60:02d}:{n % 60:02d}"
    s["clockLabel"] = "ONE CLOCK · SIMULATION"
    s["clockRate"] = rate
    last = n + rate * d

# ------------------------------------------------------------------ Short framings (9:16)
byid = {s["id"]: s for s in shots}
byid["s2-hook"]["short"] = {"flashT": -0.45}
for sid in ("s2-hook", "s2-how", "s2-yield", "s2-fireball", "s2-homes", "s2-burns", "s2-glass"):
    s = byid[sid]
    d = s["end"] - s["start"]
    widths = {"s2-hook": (7, 10), "s2-how": (12, 24), "s2-yield": (12, 8), "s2-fireball": (8, 6), "s2-homes": (10, 22),
              "s2-burns": (20, 31), "s2-glass": (34, 52)}[sid]
    ov = s.setdefault("short", {})
    ov["city"] = "washington-wide"
    ov["view"] = {"center": DC, "widthKm": widths[0]}
    ov["camera"] = [{"t": 0, "center": DC, "widthKm": widths[0]}, {"t": round(d, 2), "center": DC, "widthKm": widths[1]}]
    labs = [dict(x) for x in s.get("labels", [])]
    for x in labs:
        x["at"] = [DC[0], x["at"][1]]      # keep the plates central in the narrow frame
    ov["labels"] = labs
ov = byid["s2-glass"]["short"]          # the reward: the end pill would print over this label
ov["labels"] = [x for x in ov["labels"] if x["text"] != "THE LAST RING"]
ov = byid["s2-fireball"]["short"]       # one size only: the width (the ring label gives the radius)
ov["rings"] = [{**r, "label": "Fireball radius"} for r in byid["s2-fireball"]["rings"]]
ov["labels"][0]["text"] = "FIREBALL: 1.7 KM ACROSS"



def vcam(sid, keys):
    """Vertical camera for a region shot: [(center, widthKm)] spread over the shot."""
    s = byid[sid]
    d = s["end"] - s["start"]
    n = max(1, len(keys) - 1)
    ov = s.setdefault("short", {})
    ov["view"] = {"center": keys[0][0], "widthKm": keys[0][1]}
    ov["camera"] = [{"t": round(d * i / n, 2), "center": c, "widthKm": w} for i, (c, w) in enumerate(keys)]
    return ov


def vl(at_, text, color=WHITE, t=None):
    d = {"at": at_, "text": text, "color": color}
    if t is not None:
        d["t"] = round(t, 2)
    return d


# Short 1: London and Faslane above the subtitles, each label on its own dot
s = byid["s1-hook"]
ov = vcam("s1-hook", [([2.0, 48.0], 3900), ([0.0, 48.5], 3300)])
ov["labels"] = [vl([-6.0, 44.0], "US LAND MISSILES: NOT YET", BLUE, W("p22", "before") - s["start"])]

# Short 1: the Brussels plate sits off its dot so that Büchel's dot shows
s = byid["s1-europe"]
bru = next(c for c in s["cities"] if c.get("label") == "BRUSSELS")
s["short"] = {"cities": [{k: v for k, v in c.items() if not (c is bru and k == "label")} for c in s["cities"]],
              "labels": s["labels"] + [vl([2.7, 50.35], "BRUSSELS", RED, bru["t"])]}

# Short 3
s = byid["s3-hook"]
byid["s3-hook"]["short"] = {"camera": [{"t": 0, "lat": 40, "lon": -103, "scale": 1250},
                                       {"t": round(s["end"] - s["start"], 2), "lat": 37, "lon": -104, "scale": 1550}]}
# label plates sit beside the dots, not on them: each name is its own point with no dot
byid["s3-hook"]["short"]["markers"] = [D(p, None, RED, None, "target", 9) for _, p in FIELDS] + [
    D(q, None, RED, n, "dot", 0) for n, q in (("MONTANA", off(MALMSTROM, -1100, 0)), ("NORTH DAKOTA", off(MINOT, -50, -220)),
                                             ("WYOMING", off(WARREN, -150, -450)))]
# heads already below the title on frame 0
byid["s3-hook"]["short"]["arcs"] = [{**x, "t0": x["t0"] - 9, "t1": x["t1"] - 5} for x in s["arcs"]]
# loop shot: three unnamed squares, the names placed clear of them
s = byid["s3-inside"]
s["short"] = {"cities": [{k: v for k, v in c.items() if k != "label"} for c in s["cities"]],
              "labels": [vl(off(MALMSTROM, -570, 110), "MONTANA", BLUE), vl(off(MINOT, 0, 500), "NORTH DAKOTA", BLUE),
                         vl(off(WARREN, 0, -130), "WYOMING", BLUE), vl([-101.0, 57.5], "STILL INSIDE?", YELLOW, 0.2)]}
s = byid["s3-fields"]
ov = vcam("s3-fields", [([-106.0, 44.5], 1900), ([-106.0, 44.5], 1700)])
ov.update({"legend": None, "labels": [vl(off(MALMSTROM, 0, 230), "MONTANA: 150", RED, 0),
                                      vl(off(MINOT, -60, 230), "NORTH DAKOTA: 150", RED, W("p25", "North") - s["start"]),
                                      vl(off(WARREN, 0, -200), "WYOMING: 150", RED, W("p25", "Wyoming") - s["start"])]
              + [vl([-106.0, 37.5], "WARHEADS PER FIELD (SIM)", YELLOW, W("p25", "fifty") - s["start"]),
                 vl([-106.0, 35.8], "DOTS ILLUSTRATIVE", MUTED)]})
# Montana's dots are on the map from the start of the shot
ov["cities"] = [{**c, "t": 0} for c in s["cities"][:24]] + s["cities"][24:]
s = byid["s3-rehook"]
s["short"] = {"labels": [vl(off(MINOT, 0, 4), "MINOT AIR FORCE BASE", BLUE, 0.3), vl(MINOT_TOWN, "MINOT", WHITE, 0.8),
                         vl(off(MINOT, 1, -14), "GONE BEFORE THEY ARRIVE", YELLOW, W("p26", "gone") - s["start"])]}
s = byid["s3-minot"]
ov = vcam("s3-minot", [([-101.0, 49.0], 2200), ([-101.0, 49.5], 2500), ([-101.0, 49.0], 2100)])
ov["legend"] = None
ov["labels"] = [vl(off(MINOT, -100, 420), "LEAVE: MINUTE 46", BLUE, W("p26", "leave") - s["start"]),
                vl(off(MINOT, 100, 230), "LAND: JUST BEFORE 51", AMBER, W("p26", "land") - s["start"]),
                vl(off(MINOT, 0, -420), "DOTS ILLUSTRATIVE", MUTED)]
s = byid["s3-burst"]
ov = vcam("s3-burst", [([-101.36, 48.0], 330), ([-101.36, 48.0], 390)])
ov["legend"] = None
ov["labels"] = [vl(off(MINOT, 0, 55), "GROUND BURSTS", WHITE, 0.2), vl(off(MINOT, 0, -110), "HEAVY LOCAL FALLOUT", ORANGE, W("p26", "heavy") - s["start"]),
                vl(off(MINOT, 0, -160), "RINGS ILLUSTRATIVE", MUTED)]

# ------------------------------------------------------------------ audio, banner, episode
b0 = round(min(FL + 0.1 - 0.3, W("p01", "simulation") - 0.3), 2)
booms = []
for s in shots:
    if s.get("flashT") is not None and s["flashT"] >= 0:
        booms.append(round(s["start"] + s["flashT"], 2))
    if s.get("burst"):
        booms.append(round(s["start"] + s["burst"]["t"], 2))
booms += [S("p22"), W("p15", "bursts")]
booms = sorted(set(round(t, 1) for t in booms))
booms = [t for i, t in enumerate(booms) if i == 0 or t - booms[i - 1] > 0.6]
S3 = S("p25")
music = [
    {"src": "bed_tense.mp3", "from": 0, "to": S("p04") + 0.3, "loop": [3, 92], "gain_db": -15},
    {"src": "bed.mp3", "from": S("p04") - 0.5, "to": S("p13") + 0.5, "loop": [2, 174], "gain_db": -17},
    {"src": "bed_tense.mp3", "from": S("p13") - 0.5, "to": S3 - 0.2, "loop": [3, 92], "gain_db": -15},
    # Short 3 first_sound: drop to near silence on the first word
    {"src": "bed_tense.mp3", "from": S3 - 0.3, "to": S3 + 3.0, "loop": [3, 92], "gain_db": -36},
    {"src": "bed_tense.mp3", "from": S3 + 2.7, "to": END, "loop": [3, 92], "gain_db": -15},
]
sfx = [{"src": "impact.mp3", "t": round(s["start"] + 0.15, 2), "gain_db": -10} for s in shots if s["type"] == "chapter"]
sfx += [{"src": "radar.mp3", "t": round(s["start"], 2), "gain_db": -9} for s in shots if s["type"] == "radar"]
sfx += [{"src": "boom.mp3", "t": t, "gain_db": -5} for t in booms]

episode = {"slug": EP.name, "fps": 60, "width": 1920, "height": 1080, "durationSeconds": END,
           "narration": f"episodes/{EP.name}/narration.wav",
           "banner": {"start": b0, "end": round(b0 + 3.5, 2), "line": "BUILT FROM PUBLISHED MODELS"},
           "musicPlan": music, "sfxPlan": sfx,
           "attribution": "Maps: Natural Earth (public domain); OpenStreetMap contributors (ODbL) via OpenFreeMap and OpenMapTiles. Imagery: NASA Blue Marble and Black Marble. Narration: AI-generated.",
           "shots": shots}
for s in shots:
    if not s.get("flashes"):
        s.pop("flashes", None)
(EP / "episode.json").write_text(json.dumps(episode, indent=1, ensure_ascii=False), encoding="utf-8")

prev = 0
for s in shots:
    flag = "" if abs(s["start"] - prev) < 0.01 else f"  <-- gap/overlap {s['start'] - prev:+.2f}"
    dur = s["end"] - s["start"]
    flag += "  <-- SHORT" if dur < 2.0 else ""
    flag += "  <-- LONG" if dur > (8 if s["start"] < 90 else 11) and s["type"] != "endslate" else ""
    print(f"{s['id']:14} {s['type']:9} {s['start']:7.1f} {s['end']:7.1f} {dur:5.1f} {s.get('clock', ''):9}{flag}")
    prev = s["end"]
print(len(shots), "shots,", END, "s")
