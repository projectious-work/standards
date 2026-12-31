# Contributing to the standards

Reports and corrections are welcome. The fastest way to help is an
[issue](https://github.com/projectious-work/standards/issues/new/choose) that names a rule ID and shows where the rule
was wrong, unclear, or missing.

- A small correction can go straight to a pull request.
- Open an issue before you propose a new rule, a new standard, or a larger change of the tool.
- Report a vulnerability [in private](SECURITY.md), never in an issue.
- Everyone follows the [Code of Conduct](CODE_OF_CONDUCT.md).

## Set up

You need Git, Python 3.11 or newer, and [uv](https://docs.astral.sh/uv/), which runs the linter. The tool itself has no
dependencies.

```sh
git clone https://github.com/projectious-work/standards.git
cd standards
git config core.hooksPath .githooks   # runs the checks of a push
```

## Change a standard

1. Create a branch from `main`: `chore/` for text and standards, `feat/` or `fix/` for the tool.
2. Edit `standards/<file>.md` and its `## Agent briefing`. A rule keeps its ID; a new one gets the next free number.
   [Standard design](standards/standard-design.md) has the rules for rules.
3. Run `python3 scripts/standards.py sync`. It writes the skills and the block in `AGENTS.md`.
4. Add an entry under `Unreleased` in [CHANGELOG.md](CHANGELOG.md).

Never edit these generated files by hand: `scripts/standards.py`, `.agents/skills/s-*`, the block between the
`COMPANY_STANDARDS` markers in `AGENTS.md`, and `docs/models/`.

## Change the tool

Edit `src/standards_tool/` and run `python3 scripts/build-standards.py`, which writes `scripts/standards.py`. The
[module guide](src/standards_tool/README.md) says which module owns what. A change of behavior first needs a new
version of its specification in `docs/specs/`; a maintainer helps with that.

```sh
python3 -m unittest discover -s scripts/tests          # all tests, a few minutes
python3 -m unittest scripts/tests/test_config.py       # one file
```

## Change the documentation

The site is in `docs-site/`. Its pages about standards, releases, and the roadmap are made from `standards/`,
`CHANGELOG.md`, and `roadmap.yaml`, so change those files. [docs-site/README.md](docs-site/README.md) names the tools.

```sh
scripts/docs-site.py serve   # live preview
scripts/docs-site.py check   # build, pages, and links
```

## Send it

- Use [Conventional Commits](https://www.conventionalcommits.org/), for example `docs(standards): clarify SEC-004`.
- Say in the pull request what changes for users and how you checked it.
- Run the checks of a merge on the committed files, and paste the lines into the pull request. They take about five
  minutes. A maintainer can run them for you.

  ```sh
  scripts/check merge > ../proof.txt
  ```

All checks run on a computer of the author or a maintainer; this repository has no GitHub Actions. The owner approves
every merge, and pull requests are squash-merged. The owner may accept a change, ask for changes, defer it, or decline
it with a reason.

## Release

This part is for maintainers. The rules are in
[Git branching and releases](standards/git-branching-and-releases.md#releases-and-tags).

1. On `release/vX.Y.Z`, turn `Unreleased` in `CHANGELOG.md` into the version, and put the version into `README.md`. The
   pull request holds the title and the text of the GitHub release (`DOC-061`).
2. Run `scripts/check release`, the [security test plan](docs/guides/security-test-plan.md), and
   `scripts/check-templates.py`.
3. After the merge, set the tag with `scripts/standards.py release-tag`, push it, and publish the GitHub release.
4. Publish the site with `scripts/docs-site.py deploy`.
5. Set the items in `roadmap.yaml` to `released`.

## Licence

By contributing, you agree that text is licensed under [CC BY 4.0](LICENSE), scripts under [MIT](LICENSE-CODE), and
project templates under [0BSD](templates/projects/LICENSE).
