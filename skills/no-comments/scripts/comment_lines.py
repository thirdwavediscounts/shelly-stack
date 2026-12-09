#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

SLASH = {"line": ["//"], "blocks": [("/*", "*/")], "strings": ['"']}
CSS = {"line": [], "blocks": [("/*", "*/")], "strings": ['"', "'"]}
HASH = {"line": ["#"], "blocks": [], "strings": ['"""', "'''", '"', "'"]}
SQL = {"line": ["--"], "blocks": [("/*", "*/")], "strings": ["'", '"']}
LUA = {"line": ["--"], "blocks": [("--[[", "]]")], "strings": ['"', "'"]}
HASKELL = {"line": ["--"], "blocks": [("{-", "-}")], "strings": ['"']}
MARKUP = {"line": [], "blocks": [("<!--", "-->")], "strings": []}
MIXED = {"line": ["//"], "blocks": [("<!--", "-->"), ("/*", "*/")], "strings": []}
SEMI = {"line": [";", "#"], "blocks": [], "strings": ['"']}
NO_COMMENTS = {"line": [], "blocks": [], "strings": []}

BY_SUFFIX = {
    **dict.fromkeys(
        "js jsx ts tsx mjs cjs mts cts go rs java kt kts swift c h cc cpp cxx hpp hh m mm cs "
        "scala dart php sol zig groovy gradle proto json jsonc json5 scss sass less fs fsx".split(),
        SLASH,
    ),
    "css": CSS,
    **dict.fromkeys(
        "py pyi sh bash zsh fish rb pl pm r yml yaml toml tf tfvars hcl nix ps1 psm1 cfg conf "
        "properties mk cmake graphql gql tcl jl ex exs cr nim awk dockerfile env service timer txt "
        "socket mount path target".split(),
        HASH,
    ),
    **dict.fromkeys("sql psql pgsql".split(), SQL),
    "lua": LUA,
    **dict.fromkeys("hs elm".split(), HASKELL),
    **dict.fromkeys("xml svg xhtml xsl md mdx markdown".split(), MARKUP),
    **dict.fromkeys("html htm vue svelte astro".split(), MIXED),
    **dict.fromkeys("ini clj cljs cljc el lisp scm asm s".split(), SEMI),
    **dict.fromkeys(
        "lock csv tsv snap log map png jpg jpeg gif webp ico pdf woff woff2 ttf otf "
        "zip gz tgz".split(),
        NO_COMMENTS,
    ),
}
BY_NAME = {
    **dict.fromkeys(
        "Dockerfile Containerfile Makefile GNUmakefile makefile Justfile justfile Rakefile Gemfile "
        "Procfile Brewfile CODEOWNERS Caddyfile Vagrantfile .gitignore .gitattributes "
        ".dockerignore .editorconfig .npmrc".split(),
        HASH,
    ),
    **dict.fromkeys(".nvmrc .node-version .python-version .tool-versions".split(), NO_COMMENTS),
}
SLASH_SHEBANG = re.compile(r"\b(node|deno|bun|tsx|ts-node)\b")
SUPPRESSION = re.compile(
    r"#!?\[(allow|expect)\(|@SuppressWarnings\b|@Suppress\(|#pragma\s+(warning|clang\s+diagnostic|GCC\s+diagnostic)"
)
HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")


def git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def syntax(path: Path, text: str):
    if path.name in BY_NAME:
        return BY_NAME[path.name]
    if path.name.startswith(".env") or ".env." in path.name:
        return HASH
    suffix = path.suffix.lower().lstrip(".")
    if suffix in BY_SUFFIX:
        return BY_SUFFIX[suffix]
    if text.startswith("#!"):
        return SLASH if SLASH_SHEBANG.search(text.split("\n", 1)[0]) else HASH
    return None


def comment_lines(text: str, lang: dict) -> set[int]:
    found: set[int] = set()
    i, line, state, end = 0, 1, None, ""
    while i < len(text):
        c = text[i]
        if c == "\n":
            line += 1
            i += 1
            if state == "line" or (state == "string" and len(end) == 1):
                state = None
            continue
        if state is None:
            hit = next((b for b in lang["blocks"] if text.startswith(b[0], i)), None)
            if hit:
                state, end = "block", hit[1]
                found.add(line)
                i += len(hit[0])
                continue
            hit = next((t for t in lang["line"] if text.startswith(t, i)), None)
            if hit == "//" and i > 0 and text[i - 1] == ":":
                hit = None
            if hit == "#" and i > 0 and not text[i - 1].isspace():
                hit = None
            if hit:
                state = "line"
                found.add(line)
                i += len(hit)
                continue
            hit = next((q for q in lang["strings"] if text.startswith(q, i)), None)
            if hit:
                docstring = len(hit) == 3 and text[text.rfind("\n", 0, i) + 1 : i].strip() == ""
                state, end = ("block" if docstring else "string"), hit
                if docstring:
                    found.add(line)
                i += len(hit)
                continue
            i += 1
        elif state in ("line", "block"):
            found.add(line)
            if state == "block" and text.startswith(end, i):
                state = None
                i += len(end)
            else:
                i += 1
        else:
            if c == "\\" and i + 1 < len(text) and text[i + 1] != "\n":
                i += 2
            elif text.startswith(end, i):
                state = None
                i += len(end)
            else:
                i += 1
    if text.startswith("#!"):
        found.discard(1)
    return found


def added_lines(base: str) -> dict[str, set[int] | None]:
    merge_base = git("merge-base", base, "HEAD").strip()
    added: dict[str, set[int] | None] = {}
    path = None
    for row in git("diff", "--no-color", "--no-ext-diff", "--unified=0", "--src-prefix=a/", "--dst-prefix=b/", merge_base).splitlines():
        if row.startswith("+++ "):
            path = None if row == "+++ /dev/null" else row[6:]
            if path:
                added.setdefault(path, set())
        elif path and (m := HUNK.match(row)):
            start, count = int(m.group(1)), int(m.group(2) or "1")
            added[path].update(range(start, start + count))
    for path in git("ls-files", "--others", "--exclude-standard").splitlines():
        added[path] = None
    return added


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Print each in-scope line that holds a comment or a lint suppression as path:line: text. "
        "With no PATH, the scope is every line added since the merge base with --base. That includes "
        "uncommitted edits and untracked files. No output means nothing in scope for Comment Sicko."
    )
    parser.add_argument("--base", default="main")
    parser.add_argument("paths", nargs="*")
    args = parser.parse_args()
    if not args.paths:
        os.chdir(git("rev-parse", "--show-toplevel").strip())
    scope = {p: None for p in args.paths} if args.paths else added_lines(args.base)
    for name, wanted in sorted(scope.items()):
        path = Path(name)
        if not path.is_file() or (wanted is not None and not wanted):
            continue
        text = path.read_text(errors="ignore")
        if "\0" in text:
            continue
        lang = syntax(path, text)
        rows = text.split("\n")
        lines = set(range(1, len(rows) + 1)) if wanted is None else wanted
        if lang is None:
            print(f"{name}: unknown comment syntax")
            continue
        hits = comment_lines(text, lang)
        hits |= {n for n in lines if n <= len(rows) and SUPPRESSION.search(rows[n - 1])}
        for n in sorted(hits & lines):
            print(f"{name}:{n}: {rows[n - 1].strip()[:160]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
