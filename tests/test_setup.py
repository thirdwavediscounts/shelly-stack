"""Exercise local setup in temporary checkouts with an isolated home."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/setup-stack/scripts/attach.py"
NAMES = ("design-principles", "project-goals", "empirical-research")


class SetupTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.env = {"HOME": str(self.home), "PATH": os.environ["PATH"]}
        self.repo = self.home / "example project"
        self.profile = self.home / ".local/share/decision-stacks/example"
        for name in NAMES:
            folder = self.profile / name
            folder.mkdir(parents=True)
            (folder / "SKILL.md").write_text(f"---\nname: {name}\ndescription: Test\n---\nExample\n")
        self.git("init", "-q", str(self.repo), cwd=self.home)

    def git(self, *args, cwd=None):
        return subprocess.check_output(["git", *args], cwd=cwd or self.repo, env=self.env, text=True)

    def attach(self, *args, cwd=None, expect_success=True):
        run = subprocess.run([sys.executable, SCRIPT, *args], cwd=cwd or self.repo,
                             env=self.env, capture_output=True, text=True)
        self.assertEqual(run.returncode, 0 if expect_success else 2, run.stderr)

    def test_shared_profile_and_clean_rerun(self):
        self.attach("example")
        exclude = self.repo / ".git/info/exclude"
        first = exclude.read_bytes()
        self.attach("example")
        self.assertEqual(first, exclude.read_bytes())
        second = self.home / "second"
        self.git("init", "-q", str(second))
        self.attach("example", cwd=second)
        for checkout in (self.repo, second):
            self.assertEqual(self.git("status", "--porcelain", cwd=checkout), "")
            for name in NAMES:
                link = checkout / ".codex/skills" / name
                self.assertTrue(link.samefile(self.profile / name))

    def test_local_client_directory(self):
        self.attach("example", "--folder", ".claude")
        self.assertTrue((self.repo / ".claude/skills/project-goals").samefile(self.profile / "project-goals"))
        self.assertFalse((self.repo / ".codex").exists())
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_conflict_stops_before_any_links(self):
        conflict = self.repo / ".agents/skills" / NAMES[-1]
        conflict.mkdir(parents=True)
        self.attach("example", expect_success=False)
        self.assertTrue(conflict.is_dir())
        self.assertFalse((self.repo / ".codex").exists())

    def test_preserve_local_skills_and_tracked_paths(self):
        folder = self.repo / ".codex/skills" / NAMES[-1]
        folder.mkdir(parents=True)
        existing = folder / "SKILL.md"
        existing.write_text("locally owned")
        self.attach("example", expect_success=False)
        self.assertEqual(existing.read_text(), "locally owned")
        self.git("add", "-f", str(existing))
        existing.unlink()
        folder.rmdir()
        self.attach("example", expect_success=False)
        self.assertEqual(list(folder.parent.iterdir()), [])

    def test_reject_escape_and_wrong_root(self):
        self.attach("../example", expect_success=False)
        nested = self.repo / "nested"
        nested.mkdir()
        self.attach("example", cwd=nested, expect_success=False)
        (self.repo / ".codex").symlink_to(nested)
        self.attach("example", expect_success=False)
        self.assertEqual(list(nested.iterdir()), [])

    def test_only_setup_ships(self):
        manifests = [json.loads((ROOT / path).read_text()) for path in
                     ("plugin.json", ".codex-plugin/plugin.json", ".claude-plugin/plugin.json")]
        self.assertEqual(len({m["version"] for m in manifests}), 1)
        self.assertEqual({m["name"] for m in manifests}, {"shelly-stack"})
        self.assertEqual(list((ROOT / "skills").glob("*/SKILL.md")), [SCRIPT.parents[1] / "SKILL.md"])
        for path in (".claude-plugin/marketplace.json", ".agents/plugins/marketplace.json"):
            self.assertEqual(json.loads((ROOT / path).read_text())["plugins"][0]["name"], "shelly-stack")
