"""Attach an existing local decision profile to this checkout without overwriting skills."""
from pathlib import Path
import argparse
import os
import re
import subprocess

NAMES = ("design-principles", "project-goals", "empirical-research")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("profile", help="lowercase name under ~/.local/share/decision-stacks")
    cli.add_argument("--folder", choices=(".codex", ".claude", ".agent", ".agents"), default=".codex",
                     help="Local project folder whose skills directory the client reads")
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
    for folder in (base.parent, base):
        if folder.is_symlink() or (folder.exists() and not folder.is_dir()):
            cli.error(f"Refusing to write through {folder}")
    pending, excludes = [], []
    for key in NAMES:
        src, dest = profile / key, base / key
        doc = src / "SKILL.md"
        if profile.is_symlink() or src.is_symlink() or doc.is_symlink() or not doc.is_file():
            cli.error(f"Missing or indirect source: {doc}")
        header = doc.read_text().split("---", 2)
        if len(header) != 3 or header[0] or f"name: {key}" not in header[1].splitlines():
            cli.error(f"Unexpected skill name or header: {doc}")
        # Codex reads both locations. A second copy would make selection ambiguous.
        if args.folder in (".codex", ".agents"):
            other = root / (".agents" if args.folder == ".codex" else ".codex") / "skills" / key
            if os.path.lexists(other):
                cli.error(f"Preserving existing skill: {other}")
        if os.path.lexists(dest):
            if not dest.is_symlink() or dest.resolve() != src.resolve():
                cli.error(f"Preserving existing skill: {dest}")
        else:
            pending.append((src, dest))
        if repo:
            path = dest.relative_to(root).as_posix()
            if git("ls-files", "--", path).stdout:
                cli.error(f"Preserving tracked path: {path}")
            if git("check-ignore", "-q", "--", path, ok=(0, 1)).returncode:
                excludes.append("/" + path)

    created = []
    try:
        base.mkdir(parents=True, exist_ok=True)
        for src, dest in pending:
            dest.symlink_to(src, target_is_directory=True)
            created.append((src, dest))
        if excludes:
            local = Path(git("rev-parse", "--git-path", "info/exclude").stdout.strip())
            local.parent.mkdir(parents=True, exist_ok=True)
            with local.open("a") as rules:
                rules.write("\n" + "\n".join(excludes) + "\n")
        if repo:
            for key in NAMES:
                git("check-ignore", "-q", "--", str(base / key))
    except BaseException:
        for src, dest in created:
            if dest.is_symlink() and dest.readlink() == src:
                dest.unlink()
        raise
    print(f"{name} attached to {root}. Created {len(created)} links.")


if __name__ == "__main__":
    main()
