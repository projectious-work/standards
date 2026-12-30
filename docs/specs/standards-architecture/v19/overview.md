# standards-architecture: overview (architecture, v19)

Non-normative. Structure follows *arc42 Architecture Documentation*; sections that carry no information are left out
(arc42 §12 glossary is in `requirements.md`; quality is section 10, risks are section 11). Requirements: `STA-NNN` in
`requirements.md`; catalog ids in `interfaces.toml`. This version documents the product
and extends two commands.

## Changes from v18

Two commands grow for roadmap item RM-79. `change-review` also names the tests and checks that a change touches
(`STA-076`), with patterns that are data of the bundle (`STA-083`, D-30). `check-plan` compares with the target branch
(`STA-078`). The feature specifications `standards-change-review@v2` and `standards-check-matrix@v2` define the details.

With 83 requirements this version is above the size that `SPL-049` recommends. It stays whole for now: most
requirements describe one program, and 14 other specifications cite their IDs. The review
of all specifications before the next major release (`SPL-050`) decides on a split.

## 1. Goal

One tool delivers and checks the standards everywhere, offline and with the same result. Its quality goals:

| Goal (*ISO/IEC 25010*) | Meaning here | Requirements |
|---|---|---|
| Self-sufficiency (portability, installability) | A bundle works from its own files with Python and git; no process tool, CI, or network | `STA-001`, `STA-002`, `STA-048` |
| Determinism (reliability) | Same inputs give byte-identical output | `STA-004`, `STA-011` |
| Offline operation (security) | No network at install, sync, or check | `STA-002`, `STA-053` |
| Actionable errors (usability) | Every error names file, cause, fix; exit status distinguishes failure from misuse | `STA-040`, `STA-046` |
| Small always-on footprint (efficiency of agent context) | At most 1,100 words always loaded | `STA-009`, `STA-047` |

## Success criteria

- The same release gives the same files on every computer; the tests compare the bytes (`STA-004`, `STA-049`).
- A consumer needs nothing but Python and git for install and check (`STA-001`, `STA-048`).

## 2. Assumptions and dependencies

Python 3.11 or later and git; one stdlib-only shipped file; no CI; the owner approves every merge; text is
public-safe; a repository uses exactly one bundle (`STS-011`); output must stay compatible with
generated views of release v3.0.0 (`STA-011`).

## 3. Scope and non-goals

C4 context view. Diagram: `diagrams/context.toml`.

Out of scope: hosting, MCP servers, runtime policy enforcement (`STS-007`, `STS-008`).

## 4. Solution strategy

- **Data-driven generator.** What the bundle contains (skills, procedures, always-on entries, limits,
  pin) lives in `standards/bundle.toml`; `standards.py` is a generic engine. A bootstrapped bundle
  reuses the engine unchanged (D-01).
- **Three levels of *Progressive Disclosure*.** Full standard (authoritative), generated skill
  (on demand), always-on block (capped).
- **Lint as the enforcement point.** Meta-rules that are machine-checkable become lint checks; the
  meta-standard states the rest (D-02, D-07).
- **Scaffolding from templates.** New standards and bundles start from kind templates with explicit
  placeholders, so open decisions are visible and a release gate can stop them (D-03 to D-06).
- **Module tree in, single file out.** *Hexagonal Architecture* in the small: pure functions on text
  and `Path` values form the core; `git()`, `read`, `write` in `foundation` are the adapters;
  `main()` is the composition root. The source is a tree of packages with public APIs; the build
  joins it into one stdlib-only file, which `STS-003` requires and which keeps vendoring a plain copy.

## 5. Building-block view (C4 container, and modules)

Diagram: `diagrams/container.toml`.

