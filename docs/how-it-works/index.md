# How it works

> How the rules reach an agent, which file wins, and what the tool can and cannot do.


A long rule book in the context of an agent costs money and hides what matters. The standards therefore load in three
levels.

{{< image src="images/levels.svg" alt="Three levels: AGENTS.md is always loaded, a skill loads when the task matches, and the full standard is read when the skill is not enough." caption="An agent starts with the short level and goes deeper only when the task needs it." >}}

1. **Always on.** The briefings on communication, execution budget, and working agreement stand in `AGENTS.md`, between
   two `COMPANY_STANDARDS` markers.
2. **Skills.** Each group of standards has one skill, such as `s-security`. The agent sees its description and loads it
   when the task matches. A few skills hold a procedure instead, such as `s-pause`.
3. **Full standard.** The skill names the file and its sections. This text decides when a summary leaves a question open.

## Files in your repository

| Path | What it is | Who changes it |
|---|---|---|
| `.standards/` | The installed release, with the tool and `lock.json` (version, commit, and hash of each file) | only `install` |
| `.agents/skills/s-*` | The generated skills | only `install` and `sync` |
| `.claude/skills/s-*` | Links to these skills for Claude Code | only `install` and `sync` |
| `AGENTS.md` | Your text, and the generated block between the markers | you, outside the block |
| `standards.toml` | Your settings and exceptions | you |

The files are committed like code. A person or an agent that clones the repository has everything, without a network.

## Terms

- **Rule ID:** a prefix and a number, such as `SEC-004`. It never changes its meaning; a removed rule stays listed as
  retired.
- **Profile:** the kind of software, such as `cli` or `service`. It selects the standards that apply.
- **Overlay:** an addition for a special condition, such as `host-gated-release`.
- **Exception:** a recorded deviation from one rule, with a reason, an approver, and an end date.
- **Bundle:** a set of standards with its manifest. This repository is one; you can
  [make your own](guides/own-standards.md).

## Limits and trust

- The rules are instructions. An agent can overlook one, so review its work. The checks cover only what a program can
  decide.
- The tool opens no network connection, starts no program but Git, and runs no content of your repository.
- It sends no usage data. Your agent sends to its provider what you allow there; that is outside this project.
- `check` compares files with `lock.json`. It finds accidental edits, not an attacker who changes both.
- For the exact release, clone a tag. `lock.json` records the commit that you installed from.


---
Source: https://projectious-work.github.io/standards/docs/how-it-works/index.md
