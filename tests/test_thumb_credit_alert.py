import types

import pytest

from studio import __main__ as cli
from studio import imagegen, notify


@pytest.mark.parametrize("error,alerts", [("Gemini image failed: HTTP 402: credits depleted", 1), ("Gemini image failed: HTTP 500: x", 0)])
def test_only_an_empty_credit_alerts(tmp_path, monkeypatch, error, alerts):
    ep = tmp_path / "048-x"
    ep.mkdir()
    sent = []

    def fail(*a, **k):
        raise RuntimeError(error)
    monkeypatch.setattr(imagegen, "generate", fail)
    monkeypatch.setattr(notify, "send", sent.append)
    with pytest.raises(RuntimeError):
        cli.cmd_thumbimages(types.SimpleNamespace(episode=str(ep), force=False))
    assert len(sent) == alerts


def test_a_broken_alert_keeps_the_real_error(tmp_path, monkeypatch):
    ep = tmp_path / "048-x"
    ep.mkdir()

    def fail(*a, **k):
        raise RuntimeError("HTTP 402")

    def broken(text):
        raise OSError("no network")
    monkeypatch.setattr(imagegen, "generate", fail)
    monkeypatch.setattr(notify, "send", broken)
    with pytest.raises(RuntimeError, match="402"):
        cli.cmd_thumbimages(types.SimpleNamespace(episode=str(ep), force=False))