Modules of `standards.py` (catalog: `module.*`), from the top: `commands`, `scaffold`, `impact`, `releases`,
`changes`, `adherence`, `checks`, `review`, `lint`, `views`, `repository`, `models`, `specs`, `theme`, `drawing`,
`bundle`, `formats`, `foundation`. Dependencies point toward `foundation` without cycles; `main.py` composes. The
module map `modules.toml` of this repository lists them, and the build compares it with the imports. The catalog holds
the public APIs.

## 6. Runtime view

1. **install** (source mode): require clean checkout and release tag; load and validate the manifest;
   list tracked files under `standards/`; copy them and `standards.py`, `git-graph.py`, `LICENSE-CODE`
   to `<repo>/.standards/`; hash into `lock.json`; run `render` for skills and block. Failure at any
   step before the copy leaves the repository untouched.
2. **sync** (both modes): load manifest; compute expected files in memory; write the differences
   (skills, links, block between markers), remove stale generated skills; lint. `--check` prints
   `stale:` lines and writes nothing.
3. **check** (consumer): verify hashes against `lock.json`; `sync --check` equivalent; lint with the
   vendored manifest; validate `standards.toml`; repository checks. One summary line.
4. **sync --check [--release] [--base ref]** (source): as 2, plus the lints; placeholders are
   warnings, or errors with `--release`; with `--base`, read standards at `<ref>` through git to find
   vanished IDs and the changelog rule.
5. **check-specs [--base ref]**: as `SPL-042`; for each new version also the answers to the
   rulebook, the summary, the required sections, the views, and the drawings.
   **spec-page**: load the theme and the named versions, run the same checks on them, compare each with its
   predecessor, choose the parts by the rulebook, draw, render, print.
6. **new-standard**: require source mode and manifest; validate arguments; render the template; compute
   the README row and the manifest edit in memory; validate the resulting bundle; write all files;
   print the manual steps.
7. **new-bundle**: validate `<dir>`, name, owner; build every file text in memory (manifest from name and
   owner, templates, STD copy, schemas, script, licence files); validate the new
   manifest and compute the generated views from it; write all files, or none if a write fails.
8. **release-tag**: find the release commit on `main` or an `lts/*` line, compare it with the approved commit,
   run the other checks, print each result, and let git write the tag.
9. **change-review**: find the common commit of HEAD and the target branch, let git list the files that differ,
   compare the text of each before and after with the patterns of the bundle, and print the empty record or compare a
   filled-in one with both lists.
10. **check-plan**: read the matrix of the bundle and the table of `standards.toml`, print the values in force, or
    compare the lines of a proof with them and with the tree that git names. With a target branch, read the settings
    there too and take the stronger value of each check.
11. **new-project** (source mode): check arguments, template, folder, and the conditions of `install`; let git list the
    files of the template, write them with the new name, then run `install` on the folder. `commands` calls both parts.
12. **adherence**: let git list the messages of the commits on the first-parent line, count the records and the skipped
    checks in them, and print the counts with the exceptions of `standards.toml`.
13. **git-graph.py**: load `standards.py` from its own directory, load the theme, read the history with git, write
   one page.

## 7. Deployment view

Diagram: `diagrams/deployment.toml`.

```text
standards repository (source mode)        consumer repository (consumer mode)
  standards/  bundle.toml, *.md, schemas    .standards/  copy of standards/, standards.py,
  src/, scripts/ (tool, build, tests)                    git-graph.py, LICENSE-CODE, lock.json
  templates/standards, bundle, projects     .agents/skills/s-*/SKILL.md   (generated)
  CHANGELOG.md, docs/specs/                 .claude/skills/s-* -> ../../.agents/skills/s-*
        | install (tag vX.Y.Z)              AGENTS.md  (block between marker lines generated)
        +---------------------------------> standards.toml (repository's own settings)
```

`templates/`, `src/`, the build, `scripts/check-templates.py`, and `scripts/tests/` stay in the source repository. A
bundle made by `new-bundle` is a source repository of its own (it has the manifest, script, and templates for
standards) and is installed into consumers the same way.

## 8. Crosscutting concepts

