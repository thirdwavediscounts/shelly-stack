# Codex runtime

- **Models.** Read live visible models (`visibility == "list"`) and their `supported_reasoning_levels[].effort` from `~/.codex/models_cache.json`. Each entry is `codex/<slug>` with `reasoningEffort=<effort>`. Any value not in that file is unavailable; say so and ask the user. Native `spawn_agent` cannot run another provider.
- **Start a helper.** `spawn_agent` with the brief. For a `codex/<model>` value, pass the model slug as `model` and map `reasoningEffort` to `reasoning_effort`. Use `fork_turns: "none"` when passing either option if the tool offers that field. For `inherit`, omit both options.
- **Read-only.** Spawn reviewers in Codex's read-only sandbox.
- **Other tools.** PRs and CI: `gh`. History: `~/.codex/sessions/`.
