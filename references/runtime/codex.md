# Codex runtime

- **Start a helper.** `spawn_agent` with the brief. For a `codex/<model>` value, pass the model slug as `model` and map `reasoningEffort` to `reasoning_effort`. Use `fork_turns: "none"` when passing either option if the tool offers that field. For example, pass `model: "gpt-6-luna"` and `reasoning_effort: "low"` for a reader configured at low. For `inherit`, omit both options. Native `spawn_agent` cannot run another provider.
- **Read-only.** Spawn reviewers in Codex's read-only sandbox.
- **Other tools.** PRs and CI: `gh`. History: `~/.codex/sessions/`.
