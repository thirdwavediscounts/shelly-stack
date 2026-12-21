---
name: how
description: "Explain how a subsystem works, why it was built that way, or teach a body of work plainly. Use for 'how does X work', 'why we picked Y', 'teach me this', placement/ownership questions, design rationale, or code walkthroughs."
---

# How

Explain how code works, why it is built that way, or teach a subsystem plainly so the reader can work in it.

If the scope is ambiguous, state your interpretation and explore. The user can redirect.

## Modes

- **How (runtime behavior & architecture):** Explain structure, data flow, ownership, and mental models from the current code. For a 1-2 file lookup, read the files yourself and cite `file:line`. For a full subsystem walkthrough, spawn one read-only helper with the reader brief (per `<SHELLY_ROOT>/references/runtime.md`) on the `how explainer` role.
- **Why (rationale & history):** Answer from the record, not guesses: read the commits and PR discussions that introduced the target and each later change. Cite what the authors wrote, mark inferences as inferences, and say what the record does not answer.
- **Teach (guided understanding):** Combine how and why in plain spoken English at the user's pace. Start with a plain 1-2 sentence definition, tie it to the code in front of you, and stop to let the user ask for deeper layers. For 3+ moving parts, build up a short series of Mermaid diagrams one piece at a time instead of one giant diagram at the end.

## Reply

Lead with the main point, then the plain explanation with citations (`file:line`, commit hashes, PRs). Never write a report about what you did.
