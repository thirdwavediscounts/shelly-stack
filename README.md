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

The client chooses agents and models. No helper prompt, role file or hook is required. Existing project safeguards still apply.

Run `python3 -m unittest discover -s tests` to check setup. The legacy workflows remain in Git history.

Based on Lauren Tan's pstack. See [LICENSE](LICENSE).
