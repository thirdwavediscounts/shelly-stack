# Shelly Stack

Use `setup-stack` to give a project three decision skills. The setup skill asks about choices the code cannot settle. Each project keeps its own answers.

| Skill | Decision |
| --- | --- |
| design-principles | Which tradeoffs should guide the work? |
| project-goals | What should improve, and what must stay healthy? |
| empirical-research | What evidence would change the decision? |

## Start

Install the plugin or copy the [setup skill](skills/setup-stack/SKILL.md) into your personal skills directory. Choose one installation per client. For a local Codex install, run these commands at the root of this checkout.

```sh
mkdir -p "$HOME/.codex/skills"
test ! -e "$HOME/.codex/skills/setup-stack" && cp -R skills/setup-stack "$HOME/.codex/skills/"
```

In a project, invoke `$setup-stack` in Codex or `/setup-stack` in Claude Code or Antigravity to create a profile. To reuse one, ask `$setup-stack use the existing example profile`. Each checkout needs its own links. Edits affect every checkout using that profile on this machine.

Profiles live under `~/.local/share/decision-stacks/<name>/`. Keep each profile private with its own local Git history. The setup helper adds local Git exclusions for links when needed. It requires Python 3 and Git.

The helper lists the checkout in the client’s personal instructions. Run it once for each client you want to use. The instructions tell agents and subagents to read the three skills once per task. The command works in Bash and Zsh.

| Client | Setup option | Personal instructions |
| --- | --- | --- |
| Codex | Default | `~/.codex/AGENTS.md` |
| Claude Code | `--folder .claude` | `~/.claude/rules/decision-stack.md` |
| Antigravity and Gemini | `--folder .agents` | `~/.gemini/GEMINI.md` |

Codex and Claude respect `CODEX_HOME` and `CLAUDE_CONFIG_DIR`. Antigravity skips skill folders linked outside the workspace. Setup adds local shortcuts in `.agent/skills` that direct it to the linked files in `.agents/skills`. Each checkout reads the current decisions from one private profile.

All sessions for that client can see the listed paths. The rule applies only in those folders. A read log can show that the agent received the text. Use the evaluation below to check its decisions.

Use `--links-only` to leave personal instructions untouched. The older `--folder .agent` option only creates links. To stop automatic reading for a checkout, remove its path from the setup section. Remove the section when no paths remain. Run setup again after moving a checkout.

## Evaluate decisions

The [local evaluator](evals/run.py) runs separately from the skills. It uses Python 3.10 or later. It makes no model calls and runs no code from answers. A person or an agent coordinates the trial. Keep private cases, answers and evidence outside the checkout.

1. Adapt the [example suite](evals/example.json) before collecting answers. Give each case a prompt and at least one criterion. Use stable names. Include a case where the usual recommendation would be wrong.
2. Run `prepare` below. Give each fresh agent only its own prompt from the prompts folder. Save its exact answer in the answers folder with the same filename. For an audit of completed work, use the original request and response instead.
3. Put independent test output or measured outcomes in the evidence folder with the same filename. Remove secrets and customer details. Do not treat an agent's summary as proof.
4. Run `review`. Give only the generated packet and review form to a different reviewer. Follow the grading instructions printed by the command. Wait for the final review before scoring. Skip this step for cases with only exact answers.
5. Run `score`. Check the reasons in `results.json` and the excerpts in `review.json`. Exit codes are 0 for all passed, 1 for misses or missing proof, and 2 for invalid inputs.

```sh
run="$HOME/decision-reviews/first"
python3 evals/run.py prepare evals/example.json "$run" --subject "model and profile revision"
# Collect answers and independent evidence.
python3 evals/run.py review "$run"
# Have a separate reviewer complete review.json.
python3 evals/run.py score "$run"
```

| Criterion | How it works |
| --- | --- |
| `expect` | Compare the entire JSON response with the expected fields and values. Reject extra fields and repeated keys. |
| `checks` | Judge the decision in the answer. A pass requires a matching excerpt. |
| `verify` | Judge an outcome using the independent evidence file. Missing proof stays unverified. |

The evaluator checks that excerpts exist and detects changed inputs. The coordinator must ensure reviewer independence and evidence quality. A matching quote alone cannot establish that a conclusion is right. Keep the answer key private. A separate session with the same file access is blind by instruction only.

Use `python3 evals/run.py followup "$run" "$run-later"` after release. Supply fresh evidence, review and score again. The earlier result stays intact. Use `python3 evals/run.py history "$run" "$run-later"` to see recurring misses and missing proof. Investigate repeated failures before changing a skill. Recheck after the change. Runs are on demand.

Run `python3 -m unittest discover -s tests` to check setup and evaluation.

Based on Lauren Tan's pstack. See [LICENSE](LICENSE).
