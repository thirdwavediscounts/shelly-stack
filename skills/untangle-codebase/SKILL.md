---
name: untangle-codebase
description: "Untangle one app or package so later changes land in one place. Lists every hidden link, needless link, surplus piece, and special case, redesigns cleanly, fixes all of it against a pinned behavior baseline, and repeats until nothing worth fixing is left. Runs only when the user asks to untangle the codebase by name."
argument-hint: "[app, package, or folder to untangle]"
---

# Untangle codebase

Refactor one app or package until a typical change lands in one place (full-scale `../shelly-mode/playbooks/refactoring.md`). Every piece gets one question: **should these pieces change together?**

The target is `$ARGUMENTS`. With no target, pick the unit with the most commits in the last 90 days, state it, and start. One run untangles one unit and ships one PR.

## 1. Frame

1. List what must not change (public routes, env vars, service/cron IDs, OAuth origins, exported package APIs, DB schema/RPCs, code another person owns, intentional copies). Put fixes touching these in open items, never in the diff.
2. Pin current behavior with the project's verify skill, E2E tests, or a recorded baseline (typecheck/lint alone is not a pin).
3. Count source lines and start a decision log with `show-me-your-work`.

## 2. Inventory problems

Change nothing yet. Record each problem as `file:line` + one plain sentence in `problems.md`:
- **Hidden links:** copied logic/values, implicit globals/files, one feature split across layer folders, unwritten call orders, or files that always change together in git history.
- **Needless links:** callers reaching into internals, stable code importing volatile code, one-caller flags in general functions, shallow modules.
- **Surplus:** pass-through wrappers, unused config/extension points, dead code.
- **Special cases:** one-value `if`s, swallowed errors, retries/sleeps, disabled tests.

## 3. Redesign and fix

Read `../principle-model-the-domain/SKILL.md` and `../principle-subtract-before-you-add/SKILL.md`.

1. Group related problems under one root fix instead of patching special cases individually. Run `architect` for fixes that change types, exported signatures, or module boundaries.
2. Delete dead code, pass-through wrappers, and unused config first.
3. Land one fix per commit and rerun the pin after each; revert and log if behavior changed.
4. Clean up tests last so they check observable behavior (`../principle-test-behavior-not-implementation/SKILL.md`).

## 4. Check and repeat

Run `shelly-swarm` with 4 read-only workers over the unit (hidden links, needless links, surplus, special cases). Feed findings back to step 2 until a round finds nothing worth fixing, then run **Opening a PR**.

## Reply

Unit and PR, fixes shipped, pin before/after, special cases and source lines before/after, open items, and the next unit to untangle.
