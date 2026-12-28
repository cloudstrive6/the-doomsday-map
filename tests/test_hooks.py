import copy
import json

import pytest

from studio import hooks

F = "The simulated clock keeps on moving and the map changes again near the coast. "   # 14 words
LONG = {"hook": "Nine in the morning, Yasny: a warhead lands.", "loop": "What is left to fire back?",
        "rehook": "Then the second clock starts.", "reward": "What is left is a quiet sea."}


def short(i, kind):
    return {"id": f"s{i}", "kind": kind, "hook": f"Missile number {i} leaves the water last.", "loop": f"Does missile {i} land first?",
            "rehook": f"The flight path of missile {i} is shorter.", "reward": f"Missile {i} lands first, by six minutes.",
            "first_frame": "launch", "first_text": [f"MISSILE {i}", "LAST OUT"], "first_sound": "hit"}


PLAN = {"long": LONG, "shorts": [short(1, "route"), short(2, "clock"), short(3, "question")]}


def passage(s):
    return f"{s['hook']} {s['loop']} {F * 2}\n\n{s['rehook']} {F * 2}{s['reward']} [A1, C]"


def script(plan=PLAN):
    a, b, c = plan["shorts"]
    return "\n\n".join(["# T", "Episode 047. Lane: test.", "## Cold open [SIMULATION]", f"{LONG['hook']} {F}[C]", f"{F}{LONG['loop']}",
                        "## Chapter 01: one [REAL DATA]", F, passage(a), "## Chapter 02: two [SIMULATION]", F, passage(b), f"{LONG['rehook']} {F}",
                        "## Chapter 03: three [SIMULATION]", F, passage(c), f"{F * 2}", f"{F}{LONG['reward']}",
                        "## End slate", "Next on the map: a quiet harbour."])


def make(tmp_path, plan=PLAN, text=None, name="047-x"):
    ep = tmp_path / name
    ep.mkdir()
    (ep / "script.md").write_text(text or script(), encoding="utf-8")
    if plan is not None:
        (ep / "hooks.json").write_text(json.dumps(plan), encoding="utf-8")
    return ep


def test_good_plan_is_clean(tmp_path):
    assert hooks.check(make(tmp_path)) == []


def edit(path, value):
    p = copy.deepcopy(PLAN)
    o = p
    for k in path[:-1]:
        o = o[k]
    o[path[-1]] = value
    return p


@pytest.mark.parametrize("plan,want", [
    (None, "missing"),
    ({"long": {}}, "cannot be read"),
    (edit(["shorts", 0, "hook"], "This line is nowhere."), "s1 hook: spoken 0 times"),
    (edit(["shorts", 0, "first_sound"], ""), "s1 first_sound"),
    (edit(["shorts", 0, "kind"], "list"), "s1 kind"),
    (edit(["shorts", 1, "loop"], PLAN["shorts"][1]["rehook"]), "s2 loop"),
    (edit(["shorts", 1, "rehook"], PLAN["shorts"][1]["loop"]), "s2 rehook: at"),
    (edit(["shorts", 2, "reward"], LONG["rehook"]), "s3"),
    (edit(["shorts", 0, "reward"], PLAN["shorts"][1]["reward"]), "stay inside one chapter"),
    (edit(["long", "hook"], LONG["loop"]), "long hook: must be the first words"),
    (edit(["long", "rehook"], LONG["hook"]), "long rehook: at 0%"),
    (edit(["long", "reward"], LONG["loop"]), "long reward"),
    (edit(["shorts"], PLAN["shorts"][:2]), "exactly three"),
    ({"long": None, "shorts": []}, "cannot be read"),
    ({"long": LONG, "shorts": ["a", "b", "c"]}, "cannot be read"),
    (edit(["shorts", 0, "kind"], ["route"]), "s1 kind"),
    (edit(["shorts", 0, "first_text"], "ONE LINE"), "s1 first_text"),
])
def test_bad_plan_is_caught(tmp_path, plan, want):
    assert any(want in f for f in hooks.check(make(tmp_path, plan))), hooks.check(tmp_path / "047-x")


def test_rehook_needed_only_over_40_s(tmp_path):
    p = edit(["shorts", 1, "rehook"], "")
    assert hooks.check(make(tmp_path, p, name="047-x")) == []
    s = PLAN["shorts"][1]["loop"]
    longer = script().replace(s, f"{s} {F}{F}")
    assert any("s2 rehook: missing" in f for f in hooks.check(make(tmp_path, p, longer, name="048-x")))


