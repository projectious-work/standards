# standards-architecture: overview (architecture, v14)

Non-normative. Structure follows *arc42 Architecture Documentation*; sections that carry no
information are left out (arc42 §12 glossary is in `requirements.md`; §10 and §11 share section 10). Requirements: `STA-NNN`
in `requirements.md`; catalog ids in `interfaces.toml`. This version documents the tool as it is
and designs only what the concept adds: the bundle manifest, the meta-standard, kinds and
templates, `new-standard`, `new-bundle`, placeholders, and seven new checks.

## Changes from v13

One change for roadmap item RM-62: the command `change-review` lists the files of a change and checks the record of
its review (`STA-076`, D-25). The module `changes` is new. The feature specification `standards-change-review@v1`
defines the record. The helper that prints a value on one line moves from `impact` to `foundation`.  This command calls git through a
stricter helper: exact bytes, no local replacements, nothing fetched. The other commands keep theirs.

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

Modules of `standards.py` (catalog: `module.*`), from the top: `commands`, `scaffold`, `impact`, `releases`, `changes`,
`review`, `lint`, `views`, `repository`, `models`, `specs`, `theme`, `drawing`, `bundle`, `formats`, `foundation`.
Dependencies point toward
`foundation` without cycles; `main.py` composes. The module map `modules.toml` of this repository
lists them, and the build compares it with the imports. `diagrams/components.toml` draws the part
that changes; the catalog holds the public APIs.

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
4. **sync --check [--release] [--base ref]** (source): as 2, plus new lints; placeholders are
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
   owner, templates, STD copy, schemas, script, licence files); write; then run the equivalent of
   `sync` and `sync --check` in `<dir>` and fail if the check does not exit 0.
8. **release-tag**: find the release commit on `main` or an `lts/*` line, compare it with the approved commit,
   run the other checks, print each result, and let git write the tag. A drawing stands in v11.
9. **change-review**: find the common commit of HEAD and the target branch, let git list the files that differ, and print
   the empty record or compare a filled-in one with the list.
10. **git-graph.py**: load `standards.py` from its own directory, load the theme, read the history with git, write
   one page.

## 7. Deployment view

Diagram: `diagrams/deployment.toml`.

```text
standards repository (source mode)        consumer repository (consumer mode)
  standards/  bundle.toml, *.md, schemas    .standards/  copy of standards/, standards.py,
  src/, scripts/ (tool, build, tests)                    git-graph.py, LICENSE-CODE, lock.json
  templates/standards, templates/bundle     .agents/skills/s-*/SKILL.md   (generated)
  CHANGELOG.md, docs/specs/                 .claude/skills/s-* -> ../../.agents/skills/s-*
        | install (tag vX.Y.Z)              AGENTS.md  (block between marker lines generated)
        +---------------------------------> standards.toml (repository's own settings)
```

`templates/`, `src/`, the build, and `scripts/tests/` stay in the source repository. A bundle made by `new-bundle` is a
source repository of its own (it has the manifest, script, and templates) and is installed into
consumers the same way.

## 8. Crosscutting concepts

Error format and exit codes, determinism, path containment, no network, atomic edits (`crosscutting.*`
in the catalog). Rule IDs, briefings, and anchors follow the meta-standard. Schema validation uses the
tool's own validator for `standards.toml`, `roadmap.yaml`, and the manifest.

## 9. Decisions and alternatives

Local ids `D-NN`; none is an ADR yet (see open questions).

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

Deviations from the recommendations, with reason:

- The manifest also holds `title`, `source`, `marker`, `generator`, and `long_briefing`, not only name
  and owner. The block heading, lock `source`, marker lines, and the generated-file marker are
  company text today; leaving them in code would brand every bundle, and changing the generated-file
  marker would make a new release refuse older generated skills (`STA-011`).
- `new-standard` needs `--skill` or `--on-demand` unless the kind fixes the placement.
- `new-bundle` also copies `templates/`, so the new owner can run `new-standard` there.

## 10. Quality requirements

Quality scenarios are `STA-046` to `STA-049`; goals in section 1.

## 11. Risks

Technical debt is included.

