"""Attach an existing local decision profile to this checkout without overwriting skills."""
from pathlib import Path
import argparse
import os
import re
import subprocess
import tempfile

NAMES = ("design-principles", "project-goals", "empirical-research")

START = "<!-- setup-stack:start -->"
END = "<!-- setup-stack:end -->"
TITLE = "## Start each task in these projects"
READ = """In these folders and their subfolders, read all three project skills before answering or acting. This includes advice and subagent tasks. Run this once from the project root and apply the relevant guidance.

```sh
cat {folder}/skills/{design-principles,project-goals,empirical-research}/SKILL.md
```"""


def instruction_file(folder):
    if folder == ".codex":
        home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
        return home.expanduser() / "AGENTS.md"
    if folder == ".claude":
        home = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
        return home.expanduser() / "rules/decision-stack.md"
    if folder == ".agents":
        return Path.home() / ".gemini/GEMINI.md"


def registration(root, folder, doc, cli):
    """Only list checkout paths here. The current decisions stay in the linked files."""
    read = READ.replace("{folder}", folder)
    if (not doc.is_absolute() or doc.parent.is_symlink() or doc.is_symlink()
            or (doc.exists() and not doc.is_file())):
        cli.error(f"Cannot safely update {doc}. Use --links-only to skip registration.")
    if folder == ".codex" and doc.with_name("AGENTS.override.md").is_file():
        cli.error("AGENTS.override.md can hide AGENTS.md. Use --links-only to skip registration.")
    if not str(root).isprintable() or any(c in str(root) for c in "`<>"):
        cli.error("Cannot list this path safely in Markdown. Use --links-only.")

    original = doc.read_bytes() if doc.exists() else b""
    text = original.decode()
    line = f"- `{root}`"
    if START in text or END in text:
        before, _, rest = text.partition(START)
        block, _, after = rest.partition(END)
        header, _, instructions = block.strip().partition("\n\n")
        rows = header.splitlines()
        if (text.count(START) != 1 or text.count(END) != 1 or END in before
                or rows[:1] != [TITLE] or instructions != read
                or any(not re.fullmatch(r"- `/[^`]+`", row) for row in rows[1:])):
            cli.error(f"Preserving edited setup block in {doc}. Use --links-only.")
        if line in rows:
            return
        header += "\n" + line
    else:
        before = text
        if text and not text.endswith("\n\n"):
            before += "\n" if text.endswith("\n") else "\n\n"
        header = TITLE + "\n" + line
        after = "\n"
    updated = f"{before}{START}\n{header}\n\n{read}\n{END}{after}"
    return doc, original, updated.encode()


def save_registration(doc, original, updated):
    doc.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=doc.parent) as folder:
        pending = Path(folder) / doc.name
        pending.write_bytes(updated)
        if doc.is_symlink() or (doc.read_bytes() if doc.exists() else b"") != original:
            raise SystemExit(f"{doc} changed during setup. Retry.")
        pending.chmod(doc.stat().st_mode & 0o777 if doc.exists() else 0o600)
        pending.replace(doc)


# Antigravity skips skill folders linked outside a workspace. Its local entries
# direct the agent to the same live files that Gemini CLI uses.
SHORTCUTS = {
    "design-principles": "Use for design tradeoffs and automation decisions.",
    "project-goals": "Use to choose priorities and measures of success.",
    "empirical-research": "Use to check proposals, assumptions and claimed improvements.",
}


