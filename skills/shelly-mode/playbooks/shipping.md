### Shipping

**You own what lands. Verify each PR independently, land only the verified run from the root, then leave the stack alone.**

0. **Open items gate.** Confirm the **Before merge** list in `../playbooks/opening-a-pr.md` is empty or every item has the user's explicit "leave it". Ask now if anything is unanswered.
1. **Verify each PR independently before it lands.** Read `../../principle-prove-it-works/SKILL.md`. Use the client's PR tools (`<SHELLY_ROOT>/references/runtime.md`) or `gh`. For a stack or non-trivial PR, spawn an independent verifier helper in its own worktree to drive the real change (via the project's verification skill or deploy target's dry-run/gate) and post `PASS`, `PASS+NOTES`, or `FAIL`. Green CI alone is not a verdict. For a single small or docs-only PR, direct proof on the real artifact is enough.
2. **Land only the contiguous verified run from the bottom.** Stop at the first unmerged PR without `PASS` or `PASS+NOTES`.
3. **Re-check verdicts after rebases.** Compare `git patch-id` at the verdict SHA with current HEAD. Re-verify if code changed beyond tests, docs, or lint config.
4. **Land bottom-up, one PR at a time.** Squash-merge via the client's PR tool or `gh pr merge <pr> --squash` (never pass `--delete-branch` from a worktree; delete the remote branch separately with `git push origin --delete <branch>`). Read the PR back (`gh pr view <pr> --json state,mergedAt,baseRefName`) to confirm it merged into trunk. For the next PR in a stack, retarget to trunk (`gh pr edit <pr> --base <trunk>`), rebase, and push with `--force-with-lease`.
5. **Watch the stack land.** On a multi-PR stack, watch with `../scripts/watch-pr/watch-pr --queued-stack --stack-prs ...` until `COMPLETE` at the ceiling. Stop at the ceiling.

**Reply:** verified run and ceiling, each PR's verdict, what landed and how you confirmed it. End with this closing block (one line each): prod runbook path or `none`; remote box/worker activation step or `none`; effect on existing data or `none`; open items (`none` or each item with quoted "leave it"). Keep any Linear ticket In Review while any line is not `none`.
