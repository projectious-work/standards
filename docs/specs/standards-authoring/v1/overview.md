# standards-authoring: overview (feature, v1)

Non-normative. Requirements: `SAU-NNN` in `requirements.md`; catalog ids in `interfaces.toml`;
journeys `U1` to `U9` in `journeys.md`. Basis: `standards-architecture@v1`.

## 1. What this feature is

This feature specifies everything `standards-architecture@v1` requires for the v3.1.0
implementation: the manifest `standards/bundle.toml`, the meta-standard `standard-design.md` with
the procedure skill `s-standard-design`, the seven kinds and their templates, `new-standard` and
`new-bundle` with their skeletons, placeholders and `sync --check --release`, the new lints, source
and consumer mode, the 950-word always-on cap, and the fixes to existing standards that the new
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
| `s-standard-design` step 1 `Idea` | `SAU-019` | Searches the ideas folder; records an `open` idea when none exists; requires adoption into a roadmap item before the next step |
| `layout` kind rule and template | `SAU-020`, `SAU-027` | A standard for a managed folder states folder, file-name pattern, required fields, lifecycle, validation, the way the idea rules do |
| Skeleton `specification-chain.md` | `SAU-046` | Neutral `### Ideas` subsection with `SPC-006` to `SPC-010`; every bundle decision is a placeholder with a suggested value |
| Non-goal | `SAU-077` | The tool does not read, create, or validate ideas; `new-bundle` creates no `docs/` and no `docs/ideas/README.md` |

The chain for a change becomes: idea, roadmap item, concept, architecture, feature or fix. For a
standard the procedure maps it to the six steps of `SAU-018`.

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

## 7. Open questions for the owner

1. **Text of `RMP-047` to `RMP-051`.** The rules are not in `standards/` on `main` yet. This
   specification restates the content it needs (`SAU-019`, `SAU-046`, `format idea-file`) and cites
   no `RMP` ID in a standard (`SAU-017`). The mapping of status to field (`adopted` to `roadmap`,
   `declined` to `rationale`, `superseded` to `supersededBy`) is an assumption; align it with the
   merged rule text before freezing.
2. **Step `Idea` is a sixth step.** `STA-014` and `STS-027` name five steps (brief or concept,
   outline or architecture, rules, integrate, verify). A leading step does not remove any of them,
   but the lists differ. Confirm that `Idea` is added, or that it stays a precondition of step 1.
3. **`STD` cannot cite `RMP` IDs.** `STA-013` allows only `STD` IDs in `standard-design.md`, so the
   procedure names the ideas folder generically (`docs/ideas/` unless the specification chain
   standard names another) and does not cite `RMP-047` to `RMP-051`. Should `specification-layout-and-lifecycle.md`
   or the roadmap standard carry the company binding?
4. **Attribution line.** `STA-013` allows an attribution line in `standard-design.md`; `STA-025`
   forbids the text `projectious` in a new bundle outside `ATTRIBUTION.md`, `LICENSE-CODE`, and the
   SPDX header, and `STA-022` copies the file as-is. `SAU-017` reconciles them with the line
   `Attribution: see ATTRIBUTION.md.` that names no one. Confirm.
5. **Release gate and `bundle.toml`.** The placeholder scope (`format.placeholder`) is the
   standard files. A new skill group's description placeholder (`SAU-032`) and the `bundle.source`
   placeholder of a new bundle (`SAU-040`) sit in `bundle.toml` and are neither open items nor
   release errors. `new-standard` prints a sixth step for the description; `bundle.source` is caught
   only when `install` compares sources. Extending the scan to `bundle.toml` needs a new version of
   `standards-architecture`.
6. **Files not named in `STA-022`.** `new-bundle` also writes `standards.toml` and the roadmap
   schema, because `sync --check` of `STA-024` fails without them (`SAU-039`, `SAU-051`); and the
   bundle templates use more variables than `STA-017` allows for kind templates (`SAU-051`).
   Confirm, or extend the architecture.
7. **Title limit.** `--title` is limited to 80 characters, like `--owner` (`SAU-029`); `STA` fixes
   no limit.
8. **Suggested prefixes of the skeletons.** `SPC`, `GIT`, `VER` (open question 2 of the
   architecture) and the title `Standards of <owner>` and the licence line `CC BY 4.0` for
   `standard-design.md` in `ATTRIBUTION.md` (`SAU-043`) are assumptions.
9. **Release number.** Unchanged from the architecture: v3.1.0 (minor); the new lints fail on four
   existing standards until `SAU-070` and `SAU-071` are applied in the same release.

## 8. Basis conflicts found

None that forces a change of the basis. Items 2, 3, 4, 5, and 6 of section 7 are tensions inside
the basis or between the basis and the new ideas rule; each is resolved in the narrowest way
that keeps every `STS` and `STA` requirement true, and none edits the basis.
