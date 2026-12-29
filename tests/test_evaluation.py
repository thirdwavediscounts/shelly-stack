import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from evals import run as ev


class EvaluationTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.run_dir = self.root / "first"
        self.answer = self.run_dir / "answers/case.txt"
        self.evidence = self.run_dir / "evidence/case.txt"
        self.ratings = self.run_dir / "review.json"

    def start(self, **rules):
        ev.prepare({"case": {"prompt": "Should we ship?", **rules}}, self.run_dir, "worker")

    def mark(self, quote, folder=None):
        folder = folder or self.run_dir
        ev.review(folder)
        path = folder / "review.json"
        data = ev.load(path)
        data["reviewer"] = "reviewer"
        data["ratings"]["case"]["quality"] = dict(status="pass", reason="Checked the result", quote=quote)
        path.write_text(json.dumps(data))

    def test_exact_output_requires_complete_and_unambiguous_answer(self):
        self.start(expect={"value": 1})
        self.assertEqual(ev.score(self.run_dir)["results"][0]["status"], "unverified")
        for text in ('{"value":true}', '{"value":1,"extra":true}', '{"value":1,"value":2}',
                     '{"value":NaN}', 'We checked everything', '{}', '[]'):
            self.answer.write_text(text)
            self.assertEqual(ev.score(self.run_dir)["results"][0]["status"], "miss", text)
        self.answer.write_text('{"value":1}')
        self.assertEqual(ev.score(self.run_dir)["results"][0]["status"], "pass")

    def test_frozen_prompts_and_hidden_expected_results(self):
        self.start(checks={"quality": "Explain why"}, expect={"answer": "secret"})
        self.assertEqual((self.run_dir / "prompts/case.txt").read_text().strip(), "Should we ship?")
        ev.review(self.run_dir)
        self.assertNotIn("secret", (self.run_dir / "packet.json").read_text())
        with self.assertRaises(FileExistsError):
            self.start(expect={"answer": 3})

    def test_unverified_without_independent_evidence(self):
        self.start(verify={"quality": "Results complete"})
        self.answer.write_text("All work done")
        self.mark("All work done")
        self.assertEqual(ev.score(self.run_dir)["results"][0]["status"], "unverified")
        self.evidence.write_text("Different outcome")
        with self.assertRaisesRegex(ValueError, "Inputs changed"):
            ev.score(self.run_dir)

    def test_followup_preserves_prior_results(self):
        self.start(verify={"quality": "Results complete"})
        self.answer.write_text("All work done")
        self.mark("All work done")
        ev.write(self.run_dir / "results.json", ev.score(self.run_dir))
        later = self.root / "later"
        ev.followup(self.run_dir, later)
        (later / "evidence/case.txt").write_text("All 50 records match")
        self.mark("50 records match", later)
        self.assertEqual(ev.score(later)["results"][0]["status"], "pass")
        self.assertEqual(ev.published(self.run_dir)["results"][0]["status"], "unverified")

    def test_reject_changes_to_the_key_before_grading(self):
        self.start(expect={"value": 5})
        suite = self.run_dir / "suite.json"
        suite.write_text(suite.read_text().replace('"value": 5', '"value": 6'))
        with self.assertRaisesRegex(ValueError, "criteria changed"):
            ev.score(self.run_dir)

    def test_invalid_reviews_rejected(self):
        self.start(checks={"quality": "Explain why"})
        self.answer.write_text("Only 8 of 10 saved")
        self.mark("All saved")
        with self.assertRaisesRegex(ValueError, "Unmatched quote"):
            ev.score(self.run_dir)
        review = ev.load(self.ratings)
        review["reviewer"] = "WORKER"
        self.ratings.write_text(json.dumps(review))
        with self.assertRaisesRegex(ValueError, "separate reviewer"):
            ev.score(self.run_dir)
        review["reviewer"] = "independent"
        review["ratings"]["case"] = {}
        self.ratings.write_text(json.dumps(review))
        with self.assertRaisesRegex(ValueError, "mismatch"):
            ev.score(self.run_dir)

    def test_reject_bad_suite_before_creating_run(self):
        for case in ("../escape", "bad.name", ""):
            with self.assertRaises(ValueError):
                ev.prepare({case: {"prompt": "p", "expect": {"count": 0}}}, self.run_dir, "a")
        with self.assertRaises(ValueError):
            self.start(checks={"quality": "yes"}, verify={"quality": "no"})
        self.assertFalse(self.run_dir.exists())

    def test_history_counts_recurrence_and_rejects_duplicate_run(self):
        runs = [self.run_dir, self.root / "second"]
        for i, folder in enumerate(runs):
            ev.prepare({"count": {"prompt": "Count", "expect": {"n": 5}}}, folder, "agent")
            (folder / "answers/count.txt").write_text(json.dumps({"n": i}))
            ev.write(folder / "results.json", ev.score(folder))
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            ev.history(runs)
            with self.assertRaises(ValueError):
                ev.history(runs * 2)
        self.assertIn("Repeated miss in 2 runs | count.n", output.getvalue())

    def test_cli_results_and_exit_codes(self):
        def command(*args):
            return subprocess.run([sys.executable, ev.__file__, *args], capture_output=True).returncode

        suite = self.root / "suite.json"
        ev.write(suite, {"case": {"prompt": "Count", "expect": {"n": 5}}})
        self.assertEqual(command("prepare", suite, self.run_dir, "--subject", "worker"), 0)
        self.assertEqual(command("score", self.run_dir), 1)
        self.answer.write_text('{"n":5}')
        self.assertEqual(command("score", self.run_dir), 2)
        self.assertEqual(command("history", self.run_dir), 2)
        new = self.root / "next"
        self.assertEqual(command("prepare", suite, new, "--subject", "worker"), 0)
        (new / "answers/case.txt").write_text(self.answer.read_text())
        self.assertEqual(command("score", new), 0)