def shortcut(key):
    return (f"---\nname: {key}\ndescription: {SHORTCUTS[key]}\n---\n\n"
            f"Read and apply `.agents/skills/{key}/SKILL.md` from this project's root.\n")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("profile", help="lowercase name under ~/.local/share/decision-stacks")
    cli.add_argument("--folder", choices=(".codex", ".claude", ".agent", ".agents"), default=".codex",
                     help="Use .codex for Codex, .claude for Claude, .agents for Antigravity and Gemini")
    cli.add_argument("--links-only", action="store_true",
                     help="Leave personal instructions unchanged")
    args = cli.parse_args()
    name = args.profile
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", name):
        cli.error("Use letters a-z, digits and hyphens for the profile name.")
    profile = Path.home() / ".local/share/decision-stacks" / name
    root = Path.cwd()
    probe = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True,
                           env={**os.environ, "LC_ALL": "C"})
    if probe.returncode and "not a git repository" not in probe.stderr.lower():
        cli.error(probe.stderr.strip())
    repo = probe.returncode == 0
    if repo and Path(probe.stdout.strip()).resolve() != root:
        cli.error("Run from the checkout root: " + probe.stdout.strip())

    def git(*args, ok=(0,)):
        result = subprocess.run(["git", *args], capture_output=True, text=True)
        if result.returncode not in ok:
            cli.error(result.stderr.strip())
        return result

    base = root / args.folder / "skills"
    shortcuts = root / ".agent/skills"
    bases = [base, shortcuts] if args.folder == ".agents" else [base]
    for directory in bases:
        for folder in (directory.parent, directory):
            if folder.is_symlink() or (folder.exists() and not folder.is_dir()):
                cli.error(f"Refusing to write through {folder}")

    pending, entries, excludes = [], [], []

    def protect(dest):
        if repo:
            path = dest.relative_to(root).as_posix()
            if git("ls-files", "--", path).stdout:
                cli.error(f"Preserving tracked path: {path}")
            if git("check-ignore", "-q", "--", path, ok=(0, 1)).returncode:
                excludes.append("/" + path)

    for key in NAMES:
        src, dest = profile / key, base / key
        doc = src / "SKILL.md"
        if profile.is_symlink() or src.is_symlink() or doc.is_symlink() or not doc.is_file():
            cli.error(f"Missing or indirect source: {doc}")
        header = doc.read_text().split("---", 2)
        if len(header) != 3 or header[0] or f"name: {key}" not in header[1].splitlines():
            cli.error(f"Unexpected skill name or header: {doc}")
        # Codex can see both folders. Allow only links to the same profile.
        if args.folder in (".codex", ".agents"):
            other = root / (".agents" if args.folder == ".codex" else ".codex") / "skills" / key
            if os.path.lexists(other) and (not other.is_symlink() or other.resolve() != src.resolve()):
                cli.error(f"Preserving existing skill: {other}")
        if os.path.lexists(dest):
            if not dest.is_symlink() or dest.resolve() != src.resolve():
                cli.error(f"Preserving existing skill: {dest}")
        else:
            pending.append((src, dest))
        protect(dest)
        if args.folder == ".agents":
            entry = shortcuts / key
            file = entry / "SKILL.md"
            if os.path.lexists(entry):
                if (entry.is_symlink() or file.is_symlink() or not file.is_file()
                        or file.read_text() != shortcut(key)):
                    cli.error(f"Preserving existing skill: {entry}")
            else:
                entries.append(file)
            protect(entry)

    instructions = None if args.links_only else instruction_file(args.folder)
    update = registration(root, args.folder, instructions, cli) if instructions else None
    created, written = [], []
    try:
        base.mkdir(parents=True, exist_ok=True)
        for src, dest in pending:
            dest.symlink_to(src, target_is_directory=True)
            created.append((src, dest))
        for file in entries:
            file.parent.mkdir(parents=True)
            with file.open("x") as stream:
                written.append(file)
                stream.write(shortcut(file.parent.name))
        if excludes:
            local = Path(git("rev-parse", "--git-path", "info/exclude").stdout.strip())
            local.parent.mkdir(parents=True, exist_ok=True)
            with local.open("a") as rules:
                rules.write("\n" + "\n".join(excludes) + "\n")
        if repo:
            for directory in bases:
                for key in NAMES:
                    git("check-ignore", "-q", "--", str(directory / key))
        if update:
            save_registration(*update)
        if instructions:
            print(f"This checkout is listed in {instructions}.")
    except BaseException:
        for file in written:
            file.unlink()
            file.parent.rmdir()
        for src, dest in created:
            if dest.is_symlink() and dest.readlink() == src:
                dest.unlink()
        raise
    print(f"{name} attached to {root}. Created {len(created)} links.")


if __name__ == "__main__":
    main()
