"""Offline subscription and gate tests. Run with python -I pipeline/test_subscription.py."""
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import subscription as sub


class TestFallback(unittest.TestCase):
    def test_classification(self):
        for result, err, rc, expect in [
            ("You have hit your weekly limit", True, 1, 75),
            ("Usage limit reached", True, 0, 75),
            ("hit your limit", False, 0, 0),
            ("Invalid login", True, 1, 1),
            ("rate_limit", True, 1, 1),
            ("limit reached", True, 1, 1),
            ("completed", False, 75, 1),
        ]:
            line = json.dumps(dict(type="result", result=result, is_error=err))
            self.assertEqual(sub.classify(["garbage", line], rc), expect)
        self.assertEqual(sub.classify([], 75), 1)
        self.assertEqual(sub.classify([], 0), 1)

    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(root.name)
        self.ep = Path("episodes/031-sample")
        self.ep.mkdir(parents=True)

    def test_editorial_is_held(self):
        with patch("editorial.build") as build:
            self.assertEqual(sub.research(), 75)
            build.assert_called_once_with(sub.call)
        self.assertFalse(Path(".current_episode").exists())

    def test_existing_package_keeps_its_place(self):
        (self.ep / "status.json").write_text(json.dumps({"stage":"packaged","history":[{"note":"checked"}]}))
        for f in ("script_review.md", "visual_review.md", "thumb_review.md", "metadata.json"):
            (self.ep / f).write_text("PASS")
        with patch("editorial.build") as build:
            self.assertEqual(sub.research(), 0)
            build.assert_not_called()
        self.assertEqual(Path(".current_episode").read_text().strip(), self.ep.name)

    def test_private_dispatch(self):
        worker = Mock()
        worker.ask.return_value = " acknowledgment \n"
        with patch.dict(sys.modules, private_relay=worker), patch.dict(
                os.environ, SUBSCRIPTION_DISPATCH_TOKEN="offline-test", clear=True):
            self.assertEqual(sub.call("smoke"), "acknowledgment")
            worker.ask.assert_called_once_with("smoke", images=(), search=False, timeout=360)
            images = [Path("sheet_01.png")]
            sub.call("review", images)
            worker.ask.assert_called_with("review", images=images, search=False, timeout=360)
            sub.call("verify facts", search=True)
            worker.ask.assert_called_with("verify facts", images=(), search=True, timeout=360)

    def test_relay_failure_is_closed(self):
        worker = Mock()
        worker.ask.side_effect = ["   ", RuntimeError("worker unavailable")]
        with patch.dict(sys.modules, private_relay=worker), patch.dict(
                os.environ, SUBSCRIPTION_DISPATCH_TOKEN="offline-test", clear=True):
            for _ in range(2):
                with self.assertRaises(RuntimeError):
                    sub.call("review")
        self.assertFalse((self.ep / "review_final.md").exists())

    def test_growth_is_advisory(self):
        Path("data").mkdir()
        Path("data/scorecard.md").write_text("Example scorecard")
        with patch.object(sub, "call", return_value="# Growth review\n" + "Example observations. " * 10) as relay:
            self.assertEqual(sub.growth(), 0)
            self.assertIn("Example scorecard", relay.call_args.args[0])
        self.assertEqual(len(list(Path("data/insights").glob("*-subscription.md"))), 1)
        self.assertFalse(Path("data/ideas.md").exists())

    def test_missing_dispatch(self):
        with patch.dict(os.environ, {}, clear=True), self.assertRaises(RuntimeError):
            sub.call("test")

    def test_missing_frames(self):
        (self.ep / "build/review").mkdir(parents=True)
        with patch.dict(os.environ, EP=self.ep.name), self.assertRaises(RuntimeError):
            sub.review()

    def test_review(self):
        frames = self.ep / "build/review"
        frames.mkdir(parents=True)
        for i in range(16):
            (frames / f"long_{i}.png").touch()
        for f in ("review/sheet_00.png", "review/shots.txt", "thumb_a.png", "qc.json"):
            (self.ep / "build" / f).touch()
        for f in ("script.md", "metadata.json", "research.md"):
            (self.ep / f).touch()
        Path("pipeline/prompts").mkdir(parents=True)
        Path("pipeline/prompts/review_final.md").touch()
        Path("CLAUDE.md").touch()
        with patch.dict(os.environ, EP=self.ep.name), patch.object(sub, "call", return_value="PASS") as call:
            with self.assertRaises(RuntimeError):
                sub.review()
            self.assertFalse((self.ep / "review_final.md").exists())
            call.return_value = ("FAIL\nHook and opening Story pacing Map readability Subject and fidelity "
                                 "Motion and pacing Packaging Accuracy and labelling near_still pace: mean")
            self.assertEqual(sub.review(), 0)
            self.assertTrue((self.ep / "review_final.md").read_text().startswith("FAIL"))


if __name__ == "__main__":
    unittest.main()
