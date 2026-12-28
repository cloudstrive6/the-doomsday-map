"""Hook plan: is it on for this episode, and does the script really carry the hooks it promises?

`python -m studio hooks <ep>` prints ON or OFF (config/hook_test.json). When ON it compares episodes/<ep>/hooks.json
with script.md, and with shorts.json and narration/timing.json once they exist. Every finding is a WARN line: the agents
fix them, but a finding never stops an episode (new checks start as warnings). The rules are in pipeline/hooks.md."""
from __future__ import annotations

import json
import re
from pathlib import Path

from .config import ROOT
from .narrate import REF, parse_script

WPM = 138
KINDS = {"strike", "route", "clock", "question"}
TAIL = .4        # a window may run this long after the reward: the next paragraph starts .55 s after it
EARLY = ("idea", "researched")


def _cfg() -> dict:
    return json.loads((ROOT / "config" / "hook_test.json").read_text(encoding="utf-8"))


def _num(ep: Path) -> int:
    return int(ep.name[:3]) if ep.name[:3].isdigit() else -1


def enabled(ep: Path, cfg: dict | None = None) -> bool:
    """standard: every episode from from_episode on. test: only the first `episodes` of them. An episode that was dropped,
    or that got past its script without a hook plan, is not counted, so the test moves on to the next one. A script that
    already exists without a plan is never sent back for one."""
    from .pipeline import get_stage

    def carries(d: Path) -> bool:
        return get_stage(d) != "dropped" and ((d / "hooks.json").exists() or get_stage(d) in EARLY)
    cfg = cfg or _cfg()
    n = _num(ep)
    if cfg["status"] not in ("test", "standard") or n < cfg["from_episode"]:
        return False
    if not carries(ep):
        return False
    if cfg["status"] == "standard":
        return True
    before = [d for d in ep.parent.iterdir() if d.is_dir() and cfg["from_episode"] <= _num(d) < n and carries(d)]
    return len(before) < cfg["episodes"]


def _norm(s: str) -> str:
    s = re.sub(r"['\u2018\u2019]", "", REF.sub("", s).lower())
    s = re.sub(r"\b([a-z])\.(?=[a-z]\b)", r"\1", s)          # U.S. reads as US
    return " ".join(re.findall(r"[a-z0-9]+", s))


def _n(s: str) -> int:
    return len(_norm(s).split())


def _spoken(s: str) -> int:
    """Words as a person counts them: twenty-six is one."""
    return len(REF.sub("", s).split())


def _find(units: list[dict], quote: str) -> list[tuple[int, int]]:
    """(unit index, word offset inside the unit) of every place the quoted sentence is spoken."""
    q, out = _norm(quote), []
    if not q:
        return out
    for i, u in enumerate(units):
        t = f" {_norm(u['text'])} "
        k = t.find(f" {q} ")
        while k >= 0:
            out.append((i, len(t[:k].split())))
            k = t.find(f" {q} ", k + 1)
    return out


