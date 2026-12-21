### Refactoring

**You own the contract. The structure changes. The behavior does not.**

Split out any new feature or real bug and ship the structural change first. Large cross-cutting rewrites belong to `../playbooks/figure-it-out.md` or `untangle-codebase`.

1. **Pin behavior first.** Read the code (or load `how` for larger subsystems) and capture current behavior with an E2E verification run or equivalence script (typecheck and lint are not a pin).
2. **Name the target structure.** Read `../../principle-model-the-domain/SKILL.md`. Keep boring local code as-is; reshape only to remove branches, indirection, or invalid states. Run `architect` if types, exported signatures, or module boundaries change.
3. **Subtract first, then move.** Delete dead code, one-caller wrappers, and unused validators first (`../../principle-subtract-before-you-add/SKILL.md`). Move in small behavior-preserving steps, migrating every internal caller and deleting the old API in the same wave. Spot-check renames in strings and prose.
4. **Prove equivalence and reader-load win.** Verify unchanged behavior on the real artifact (`../../principle-prove-it-works/SKILL.md`) and confirm reader load dropped (`../../principle-minimize-reader-load/SKILL.md`); revert if it did not.
5. **Ship.** Rebase into small ordered commits (`../../principle-sequence-verifiable-units/SKILL.md`: subtraction, then reshape, then cleanup) and run **Opening a PR**.

**Reply:** what structure changed, the pin and equivalence proof, reader-load delta, and what shipped vs. reverted.
