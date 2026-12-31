# Troubleshooting

> What the messages mean and how to repair the cause.


Each message of `check` names its repair after `fix:`. The last line sums up what failed.

| Message | Cause | Repair |
|---|---|---|
| `modified: .standards/...` | Someone edited an installed file | Restore it with Git, or install the release again |
| `stale: ...` | A skill or the block in `AGENTS.md` does not match the settings | Run `python3 .standards/standards.py sync` and commit |
| `no [agents] table` | A warning: no models and AI services are declared | [Declare them](guides/configure.md#declare-agents) |
| `No module named 'tomllib'` | Python is older than 3.11 | Use a newer one, such as `python3.13` |

## The agent does not use the rules

1. Run `check`; it finds a missing block or missing skills.
2. Start the agent in the root of the repository. It looks for `AGENTS.md` and the skills there.
3. If your Claude Code does not read `AGENTS.md`, add a file `CLAUDE.md` with the line `@AGENTS.md`.
4. Ask the agent to load the skill by its name, such as `s-security`.
5. On Windows, the links in `.claude/skills/` need symbolic links in Git. Windows is not tested.

## A rule does not fit

If it cannot apply, for example because the software has no user interface, note the reason where the work is described.
If it applies and you decide otherwise, [record an exception](guides/configure.md#record-an-exception).

## Get help

[Open an issue](https://github.com/projectious-work/standards/issues/new/choose) with the version, the command, and its
output. Remove secrets, names, and private paths first. Report a vulnerability [in private](security.md).


---
Source: https://projectious-work.github.io/standards/docs/troubleshooting/index.md
