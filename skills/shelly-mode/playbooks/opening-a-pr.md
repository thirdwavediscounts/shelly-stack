### Opening a PR

Invoked at the end of every other playbook, and before the first `git push` of a PR branch. Commit freely while building. Put steps 1 to 7 in the task list when you reach this playbook.

1. Read `../../principle-subtract-before-you-add/SKILL.md` and `../../principle-minimize-reader-load/SKILL.md`. Keep the smallest change that solves the problem, and cut AI slop from the diff (extra comments, defensive checks on trusted paths, casts to `any`, needless nesting).
2. Load `unslop` on the diff's prose and comments.
3. Load `no-comments` on the diff (rerun before merge if more code commits landed).
4. Skip this step and step 5 for a small diff (`skip: small diff`). A diff is small when it changes only docs, config, text, styling, or one function body. A diff that changes how a database, a pipeline, money, or a shared package behaves is never small. For any other diff, spawn a read-only reviewer helper given `<SHELLY_ROOT>/references/maintainability-reviewer.md` on the diff. Fix or dismiss each finding with a reason.
5. When the diff is not small and the work came from a Linear ticket, spec, or grilling session, spawn a read-only reviewer helper given `<SHELLY_ROOT>/references/spec-reviewer.md` in the same turn as step 4. Pass the spec (issue body + comments) with the diff. Fix missing requirements or record scope changes.
6. Clear the open-items list in **Before merge** with the user, then rebase into small ordered commits per **Commits**.
7. Draft the title (`type(scope): subject`, imperative, no trailing period) and write the description with the `pr` skill, then run `unslop` on the draft. Open the PR ready (`draft: false`) using the client's PR tools (`<SHELLY_ROOT>/references/runtime.md`) or `gh pr create`. Read the PR back (`gh pr view <number>`) before citing its status.

**Worktree & commits.** Work from a git worktree off main. Rebase into small, ordered commits before opening the PR, one commit per improvement.

**Size & stacks.** Default to one PR per round of work. Split only when parts cannot land together. Before opening, state which deploy targets the diff triggers. For a stack, target the parent branch (`gh pr create --base <parent-branch>`) and link each PR body to its parent.

**Before merge.** Before step 6 and again before asking to merge, list every open item (follow-ups, review findings, deferred fixes, deploy-time checks, running side sessions/jobs, required env vars). Recommend folding in only what the ask needs. Ask about open items first; ask to merge only when the list is empty or every item has an explicit "leave it".

**Babysit.** Opening a PR does not start a babysit. Post the URL and keep building unless the user asked to babysit (or you are an Autopilot owner whose brief includes babysitting).
