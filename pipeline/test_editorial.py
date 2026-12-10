"""Offline end-to-end tests using fabricated observations, no publishing or credentials."""
import copy
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import editorial as ed


def fixtures():
    facts = [{"id": f"{key}{i}", "claim": f"2024-01-08 Public school data row number {key}{i}.",
              "sources": ["https://example.org/a", "https://example.net/b"]}
             for key, n in [("A", 25), ("B", 6)] for i in range(1, n + 1)]
    research = {"checked_on": datetime.now(timezone.utc).date().isoformat(),
                "framing": "An example for automated validation only.", "facts": facts}
    units = [{"id": f"p{i:02d}", "tag": "REAL DATA", "section": "Families",
              "text": "Families speak about learning in a different classroom each day. " * 4,
              "refs": ["A1"]} for i in range(1, 41)]
    units[0].update(tag="SIMULATION", text="Morning has arrived. This is a simulation and it has not happened.")
    units[1].update(tag="REAL HISTORY", refs=["B1"])
    units[-2].update(section="The day after", tag="SIMULATION")
    units[-1].update(section="End slate", tag="SIMULATION", text="What would a class remember?")
    script = {"title": "What if the classroom changed?", "paragraphs": units}
    ids = [u["id"] for u in units]
    def review(items):
        return {"verdict": "PASS", "findings": [],
                "checks": [{"id": k, "evidence": f"Example evidence for test row {k}."} for k in items]}
    shots = {"shots": [{"id": u["id"], "tag": u["tag"], "subject": "The same desk.", "movement": "Slow zoom out.",
                         "reveal": "Class notes in pencil."} for u in units]}
    pack = {"titles": [f"What if the classroom changed {i}?" for i in range(3)],
            "description": "The classroom story is a simulation based on historical information from public records.",
            "thumbnails": [{"copy": "A desk", "concept": "Empty desk from overhead."} for i in range(3)],
            "shorts": [{"first": ids[i], "last": ids[i+2], "title": "An imagined first day"} for i in (0, 4, 8)]}
    return [research, script, review(ids), shots, pack, review(ids + ["titles", "description", "thumbnails", "shorts"])]


class Editorial(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name) / "continuity"
        self.folder = self.base / next(iter(ed.TOPICS))
        self.items = fixtures()

    def run_draft(self, items):
        mock = Mock(side_effect=[json.dumps(v) if isinstance(v, dict) else v for v in items])
        ed.build(mock, self.base)
        return mock

    def test_end_to_end(self):
        mock = self.run_draft(self.items)
        self.assertEqual([c.kwargs["search"] for c in mock.call_args_list], [True, False, True, False, False, False])
        manifest = json.loads((self.folder / "handoff.json").read_text())
        self.assertEqual(manifest, ed.manifest(self.folder))
        self.assertFalse(manifest["publishable"])
        self.assertIn("## Families [REAL HISTORY]", (self.folder / "script.md").read_text())
        self.assertFalse((self.folder / "shotlist.py").exists())

    def test_resume_after_interruption(self):
        with self.assertRaises(TimeoutError):
            self.run_draft(self.items[:3] + [TimeoutError()])
        self.assertFalse((self.folder / "handoff.json").exists())
        self.assertEqual(self.run_draft(self.items[3:]).call_count, 3)

    def test_rejection(self):
        self.items[2]["verdict"] = "FAIL"
        with self.assertRaises(ed.Hold):
            self.run_draft(self.items)
        self.assertFalse((self.folder / "handoff.json").exists())
        self.assertFalse((self.folder / "shots.json").exists())

    def test_revision_is_required(self):
        failed = {"verdict": "FAIL", "checks": [], "findings": ["Correct the first classroom example."]}
        with self.assertRaises(ed.Hold):
            self.run_draft(self.items[:2] + [failed])
        with self.assertRaisesRegex(ed.Hold, "Rejected work must change"):
            self.run_draft([self.items[1]])
        # A new UTC day or a human correction can invalidate the old draft.
        self.items[1]["paragraphs"][1]["text"] += " The teacher asks a question."
        (self.folder / "script.sha256").write_text("changed")
        retried = self.run_draft(self.items[1:])
        self.assertIn("Correct the first classroom example.", retried.call_args_list[0].args[0])
        self.assertTrue((self.folder / "handoff.json").exists())

    def test_blocked(self):
        with self.assertRaises(ed.Hold):
            self.run_draft([{"blocked": True}])

    def test_no_duplicate_bundle(self):
        for _ in ed.TOPICS:
            self.run_draft(self.items)
        self.assertEqual(self.run_draft([]).call_count, 0)
        self.assertEqual(len(list(self.base.glob("*/handoff.json"))), len(ed.TOPICS))

    def test_changed_file(self):
        self.run_draft(self.items)
        (self.folder / "script.md").write_text("altered")
        with self.assertRaises(ed.Hold):
            self.run_draft([])

    def test_data_and_source_gates(self):
        bad = copy.deepcopy(self.items[0])
        bad["facts"][0]["sources"][1] = "https://www.example.org/a"
        with self.assertRaises(ed.Hold):
            ed.check_research(bad)
        self.items[1]["paragraphs"][1]["refs"] = ["B44"]
        with self.assertRaises(ed.Hold):
            ed.check_script(self.items[1], self.items[0])

    def test_plan_gates(self):
        self.items[3]["shots"].pop()
        with self.assertRaises(ed.Hold):
            ed.check_shots(self.items[3], self.items[1]["paragraphs"])
        self.items[4]["shorts"][1]["first"] = "p02"
        with self.assertRaises(ed.Hold):
            ed.check_packaging(self.items[4], self.items[1]["paragraphs"])


if __name__ == "__main__":
    unittest.main()
