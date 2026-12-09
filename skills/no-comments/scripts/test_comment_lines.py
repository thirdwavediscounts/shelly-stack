#!/usr/bin/env python3
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("comment_lines.py")

BASE = {
    "a.ts": "/**\n * Old doc.\n */\nexport const a = 1;\n",
    "keep.py": "x = 1\n# old comment\n",
    "README.md": "# Title\n",
}

COMMITTED = {
    "a.ts": (
        "/**\n * Old doc.\n * New doc line.\n */\nexport const a = 1;\n"
        'export const url = "https://example.com/a#b";\n'
        "const b = 2; // trailing note\n"
    ),
    "keep.py": 'x = 1\ns = "a # b"\n\ndef f():\n    """Docstring."""\n    return 1\n',
    "lib.rs": "#[allow(dead_code)]\nfn f() {}\n",
    "run.sh": "#!/bin/bash\necho ${#arr[@]} $#\n# real comment\n",
    "README.md": "# Title\n\n## Section\n\n<!-- hidden -->\n",
    "data.json": '{"a": "//"}\n',
    "tsconfig.json": '{\n  /* strict */\n  "a": "https://x"\n}\n',
    "b.ts": "const re = /`/;\nconst t = `a${`b`}`;\nconst x = 1; // after a backtick\n",
    "weird.xyz": "hello\n",
}

EXPECTED_DIFF = """\
README.md:5: <!-- hidden -->
a.ts:3: * New doc line.
a.ts:7: const b = 2; // trailing note
b.ts:3: const x = 1; // after a backtick
keep.py:5: \"\"\"Docstring.\"\"\"
keep.py:7: w = 1  # uncommitted note
lib.rs:1: #[allow(dead_code)]
new.go:2: // new comment
run.sh:3: # real comment
tsconfig.json:2: /* strict */
weird.xyz: unknown comment syntax
"""


def run(cwd: Path, *args: str) -> str:
    return subprocess.run(args, cwd=cwd, check=True, capture_output=True, text=True).stdout


def write(root: Path, files: dict[str, str]) -> None:
    for name, body in files.items():
        (root / name).write_text(body)


class CommentLinesTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        run(self.root, "git", "init", "-q", "-b", "master")
        run(self.root, "git", "config", "user.email", "dev@example.com")
        run(self.root, "git", "config", "user.name", "Dev")
        write(self.root, BASE)
        run(self.root, "git", "add", "-A")
        run(self.root, "git", "commit", "-q", "-m", "base")
        run(self.root, "git", "checkout", "-q", "-b", "feature")
        write(self.root, COMMITTED)
        run(self.root, "git", "add", "-A")
        run(self.root, "git", "commit", "-q", "-m", "change")
        (self.root / "keep.py").write_text(COMMITTED["keep.py"] + "w = 1  # uncommitted note\n")
        (self.root / "new.go").write_text("package x\n// new comment\n")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_diff_scope_finds_added_comments_only(self) -> None:
        (self.root / "sub").mkdir()
        self.assertEqual(run(self.root / "sub", sys.executable, str(SCRIPT), "--base", "master"), EXPECTED_DIFF)

    def test_no_comment_change_prints_nothing(self) -> None:
        run(self.root, "git", "checkout", "-q", "-f", "master")
        run(self.root, "git", "clean", "-q", "-fd")
        run(self.root, "git", "checkout", "-q", "-b", "plain")
        (self.root / "a.ts").write_text(BASE["a.ts"] + 'export const two = "x//y";\n')
        self.assertEqual(run(self.root, sys.executable, str(SCRIPT), "--base", "master"), "")

    def test_files_scope_reads_whole_files(self) -> None:
        out = run(self.root, sys.executable, str(SCRIPT), "README.md", "a.ts")
        self.assertEqual(
            out,
            "README.md:5: <!-- hidden -->\n"
            "a.ts:1: /**\na.ts:2: * Old doc.\na.ts:3: * New doc line.\na.ts:4: */\n"
            "a.ts:7: const b = 2; // trailing note\n",
        )


if __name__ == "__main__":
    unittest.main()
