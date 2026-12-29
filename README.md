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

In a project, ask `$setup-stack` to create a profile. To reuse one, ask `$setup-stack use the existing example profile`. Each checkout needs its own links. Edits affect every checkout using that profile on this machine.

Profiles live under `~/.local/share/decision-stacks/<name>/`. Keep each profile private with its own local Git history. The setup helper adds local Git exclusions for links when needed. It requires Python 3 and Git.

For the default Codex setup, the helper adds one section to your personal `AGENTS.md` in `CODEX_HOME` (normally `~/.codex`). It lists checkout paths and asks agents and subagents to read the three linked files once per task. The command works in Bash and Zsh. Existing project instructions and hooks stay in place.

All Codex sessions can see the listed paths. The rule applies only in those folders. The skill text stays in the profile. Reading it depends on the agent following the instruction. To check, start a fresh task without mentioning skills. After the answer, ask for an exact sentence from each skill without further reading.

Use `--links-only` to leave personal instructions untouched. Other client folders also skip registration. To stop automatic reading for a checkout, remove its path from the setup section. Remove the section when no paths remain. Run setup again after moving a checkout.

Run `python3 -m unittest discover -s tests` to check setup. The legacy workflows remain in Git history.

Based on Lauren Tan's pstack. See [LICENSE](LICENSE).
