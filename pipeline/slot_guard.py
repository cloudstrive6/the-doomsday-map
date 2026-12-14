"""One produce attempt per slot, and none during a Claude cooldown. Runs in the produce `check` job, before any AI.

produce.yml has two timers for the same slot: tick.yml's dispatch (05:00 and 17:00 UTC, from cron-job.org) and the
workflow's own cron at 05:15 and 17:15 as a backup. Without this guard both start Claude, so a limit hit is repeated
(run 49137729480 and 49078893853, 2026-12-10 to 2026-12-13). The rule: of all produce runs created in the same slot, only
the one with the lowest run id may start the create job; a later one skips. A run that never started create (queue
full, check failed, cancelled) does not count as an attempt, so the backup still covers a missed tick.

Writes `skip=true|false` and `reason=...` to GITHUB_OUTPUT. The API lookup fails open: a GitHub API error never
blocks the slot (it logs a warning and lets this run go ahead).
"""
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cooldown

SLOT_HOURS = (5, 17)               # UTC; the tick dispatches then and the backup cron follows at :15


def slot_start(now):
    """The most recent 05:00 or 17:00 UTC at or before `now`."""
    now = now.astimezone(timezone.utc)
    cands = [now.replace(hour=h, minute=0, second=0, microsecond=0) for h in SLOT_HOURS]
    cands += [c - timedelta(days=1) for c in cands]
    return max(c for c in cands if c <= now)


def started_create(run, jobs):
    """Did this earlier run start (or is it about to start) the AI create job?"""
    if run.get("conclusion") == "cancelled":
        return False
    create = [j for j in jobs if j.get("name") == "create"]
    if create:
        return any(j.get("conclusion") not in ("skipped", "cancelled") for j in create)
    return run.get("status") != "completed"     # still in its check job: it may yet start create


def earlier_attempt(runs, jobs_of, this_id, start):
    """The id of an earlier run of this slot that attempted create, else None."""
    for run in sorted(runs, key=lambda r: r["id"]):
        if run["id"] >= this_id:
            break
        created = datetime.fromisoformat(run["created_at"].replace("Z", "+00:00"))
        if created >= start and started_create(run, jobs_of(run["id"])):
            return run["id"]
    return None


def _gh(path):
    out = subprocess.run(["gh", "api", path], check=True, capture_output=True, text=True, timeout=60).stdout
    return json.loads(out)


def decide(now, this_id, guard_slot, runs_of, jobs_of, cooldown_path=None):
    """Returns (skip, reason)."""
    until = cooldown.until_active(now, cooldown_path)
    if until:
        return True, f"Claude usage limit cooldown until {until.isoformat()}"
    if guard_slot:
        start = slot_start(now)
        try:
            other = earlier_attempt(runs_of(start), jobs_of, this_id, start)
        except Exception as e:                    # fail open: never lose a slot to an API hiccup
            print(f"::warning::slot guard could not read earlier runs ({type(e).__name__}); not skipping")
            return False, ""
        if other:
            return True, f"slot {start.isoformat()} already attempted by run {other}"
    return False, ""


def main(argv):
    this_id = int(argv[argv.index("--run-id") + 1])
    guard_slot = "--guard-slot" in argv
    repo = os.environ["GITHUB_REPOSITORY"]

    def runs_of(start):
        since = quote(">=" + start.strftime("%Y-%m-%dT%H:%M:%SZ"))
        return _gh(f"repos/{repo}/actions/workflows/produce.yml/runs?per_page=30&created={since}")["workflow_runs"]

    def jobs_of(run_id):
        return _gh(f"repos/{repo}/actions/runs/{run_id}/jobs?per_page=50")["jobs"]

    skip, reason = decide(datetime.now(timezone.utc), this_id, guard_slot, runs_of, jobs_of)
    print(f"skip={str(skip).lower()} {reason}")
    if skip:
        print(f"::notice::Produce skipped before any AI: {reason}")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"skip={str(skip).lower()}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
