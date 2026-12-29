# projectious.work standards

The engineering and agent-operation standards of
[projectious.work](https://projectious.work), plus the tooling that delivers
them to AI coding agents (Claude Code, Codex, and any harness that reads
`AGENTS.md` and `.agents/skills/`).

## What is here

| Path | Content |
|---|---|
| `standards/` | One Markdown file per standard; each ends with an `## Agent briefing`. |
| `standards/schemas/` | JSON schemas referenced by standards. |
| `standards/sources/` | Third-party material that standards adapt, kept unmodified. |
| `standards/languages/` | One language guide per supported language. |
| `scripts/standards.py` | Installs, regenerates, and checks the standards in a repository. Built, one file. |
| `src/standards_tool/` | Source of `scripts/standards.py`, as a module tree; build with `scripts/build-standards.py`. |
| `scripts/git-graph.py` | Writes a self-contained HTML history view: commits, the branches behind squash merges, releases, specifications. |
| `scripts/check` | Runs the checks that a push, a merge, or a release of this repository needs. |
| `scripts/tests/` | Tests for the scripts (`python3 -m unittest discover -s scripts/tests`). |
| `templates/projects/` | One small working project per language, for `new-project` (0BSD; free to use without a notice). |
| `scripts/check-templates.py` | Creates projects from the templates and runs their checks; needs the tools of the languages. |
| `scripts/check-packages.py` | Checks licences and known vulnerabilities of the packages that the templates lock; needs a network. |
| `scripts/macos-test.sh` | Tries the templates and the checks of this repository on a Mac; needs one command and installs nothing there. |
| `standards.toml` | This repository's own settings (see below). |

The standards cover agent communication, execution budget, working
agreement, building, use, and the choice of models per task; Git branching (*GitHub Flow*), approval modes,
and releases; specification kinds, layout, and spec-driven development;
architecture, code design, refactoring, and language guides; application
engineering (*Twelve-Factor App* alignment, CLI design); agent interfaces;
application security, secrets, data, cryptography, and supply chain;
operations and deployment; public documentation; user-interface design;
roadmaps; and an informative ISO/IEC 27001:2022 control mapping. Every
normative rule has a stable rule ID, such as `SEC-004`.

## How agents receive them

Each standard loads in three levels so only what a task needs enters context:

1. **Always on:** the communication, execution-budget, and working-agreement
   briefings, written
   into the repository's `AGENTS.md` between `COMPANY_STANDARDS` markers.
2. **Skills:** one `s-*` skill per standard group, plus the procedure
   skills `s-pause`, `s-resume`, and `s-design-system`, in
   `.agents/skills/` (with `.claude/skills/` symlinks), loaded when the task
   matches. The standards
   depend on no external process tool.
3. **Full standard:** the file the skill names; it is authoritative.

## Use in a repository

From a clean checkout of a release tag:

```sh
git clone --branch <tag> https://github.com/projectious-work/standards /tmp/standards
python3 /tmp/standards/scripts/standards.py install /path/to/repo
```

This vendors the bundle into `.standards/` (with `lock.json` recording version,
commit, and file hashes), generates the skills, and writes the always-on block
into `AGENTS.md`. It also copies `git-graph.py`. Then create `standards.toml`
in the repository root (profiles, languages, writing language, merge approval
mode, ticket system; see `standards/application-profiles.md` and
`standards/schemas/repository-settings-v1.schema.json`). Commit the result
through a `chore/` pull request.

In the repository afterwards:

```sh
python3 .standards/standards.py check   # exit 1 on local edits or drift
python3 .standards/standards.py sync    # regenerate skills and AGENTS.md block
python3 .standards/standards.py check-specs --base main   # docs/specs/ rules
python3 .standards/standards.py spec-page payments-api@v2 > review.html   # page for an approval
python3 .standards/git-graph.py --output git-graph.html   # history view
```

`check` also validates rule IDs, briefings, links, and `standards.toml`.

To upgrade, rerun `install` from a newer tag.

## Start a project

From the same checkout, `new-project` creates a repository with a small working program,
the tools of the language guide, tests, and the installed standards:

```sh
python3 /tmp/standards/scripts/standards.py new-project ../billing-api --language python
```

The languages are `python`, `typescript`, `go`, `rust`, `zig`, `c`, `cpp`, and `web`
(HTML and CSS). The command downloads nothing; it ends with the commands that install the
libraries and run the checks. The guides recommend a library for each topic, and a project
names another one in `standards.toml`:

```toml
[libraries.python]
http-client = "aiohttp"
```

## Changing a standard

1. Edit `standards/<file>.md` on a `chore/` branch, including its
   `## Agent briefing`.
2. Run `python3 scripts/standards.py sync`; `sync --check` exits 1 on drift.
3. Merge after approval in the mode `standards.toml` declares (here: owner); releases follow
   `standards/git-branching-and-releases.md` and are listed in `CHANGELOG.md`.

## License

Standards text: [CC BY 4.0](LICENSE). Scripts: [MIT](LICENSE-CODE).
`standards/sources/` keeps its own licenses.
