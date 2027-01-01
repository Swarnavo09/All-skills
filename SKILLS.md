# Claude Code skills in this repository

Copied on 1 January 2027 from the official sources. Claude Code loads them when it opens this repository.

| Set | Version | Source | License |
|---|---|---|---|
| Graphify | 0.9.140 | https://github.com/Graphify-Labs/graphify (PyPI: `graphifyy`) | Apache-2.0 |
| Ponytail | 5.4.0, commit c018488 | https://github.com/DietrichGebert/ponytail | MIT |
| Agent Skills | 0.6.22, commit abeb209 | https://github.com/addyosmani/agent-skills | MIT |

## Where things are

- `.claude/skills/`: the skills
- `.claude/commands/`: Agent Skills commands
- `.claude/agents/`: the reviewers that `/ship` uses
- `third-party-licenses/`: original licenses

## Commands

- Graphify: `/graphify .`, `/graphify query "..."`, `/graphify . --update`
- Ponytail: `/ponytail lite|full|ultra|off`, `/ponytail-audit`, `/ponytail-review`, `/ponytail-gain`
- Agent Skills: `/spec`, `/plan-tasks`, `/build`, `/test`, `/review-code`, `/ship`

Graphify also needs its Python tool. Its skill installs `graphifyy` the first time it runs.

## Changes from the originals

- `/plan` is `/plan-tasks` and `/review` is `/review-code`, because Claude Code has its own commands with those names.
- The `agent-skills:` prefix was removed inside the commands, because these are project skills and not a plugin.
- Ponytail's background hooks and task board were left out. No script runs when a session starts.
- These copies do not update by themselves.