Error format and exit codes, determinism, path containment, no network, atomic edits (`crosscutting.*`
in the catalog). Rule IDs, briefings, and anchors follow the meta-standard. Schema validation uses the
tool's own validator for `standards.toml`, `roadmap.yaml`, and the manifest.

## 9. Decisions and alternatives

Local ids `D-NN`; none is an ADR yet (see "Open points").

| Id | Decision | Rationale and rejected options |
|---|---|---|
| D-01 | Bundle manifest `standards/bundle.toml`, schema `bundle-v1`, instead of constants in code | A bootstrapped bundle needs the same generator with other content; code constants would force a fork. Python module as manifest: rejected, it executes content. YAML: rejected, needs a subset parser; TOML is already read |
| D-02 | Meta-standard `standard-design.md` (`STD`) owns meta-rules; README keeps pointers | One owner per topic; copyable into new bundles (so it cites only `STD` IDs, `STA-013`) |
| D-03 | Seven kinds, one template each in `templates/standards/<kind>.md` at the tool root | Templates serve authors, not consumers: under `standards/` they would be vendored, linted as standards, and inflate every install. At the tool root they ship with `standards.py` in the source repository and are copied into new bundles |
| D-04 | `new-standard` with `--file --prefix --kind --title` and `--skill` or `--on-demand`; source mode only; atomic | Registration is mechanical and error-prone by hand; consumers have no templates or manifest source of truth. Auto-generated skill name rejected: a description needs the author's judgment |
| D-05 | `new-bundle` creates a standalone bundle; skeletons `SPC`, `GIT`, `VER` | Concept `STS-032` to `STS-035`; no layering (`STS-011`). Branding-free by test (`STA-025`) |
| D-06 | Placeholder `{{decide: <question>}}`; warning in `check`/`sync --check`, error under `--release` | Not `TODO`/`FIXME` (no clash with `ARC-034`); the release gate is a flag on `sync --check` because the release check is already that command |
| D-07 | Seven new checks (`STA-032` to `STA-038`) | Close gaps that let a standard exist unlisted, a skill reference dangle, or a rule vanish silently. Base-dependent checks sit on `sync --check --base` (not `check-specs`) because they read standards history, and consumers have none |
| D-08 | Always-on cap 1,100 (v1: 950), set in the manifest | `STS-015`; a limit in data can differ per bundle |
| D-09 | Source as a module tree, built into one file that is committed | Boundaries become checkable, and duplicate names, one of which hid a defect in v3, are rejected. A single file: rejected, it passed its limit of 3,500 lines. Vendoring a package: rejected, `STS-003`. A zip application: rejected, consumers could not read the diff |
| D-10 | The tool validates the declared module map, not the code | Works for every language and needs no parser; `STS-007` excludes a policy engine. Running the repository's own boundary check: rejected, the tool never runs repository content (`STA-053`) |
| D-11 | An overdue flag is a warning, also in the release check; an incomplete or duplicate entry is an error | A date that passes would otherwise fail a check that nobody changed (owner decision of 2026-12-20). Reading the code for flags: rejected, it needs a parser per language (`STS-042`) |
| D-12 | Agents research, the tool checks and draws; its only input is a file with sources and dates | Keeps the tool offline (`STA-002`) and its output repeatable (`STA-004`); web sources change form too often for adapters in a vendored file. A fetching script: rejected for both reasons |
| D-13 | The charts are a command of `standards.py`, not a second script such as `git-graph.py` | One validation of `models.toml` serves the check and the charts; the module tree keeps the parts separate (D-09) |
| D-14 | Project values stay in `standards.toml`; the query is a command of `standards.py` | Owner decision of 2026-12-19. A file in `.standards/`: rejected, it is verified against `lock.json` and replaced by an install. A Go program: rejected, it needs binaries per platform and signing, and consumers have Python already |
| D-15 | A tuned number appears in the generated views, one that applies by an exception with its expiry date | Agents see it without a call. Leaving out expired ones: rejected, the views would become stale on a day when nobody changed anything (`STA-004`); an expired exception fails the check anyway |
| D-16 | `impact` searches the text at each call; there is no stored graph of the rules | A search of this repository takes under a second. A stored graph: rejected, it can be out of date and is one more generated file. A tool that asks a model for related rules: rejected, the tool stays offline and repeatable (`STA-002`, `STA-004`) |
| D-17 | The page is printed, not written and not committed | The caller decides where it goes, and no copy can be out of date. A file in the version: rejected, it repeats the content it is made from |
| D-18 | Replaced by D-20 (v10). It said that the tool embeds drawn SVG files and does not draw Mermaid itself | Still true for Mermaid: drawing it needs a browser or a large library, against `STA-001` |
| D-19 | The rulebook of the page is a data file of the bundle | It is content of the standards, not of the program (`STA-006`), and another bundle can have other questions. Free templates: rejected, the tool could no longer check that a part is complete |
| D-20 | The tool draws the diagrams of a specification from data: boxes with places on a grid, and lines | Needs only the standard library, takes the colors of the theme, and is never out of date. Drawn Mermaid files: rejected after the reading trial, they were hard to read and could be older than their source. Automatic placing: rejected, it needs a large library, and the author knows best what belongs together |
| D-21 | A theme is a TOML file with fixed roles; `theme.file` in `standards.toml` names it | A company keeps one file for all its repositories. A style sheet: rejected, it could hide content or load something. Brand values in the bundle: rejected, they belong to the company and its licence |
| D-22 | `release-tag` sets the tag in the clone and never pushes it | The tool stays offline (`STA-002`), and some environments may not push tags; there a person runs the same command. A script at the git host: rejected, `STS-010` excludes a CI workflow. Reading the approval from the git host: rejected, it needs a network and one adapter per host; the caller names it, and the tag records it |
| D-23 | `git-graph.py` takes the look from `standards.py` beside it | One implementation of theme, check, and digest. An own reader in the script: rejected, two readers would drift apart. The page as a command of `standards.py`: rejected for now, everyone who calls the script would have to change |
| D-24 | A page that the reader operates has one script of the tool; a prototype has its own program in a sealed frame | The reader judges a behavior by trying it. Program code of a specification in the page itself: rejected, it could change what is approved. Prototypes from data only: rejected by the owner, they show no movement. A library for either: rejected, `STA-001` |
| D-25 | The list of files of a review comes from git, and the check asks git again | A reviewer who writes the list can leave a file out without anybody noticing. A tool that starts the reviewing agent: rejected, it would bind the standards to an agent product and need a network (`STA-002`). Reading the callers of a function: rejected, it needs a parser per language (D-10) |
| D-26 | The tool names the checks and compares the proof; an entry point of the repository runs them | The tool never runs repository content (`STA-053`), and only the repository knows its tools. A runner in the tool: rejected for both reasons. A file for the proof in the repository: rejected, it would change the tree that it describes; the message of the merge commit travels with the history |
| D-27 | `new-project` is a command of `standards.py` that copies files as git holds them | It needs the same checks and the same installation as `install`. An external program for templates: rejected, `STA-001`. Reading the folder instead of git: rejected, files that work on a template leaves behind would get into projects |
| D-28 | The trial of the templates is a script outside the tool | It needs a network and runs downloaded programs, which `STA-002` and `STA-053` exclude for the tool. A part of the unit tests: rejected, they run offline (`STA-049`) |
| D-29 | Records stand in the message of the merge commit, and the tool only reads them | They travel with the history like the proof (D-26). A command that appends to a file: rejected, it needs a clock and a random name (`STA-004`) and gives each branch one more file. A hook of an agent program: rejected for now, not every program has an event for skills |
| D-30 | Touched tests and checks are found by text patterns from a data file of the bundle | They work for all languages without a parser (D-10) and also in a file that does not parse. The tool names the place and does not judge, so it is no policy engine (`STS-007`). A parser per language: rejected, only Python has one in the standard library (`STA-001`). An external analyzer: rejected for the same reason |

