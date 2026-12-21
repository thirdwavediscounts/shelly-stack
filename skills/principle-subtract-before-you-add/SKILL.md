---
name: principle-subtract-before-you-add
description: "Apply when sequencing an addition, refactor, or rewrite. Remove dead code, redundant validators, and legacy APIs in the same wave, and make the smallest diff that solves the problem."
user-invocable: false
disable-model-invocation: true
---

# Subtract Before You Add

When evolving a system, remove complexity first, then build. Default to subtraction.

Make simplification a continual investment. Leave the design simpler and more capable behind the same or smaller surface than you found it.

- Sequence removal before construction
- Make the smallest change that solves the problem (fewer lines beat boilerplate)
- Consolidate repeated decisions behind one source of truth and pass the result as a simple flag
- When a new internal API replaces an old one, migrate every caller and delete the old API and its legacy tests in the same wave (no compatibility shims when no external callers depend on it)
- Cut before you polish (get to the minimum before investing in quality)
- Design for observed usage, not speculative edge cases
- No speculative validators, parsers, or guards beyond what the spec demands
- Simplify prompts (remove redundant instructions, excessive templates)
- When a reference has no novel content, delete it rather than leaving a stub
