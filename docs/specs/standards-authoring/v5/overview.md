# standards-authoring: overview (feature, v5)

Non-normative. Requirements: `SAU-NNN` in `requirements.md`; catalog ids in `interfaces.toml`;
journeys `U1` to `U9` in `journeys.md`. Basis: `standards-architecture@v15`.

## Changes from v4

The first review of all specifications (roadmap item RM-48) found nine requirements that nobody needs any more. Six
described the finished delivery of release v3.1.0 (`SAU-001`, `SAU-070`, `SAU-071`, `SAU-073` to `SAU-075`), three
repeated the architecture (`SAU-006`, `SAU-044`, `SAU-052`). They are retired. Numbers that change with every new skill
are gone, and lists that had become incomplete are complete again. This specification now has 70 requirements, with a
limit of 80. The tool does not change.

## Goal

Whoever adds a standard, or starts a bundle of standards of their own, gets the right form at once, and the tool
finds what is missing.

## Scope and non-goals

This feature is what `standards-architecture@v15` requires for writing standards: the manifest `standards/bundle.toml`,
the meta-standard `standard-design.md` with the procedure skill `s-standard-design`, the seven kinds and their
templates, `new-standard` and `new-bundle` with their skeletons, placeholders and `sync --check --release`, the lints of
a bundle, and what `install`, `sync`, and `check` do in source and consumer mode. It is one specification because
these parts share the manifest and the lints. It owns their details; the architecture names them only.

- The tool does not read, create, or validate ideas (`SAU-077`).
- The tool does not judge whether a rule is good.
- Settings, flags, the module map, the choice of models, the approval page, the impact of a rule, reviews of changes,
  release tags, and the history page have specifications of their own.

## Success criteria

- A new standard and a new bundle pass `sync --check` directly after the command that creates them (`SAU-034`,
  `SAU-048`).
- `check-specs` names no requirement of this specification that repeats another one.

## Assumptions and dependencies

- Python 3.11 or later and git. The person who runs `new-bundle` has a checkout of the standards repository.
- The generated files of release v3.0.0 are kept as fixtures (`SAU-014`).

## Ideas intake

The company rule for ideas (a managed folder `docs/ideas/`, one file per idea
`<YYYY-MM-DD>-<slug>.md`, front matter `title`, `status` of `open`, `adopted`, `declined`,
`superseded`, `recorded`, `source`, and `roadmap`, `rationale`, `supersededBy` by status; an adopted
idea becomes a roadmap item before any specification exists) is realised in three places and left
out of the tool.

| Place | Requirement | What it does |
|---|---|---|
| `s-standard-design` step 1 `Brief or concept` | `SAU-019` | Begins by searching the ideas folder; records an `open` idea when none exists; requires adoption into a roadmap item before the brief |
| `layout` kind rule and template | `SAU-020`, `SAU-027` | A standard for a managed folder states folder, file-name pattern, required fields, lifecycle, validation, the way the idea rules do |
| Skeleton `specification-chain.md` | `SAU-046` | Neutral `### Ideas` subsection with `SPC-006` to `SPC-010`; every bundle decision is a placeholder with a suggested value |
| Non-goal | `SAU-077` | The tool does not read, create, or validate ideas; `new-bundle` creates no `docs/` and no `docs/ideas/README.md` |

The chain for a change becomes: idea, roadmap item, concept, architecture, feature or fix. For a
standard the procedure maps it to the five steps of `SAU-018`.

## Design notes

- **Messages and check ids.** Check ids (`lint.manifest`, ...) name checks in the specifications;
  the printed line carries the catalog message. Tests recognise a finding by its cause phrase
  (`[[check]] causes`, `[[message]]`), not by the id.
- **`new-standard` regenerates the views.** `STA-020` lists "run `sync`" as a manual step, while
  journey `A3` and the catalog `observable` of `STA` require `sync --check` to exit 0 right after
  `new-standard`. `SAU-034` satisfies both: the command regenerates the views itself, and still
  prints the step (a no-op).
- **Manifest edits are text edits.** `new-standard` appends lines to `bundle.toml` and leaves all
  other bytes, comments included, unchanged (`SAU-032`); it does not re-serialise the file.
- **New skill group placeholder.** The description is `Draft: {{decide: ...}}` with the words `Not
  for` inside the question, so that the existing description lint passes and the file is valid
  until the owner replaces it.
- **Golden test.** `SAU-014` uses fixtures taken from tag `v3.0.0`, so that "differs only in the
  version line and in changed standards" (`STA-011`) is a byte comparison and not a judgment.
- **Consumer summary line.** `check` prints `<bundle.title> <version>: ok (<counts>)`. The company title is
  `Company standards`, so the capital letter differs from the v3.0.0 line `company standards`.
