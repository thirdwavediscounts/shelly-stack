### Feature

**You own the design. Plan, review, verify.** Delegate implementation on non-small work; stay in the lead.

1. **Look first.** Read the code the change touches, sibling patterns, and live system state. Load `how` only when crossing unread subsystems. List what the existing system already guarantees so you do not add speculative checks.
2. **Design.** If the change adds or changes a type, exported signature, or module boundary, load `architect` first (`skip: one function body` otherwise). Batch 2+ open product decisions through `grilling` when the user is present. Read the principle that applies before sketching:
   - New types, validation, or boundaries: `../../principle-model-the-domain/SKILL.md` and `../../principle-boundary-discipline/SKILL.md`.
   - Crash/retry-safe jobs or steps: `../../principle-make-operations-idempotent/SKILL.md`.
   - Product/UX tradeoffs: `../../principle-experience-first/SKILL.md`.
3. **Implement.** Write small tasks yourself. Otherwise delegate to a helper on `feature, refactoring` with explicit file paths, named data shape, and success criteria (or `arena` when asked for a bakeoff). Split shared writes before parallelizing (`../../principle-separate-before-serializing-shared-state/SKILL.md`). Script repeated multi-file edits (`../../principle-build-the-lever/SKILL.md`). Follow `../../principle-test-behavior-not-implementation/SKILL.md` for any tests.
4. **Verify.** Read `../../principle-prove-it-works/SKILL.md` and prove behavior on the real surface (not "it compiles"). Run the repo smoke suite if one exists.
5. **Organize and ship.** Rebase into small ordered commits (`../../principle-sequence-verifiable-units/SKILL.md`). Run `interrogate` if the user asks to challenge the design. Run **Opening a PR**.

**Reply:** what you built, design choices and tradeoffs, verification evidence, and open decisions.
