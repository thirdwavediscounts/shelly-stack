---
name: setup-stack
description: "Set up or refresh three decision skills for a project or organization when the user asks to configure their stack. Can attach an existing named stack to another checkout."
---

Give this project its own design principles, goals and standard of evidence. Keep the interview short. Use the user's language.

## Choose the scope

Use the requested project root, defaulting to the current Git checkout. Check the client’s project skills and existing links first. A second run keeps existing decisions and fills gaps. Preserve unrelated files.

Each profile lives at `~/.local/share/decision-stacks/<name>/`. Default to a new project profile. Reuse a profile across repositories only when the user identifies it for reuse. Attach that profile directly without another interview. Explain that edits then affect every linked checkout. A project that needs different goals gets an independent profile. Never infer common ownership from similar names or carry spending authority between projects.

## Learn the decisions

For a new profile, read the project and recent decisions before asking questions. Treat previous choices as clues. Leave other profiles private. Start with a concrete tradeoff from this project.

Ask only unresolved questions. Group independent ones, give your recommendation and follow up on answers that change the decision. Learn what to optimize, what must hold, what the agent may decide, and what evidence earns trust. If the user delegated a first draft, label assumptions. Otherwise confirm the short decision list before installing it. Setup grants no new authority.

## Save and check

Write exactly three skill folders inside the profile. Each contains a short `SKILL.md` with YAML name matching the folder and a description of when to use it. Keep the body focused on decisions that would change the answer.

- `design-principles` captures tradeoffs, reasons and autonomy boundaries.
- `project-goals` names outcomes, meaningful measures and costs elsewhere.
- `empirical-research` defines a fair comparison, contrary evidence and how to check results in use.

Keep implementation details in the project. Keep a private local Git history in the profile for reversible updates. Review changes to shared profiles before applying project-specific requests. Never publish the profile.

Run [attach.py](scripts/attach.py) with Python 3 from the project root. Pass the profile name. For Codex, explain that setup links the skills into `.codex/skills` and adds the checkout path to personal Codex instructions. This tells agents and subagents to read all three before work. Only the paths and read command go there. Use `--links-only` if the user wants discovery alone.

For another client, use `--folder` with its supported project folder, such as `.claude`. Never replace an existing skill. For a folder outside Git, open the client at that folder. Check the links and the startup instruction. Try a real decision without naming the skills. Report the profile name, scope, checks and open assumptions.
