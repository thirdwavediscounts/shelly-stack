---
name: arena
description: "Spawn N parallel candidates at the same task, pick a base, graft the strongest parts of the losers into it. Use for 'arena this', 'throw it in the arena', or when the architect skill or a shelly-mode playbook calls for a bakeoff."
---

# Arena

Open the task list with one entry per phase (Frame, Fan out, Cross-judge, Pick, Graft, Verify) before launching anything.

## Phase A: Frame

1. State the artifact each candidate produces.
2. Derive a rubric of 3-6 concrete gradeable criteria (for Phase D only; candidates see only the task).
3. Read `arena runners` from your models file per `<SHELLY_ROOT>/references/runtime.md` (default: 3 runners on `inherit`). If unavailable entries leave fewer than two runners, ask the user. Spawn each runner with the delegate brief and its own worktree or `/tmp/arena-<slug>/candidate-<n>/` (`../principle-separate-before-serializing-shared-state/SKILL.md`).

## Phase B: Fan out

Spawn all N helpers asynchronously in one turn with the task, shared grounding path, output path, and a request for a short rationale (alternatives considered and rejected). If a candidate drops out, continue with N-1 and note it.

## Phase C: Cross-judge

After Phase B completes, pick one non-parent model from `arena cross-judge pool` (or the other runners' entries; skip if only `inherit` is available and say so). Spawn one read-only helper with the rubric and candidate paths to score each criterion and recommend a base in parallel with Phase D.

## Phase D: Pick a base

Read every candidate end to end, score criterion by criterion, and compare with the cross-judge. Pick the base easiest to extend without breaking invariants; break ties by smaller API and cleaner boundary (`../principle-subtract-before-you-add/SKILL.md`).

## Phase E: Graft

Port only the 1-2 strongest ideas from losers by hand so the result stays coherent under one mental model. Reject any added guard unless it names a real event it stops under actual data/schedule. If candidates converged, ship the consensus without grafting; if they wildly diverged, reframe Phase A and rerun.

## Phase F: Verify

Verify the synthesized artifact per `../principle-prove-it-works/SKILL.md`.

## Outputs

The synthesized artifact plus a short note naming the base, cross-judge verdict (or skipped), each graft and its source, rejections, dropouts, and verification result.
