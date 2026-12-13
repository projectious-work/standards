# standards-authoring: overview (feature, v1)

Non-normative. Requirements: `SAU-NNN` in `requirements.md`; catalog ids in `interfaces.toml`;
journeys `U1` to `U9` in `journeys.md`. Basis: `standards-architecture@v2`.

## Changes from v1

Only the always-on cap changes: `SAU-072` and the cap in the other requirements, `company_limits`, the manifest constant, and the type-mutation case in `interfaces.toml`, and journey U9. The owner decided on 2026-12-13 to
raise it from 950 to 1,100 words, so that new skills (first
`s-architecture-decision`, roadmap item RM-4) can be described; v3.1.0 used
934 of 950 words. No other requirement, interface, or journey changes. The
raise is a minor change to the bundle (release v3.2.0 or later): it adds
room, and no existing bundle that met 950 fails 1,100.

## 1. What this feature is

This feature specifies everything `standards-architecture@v2` requires for the v3.1.0
implementation: the manifest `standards/bundle.toml`, the meta-standard `standard-design.md` with
the procedure skill `s-standard-design`, the seven kinds and their templates, `new-standard` and
`new-bundle` with their skeletons, placeholders and `sync --check --release`, the new lints, source
and consumer mode, the 1,100-word always-on cap, and the fixes to existing standards that the new
lints require. It is one specification because the parts share the manifest, the lints, and the
release; the requirement groups in `requirements.md` follow the architecture's sections.

## 2. Ideas intake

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

## 3. Design notes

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
- **Consumer summary line.** `check` prints `<bundle.title> <version>: ok`. The company title is
  `Company standards`, so the capital letter differs from the v3.0.0 line `company standards`.
- **Self-sufficiency of a new bundle.** The new bundle needs `standards.toml` and three schemas so
  that its own `sync --check` passes (`SAU-039`, `SAU-051`).

## 4. Test strategy

Unit tests in `scripts/tests/` only; offline; every `[[case]]` and `[[manifest_case]]` is one
test; every `[[check]]` has a passing and a failing test (`SAU-076`). Failure cases assert the exit
code, the cause phrase, the `error: ... fix:` shape, and that the tree is unchanged. Success cases
assert the file tree, the golden stdout, and `sync --check`. Static tests (AST scan, `grep`, `cmp`)
cover `SAU-002`, `SAU-005`, `SAU-042`, `SAU-044`.

## 5. Not observable or covered by review

- `SAU-016`, `AGENTS.md` part: that no meta-rule text remains is a review item.
- `STA-051` (no transmission or storage of file content) follows from `SAU-002` (no network, no
  other process) and the write list of `SAU-039`; no separate test.
- `STA-049` is satisfied by `SAU-076`, which also tests the tests' coverage by name.
- The merge approval of the owner (`STS-030`) is a git-host control.

## 6. Trace: architecture requirements to feature requirements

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
| 025 | 044 |
| 026 | 045, 046, 047 |
| 027 | 049, 064 |
| 028 | 002, 036 |
| 029 | 052, 055 |
| 030 | 053 |
| 031 | 054 |
| 032 | 056 |
| 033 | 057 |
| 034 | 058, 070 |
| 035 | 059, 071 |
| 036 | 060, 061 |
| 037 | 062 |
| 038 | 063 |
| 039 | 060 |
| 040 | 006 |
| 041, 042 | 066 |
| 043 | 067 |
| 044 | 065, 068 |
| 045 | 069 |
| 046 | 006 |
| 047 | 012, 072 |
| 048 | 013, 048 |
| 049 | 076 |
| 050 | 036, 050 |
| 051 | 002, 036 (review: see section 5) |
| 052 | 055, 060 |
| 053 | 002, 035, 060 |

Reverse: `SAU-001`, `SAU-073`, `SAU-074`, `SAU-075` realise release delivery (`STS-029`, `STS-030`);
`SAU-077` realises the non-goal and the ideas rule; `SAU-019`, `SAU-020`, `SAU-027`, `SAU-046`
realise the ideas intake and have no `STA` counterpart (see section 7, items 1 and 2).

## 7. Decisions on the open questions of the draft

1. **`RMP-047` to `RMP-051`.** The rule text (pull request #18) uses the status-to-field mapping
   assumed here: `adopted` → `roadmap`, `declined` → `rationale`, `superseded` → `supersededBy`.
2. **Idea step.** No sixth step: the idea is the start of step 1 `Brief or concept`, so the five
   steps of `STA-014` and `STS-027` stand (`SAU-018`, `SAU-019`).
3. **`STD` cites no `RMP` ID.** The procedure names the ideas folder generically; the company
   binding stays in the roadmap standard (`RMP-047`).
4. **Attribution line.** `Attribution: see ATTRIBUTION.md.` (`SAU-017`) is accepted.
5. **Placeholders in `bundle.toml`.** Out of scope: the frozen placeholder scope is the standard
   files (`format.placeholder`). Recorded as an idea for `standards-architecture@v2`
   (`docs/ideas/2026-12-08-placeholders-in-bundle-manifest.md`).
6. **Extra files of `new-bundle`.** Accepted as needed to satisfy `STA-024`.
7. **Title limit.** 80 characters, accepted.
8. **Skeleton prefixes and attribution details.** `SPC`, `GIT`, `VER`; title `Standards of <owner>`;
   `CC BY 4.0` for `standard-design.md` in `ATTRIBUTION.md`, accepted.
9. **Release number.** v3.1.0 (minor); `SAU-070` and `SAU-071` fix the existing standards in the
   same release.

## 8. Basis conflicts found

None that forces a change of the basis. Items 2 to 6 of section 7 were tensions inside
the basis or between the basis and the new ideas rule; each is resolved in the narrowest way
that keeps every `STS` and `STA` requirement true, and none edits the basis.