Deviations from the recommendations, with reason:

- The manifest also holds `title`, `source`, `marker`, `generator`, and `long_briefing`, not only name
  and owner. The block heading, lock `source`, marker lines, and the generated-file marker are
  company text today; leaving them in code would brand every bundle, and changing the generated-file
  marker would make a new release refuse older generated skills (`STA-011`).
- `new-standard` needs `--skill` or `--on-demand` unless the kind fixes the placement.
- `new-bundle` also copies `templates/` without the project templates, so the new owner can run `new-standard` there.

## 10. Quality requirements

Quality scenarios are `STA-046` to `STA-049`; goals in section 1.

## 11. Risks

Technical debt is included.

| Risk | Level | Response |
|---|---|---|
| A change of the generator changes generated output unnoticed | low | Golden test `STA-049`; marker kept (`STA-011`) |
| The own drawing code has errors in rare arrangements | medium | Few forms, fixed limits, and an error instead of a bad picture (`STA-070`) |
| The built file grows with every module | low | The limits for the size of a module apply to the source; the built file has none |
| A prototype finds a way out of its frame through a defect of the browser | low | The page holds nothing secret beyond the specification; hostile programs are tested in Chromium and were tried once in Firefox and WebKitGTK |
| A prototype gives away what the reader has set by contacting an address, which Firefox and Safari allow | low | It never sees the page; a reviewer reads its program first (`standards-contract-review@v4`) |
| The script of the page has errors that the Python tests do not see | medium | The feature tests it in a browser; without the script the page shows the whole proposal |
| Someone copied `git-graph.py` alone into another place, and it stops working | low | The message says that both files belong together; an install always brings both |
| Unsigned releases | medium | Accepted (`standards@v15`); install diff reviewed in the consumer's pull request |
| The built file and its source can drift apart | low | `build-standards.py --check` and a unit test compare them (`STA-054`) |
| The clone is out of date, and the command misses a newer tag or merge | low | The output names the command that updates it; the git host refuses a push that would move a tag |
| Reviewers fill in the record without care | medium | Accepted; the development note of RM-62 records whether the check finds gaps in ten reviews |
| The patterns miss a way to weaken a test, or a new test library appears | medium | Accepted; the patterns are data and are corrected without a change of the tool |
| A repository has settings files that the data does not know | medium | The file that `checks.runner` names is always known; others are added to the data |
| A proof is written without running the checks | medium | Accepted; its reasons and names stand in the history, and a project can require the result at its git host |
| Records are missing or careless, and someone trusts the counts too much | medium | The report says how many changes have none; no count is a target (`standards-adherence@v1`) |
| Project templates get old between releases | medium | The trial is required before each release (`standards-project-templates@v1`) |
| Nobody acts on the warning for an overdue flag | low | Accepted; it names the flag, the owner, and the days, and repeats in every check until the flag is removed or its date is renewed in a reviewed change |
| The tree costs agents more on changes that cross modules (pilot: 20% more tokens on one such task, 7% overall) | medium | Accepted for checked boundaries; measured again in larger repositories |
| Nobody refreshes an old `models.toml` | low | Accepted; every check repeats the warning, and each value shows its date |
| Placeholder text counts toward the always-on words | low | Skeleton descriptions are short; the cap check still applies |

