# Claude Code runtime

- **Models.** Claude models use `claudeAgent/<alias>` (`opus`, `sonnet`, `haiku`, or a full model id supported by your `Agent` tool) with `effort` (`low`, `medium`, `high`, `xhigh`, `max`). Pass the alias/id as `Agent`'s `model` and the effort as `effort` (`inherit` omits both). When the Codex companion script below exists, also read live visible `codex/<slug>` models and their `supported_reasoning_levels[].effort` from `~/.codex/models_cache.json` with `reasoningEffort`.
- **Start a helper.** A delegate is `Agent` with `subagent_type: "shelly-stack:shelly-agent"`, `run_in_background: true`, and the brief as `prompt`. A reader is `Agent` with `subagent_type: "Explore"`. Add `isolation: "worktree"` for a helper that writes in parallel with others or reviews.
- **Codex seats.** A `codex/<model>` value runs through the Codex plugin's companion script, not the `Agent` tool:
  1. Find it: `ls ~/.claude/plugins/cache/openai-codex/codex/*/scripts/codex-companion.mjs | sort -V | tail -1`. If none exists, the value is unavailable.
  2. Write the full brief to a file.
  3. Run `node <script> task --fresh --model <model> --effort <effort> --cwd <seat folder> --prompt-file <brief file>` with the Bash tool's `run_in_background: true`, using an effort supported by that model in `~/.codex/models_cache.json`. Add `--write` for a seat that edits files in its own worktree. Leave it out for a reviewer or judge, which then runs in Codex's read-only sandbox.
  4. When it ends, its stdout is the reply. A nonzero exit or empty reply drops the seat. Name the reason from the first line of output and go on with the other seats.
- **Other providers.** An `antigravity/...` value is unavailable. Say so.
- **Wait and stop.** Background helpers wake you when done. Stop one with `TaskStop`. The `Workflow` tool runs only when the user asked for a workflow.
- **Read-only.** No Claude helper is read-only: `Explore` and `Plan` lack edit tools but keep the shell. Spawn reviewers with `isolation: "worktree"` and check them per the shared rules. Codex seats without `--write` are read-only.
- **Other tools.** Ask the user: `AskUserQuestion`. Task list: the todo tool. PRs and CI: `gh`. History: read only this workspace's `~/.claude/projects/<slug>/` folder, where every character of the absolute workspace path that is not a letter, digit, or `-` becomes `-`. Helper transcripts sit beside it in `<uuid>/subagents/` and tool results in `<uuid>/tool-results/`.
