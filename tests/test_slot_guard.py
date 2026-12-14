"""Idle Claude spend in produce: one attempt per slot, a cooldown after a confirmed limit, and no AI when the queue
is full. Offline: no Claude, no GitHub, no YouTube call is possible here."""
import datetime as dt
import json
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import cooldown  # noqa: E402
import slot_guard  # noqa: E402
import subscription  # noqa: E402

U = dt.timezone.utc


def t(h, m=0, day=13):
    return dt.datetime(2026, 12, day, h, m, tzinfo=U)


# ---------------------------------------------------------------- slot windows
@pytest.mark.parametrize("now,start", [
    (t(5, 0), t(5)), (t(5, 15), t(5)), (t(16, 59), t(5)), (t(17, 15), t(17)), (t(23, 59), t(17)),
    (t(0, 30, 14), t(17, 0, 13)), (t(4, 59, 14), t(17, 0, 13)), (t(5, 0, 14), t(5, 0, 14))])
def test_slot_start(now, start):
    assert slot_guard.slot_start(now) == start


# ---------------------------------------------------------------- one attempt per slot
def run(i, created, status="completed", conclusion="success"):
    return {"id": i, "created_at": created.strftime("%Y-%m-%dT%H:%M:%SZ"), "status": status, "conclusion": conclusion}


def job(name, conclusion, status="completed"):
    return {"name": name, "status": status, "conclusion": conclusion}


def test_backup_skips_when_the_tick_run_already_started_create():
    runs = [run(100, t(5, 1)), run(101, t(5, 15), "in_progress", None)]
    jobs = {100: [job("check", "success"), job("create", "failure")]}
    assert slot_guard.earlier_attempt(runs, lambda i: jobs[i], 101, t(5)) == 100


def test_tick_run_after_a_backup_attempt_is_skipped_too():
    runs = [run(100, t(5, 15)), run(101, t(5, 26), "queued", None)]
    jobs = {100: [job("check", "success"), job("create", None, "in_progress")]}
    assert slot_guard.earlier_attempt(runs, lambda i: jobs[i], 101, t(5)) == 100


def test_only_the_lowest_id_proceeds():
    runs = [run(100, t(5, 1), "in_progress", None), run(101, t(5, 1), "in_progress", None)]
    jobs = {100: [job("check", None, "in_progress")], 101: [job("check", None, "in_progress")]}
    f = lambda i: jobs[i]  # noqa: E731
    assert slot_guard.earlier_attempt(runs, f, 100, t(5)) is None
    assert slot_guard.earlier_attempt(runs, f, 101, t(5)) == 100


@pytest.mark.parametrize("earlier_run,earlier_jobs", [
    (run(100, t(5, 1)), [job("check", "success"), job("create", "skipped")]),       # queue was full: no AI ran
    (run(100, t(5, 1), conclusion="cancelled"), [job("check", "success"), job("create", "cancelled")]),
    (run(100, t(5, 1), conclusion="failure"), [job("check", "failure")]),            # the check itself failed
    (run(100, t(4, 59, 13) - dt.timedelta(hours=1)), [job("create", "failure")]),    # an earlier slot, not this one
])
def test_a_run_that_never_started_create_does_not_block_the_backup(earlier_run, earlier_jobs):
    assert slot_guard.earlier_attempt([earlier_run, run(101, t(5, 15))], lambda i: earlier_jobs, 101, t(5)) is None


def test_decide_cooldown_skips_every_run_and_slot_guard_only_when_asked(tmp_path):
    cf = tmp_path / "c.json"
    boom = lambda *a: (_ for _ in ()).throw(AssertionError("no API call expected"))  # noqa: E731
    cooldown.start("You've hit your limit", now=t(5), path=cf)
    skip, why = slot_guard.decide(t(6), 5, False, boom, boom, cf)
    assert skip and "cooldown" in why
    skip, _ = slot_guard.decide(t(11), 5, False, boom, boom, cf)          # 6 h later: window reopened
    assert not skip


def test_decide_guard_off_makes_no_api_call(tmp_path):
    boom = lambda *a: (_ for _ in ()).throw(AssertionError("no API call expected"))  # noqa: E731
    assert slot_guard.decide(t(5, 15), 5, False, boom, boom, tmp_path / "none.json") == (False, "")


def test_decide_fails_open_on_an_api_error(tmp_path):
    def bad(*a):
        raise RuntimeError("api down")
    assert slot_guard.decide(t(5, 15), 5, True, bad, bad, tmp_path / "none.json") == (False, "")


def test_decide_skips_when_the_tick_attempted(tmp_path):
    runs = lambda start: [run(100, t(5, 1)), run(101, t(5, 15))]  # noqa: E731
    jobs = lambda i: [job("create", "failure")]  # noqa: E731
    skip, why = slot_guard.decide(t(5, 16), 101, True, runs, jobs, tmp_path / "none.json")
    assert skip and "run 100" in why


