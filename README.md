<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs-site/static/images/logo-dark.svg">
    <img src="docs-site/static/images/logo-light.svg" alt="" width="88">
  </picture>
</p>

<h1 align="center">projectious.work standards</h1>

<p align="center">Engineering and agent-operation standards of projectious.work, delivered to AI coding agents as
<code>AGENTS.md</code> rules and skills.</p>

<p align="center">
  <a href="https://github.com/projectious-work/standards/releases/latest"><img src="https://img.shields.io/github/v/release/projectious-work/standards?label=release&color=1d3352" alt="Latest release"></a>
  <a href="https://projectious-work.github.io/standards/"><img src="https://img.shields.io/badge/docs-website-1d3352" alt="Documentation"></a>
  <a href="#licence"><img src="https://img.shields.io/badge/licence-CC%20BY%204.0%20and%20MIT-1d3352" alt="Licence: CC BY 4.0 and MIT"></a>
</p>

<p align="center">
  <a href="https://projectious-work.github.io/standards/docs/getting-started/">Getting started</a> ·
  <a href="https://projectious-work.github.io/standards/docs/">Documentation</a> ·
  <a href="https://projectious-work.github.io/standards/rules/">Standards</a> ·
  <a href="https://projectious-work.github.io/standards/docs/roadmap/">Roadmap</a> ·
  <a href="https://projectious-work.github.io/standards/changelog/">Releases</a>
</p>

> **Status:** stable and in use in the repositories of projectious.work. The current release is v5.5.0. It runs on Linux
> and macOS; Windows is not tested. Fixes go into the latest release only.

AI coding agents write a lot of code quickly, and each one follows other habits. A long rule book in their context is
expensive, and they overlook half of it.

These standards give agents such as Claude Code and Codex, and the people who work with them, one set of engineering
rules. One command installs them into a Git repository. An agent then loads the rules that fit its task, and a check
finds edited rules, invalid settings, and missing proofs.

![Three levels: AGENTS.md is always loaded, a skill loads when the task matches, and the full standard is read when the skill leaves a question open.](docs-site/static/images/levels.svg)

*An agent starts with three short briefings and goes deeper only when its task needs it.*

## What you get

- **Rules that can be cited.** Each has a stable ID, such as `SEC-004`. They cover architecture, code, security, tests,
  releases, documentation, user interfaces, operations, and work with agents, with guides for 15 languages.
- **Little context.** Three briefings are always on; the rest are skills that load on demand.
- **Local checks.** One Python file without dependencies. It opens no network connection.
- **Settings per repository.** Profiles, languages, approval of merges, and limits. A deviation needs a reason, a person
  who approved it, and an end date.
- **Projects to start from.** Working templates for Python, TypeScript, Go, Rust, Zig, C, C++, and web pages.

## Quick start

You need Git and Python 3.11 or newer.

1. Install a release into your repository:

   ```sh
   git clone --branch v5.5.0 https://github.com/projectious-work/standards /tmp/standards
   python3 /tmp/standards/scripts/standards.py --version
   python3 /tmp/standards/scripts/standards.py install /path/to/repo
   ```

2. Create `standards.toml` in the root of your repository:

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

3. Check it, and commit the files:

   ```sh
   cd /path/to/repo
   python3 .standards/standards.py check
   ```

   The last line says `ok` and counts the standards, rules, and skills.

[Getting started](https://projectious-work.github.io/standards/docs/getting-started/) explains each step.

## Common tasks

```sh
python3 .standards/standards.py config                              # the settings in force
python3 .standards/standards.py check-plan merge --base origin/main # the checks that a merge needs
python3 .standards/standards.py change-review --base origin/main    # an empty review record
python3 .standards/git-graph.py --output git-graph.html             # the history as a page
python3 /tmp/standards/scripts/standards.py new-project ../billing-api --language python
```

To upgrade, run `install` from a newer tag. The
[guides](https://projectious-work.github.io/standards/docs/guides/) cover settings, upgrades, new projects, reviews, and
standards of your own; the [reference](https://projectious-work.github.io/standards/docs/reference/commands/) lists all
commands.

## Limits

- The rules are instructions. An agent can overlook one, so a person still reviews its work.
- The checks cover what a program can decide, not whether code is good.
- `lock.json` finds accidental edits of the installed files. Releases are not signed.
- There is no MCP server; agents read the files.

## What is in this repository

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
| `docs-site/` | The documentation site; `scripts/docs-site.py` previews, checks, and publishes it. |
| `standards.toml` | This repository's own settings. |

## Help and contributing

- Questions and problems: [open an issue](https://github.com/projectious-work/standards/issues/new/choose), or see
  [Troubleshooting](https://projectious-work.github.io/standards/docs/troubleshooting/).
- Vulnerabilities: report them [in private](SECURITY.md).
- Changes: [CONTRIBUTING.md](CONTRIBUTING.md) has the setup and the checks. Everyone follows the
  [Code of Conduct](CODE_OF_CONDUCT.md).
- What changed: [CHANGELOG.md](CHANGELOG.md).

## Licence

Text of the standards and the documentation: [CC BY 4.0](LICENSE). Scripts: [MIT](LICENSE-CODE). Project templates:
[0BSD](templates/projects/LICENSE). `standards/sources/` keeps its own licences. The terms in italics come from
[Semantic Anchors](https://github.com/llm-coding/Semantic-Anchors). The logo belongs to
[projectious.work](https://projectious-work.github.io/brand/).
