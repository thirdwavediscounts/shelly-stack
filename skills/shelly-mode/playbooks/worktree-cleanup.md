### Worktree and disk cleanup

1. **Snapshot and audit.** Record `df -h /`, then run `../scripts/worktree-audit.sh [-b <pr-base-ref>] [repo-path]` (`../../principle-build-the-lever/SKILL.md`, `../../principle-encode-lessons-in-structure/SKILL.md`). Pass `-b origin/<branch>` if PRs target another base. Run in the background on large repos.
2. **Cross-check active sessions.** Treat the audit's bucket as advice, not permission (`../../principle-prove-it-works/SKILL.md`). Check active/recent chats for any `verify-recent-chat` or `unknown` worktree before deleting.
3. **Pause on uncommitted work.** `wip:N` (tracked edits) and in-use worktrees require user confirmation with the diff shown. Clean, merged, unused worktrees and `scratch:N` (named untracked throwaways) can be pruned.
4. **Prune confirmed worktrees.** Run `git worktree remove --force <path>` (then `rm -rf` if ignored build artifacts remain), followed by `git worktree prune`. Re-check `df -h /`.
5. **Package caches & full Mac cleanup (when asked).** Check package caches (`pnpm`, `uv`, `brew`, `npm`) and run `du -sh ~/* ~/.[!.]* 2>/dev/null | sort -h` for broad disk questions. Clear only caches the user has not asked to keep.

**Reply:** `df -h /` before/after, space reclaimed, worktrees pruned, and one-line reason for each kept.
