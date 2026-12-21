### Perf issue (and hillclimb)

**You own the measurement story. Plan, review, verify the numbers.** Tie every fix to a measurement, never guess from source.

1. **Measure baseline.** Capture a baseline via the matching verification skill (and Bug fix step 1 logs for production slowness). Vet every number with `benchmark-checklist` and `../../principle-explain-the-number/SKILL.md`.
2. **Ground hypotheses.** Load `how` when needed. Try the 7 performance mantras in order (cheapest first) and stop once one meets the target:
   1. Don't do it.
   2. Do it, but don't do it again.
   3. Do it less.
   4. Do it later.
   5. Do it when they're not looking.
   6. Do it concurrently.
   7. Do it cheaper.
3. **Fix and verify.** Load `architect` if types, exported signatures, or module boundaries change (`skip: one function body` otherwise). Implement (or delegate on `perf-issue` / `hillclimb`), verify each attempt before the next (`../../principle-sequence-verifiable-units/SKILL.md`), and compare post-fix against baseline.
   - **Hillclimb mode (iterative optimization against a target):** run a loop of one hypothesis per iteration, keep and commit only measured wins, revert misses, and log each round with `show-me-your-work`.
4. **Cite and ship.** Include before/after numbers and artifact paths in the PR. Run **Opening a PR**.

**Reply:** baseline number, post-fix number, delta, and artifact path.
