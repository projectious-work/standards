# Commands

> Every command of standards.py, its options, and its exit codes.


In a repository, the tool is `.standards/standards.py`. In a checkout of the standards, it is `scripts/standards.py`.
It needs Python 3.11 or newer and Git, and nothing else. `--help` prints the full text, `--version` the release.

## In your repository

| Command | What it does |
|---|---|
| `check` | Finds edited files, outdated skills, and invalid settings |
| `sync` | Generates the skills and the block in `AGENTS.md` again |
| `config [<key>] [--explain] [--json]` | Prints the settings in force |
| `check-plan [<occasion>] [--base <ref>] [--proof <file>]` | Prints the checks that are due, or compares a proof with them |
| `change-review --base <ref> [--check <record>]` | Prints an empty review record, or checks a filled one |
| `check-specs [--base <ref>]` | Checks the specifications in `docs/specs/` |
| `spec-page <slug>@v<N>...` | Prints an HTML page for the approval of specifications |
| `impact <rule ID> [--json]` | Lists what cites a rule |
| `adherence [--since <ref>]` | Counts used skills and broken rules in the messages of merges |
| `model-charts [--check]` | Draws the charts of `models.toml` to `docs/models/` |
| `release-tag <version> --approved <commit> --approver <name> --channel <text>` | Checks a merged release and sets its tag in your clone |

`check`, `config`, `check-plan`, `change-review`, `check-specs`, `spec-page`, `impact`, and `adherence` write no file.
`.standards/git-graph.py` draws the history as an HTML page.

## In a checkout of the standards

| Command | What it does |
|---|---|
| `install <repository> [--allow-unreleased]` | Installs or upgrades the standards |
| `new-project <folder> --language <key> [--name <name>] [--module <path>]` | Creates a project from a template |
| `new-bundle <folder> --name <slug> --owner <text>` | Creates a repository for your own standards |
| `new-standard --file <name> --prefix <PFX> --kind <kind> --title <text>` | Adds the skeleton of a standard |
| `sync [--check [--release] [--base <ref>]]` | Generates or checks the skills of this repository |

`install` and `new-project` refuse a commit without a release tag, unless you pass `--allow-unreleased`.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Success; warnings are possible |
| 1 | A check failed, or the command could not finish |
| 2 | The command or its arguments are wrong |

## Machine formats

- `config --json` and `impact --json` print JSON.
- `.standards/lock.json` holds the version, the commit, and the SHA-256 of each installed file.
- The JSON schema of `standards.toml` is
  [`repository-settings-v1.schema.json`](https://github.com/projectious-work/standards/blob/main/standards/schemas/repository-settings-v1.schema.json).
- This site offers each page as Markdown, and [`llms.txt`](https://projectious-work.github.io/standards/llms.txt) as an
  index for language models.


---
Source: https://projectious-work.github.io/standards/docs/reference/commands/index.md