- **Self-sufficiency of a new bundle.** The new bundle needs `standards.toml` and three schemas so
  that its own `sync --check` passes (`SAU-039`, `SAU-051`).

## Decisions and alternatives

- **Requirements that repeat the architecture are retired, not reworded.** One requirement has one owner (`SPL-048`),
  and the architecture was there first. Retiring them in the architecture instead: rejected, it would have to give up
  promises that hold for every command.
- **The architecture gives up the details of the catalog, not this specification.** The tests of this feature
  compare with this catalog. The other way round would split messages from their cases.
- **The number of skills is not fixed.** It was wrong after every new skill. A test compares with release v3.0.0
  instead, so that no skill is lost unnoticed.
- **No sixth step for the idea.** It is the start of step 1 `Brief or concept`, so the five steps of `STA-014` and
  `STS-027` stand (`SAU-018`, `SAU-019`).
- **`STD` cites no `RMP` ID.** The procedure names the ideas folder generically; the company binding stays in the
  roadmap standard (`RMP-047`).
- **Skeleton prefixes and attribution.** `SPC`, `GIT`, `VER`; title `Standards of <owner>`; `CC BY 4.0` for
  `standard-design.md` in `ATTRIBUTION.md`; the line `Attribution: see ATTRIBUTION.md.` in the standard itself.
- **Title limit.** 80 characters.

## Risks

| Risk | Level | Response |
|---|---|---|
| Someone looks for a retired requirement | low | `CHANGES.md` names what replaces each of them; the old version stays readable |
| The catalog and the tool drift apart again | medium | Tests compare messages, cases, files, and kinds; the review of all specifications repeats before each major release (`SPL-050`) |

## Open points

None. The architecture lists the question about the licence of a new bundle.

## Release and rollback

Nobody has to do anything, and there is nothing to take back: the tool does not change.

## Test strategy

Unit tests in `scripts/tests/` only; offline; every `[[case]]` and `[[manifest_case]]` is one
test; every `[[check]]` has a passing and a failing test (`SAU-076`). Failure cases assert the exit
code, the cause phrase, the `error: ... fix:` shape, and that the tree is unchanged. Success cases
assert the file tree, the golden stdout, and `sync --check`. Static tests (AST scan, `grep`, `cmp`)
cover `SAU-002`, `SAU-005`, `SAU-042`.

Not observable or covered by review:

- `SAU-016`, `AGENTS.md` part: that no meta-rule text remains is a review item.
- `STA-051` (no transmission or storage of file content) follows from `SAU-002` (no network, no
  other process) and the write list of `SAU-039`; no separate test.
- The merge approval of the owner (`STS-030`) is a git-host control.

## Trace: architecture requirements to feature requirements

| STA | SAU |
|---|---|
| 001, 002 | 002 |
| 003 | 003, 038 (mode and exit 2 of `new-bundle`) |
| 004 | 004 |
| 005 | 007, 011 |
| 006 | 005 |
| 007 | 008, 009 |
| 008 | 010 |
| 009 | 011, 012, 072 |
| 010 | 013 |
| 011 | 014 |
| 012 | 015, 016, 021, 022 |
| 013 | 017 |
| 014 | 018, 019, 020 |
| 015 | 021, 023, 025 |
| 016 | 023, 024 |
| 017 | 025, 026, 027 |
| 018 | 028, 030, 031, 032 |
| 019 | 028, 029 |
| 020 | 034 |
| 021 | 033 |
| 022 | 039, 040, 041, 042, 043, 051 |
| 023 | 038 |
| 024 | 048 |
| 025 | none: `STA-025` says all of it (journey U5) |
| 026 | 045, 046, 047 |
| 027 | 049, 064 |
| 028 | 002, 036 |
| 029 | 055 |
| 030 | 053 |
| 031 | 054 |
| 032 | 056 |
| 033 | 057 |
| 034 | 058 |
| 035 | 059 |
| 036 | 060, 061 |
| 037 | 062 |
| 038 | 063 |
| 039 | 060 |
| 040 | none: `format.finding` |
| 041, 042 | 066 |
| 043 | 067 |
| 044 | 065, 068, 078, 079 |
| 045 | 069, 078, 079 |
| 046 | none: `format.finding` and the messages of the catalog |
| 047 | 012, 072 |
| 048 | 013, 048 |
| 049 | 076 |
| 050 | 036, 050 |
| 051 | 002, 036 (review: see "Test strategy") |
| 052 | 002, 055, 060 |
| 053 | 002, 035, 060 |

`STA-054` to `STA-076` came after this feature. The build has its requirements in the architecture; the feature
specifications of the other commands trace the rest.

Reverse: `SAU-077` realises the non-goal and the ideas rule; `SAU-019`, `SAU-020`, `SAU-027`, `SAU-046`
realise the ideas intake and have no `STA` counterpart.