# ---------------------------------------------------------------- cooldown file
def test_cooldown_default_epoch_and_never_shortened(tmp_path):
    cf = tmp_path / "c.json"
    assert cooldown.start("You've hit your limit", now=t(5), path=cf) == t(10)
    epoch = int(t(8).timestamp())
    assert cooldown.start(f"Claude AI usage limit reached|{epoch}", now=t(6), path=cf) == t(10)   # never shortened
    assert cooldown.until_active(t(9), cf) is not None
    assert cooldown.start(f"Claude AI usage limit reached|{epoch}", now=t(6), path=tmp_path / "e.json") == t(8)
    far = int((t(5) + dt.timedelta(days=30)).timestamp())
    assert cooldown.start(f"usage limit reached|{far}", now=t(5), path=tmp_path / "d.json") == t(10)
    assert cooldown.until_active(t(11), tmp_path / "missing.json") is None
    (tmp_path / "bad.json").write_text("nope")
    assert cooldown.until_active(t(5), tmp_path / "bad.json") is None


# ---------------------------------------------------------------- claude_run.sh with a fake claude
BASH = shutil.which("bash")


def _fake_claude(bin_dir, result_line):
    bin_dir.mkdir()
    exe = bin_dir / "claude"
    exe.write_text(f"#!/usr/bin/env bash\necho x >> \"$FAKE_CLAUDE_LOG\"\ncat <<'EOF'\n{result_line}\nEOF\nexit 1\n")
    exe.chmod(exe.stat().st_mode | stat.S_IEXEC)


def _run_script(tmp_path, result_line, cooldown_first=False):
    if not BASH:
        pytest.skip("bash not available")
    _fake_claude(tmp_path / "bin", result_line)
    env = dict(os.environ, PATH=str(tmp_path / "bin") + os.pathsep + os.environ["PATH"],
               CLAUDE_CODE_OAUTH_TOKEN="fake", FAKE_CLAUDE_LOG=str(tmp_path / "calls.log"),
               GITHUB_OUTPUT=str(tmp_path / "out.txt"), CLAUDE_COOLDOWN_FILE=str(tmp_path / "cd.json"),
               PYTHON_BIN=sys.executable)
    (tmp_path / "out.txt").write_text("")
    if cooldown_first:
        cooldown.start("You've hit your limit", path=tmp_path / "cd.json")
    py = tmp_path / "bin" / "python"
    py.write_text(f"#!/usr/bin/env bash\nexec \"{Path(sys.executable).as_posix()}\" \"$@\"\n")
    py.chmod(py.stat().st_mode | stat.S_IEXEC)
    r = subprocess.run([BASH, str(ROOT / "pipeline" / "claude_run.sh"), str(tmp_path / "o.jsonl"), "5", "prompt"],
                       cwd=ROOT, env=env, capture_output=True, text=True, timeout=120)
    calls = (tmp_path / "calls.log").read_text().count("x") if (tmp_path / "calls.log").exists() else 0
    return r, calls, (tmp_path / "out.txt").read_text(), (tmp_path / "cd.json").exists()


def test_confirmed_limit_records_cooldown_and_flags_quota(tmp_path):
    line = json.dumps({"type": "result", "is_error": True, "result": "You've hit your session limit"})
    r, calls, out, has_cd = _run_script(tmp_path, line)
    assert r.returncode == 0 and calls == 1 and "quota=true" in out and has_cd


def test_open_cooldown_starts_no_claude(tmp_path):
    line = json.dumps({"type": "result", "is_error": True, "result": "You've hit your session limit"})
    r, calls, out, _ = _run_script(tmp_path, line, cooldown_first=True)
    assert r.returncode == 0 and calls == 0 and "quota=true" in out


def test_plain_rate_limit_is_not_quota_and_starts_no_cooldown(tmp_path):
    line = json.dumps({"type": "result", "is_error": True, "result": "API Error 429: rate_limit"})
    r, calls, out, has_cd = _run_script(tmp_path, line)
    assert r.returncode != 0 and calls == 1 and "quota" not in out and not has_cd


# ---------------------------------------------------------------- queue full or idle: no AI
def _queue(monkeypatch, drop=None, wip=()):
    from studio import youtube, pipeline
    now = dt.datetime(2026, 12, 15, 0, 0, tzinfo=U)
    earliest = youtube._earliest(now)
    cands = [c for c in youtube._calendar(now, 9) if c >= earliest][:9]
    booked = [c.astimezone(U).isoformat().replace("+00:00", "Z") for i, c in enumerate(cands) if i != drop]
    monkeypatch.setattr(youtube, "_bookings", lambda n, live: (booked, booked))
    monkeypatch.setattr(pipeline, "in_progress", lambda: list(wip))
    return youtube.queue_status(now=now, live=False)


def test_full_queue_asks_for_no_episode(monkeypatch):
    assert _queue(monkeypatch)["need_episode"] is False


def test_a_gap_or_unfinished_episode_asks_for_one(monkeypatch):
    assert _queue(monkeypatch, drop=2)["need_episode"] is True
    assert _queue(monkeypatch, wip=[Path("episodes/031-x")])["need_episode"] is True
