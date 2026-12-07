---
name: architect
description: "Sketch types, signatures, and module structure before code, then stay in the loop while implementation fills in. Use for 'architect this', 'design this', or non-trivial work where jumping to code would lock in the wrong shape."
---

# Architect

Before writing code, trace every system the change touches, then sketch two different shapes for it (types, signatures, module boundaries) and pick the one where each piece of state has one owner, each task has one way to do it, and callers need to know least. Redesign instead of patching if workarounds repeat.

One of the two shapes is always the baseline. The baseline is the smallest change that reuses the existing pattern. A bigger shape wins only by naming what the baseline gets wrong. Quote the user's rule word for word, and list anything you add (extra guards, edge cases) apart from it as your own proposal, each with the real event it covers. A guard against an event the real schedule and data already rule out is a defect.

For a large or contested design, run the **arena** skill instead of sketching alone. Take its runners from the `architect runners` line in your models file, per `<SHELLY_ROOT>/references/runtime.md`, and pass every runner the user's domain facts (schedules, windows, what upstream already filters), not only the code.
