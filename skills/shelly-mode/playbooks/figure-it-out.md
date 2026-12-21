# Figure it out

When a task matches no narrower playbook (a large migration, a multi-part change, or work the user reviews after stepping away), design the workflow first: a sequence of phases that scales rigor to the task, runs a hypothesis loop, and logs decisions.

1. **Frame.** Do not start until you state: the falsifiable definition of done (`../../principle-prove-it-works/SKILL.md`), rough scope and blockers, and the rigor level (higher for one-way doors and high blast radius; reversible work proceeds per `../../principle-never-block-on-the-human/SKILL.md`, with one checkpoint before a multi-hour run).
2. **Design the workflow.** Break work into atomic, independently-landable units, riskiest unknown first, with scaffold and verification harness before features. Run the `architect` skill for one-way-door design decisions (skip it for mechanical work per `../../principle-subtract-before-you-add/SKILL.md`). Parallelize only across seams in separate worktrees (`../../principle-separate-before-serializing-shared-state/SKILL.md`). Write the phase list down and add its concrete steps to the task list.
3. **Run the loop.** Treat each unit as an experiment: state the hypothesis, make the smallest change, measure against the predicate on the real artifact, keep if it advanced, revert if not (`../../principle-sequence-verifiable-units/SKILL.md`). Inspect the artifact directly, never a self-report. Verdict is `VERIFIED`, `NOT VERIFIED`, or `INCONCLUSIVE` (never hide a negative).
4. **Keep the audit trail.** Log decisions with the `show-me-your-work` skill as each step lands. Commit the trail when stakes warrant an auditable PR record.
5. **Verify and hand back.** Check the whole against the Phase 1 predicate on the real product. Encode recurring corrections as a lint, type, check, or script (`../../principle-encode-lessons-in-structure/SKILL.md`).

**Reply:** the workflow you designed, the rigor level and why, the decision-trail path, what is verified against the predicate, and what is still open.