def check(ep: Path) -> list[str]:
    p = ep / "hooks.json"
    if not p.exists():
        return ["hooks.json is missing"]
    try:
        plan = json.loads(p.read_text(encoding="utf-8"))
        long, shorts = plan["long"], plan["shorts"]
        if not isinstance(long, dict) or not isinstance(shorts, list) or not all(isinstance(s, dict) for s in shorts):
            raise TypeError("long must be an object and shorts a list of objects")
    except (ValueError, KeyError, TypeError) as e:
        return [f"hooks.json cannot be read: {e!r}"]
    units = parse_script((ep / "script.md").read_text(encoding="utf-8"))
    out: list[str] = []
    before = [0]
    for u in units:
        before.append(before[-1] + _n(u["text"]))
    total = max(1, before[-1])

    def place(label: str, quote) -> int | None:
        """Words spoken before the quote, counted over the whole script."""
        if not isinstance(quote, str) or not quote.strip():
            out.append(f"{label}: missing")
            return None
        hits = _find(units, quote)
        if len(hits) != 1:
            out.append(f"{label}: spoken {len(hits)} times in script.md, needs exactly once, word for word: \"{quote}\"")
            return None
        return before[hits[0][0]] + hits[0][1]

    at = {k: place(f"long {k}", long.get(k)) for k in ("hook", "loop", "rehook", "reward")}
    if at["hook"] not in (None, 0):
        out.append("long hook: must be the first words of the episode")
    if at["hook"] is not None and _spoken(long["hook"]) > 15:
        out.append(f"long hook: {_spoken(long['hook'])} words, at most 15")
    if at["loop"] is not None and at["loop"] > WPM:
        out.append("long loop: must be asked inside the first minute")
    if at["rehook"] is not None and not .28 <= at["rehook"] / total <= .65:
        out.append(f"long rehook: at {at['rehook'] / total:.0%} of the words, needs 28% to 65%")
    slate = next((before[i] for i, u in enumerate(units) if u["section"].lower().startswith("end slate")), total)
    if at["reward"] is not None and not .8 * total <= at["reward"] < slate:
        out.append("long reward: must be in the last fifth of the episode, before the end slate")

    if len(shorts) != 3:
        return out + ["shorts: needs exactly three passages"]
    cuts = None
    if (ep / "shorts.json").exists():
        cuts = {s.get("id"): s for s in json.loads((ep / "shorts.json").read_text(encoding="utf-8"))}
    tp = ep / "narration" / "timing.json"
    timing = json.loads(tp.read_text(encoding="utf-8"))["units"] if tp.exists() else []
    spans = []
    for s in shorts:
        sid = s.get("id", "?")
        if str(s.get("kind")) not in KINDS:
            out.append(f"{sid} kind: needs one of {', '.join(sorted(KINDS))}")
        band = s.get("first_text")
        if not isinstance(band, list) or len(band) != 2 or not all(isinstance(x, str) and x.strip() for x in band):
            out.append(f"{sid} first_text: needs the two lines of the title band, as a list")
        for k in ("first_frame", "first_sound"):
            if not str(s.get(k) or "").strip():
                out.append(f"{sid} {k}: missing (the first three seconds need picture, text, sound and voice)")
        h = place(f"{sid} hook", s.get("hook"))
        lo = place(f"{sid} loop", s.get("loop"))
        re_ = place(f"{sid} rehook", s["rehook"]) if s.get("rehook") else None
        rw = place(f"{sid} reward", s.get("reward"))
        if h is None or rw is None:
            continue
        i, j = _find(units, s["hook"])[0][0], _find(units, s["reward"])[0][0]
        end = rw + _n(s["reward"])
        if h != before[i]:
            out.append(f"{sid} hook: must open its paragraph")
        if i == 0 or units[i - 1]["section"] != units[i]["section"]:
            out.append(f"{sid} hook: opens a chapter, where the chapter card would hide the first frame; start one paragraph later")
        start = " ".join(" ".join(u["text"] for u in units[i:j + 1]).split()[:40]).lower()
        if any(u["tag"] == "SIMULATION" for u in units[i:j + 1]) and "simulat" not in start:
            out.append(f"{sid}: a simulated passage must say so in its first two sentences")
        if end != before[j + 1]:
            out.append(f"{sid} reward: must be the last sentence of its paragraph; nothing follows the reward")
        if units[i]["section"] != units[j]["section"]:
            out.append(f"{sid}: runs from \"{units[i]['section']}\" into \"{units[j]['section']}\"; stay inside one chapter")
        if end <= h:
            out.append(f"{sid}: the reward comes before the hook")
            continue
        n = end - h
        secs = n / WPM * 60
        if timing and len(timing) == len(units):
            secs = timing[j]["end"] - timing[i]["start"]
        if not 28 <= secs <= 48:
            out.append(f"{sid}: about {secs:.0f} s, needs 30 to 45 s")
        if _spoken(s["hook"]) > 12:
            out.append(f"{sid} hook: {_spoken(s['hook'])} words, at most 12")
        if lo is not None and not h < lo <= h + _n(s["hook"]) + 15:
            out.append(f"{sid} loop: must come straight after the hook")
        if secs > 40 and not s.get("rehook"):
            out.append(f"{sid} rehook: missing, and the passage is over 40 s")
        if re_ is not None and not .35 <= (re_ - h) / n <= .75:
            out.append(f"{sid} rehook: at {(re_ - h) / n:.0%} of the passage, needs 35% to 75%")
        spans.append((h, end, sid))
        if cuts is not None and timing and len(timing) == len(units):
            c = cuts.get(sid)
            if not c:
                out.append(f"{sid}: not in shorts.json")
            else:
                a, b = timing[i]["start"], timing[j]["end"]
                if abs(c["start"] - a) > .6 or not -.1 <= c["end"] - b <= TAIL:
                    out.append(f"{sid}: shorts.json cuts {c['start']} to {c['end']}, the passage is {a} to {b}")
                if c.get("kind") != s.get("kind"):
                    out.append(f"{sid}: kind differs between hooks.json and shorts.json")
                if [_norm(x) for x in c.get("title") or []] != [_norm(x) for x in band or []]:
                    out.append(f"{sid}: the title band in shorts.json is not first_text")
    spans.sort()
    for (a, b, x), (c, d, y) in zip(spans, spans[1:]):
        if c < b:
            out.append(f"{x} and {y} overlap")
    if sum(1 for s in shorts if s.get("kind") == "strike") > 1:
        out.append("shorts: at most one strike")
    return out


def run(ep: Path) -> None:
    """Never raises: a broken plan or switch must not stop an episode, or send an agent off to patch this file."""
    try:
        on = enabled(ep)
    except Exception as e:
        print(f"HOOK PLAN OFF for this episode (the switch could not be read: {type(e).__name__})")
        return
    if not on:
        print("HOOK PLAN OFF for this episode: follow the normal rules, do not write hooks.json")
        return
    print("HOOK PLAN ON for this episode: follow pipeline/hooks.md")
    if not (ep / "script.md").exists():
        return
    try:
        found = check(ep)
    except Exception as e:
        found = [f"the plan could not be checked ({type(e).__name__}: {e}); look at the format of hooks.json, shorts.json and timing.json"]
    if (ep / "narration" / "timing.json").exists():
        print("The script is narrated: script.md is frozen. For a WARN, only shorts.json and the shot list may change now.")
    for f in found:
        print("WARN", f)
    print(f"hooks: {len(found)} finding(s)" if found else "hooks: OK")