## Open points

They come from earlier versions and change no requirement of this one. The sections per kind and the prefixes `SPC`,
`GIT`, and `VER` are no longer open: they are in use since release v3.1.0, and this version confirms them.

| Point | Who decides | By when |
|---|---|---|
| Record D-01 to D-30 as ADRs? `docs/adrs/` does not exist yet, and `SPEC.toml` lists none | owner | before the next major release |
| Which licence does `new-bundle` write for the text of a new bundle? `LICENSE-CODE` (MIT) covers the script only | owner | before the first external bundle |

## Release and rollback

The release can be a minor one (`standards@v15`): both commands stay optional, and nothing changes for a consumer that
does not use them. A consumer runs `install` with the new release and adds `--base` to its entry point. To go back, it
removes the option, which the older release does not know, and runs `install` with the previous one: the files of
`.standards/` and the generated views are replaced as a whole (`STA-041`, `STA-043`).

## Trace: concept requirements to architecture elements

| STS | Elements |
|---|---|
| 001, 002 | `container.*`; `STA-005`, `STA-022` |
| 003, 024 | `STA-001`, `STA-005`, `STA-006`, `STA-041`, `STA-054` to `STA-056`, `STA-074`, `STA-079`; `container.history-script`, `container.project-templates` |
| 004, 016, 018 | `STA-041`, `STA-043`; `command.install` |
| 005, 010 | `STA-001`, `STA-002`, `STA-028`, `STA-049` |
| 006 | this specification |
| 007, 008, 009 | no element: excluded by `container.*`; sources stay under `standards/sources/` |
| 011, 017 | `STA-042` |
| 012, 013 | `STA-027`, `STA-032`, `STA-038`; `check.lint.rule-ids` |
| 014, 026 | `STA-012`, `STA-013`, `STA-015` |
| 015 | `STA-009`, `STA-047` |
| 019, 020 | `STA-043` |
| 021, 022, 023 | `STA-044`, `STA-045`, `STA-040`, `STA-046` |
| 025 | `STA-041`, `STA-043` |
| 027 | `STA-014` |
| 028 | `STA-018` to `STA-021`; `command.new-standard` |
| 029 | `STA-037` |
| 030, 031 | local gates `STA-049`; owner approval is a git-host control; public-safe text and templates by owner review |
| 032, 033, 034 | `STA-022` to `STA-026`, `STA-029` to `STA-031`; `command.new-bundle` |
| 035 | `STA-027` |
| 036 | `STA-050`, `STA-053`, `STA-055`, `STA-057` |
| 037, 038 | `STA-051`; `STA-053` and the secrets paragraph of the security section; templates by `standards-project-templates@v1` |
| 039, 040 | `STA-057`; `format.module-map`, `check.repo.module-map` |
| 041, 042 | `STA-058`; `format.flag-registry`, `check.repo.flag-registry`, `check.repo.flag-overdue` |
| 046, 047 | `STA-062` to `STA-064`; `format.setting-list`, `command.config`, `check.repo.setting-policy`, `check.lint.setting-list` |
| 048 | `STA-065`; `command.impact` |
| 053 | `STA-077`, `STA-078`; `command.check-plan`, `format.check-matrix`, `format.check-proof`, `check.repo.checks`, `check.lint.check-matrix` |
| 054 | `STA-079`, `STA-080`; `command.new-project`, `container.project-templates`, `container.template-trial`, `format.project-template` |
| 055 | `STA-006`, `STA-044`; `format.library-choice`; the tables in the guides by `standards-project-templates@v1` |
| 056 | `STA-081`, `STA-082`; `command.adherence`, `format.adherence-request`, `format.adherence-record`, `check.lint.adherence` |
| 052 | `STA-076`, `STA-083`; `command.change-review`, `format.review-record`, `format.safeguards`, `check.lint.safeguards` |
| 051 | `STA-072`, `STA-073`; `command.release-tag` |
| 049, 050 | `STA-066` to `STA-071`, `STA-074`, `STA-075`; `command.spec-page`, `format.rulebook`, `format.prototype`, `format.values`, `format.drawing`, `format.theme`, `check.specs.*`, `check.repo.theme`, `check.lint.review-data` |
| 043, 044, 045 | `STA-059` to `STA-061`; `format.model-file`, `format.model-data`, `command.model-charts`, `check.repo.model-file`, `check.repo.model-age` |
