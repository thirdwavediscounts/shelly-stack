# Runtime contract

shelly-stack runs on any model in any client that can read files and run a shell. This file maps each thing a skill asks for to the tool that does it. Skills name the action ("load the `how` skill", "spawn a delegate on the `bug-fix` role"). This file says how. When a client offers a tool named here, use it. When it does not, use the fallback. When neither works, say which step could not run and why. Never pretend a step ran.

## Words used in every skill

- `<SHELLY_ROOT>` is the folder that holds `skills/`, `references/`, and `README.md` for this package. Find it from the path of any shelly-stack `SKILL.md` you loaded: resolve symlinks first (`realpath <path>`), then go two folders up. A linked skills folder (for example `.claude/skills/<name>`) is not the root. Put the absolute path in every brief you write. Never use `${CLAUDE_PLUGIN_ROOT}` or a guessed cache path.
- **Load a skill** means: call the client's skill tool with the skill's name when one exists and lists it. Otherwise read `<SHELLY_ROOT>/skills/<name>/SKILL.md` in full and follow it. Both count as loading it. Resolve the skill's own `references/` and `scripts/` paths from its folder.
- **Principles** (`principle-*`) are always read as files, never called as tools.
- **The task list** is the client's todo or plan tool. With none, post the steps as a `- [ ]` checklist in your reply and update it when a step's state changes.
- **Ask the user** means the client's question tool. With none, ask in your reply and end the turn.
- **A secret** comes from the client's secret request tool when one exists. Otherwise follow the repository's instructions (for example `op run` or `op read`). Never ask for a secret in chat.

## Helpers (subagents)

A helper is another agent that gets only the brief you write. It does not see your conversation.

### Briefs

Every brief starts from one file under `<SHELLY_ROOT>/references/briefs/`, plus the task.

- `delegate.md`: a helper that writes code or runs a playbook step. It reads `skills/shelly-mode/SKILL.md` first.
- `reader.md`: a helper that answers one read-only question.
- `<SHELLY_ROOT>/references/maintainability-reviewer.md`, `spec-reviewer.md`, `ci-watcher.md`, and `briefs/comment-sicko.md`: reviewers.

Write the brief as: the absolute path of the brief file to read first, `<SHELLY_ROOT>`, the user's goal in one sentence, the task, file pointers (not pasted file bodies), what to return, and for any datastore the environment (staging or production) and a rule to print the target before the first write.

### Roles and models

Skills name a role, never a model. Roles: `feature, refactoring`, `bug-fix`, `perf-issue`, `hillclimb`, `judgment and prose`, `hardest tasks`, `how explorer`, `how explainer`, `why investigators`, `why synthesizer`, `reflect tooling`, `reflect judgment, divergent, synthesizer`, `arena runners`, `arena cross-judge pool`, `swarm workers`, `architect runners`, `interrogate reviewers`, `reader`.

