# Getting started

> Install the standards into a repository and see an agent use them.


At the end, your repository holds the standards of release {{< param version >}}, and its check passes. You need Git,
Python 3.11 or newer (`python3 --version`), and a Git repository. The commands work on Linux and macOS; Windows is not
tested.

## 1. Install

```sh
git clone --branch {{< param version >}} https://github.com/projectious-work/standards /tmp/standards
python3 /tmp/standards/scripts/standards.py install /path/to/repo
```

The last line of the output names the version and the folder:

```text
installed company standards {{< param version >}} (...) into /path/to/repo/.standards
```

The command adds `.standards/`, `.agents/skills/`, and `.claude/skills/`, and a marked block in `AGENTS.md`. The rest of
an existing `AGENTS.md` stays.

## 2. Say what the repository is

Create `standards.toml` in the root of the repository:

```toml
schema = 1

[repository]
profiles = ["cli"]
languages = ["python"]

[writing]
language = "en"

[approval]
mode = "owner"
```

`profiles` decides which standards apply, `languages` which language guides, and `approval.mode` who approves a merge.
[Configure a repository](guides/configure.md) lists the values.

## 3. Check

Run this in the repository:

```sh
python3 .standards/standards.py check
```

The last line ends with `ok` and counts:

```text
Company standards {{< param version >}}: ok (... standards, ... rules, ... skills checked)
```

A warning about a missing `[agents]` table is expected; it goes away when you declare
[the models and AI services](guides/configure.md#declare-agents) you use. Commit the new files, for example as
`chore: install company standards`.

## 4. Try it with an agent

Start your agent in the repository and ask: "Which rules apply to error handling in this project?" It should load the
skill `s-architecture` or `s-language-guides` and name rule IDs. Codex and other tools that know `AGENTS.md` read the
block by themselves. If your Claude Code does not, add a file `CLAUDE.md` with the line `@AGENTS.md`.

## Next steps

- [How it works](how-it-works.md): what an agent sees, and when
- [Configure a repository](guides/configure.md)
- [Review and merge a change](guides/review-and-merge.md)


---
Source: https://projectious-work.github.io/standards/docs/getting-started/index.md
