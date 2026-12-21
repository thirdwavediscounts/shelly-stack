### Session handoff (pickup or pause)

#### Pickup (resume prior work)

**You own the resume point. Read the prior trail, don't redo it.**

1. **Locate the prior trail** per `<SHELLY_ROOT>/references/runtime.md` (or a pushed branch). Never search history across other projects. Parse long transcripts in a read-only helper.
2. **Reconstruct state.** Branch/worktree, commits (`git log`, `git diff`), open items, and prior decisions. Always re-derive infra facts (hosts, SSH aliases, paths) from current `AGENTS.md`/`CLAUDE.md` rather than trusting stale transcripts.
3. **Diff done vs. pending** and route remaining work to the matching playbook without redoing completed steps.
4. **Verify inherited claims** on the real artifact (`../../principle-prove-it-works/SKILL.md`).

**Reply (pickup):** where the prior agent stopped, what you inherited vs. redid, the resume point, and the outcome.

#### Pause safely (explicit pause or before compaction)

Only pause when asked (never on "keep going" or "don't stop").

1. Stop at a safe boundary, cancel nested helpers, and take no irreversible action (no new PR/push).
2. Commit uncommitted edits as one clear `wip:` commit on the current branch (note if the tree is broken).
3. Write a concise resume note off-context (e.g. `/tmp/<slug>-resume.txt`, or point to `decisions.tsv` if one exists): intent, verified progress, current state, next steps, key files, gotchas.

**Reply (pause):** where you stopped, paths on disk, commit/tree state, and the exact first action on resume.