1. Read the role's line from your app's models file, `~/.config/shelly-stack/models-<app>.md`. `<app>` is the file name "Find your app" gives your app. If that file has no line for the role, read the shared `~/.config/shelly-stack/models.md`. These two files are "your models file" in every skill. Each line is `<role>: <value>`. A value is `inherit` (the parent's provider and model) or `<provider>/<model>` followed by optional `key=value` options, for example `claudeAgent/claude-opus-5-5 effort=high` or `codex/gpt-6.2-sol reasoningEffort=xhigh`. Panel roles hold a comma-separated list, and one helper runs per entry.
2. A role with no line in either file uses `inherit`.
3. A value your app cannot run is unavailable. Say so and ask the user. Never switch provider or model on your own.
4. Before a fan-out, list each stage and its role value in your reply so the user can stop it before spend.
5. Start with the role's effort. Raise it one step for the hardest work or lower it for routine work. When choosing effort for a code-writing delegate, use at least `medium` if the model supports it. Read-only helpers have no floor. Verification keeps the `swarm workers` value. Keep the model unchanged. For `inherit` or a model with no effort setting, pass no effort override. Pass the effort as your app's runtime file says. If the tool rejects an adjustment, report it. Retry with the role's value only if it meets the same floor.

## Find your app

Check in this order. Read only the runtime file for the first app that matches.

0. **OpenBot** (no file name of its own): you have tools from the `openbot` MCP server (for example `mcp__openbot__send_message`, shown as `openbot.send_message` in some apps). Read `runtime/openbot.md`, then keep checking the list below for the app OpenBot runs you in (Claude Code, Codex, or Antigravity). Use that app's runtime file and models file for helpers. Where the two disagree, `runtime/openbot.md` wins.
1. **T3 Code** (file name `t3`): you have a `delegate_task` tool. Read `runtime/t3.md`.
2. **Orca** (file name `orca`): your shell has `ORCA_TERMINAL_HANDLE` set (`printenv ORCA_TERMINAL_HANDLE`). Orca sets it in every terminal it runs, and its worker commands need it. Read `runtime/orca.md`.
3. **Claude Code**, CLI or desktop (file name `claude`): you have an `Agent` tool. Read `runtime/claude.md`.
4. **Codex** (file name `codex`): you have a `spawn_agent` tool. Read `runtime/codex.md`.
5. **Antigravity**, Gemini (file name `antigravity`): you have an `invoke_subagent` tool. Read `runtime/antigravity.md`.
6. **None of these:** do each helper step yourself, in order, and say it ran without an independent helper. Read only the shared models file.

Every app follows the shared rules below.

## Shared rules for helpers

### Waiting

- Start helpers asynchronously, then continue other work. When none is left, end the turn. The helper's completion wakes you.
- Do not poll a running helper, sleep, loop in the shell, or schedule wakeups to wait for it.
- Stop a helper you no longer need. Start no replacement unless the work still needs one.
- A fan-out of N helpers is N async spawns in one turn. Cap N at the panel size or the skill's limit.

### Reviewers in a worktree

- `isolation: "worktree"`, Antigravity's `Workspace: "branch"`, and Orca's `new-child` start from the last commit, so uncommitted edits are missing. Commit the work to a local branch first (a `sean/*` or scratch branch, not pushed), then spawn. Never make a helper's checkout by hand.
- Before the spawn, record the real checkout's `git rev-parse HEAD`, `git branch --show-current`, and `git status --porcelain`. Tell the reviewer to work only in its own worktree and to leave untracked repro files there, never commits or edits to tracked files.
- When it returns, run `git -C <its worktree> status --porcelain --untracked-files=no` and `git -C <its worktree> log <base>..HEAD`. Both must be empty. Then rerun the three reads on the real checkout. They must match. If anything differs, discard the review, report the breach, and restore or remove what it changed.
- Never call a writable helper read-only because its brief says so.

### Owning the result

You own every helper's work. Read its diff and write your own summary. A second opinion is the same brief on a different model. Agreement is a strong signal.

## PRs, CI, and history

- **PRs and CI.** Use your app's PR tools when its runtime file names them. Otherwise use `gh` (`gh pr checks`, `gh run view --log-failed`). Resolve the PR head before and after you read checks. A stale result or an empty check set is not a pass.
- **Waiting on CI.** With a PR watch tool, watch and end the turn. Without one, check once per turn with bounded commands. A recurring check needs a scheduling tool and either an explicit request or a playbook step that arms one for work the user handed off (autonomous run, multi-phase plan, babysit, a long bug hunt).
- **Earlier history.** Use the current conversation first. Then your app's history tool or folder from its runtime file. With none, use a transcript path the user gives. Never scan other projects' history.

## Authorization

An explicit request to open or ship a PR includes focused commits, pushes, and opening or updating the PR. A review, test run, or local fix alone does not. CI repair may push when the request covers bringing the PR to green. Merge, deploy, send messages, or rewrite published history only when separately authorized. Never bypass required checks. Preserve unrelated changes and follow the repository's branch, commit, and PR rules.