def test_words_after_the_reward_are_caught(tmp_path):
    r = PLAN["shorts"][0]["reward"]
    assert any("nothing follows the reward" in f for f in hooks.check(make(tmp_path, text=script().replace(r, r + " And so on."))))


def test_shorts_windows_must_match(tmp_path):
    ep = make(tmp_path)
    units = hooks.parse_script(script())
    t, tu = 0.0, []
    for u in units:
        d = hooks._n(u["text"]) / hooks.WPM * 60
        tu.append({**u, "start": round(t, 3), "end": round(t + d, 3)})
        t += d + .5
    (ep / "narration").mkdir()
    (ep / "narration" / "timing.json").write_text(json.dumps({"units": tu}), encoding="utf-8")
    cuts = []
    for s in PLAN["shorts"]:
        i, j = (hooks._find(units, s[k])[0][0] for k in ("hook", "reward"))
        cuts.append({"id": s["id"], "kind": s["kind"], "start": tu[i]["start"], "end": tu[j]["end"] + .3, "title": s["first_text"]})
    (ep / "shorts.json").write_text(json.dumps(cuts), encoding="utf-8")
    assert hooks.check(ep) == []
    cuts[1]["end"] += .3                              # .6 s after the reward: the next sentence is heard
    (ep / "shorts.json").write_text(json.dumps(cuts), encoding="utf-8")
    assert any("s2: shorts.json cuts" in f for f in hooks.check(ep))
    (ep / "shorts.json").write_text("[]", encoding="utf-8")
    assert any("not in shorts.json" in f for f in hooks.check(ep))


def test_a_passage_that_opens_a_chapter_is_caught(tmp_path):
    text = script().replace(f"## Chapter 02: two [SIMULATION]\n\n{F.strip()} \n\n", "## Chapter 02: two [SIMULATION]\n\n")
    assert text != script()
    assert any("s2 hook: opens a chapter" in f for f in hooks.check(make(tmp_path, text=text)))


def test_unlabelled_simulation_is_caught(tmp_path):
    assert any("must say so" in f for f in hooks.check(make(tmp_path, text=script().replace("simulated clock", "big old clock"))))


def test_quotes_match_as_spoken(tmp_path):
    u = [{"text": "The US calls it a dead hand."}, {"text": "Two."}]
    assert hooks._find(u, "The U.S. calls it a 'dead hand'. [A1, C]") == [(0, 0)]
    assert hooks._spoken("At six forty-two, a twenty-megaton warhead bursts.") == 7


@pytest.mark.parametrize("name,body", [("hooks.json", "{"), ("hooks.json", "[]"), ("shorts.json", "{"), ("shorts.json", '{"a": 1}'),
                                       ("shorts.json", '[{"id": "s1", "start": "1:20"}]'), ("narration/timing.json", "{}"), ("status.json", "{")])
def test_broken_files_never_raise(tmp_path, capsys, name, body):
    ep = make(tmp_path)
    (ep / "narration").mkdir()
    n = len(hooks.parse_script(script()))
    (ep / "narration" / "timing.json").write_text(json.dumps({"units": [{"start": i, "end": i + 1} for i in range(n)]}))
    (ep / name).write_text(body)
    hooks.run(ep)
    assert "HOOK PLAN" in capsys.readouterr().out


def test_switch(tmp_path, capsys):
    cfg = {"status": "test", "from_episode": 47, "episodes": 1}
    eps = {n: make(tmp_path, name=f"{n:03d}-x") for n in (46, 47, 48)}
    on = lambda c: [hooks.enabled(eps[n], c) for n in (46, 47, 48)]
    assert on(cfg) == [False, True, False]
    (eps[47] / "status.json").write_text('{"stage": "dropped"}')
    assert on(cfg)[2] is True                         # the test moves on when 047 is dropped
    (eps[47] / "status.json").write_text('{"stage": "uploaded"}')
    assert on(cfg)[2] is False
    assert on({**cfg, "status": "standard"}) == [False, True, True]
    (eps[47] / "hooks.json").unlink()                 # 047 got past its script without a plan: leave it, use 048
    assert on(cfg) == [False, False, True]
    (eps[47] / "hooks.json").write_text(json.dumps(PLAN))
    assert on({**cfg, "status": "off"}) == [False, False, False]
    hooks.run(eps[46])
    assert "OFF" in capsys.readouterr().out
