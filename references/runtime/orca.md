# Orca runtime

- **Models.** Orca starts the `claude`, `codex`, and `gemini` agents. Use `claudeAgent/<claude model id>` with `effort` (`low`, `medium`, `high`, `xhigh`, `max`), `codex/<slug>` from `.models[].slug` in `~/.codex/models_cache.json` with `reasoningEffort`, and `antigravity/<model>` for Gemini. Leave out an agent whose CLI is not installed (`command -v claude codex gemini`).
- **Load Orca's guide once.** Run `orca skills get orchestration` and follow it for every command below. Use `$ORCA_CLI_COMMAND` in place of `orca` when it is set.
- **Start a helper.** Write the brief to a file. Run `orca orchestration worker-start --environment local --spec-file <brief file> --agent <agent> --model <model> --effort <effort> --worktree <where> --task-title "<title>"`. The agent comes from the role value's provider: `claudeAgent` is `claude`, `codex` is `codex`, `antigravity` is `gemini`. `inherit` is the agent you run as, with no `--model`. Use `--worktree new-child --name <short-name>` for a helper that writes or reviews, and `--worktree current` for a reader. Start up to four at once, then end your turn.
- **Wait and stop.** Orca wakes you with each worker's report. Read recent output with `orca orchestration worker-read --dispatch <id>`. Steer with `orca orchestration send --to dispatch:<id>`. Never poll or read a worker's terminal.
- **Read-only.** Orca has no read-only mode. Spawn reviewers in a `new-child` worktree and check them per the shared rules.
- **Other tools.** PRs and CI: `gh`. History: `orca search`. Linear: the `orca-linear` skill.
