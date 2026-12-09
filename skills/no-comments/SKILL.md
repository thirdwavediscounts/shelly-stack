---
name: no-comments
description: "Spawn Comment Sicko, fix accepted findings, and offer encodings for claimed constraints. Use for 'strip the comments', 'is this PR clean of comments', 'run comment sicko', or before pushing a PR branch (Opening a PR step 3)."
---

# No comments

Spawn Comment Sicko. Act on accepted findings.

Defer to Comment Sicko's fresh perspective.

## Scope

Use the caller's files or diff. Otherwise use the current diff against the base branch, default `main`, including the working tree. A whole-codebase or multi-lane sweep runs through the **shelly-swarm** skill, one worktree per lane, under its formatter, usage, and model rules. Do not fan out ad hoc.

## Steps

1. For a diff scope, run `python3 <SHELLY_ROOT>/skills/no-comments/scripts/comment_lines.py --base <base branch>`. For a files scope, pass the file paths instead of `--base`. It prints each in-scope line that holds a comment or a lint suppression, and each file whose comment syntax it does not know. If it exits 0 and prints nothing, report 0 comments in scope and stop. Otherwise go on to step 2.
2. Spawn a helper on the `judgment and prose` role with the brief `<SHELLY_ROOT>/references/briefs/comment-sicko.md`, as `<SHELLY_ROOT>/references/runtime.md` says. Pass the scope. Pick its reasoning level per the Subagents section of the **shelly-mode** skill. Do not restate its rules.
3. Inspect its report and diff. Reject application-code edits, scope escapes, exception-protected deletions, misstated `MUST KILL` reasons, and flags that treat kept intentional code as guilty. Reshape flags on our-code surprises stay actionable. Do not restore those comments. A keep survives only with proof it is about something we cannot change. Audit missed scoped lint and TypeScript suppressions. Correctness or safety suppressions stay actionable `MUST KILL`s. Restore deletions only with exact exceptions and scoped proof. Before accepting thin `IMPORTANT` or `do not remove` kills or keeps, load the `how` or `why` skill on their symbol. If a kill is ambiguous, do not restore. If a keep is refuted or still ambiguous, delete it. Revert and rerun one rejected report with the failure named. Reject a second, report it open, and fail the no-comments skill.
4. Fix trivial accepted flags directly by deleting a dead path, dropping a parameter, or using the real API. If any fix needs a shape, load the `architect` skill once for the accepted set and surrounding code. Stop at the sketch. Architect shapes. Step 5 implements.
5. Implement the smallest root-cause fix in scope. Remove every named workaround. If the root cause is out of scope, land the smallest in-scope fix and report the rest open. The **fix-root-causes** and **redesign-from-first-principles** principles (Read `../principle-fix-root-causes/SKILL.md` and `../principle-redesign-from-first-principles/SKILL.md`) guide intent only. Neither authorizes widening the fence nor fixing instances outside it. Never bolt on symptom guards.
6. Constraint comments say `do not remove`, `do not change wording`, or `talk to X before changing`. Leave keeps about things we cannot change. Offer the cheapest in-scope type, runtime, test, or CI lint. Wait for interactive approval. Unattended and eval require caller pre-approval. If approved, encode then delete. Otherwise delete, report the constraint open, and sketch out-of-scope work.
7. Report the deletion count, restored comments, reruns, architect sketch, fixes, encoding offers, encodings, unenforced constraints, and other open work.