| Risk | Level | Response |
|---|---|---|
| Existing standards fail new checks: `host-gated-release-conformance.md`, `human-controlled-host-phase-execution.md`, and `software-verification-and-release-engineering.md` lack `## Purpose and scope`; some files use italics without the anchor line | low | The feature that implements this version fixes them in the same release |
| Moving constants to data changes generated output | low | Golden test `STA-049`; marker kept (`STA-011`) |
| The own drawing code has errors in rare arrangements | medium | Few forms, fixed limits, and an error instead of a bad picture (`STA-070`) |
| The built file grows by two modules | low | The limits for the size of a module apply to the source; the built file has none |
| A prototype finds a way out of its frame through a defect of the browser | low | The page holds nothing secret beyond the specification; hostile programs are tested in three browser engines |
| A prototype gives away what the reader has set by contacting an address, which Firefox and Safari allow | low | It never sees the page; a reviewer reads its program first (`standards-contract-review@v3`) |
| The script of the page has errors that the Python tests do not see | medium | The feature tests it in a browser; without the script the page shows the whole proposal |
| Someone copied `git-graph.py` alone into another place, and it stops working | low | The message says that both files belong together; an install always brings both |
| Unsigned releases | medium | Accepted (`standards@v10`); install diff reviewed in the consumer's pull request |
| The built file and its source can drift apart | low | `build-standards.py --check` and a unit test compare them (`STA-054`) |
| The clone is out of date, and the command misses a newer tag or merge | low | The output names the command that updates it; the git host refuses a push that would move a tag |
| Reviewers fill in the record without care | medium | Accepted; the development note of RM-62 records whether the check finds gaps in ten reviews |
| Nobody acts on the warning for an overdue flag | low | Accepted; it names the flag, the owner, and the days, and repeats in every check until the flag is removed or its date is renewed in a reviewed change |
| The tree costs agents more on changes that cross modules (pilot: 20% more tokens on one such task, 7% overall) | medium | Accepted for checked boundaries; measured again in larger repositories |
| Nobody refreshes an old `models.toml` | low | Accepted; every check repeats the warning, and each value shows its date |
| Placeholder text counts toward the always-on words | low | Skeleton descriptions are short; the cap check still applies |

## Open points

They come from earlier versions and change no requirement of this one.

| Point | Who decides | By when |
|---|---|---|
| Record D-01 to D-25 as ADRs? `docs/adrs/` does not exist yet, and `SPEC.toml` lists none | owner | next architecture version |
| Confirm the required sections per kind of standard (`kind.*`) and the prefixes `SPC`, `GIT`, `VER` | owner | next architecture version |
| Which licence does `new-bundle` write for the text of a new bundle? `LICENSE-CODE` (MIT) covers the script only | owner | before the first external bundle |

## Release and rollback

The release is minor (`standards@v10`). A consumer runs `install` with the new release. To go back, it runs
`install` with the previous one: the files of `.standards/` and the generated views are replaced as a whole
(`STA-041`, `STA-043`).

## Trace: concept requirements to architecture elements

| STS | Elements |
|---|---|
| 001, 002 | `container.*`; `STA-005`, `STA-022` |
| 003, 024 | `STA-001`, `STA-005`, `STA-006`, `STA-054` to `STA-056` |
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
| 030, 031 | local gates `STA-049`; owner approval is a git-host control; public-safe text by owner review |
| 032, 033, 034 | `STA-022` to `STA-026`, `STA-029` to `STA-031`; `command.new-bundle` |
| 035 | `STA-027` |
| 036 | `STA-050`, `STA-053`, `STA-055`, `STA-057` |
| 037, 038 | `STA-051`; `STA-053` and the secrets paragraph of the security section |
| 039, 040 | `STA-057`; `format.module-map`, `check.repo.module-map` |
| 041, 042 | `STA-058`; `format.flag-registry`, `check.repo.flag-registry`, `check.repo.flag-overdue` |
| 046, 047 | `STA-062` to `STA-064`; `format.setting-list`, `command.config`, `check.repo.setting-policy`, `check.lint.setting-list` |
| 048 | `STA-065`; `command.impact` |
| 052 | `STA-076`; `command.change-review`, `format.review-record` |
| 051 | `STA-072`, `STA-073`; `command.release-tag` |
| 049, 050 | `STA-066` to `STA-071`, `STA-074`, `STA-075`; `command.spec-page`, `format.rulebook`, `format.prototype`, `format.values`, `format.drawing`, `format.theme`, `check.specs.*`, `check.repo.theme`, `check.lint.review-data` |
| 043, 044, 045 | `STA-059` to `STA-061`; `format.model-file`, `format.model-data`, `command.model-charts`, `check.repo.model-file`, `check.repo.model-age` |
