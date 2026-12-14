"""Claude usage-limit cooldown, shared by the workflows through one small committed file (data/claude_cooldown.json).

A confirmed subscription limit (the strict wording in subscription.classify, never a plain rate_limit) records when
the window should reopen: the reset epoch if the message carries one, else now + 5 h. Until then pipeline/claude_run.sh
starts no Claude and the produce check job asks for no new episode. Run as `python -I pipeline/cooldown.py active`
(exit 0 while the cooldown is open).
"""
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

FILE = Path(os.environ.get("CLAUDE_COOLDOWN_FILE") or "data/claude_cooldown.json")   # the env var is for tests
DEFAULT = timedelta(hours=5)       # the subscription's session window
MAX = timedelta(days=7)            # a reset time further out than the weekly window is not trusted
_EPOCH = re.compile(r"usage limit reached\|(\d{10})", re.I)


def _utc(now=None):
    return now or datetime.now(timezone.utc)


def reset_from(message, now=None):
    m = _EPOCH.search(message or "")
    if not m:
        return None
    t = datetime.fromtimestamp(int(m.group(1)), timezone.utc)
    return t if _utc(now) < t <= _utc(now) + MAX else None


def until_active(now=None, path=None):
    """Reset time while the cooldown is open, else None. An unreadable file counts as no cooldown."""
    try:
        until = datetime.fromisoformat(json.loads(Path(path or FILE).read_text(encoding="utf-8"))["until"].replace("Z", "+00:00"))
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None
    if until.tzinfo is None:
        until = until.replace(tzinfo=timezone.utc)
    return until if _utc(now) < until else None


def start(message="", now=None, path=None):
    """Record a confirmed limit; never shorten a cooldown that is already open. Returns the reset time."""
    t = _utc(now)
    until = reset_from(message, t) or t + DEFAULT
    old = until_active(t, path)
    if old and old > until:
        return old
    p = Path(path or FILE)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"until": until.replace(microsecond=0).isoformat().replace("+00:00", "Z"),
                             "set_at": t.replace(microsecond=0).isoformat().replace("+00:00", "Z")}) + "\n",
                 encoding="utf-8")
    return until


if __name__ == "__main__":
    if sys.argv[1:] == ["active"]:
        u = until_active()
        if u:
            print(f"Claude usage limit cooldown until {u.isoformat()}")
        sys.exit(0 if u else 1)
    sys.exit("usage: cooldown.py active")
