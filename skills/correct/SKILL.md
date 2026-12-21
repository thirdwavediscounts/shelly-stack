---
name: correct
description: "Find mistakes agents keep repeating or bloated agent-facing markdown in this repo and replace prose rules with architecture, types, lints, or tests. Prove each check fails on a real violation. Use when stopping repeat mistakes or cutting agent-facing markdown bloat."
---

# Correct

The user keeps correcting agents in this repo for the same mistakes, or agent-facing docs (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, rules, skills) have accumulated prose bloat. Change the repo so the next agent cannot make the mistake and needs less prose.

Assume every contributor is an agent that sees only the files it opened, copies the nearest example, and takes the shortest path that compiles. Design the repo so a change that looks right from one file is right for the whole repo.

## Find the mistake classes and dead prose

Read `../principle-encode-lessons-in-structure/SKILL.md`. Read recent commits, reverts, review comments, agent instruction files, and workaround comments. Group mistakes into classes (a class counts once it has happened twice). Classify existing agent-facing claims into: restates code/types, mechanically enforceable, or irreducible judgment call.

## Fix each class at the highest level that works

1. **Remove it with architecture.** Give each piece of state one owner and each task one supported way. Hide internals so the wrong import fails. Replace hand-synced lists with one source of truth. Delete old ways and dead code an agent would copy.
2. **Enforce it with types or lints.** Make the bad state unrepresentable, or add a lint/CI check whose error names the file, type, or function to use instead. If the pattern is already common, fail only when a change adds more.
3. **Test the behavior.** Fix or delete any test that still passes when the behavior breaks, or fails when only internals change.
4. **Prune replaced and dead prose.** Delete claims that restate code, types, scripts, or rules an existing check already enforces. Keep operational/security guardrails until real enforcing code exists and passes. Keep always-on root files (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`) to concise survivors, and put task-specific judgment calls in on-demand skills or path-scoped rules.

## Fix and prove

Fix the most frequent classes now, one commit each. Prove each new check fails on a real past mistake or violation, then delete the replaced prose completely. Run the same command locally and in CI. Exceptions go on the offending line with a reason, an expiry date, and a human's approval.

## Keep the rule table

Keep a table in the agent instruction file pairing each rule with what enforces it. Drop a rule once its mistake cannot happen.

**Reply:** each class with its evidence, the level you picked, why a higher level did not work, and any prose pruned.
