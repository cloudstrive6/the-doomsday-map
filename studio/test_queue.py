"""No upload or live network. Run with python -m unittest studio.test_queue."""
import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from . import pipeline, youtube, shorts

NOW = dt.datetime(2026, 12, 10, 1, tzinfo=dt.timezone.utc)


class QueueTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.episodes = self.root / "episodes"
        self.episodes.mkdir()
        for mod in (pipeline, youtube):
            p = patch.object(mod, "ROOT", self.root)
            p.start()
            self.addCleanup(p.stop)
        p = patch.object(youtube, "yt", side_effect=AssertionError("Unexpected live request"))
        p.start()
        self.addCleanup(p.stop)

    def add(self, n, timestamp=None, *, vid=None, stage="uploaded"):
        ep = self.episodes / str(n)
        ep.mkdir()
        when = timestamp or pipeline.iso(NOW.replace(hour=0) + dt.timedelta(days=n))
        (ep / "metadata.json").write_text(json.dumps({"publish_at": when, "youtube_id": vid or str(n)}))
        (ep / "status.json").write_text(json.dumps({"stage": stage, "history": []}))
        return ep

    def status(self):
        return youtube.queue_status(now=NOW, live=False)

    def test_empty(self):
        q = self.status()
        self.assertEqual((q["target"], q["queued"], q["need_episode"]), (7, 0, True))
        self.assertEqual(q["missing_dates"][0], "2026-12-10")

    def test_full(self):
        for n in range(1, 8):
            self.add(n)
        self.assertFalse(self.status()["need_episode"])
        self.assertEqual(self.status()["queued"], 7)

    def test_later_date_cannot_hide_gap(self):
        for n in (1, 2, 4, 5, 6, 7, 8):
            self.add(n)
        self.assertEqual(self.status()["missing_dates"], ["2026-12-12"])

    def test_two_uploads_same_ny_date(self):
        self.add(1)
        self.add(2, "2026-12-11T02:00:00Z")
        self.assertEqual(self.status()["queued"], 1)
        slot = youtube.next_publish_slot(["2026-12-11T02:00:00Z"], now=NOW)
        self.assertEqual(pipeline.iso(slot), "2026-12-12T00:00:00Z")

    def test_duplicate_identity_stops(self):
        self.add(1)
        self.add(2, vid="1")
        with self.assertRaisesRegex(RuntimeError, "multiple"):
            self.status()

    def test_past_drafts_and_unfinished_do_not_count(self):
        self.add(0)
        self.add(1, stage="qc_passed")
        (self.episodes / "2").mkdir()
        (self.episodes / "2/metadata.json").write_text('{"publish_at":"2026-12-12T00:00:00Z"}')
        self.assertEqual(self.status()["queued"], 0)
        self.assertEqual(self.status()["in_progress"], ["1"])

    def test_live_move_is_authoritative(self):
        self.add(1)
        with patch.object(youtube, "_live_times", return_value={"1": "2026-12-12T00:00:00Z"}):
            q = youtube.queue_status(now=NOW, live=True)
        self.assertEqual(q["verification"], "youtube")
        self.assertEqual(q["queued"], 1)
        self.assertEqual(q["missing_dates"][0], "2026-12-10")

    def test_missing_remote_receipt_halts(self):
        self.add(1)
        with patch.object(youtube, "_live_times", return_value={}):
            with self.assertRaisesRegex(RuntimeError, "not confirmed"):
                youtube.queue_status(now=NOW, live=True)

    def test_api_outage_halts(self):
        self.add(1)
        with patch.object(youtube, "yt", side_effect=TimeoutError):
            with self.assertRaises(TimeoutError):
                youtube.queue_status(now=NOW, live=True)

    def test_batching_and_rejected(self):
        api = Mock()
        api.videos.return_value.list.return_value.execute.return_value = {"items": [
            {"id": "2", "status": {"privacyStatus": "private", "publishAt": "2026-12-11T00:00:00Z",
                                   "uploadStatus": "rejected"}}]}
        with patch.object(youtube, "yt", return_value=api):
            self.assertEqual(youtube._live_times([str(n) for n in range(51)]), {})
        self.assertEqual(api.videos.return_value.list.call_count, 2)

    def test_inside_window_and_dst(self):
        self.add(1)
        now = NOW.replace(hour=21)
        self.assertEqual(youtube.queue_status(now=now, live=False)["queued"], 1)
        self.assertEqual(pipeline.iso(youtube.next_publish_slot([], now=now)), "2026-12-12T00:00:00Z")
        summer = NOW.replace(month=7)
        self.assertEqual(pipeline.iso(youtube.next_publish_slot([], now=summer)), "2026-07-10T23:00:00Z")

    def test_partial_retry_uses_original_date(self):
        ep = self.add(1, "2099-12-11T00:00:00Z", stage="qc_passed")
        (ep / "shorts.json").write_text("[]")
        with patch.object(youtube, "upload_episode", side_effect=AssertionError), \
             patch.object(pipeline, "slot", side_effect=AssertionError), \
             patch.object(youtube, "_live_times", return_value={"1": "2099-12-11T00:00:00Z"}), \
             patch.object(shorts, "publish", return_value=[]) as publish:
            pipeline.upload_all(ep)
        publish.assert_called_once_with(ep, pipeline.shorts_times(youtube._parse_utc("2099-12-11T00:00:00Z")))
        self.assertEqual(pipeline.get_stage(ep), "uploaded")

    def test_unconfirmed_retry_stops_before_shorts(self):
        ep = self.add(1, "2099-12-11T00:00:00Z", stage="qc_passed")
        (ep / "shorts.json").write_text("[]")
        with patch.object(youtube, "_live_times", return_value={}), \
             patch.object(shorts, "publish", side_effect=AssertionError):
            with self.assertRaisesRegex(RuntimeError, "confirm"):
                pipeline.upload_all(ep)
        self.assertEqual(pipeline.get_stage(ep), "qc_passed")


if __name__ == "__main__":
    unittest.main()
