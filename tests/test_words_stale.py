"""words.json must be rebuilt whenever the narration is newer (034 crashed staging 2026-12-16 to 2026-12-20)."""
import json
import os
import time

from studio import pipeline


def _ep(tmp_path, words=True):
    ep = tmp_path / "034-test"
    nar = ep / "narration"
    nar.mkdir(parents=True)
    (nar / "timing.json").write_text(json.dumps({"units": [], "total_seconds": 1}), encoding="utf-8")
    (nar / "narration.wav").write_bytes(b"RIFF")
    if words:
        (nar / "words.json").write_text("[]", encoding="utf-8")
    return ep


def test_missing_words_is_stale(tmp_path):
    assert pipeline.words_stale(_ep(tmp_path, words=False))


def test_fresh_words_not_stale(tmp_path):
    ep = _ep(tmp_path)
    w = ep / "narration" / "words.json"
    later = time.time() + 5
    os.utime(w, (later, later))
    assert not pipeline.words_stale(ep)


def test_words_older_than_audio_is_stale(tmp_path):
    ep = _ep(tmp_path)
    w = ep / "narration" / "words.json"
    os.utime(w, (time.time() - 60, time.time() - 60))
    assert pipeline.words_stale(ep)


def test_no_narration_is_not_stale(tmp_path):
    ep = tmp_path / "x"
    ep.mkdir()
    assert not pipeline.words_stale(ep)


def test_ensure_words_aligns_when_missing(tmp_path, monkeypatch):
    ep = _ep(tmp_path, words=False)
    called = []

    def fake_align(e, heard=None):
        called.append(e)
        (e / "narration" / "words.json").write_text('[{"word": "a", "start": 0, "end": 1}]', encoding="utf-8")
        return e / "narration" / "words.json"

    import sys
    import types
    import studio.align
    monkeypatch.setitem(sys.modules, "faster_whisper", types.ModuleType("faster_whisper"))
    monkeypatch.setattr(studio.align, "align", fake_align)
    assert pipeline.ensure_words(ep) is True
    assert called == [ep]
    assert pipeline.ensure_words(ep) is False


def test_empty_words_file_is_stale(tmp_path):
    ep = _ep(tmp_path)
    (ep / "narration" / "words.json").write_bytes(b"")
    later = time.time() + 5
    os.utime(ep / "narration" / "words.json", (later, later))
    assert pipeline.words_stale(ep)


def test_missing_aligner_gives_a_clear_stop(tmp_path, monkeypatch):
    import sys
    import pytest
    monkeypatch.setitem(sys.modules, "faster_whisper", None)   # import raises ImportError
    with pytest.raises(SystemExit, match="studio align"):
        pipeline.ensure_words(_ep(tmp_path, words=False))


def test_shotlist_aligns_before_running_the_director_script(tmp_path, monkeypatch):
    ep = _ep(tmp_path, words=False)
    order = []
    monkeypatch.setattr(pipeline, "ensure_words", lambda e: order.append("align"))
    monkeypatch.setattr(pipeline.subprocess, "run", lambda *a, **k: order.append("shotlist.py"))
    monkeypatch.setattr(pipeline, "snap_boundaries", lambda e: order.append("snap"))
    import studio.build
    monkeypatch.setattr(studio.build, "stage", lambda e: None)
    monkeypatch.setattr(studio.build, "validate", lambda e: [])
    pipeline.shotlist(ep)
    assert order[:2] == ["align", "shotlist.py"]
