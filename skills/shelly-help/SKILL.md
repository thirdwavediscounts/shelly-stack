---
name: shelly-help
description: "Help for using shelly-stack: setup, shelly-mode, and picking the skill, playbook, or principle for a task or stage (understand, design, build, clean, verify, ship, overnight), with a copyable prompt for the actual task. Use when the user asks how to use shelly-stack, which skill or playbook fits what they are doing, or why a shelly-stack run went wrong, or names shelly-help or shelly-guide."
argument-hint: "[your question, what you're trying to do, or a stage name]"
---

# shelly-stack help

Answer the user's question about shelly-stack, hand them a prompt they can send, and link the file the answer came from. For a help question, do not start the work. Offer the prompt and let them say yes.

A message that asks for work ("use shelly-stack to fix this bug") is not a help question. Load `shelly-mode` and do the task.

Do not invent skills or playbooks. Read `<SHELLY_ROOT>/skills/*/SKILL.md` frontmatter and `<SHELLY_ROOT>/skills/shelly-mode/SKILL.md` (Playbooks section) on demand rather than guessing.

## 1. Route the question

If the user's need is unclear, ask one question with these options:

- Get set up
- Start a task with shelly-mode
- Pick a skill or playbook for a task
- Fix a run that went wrong
- Make shelly-stack my own

Check local state only when relevant:
- No `~/.config/shelly-stack/models-<app>.md` and no `models.md` means every role runs on `inherit` (the parent's model) until `setup-shelly-stack` runs.
- No project `verify-*` skill means mention `create-verification-skill` when the question is about proving changes work.

## 2. Quick reference

- **Get set up:** Install per `<SHELLY_ROOT>/README.md`, then run `setup-shelly-stack` once per app whose models differ. To cut token spend, lower the budget, shorten panel lists, or use `inherit`.
- **Start a task:** Say `Use shelly-mode to <goal + checkable finish condition>`. Do not list skills in order; let `shelly-mode` match a playbook. Say `new task` when switching subjects. Read [`references/prompting.md`](references/prompting.md) before helping word a prompt.
- **Pick a skill or playbook:** Default to `shelly-mode`. List `<SHELLY_ROOT>/skills/` or read `<SHELLY_ROOT>/skills/shelly-mode/SKILL.md` when the user wants a specific skill, playbook, or principle (`principle-<name>`).
- **Fix a run that went wrong:**
  - Mode faded or mixed tasks: start the next task with `shelly-mode` or say `new task`.
  - Model choice ignored: check `~/.config/shelly-stack/models-<app>.md` role names against `<SHELLY_ROOT>/references/runtime.md`.
  - Parallel agents collided: give each its own worktree.
  - Overnight run spun: give a checkable finish predicate, not a duration.
  - Claimed done from a green build: ask for real output (`principle-prove-it-works`).
  - Repeat repo mistakes: run `correct`.
- **Make shelly-stack yours:** `reflect` (turn session lessons into skill edits), `correct` (encode repeat mistakes as checks and prune dead prose), `create-skill` (author or edit skills).

## Reply

Short, in order (skip lines that do not apply):

1. **Answer.** One line.
2. **Skills / playbook.** Two to four lines: name, what it buys, when to skip.
3. **Your first prompt.** One copyable prompt in a code block, tailored to their task (adapted from [`references/recipes.md`](references/recipes.md)) with a checkable finish condition.
4. **Source.** Absolute local path of the file the answer came from.

End by offering to run the first prompt. Do not paste whole skills or sequence skills inside the prompt.
