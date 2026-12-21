---
name: show-me-your-work
description: "Keep a reviewable decision trail for long-running or unattended work: a TSV log with one row per decision (what, why, evidence, result). Local by default; commit it when a reviewer needs the trail to trust the result. Use for autonomous or multi-phase runs, or work a human reviews after stepping away."
---

# Show me your work

Keep one append-only TSV decision log (`decisions.tsv` in the work dir, or `.audit/<task-slug>.tsv`). Local by default; commit only when a reviewer needs the trail to trust the result.

## Format

Copy `references/decision-log-template.tsv` or use `scripts/log.sh <logfile> <phase> <decision> <by> <why> <evidence> <result>` (stamps `ts`, writes header on first use, sanitizes tabs/newlines/formula prefixes).

Columns:
- **ts:** ISO8601 timestamp.
- **phase:** phase or workstream (`correction` when the user rejects an approach; resumed sessions read every `correction` row first).
- **decision:** one-line choice or action in plain words.
- **by:** `user: "<short quote>"` for user calls, or `agent` for proposals. Never upgrade an `agent` row to a user decision later.
- **why:** plain-English reason.
- **evidence:** pointer only (commit SHA, PR number, `file:line`, artifact/screenshot path). Prefer evidence from committed scripts (`../principle-encode-lessons-in-structure/SKILL.md`).
- **result:** outcome (`tests green`, `reverted`, `INCONCLUSIVE`, `open`).

## Rules

- Log decision points, checkpoints, pivots, reverts, and loop iterations. Skip trivial steps.
- Append-only. Supersede a wrong call with a new row; never edit or delete history.
- Before handing back a long autonomous run, spot-check that each row's evidence resolves and add an **Attention** section flagging any weak evidence, skipped checks, or risky choices ("No flags" is valid).
- Other skills reference this skill instead of restating the columns. View in terminal with `column -s$'\t' -t decisions.tsv`.
