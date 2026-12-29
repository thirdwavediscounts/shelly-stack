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
        self.instructions = self.home / ".codex/AGENTS.md"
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
        self.assertFalse(self.instructions.exists())
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_clients_share_live_files_and_register_once(self):
        gemini = self.home / ".gemini/GEMINI.md"
        gemini.parent.mkdir()
        gemini.write_text("My preferences")
        claude = self.home / "custom claude"
        self.env["CLAUDE_CONFIG_DIR"] = str(claude)
        clients = {".codex": self.instructions, ".agents": gemini,
                   ".claude": claude / "rules/decision-stack.md"}
        for folder in clients:
            self.attach("example", "--folder", folder)
        for folder, guide in clients.items():
            original = guide.read_bytes()
            self.attach("example", "--folder", folder)
            self.assertEqual(guide.read_bytes(), original)
            self.assertEqual(guide.read_text().count(str(self.repo)), 1)
            command = guide.read_text().split("```sh\n")[1].splitlines()[0]
            self.assertTrue(command.startswith(f"cat {folder}/skills/"))
            for key in NAMES:
                link = self.repo / folder / "skills" / key
                self.assertTrue(link.samefile(self.profile / key))
        self.assertTrue(gemini.read_text().startswith("My preferences"))
        for key in NAMES:
            file = self.repo / ".agent/skills" / key / "SKILL.md"
            self.assertIn(f".agents/skills/{key}/SKILL.md", file.read_text())
            self.assertNotIn("Example", file.read_text())
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_skip_client_registration_and_preserve_existing_skill(self):
        existing = self.repo / ".agent/skills/project-goals/SKILL.md"
        existing.parent.mkdir(parents=True)
        existing.write_text("Local content")
        self.attach("example", "--folder", ".agents", expect_success=False)
        self.assertEqual(existing.read_text(), "Local content")
        self.assertFalse((self.repo / ".agents").exists())
        existing.unlink()
        existing.parent.rmdir()
        for folder in (".claude", ".agents"):
            self.attach("example", "--folder", folder, "--links-only")
        self.assertFalse((self.home / ".gemini").exists())
        self.assertFalse((self.home / ".claude").exists())

    def test_automatic_read_preserves_instructions_and_uses_current_profile(self):
        personal = self.instructions
        personal.parent.mkdir()
        personal.write_bytes(b"Personal notes\r\n")
        project = self.repo / "AGENTS.md"
        project.write_text("Project notes")
        self.attach("example")
        first = personal.read_bytes()
        self.assertTrue(first.startswith(b"Personal notes\r\n"))
        self.assertEqual(project.read_text(), "Project notes")
        self.attach("example")
        self.assertEqual(first, personal.read_bytes())
        with personal.open("a") as file:
            file.write("Later notes")
        other = self.home / "other"
        other.mkdir()
        self.attach("example", cwd=other)
        text = personal.read_text()
        self.assertTrue(text.endswith("Later notes"))
        self.assertEqual(text.count("<!-- setup-stack:start -->"), 1)
        self.assertEqual(text.count(f"- `{self.repo}`"), 1)
        self.assertEqual(text.count(f"- `{other}`"), 1)
        cmd = text.split("```sh\n")[1].split("\n")[0]
        for name in NAMES:
            (self.profile / name / "SKILL.md").write_text(f"Private decision {name}\n")
        for folder in (self.repo, other):
            output = subprocess.check_output(["bash", "-c", cmd], cwd=folder, env=self.env, text=True)
            self.assertEqual(output, "".join(f"Private decision {name}\n" for name in NAMES))
        self.assertNotIn("Private decision", personal.read_text())

    def test_personal_override_and_edited_block_preserved(self):
        self.instructions.parent.mkdir()
        override = self.instructions.with_name("AGENTS.override.md")
        override.write_text("Current instructions")
        self.attach("example", expect_success=False)
        self.assertFalse(self.instructions.exists())
        self.assertFalse((self.repo / ".codex").exists())
        override.unlink()
        for text in ("<!-- setup-stack:start -->", "<!-- setup-stack:end -->",
                     "<!-- setup-stack:start -->custom<!-- setup-stack:end -->"):
            self.instructions.write_text(text)
            self.attach("example", expect_success=False)
            self.assertFalse((self.repo / ".codex").exists())
            self.assertEqual(self.instructions.read_text(), text)
        self.attach("example", "--links-only")
        self.assertEqual(self.instructions.read_text(), text)

    def test_custom_codex_home_and_symlink(self):
        custom = self.home / "custom home"
        custom.mkdir()
        self.env["CODEX_HOME"] = str(custom)
        doc = custom / "AGENTS.md"
        doc.symlink_to(self.instructions)
        self.attach("example", expect_success=False)
        self.assertTrue(doc.is_symlink())
        doc.unlink()
        self.attach("example")
        self.assertIn(str(self.repo), doc.read_text())
        self.assertFalse(self.instructions.exists())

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
