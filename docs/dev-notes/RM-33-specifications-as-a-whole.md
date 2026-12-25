# RM-33 Checks and reviews of all specifications together

## 2026-12-24 Implementation

- **Scope:** `SPL-047` to `SPL-051` and the module file `specs/landscape.py`.
- **Specification:** none changes. `STA-045` lets `check-specs` follow `SPL-042`.
- **Cycles:** need no check, because the kinds allow a `basis` in one direction only.
- **Overlap:** shared word trigrams of 60%, as for the rules of the standards. It
  finds repeated wording, not the same idea in other words; the review does that.
- **Result here:** nine warnings about repeated requirements between six current
  specifications, none about size. They go into the first review (`SPL-050`), which
  is due before v5.0.0.
- **Frozen versions:** get warnings only, because they cannot be repaired.

## 2026-12-25 First review of all specifications

- **Read:** the current version of all nine specifications with their catalogs.
- **Result:** no contradiction that a user of v5.0.0 would notice. No specification
  is split, merged, or ended. All changes below go into RM-48.

| Specification | Requirements | Decision |
|---|---|---|
| `standards@v8` | 50 | keep, update |
| `standards-architecture@v9` | 68 | keep, shorten the catalog |
| `standards-authoring@v4` | 79 | keep, clean up; it is one below the limit |
| `standards-contract-review@v1` | 52 | keep |
| `standards-flags@v1` | 16 | keep |
| `standards-model-routing@v2` | 59 | keep |
| `standards-modularity@v1` | 18 | keep |
| `standards-rule-impact@v1` | 12 | keep |
| `standards-settings@v1` | 21 | keep |

- **Repeated requirements:** of ten warnings, five are real: `SAU-006`, `SAU-036`,
  `SAU-044`, `SAU-052`, and `SAU-053` repeat `STA-040`, `STA-028`, `STA-025`,
  `STA-029`, and `STA-030`. Four pairs promise the same for different files,
  commands, or releases and stay: `STR-002` and `STF-002`, `STR-055` and `STF-016`,
  `STM-018` and `STF-016`, `STT-015` and `STI-003`. One was a fault of the check,
  which read the bullets after `STA-068` and `STS-038` as part of them; it is fixed.
- **Catalogs:** `standards-architecture` and `standards-authoring` both describe the
  manifest, the placeholder, the kinds, the skeletons, twelve checks, and five
  commands. For the other features the architecture names only the owner (`detail`).
- **Outdated statements:**
  - `standards@v8` calls `config`, `impact`, `model-charts`, `new-standard`, and
    `new-bundle` planned and says that the script enforces 900 words.
  - `STS-028` and `STS-032` show calls without the options that `STA-018` and
    `STA-022` require.
  - `SAU-011` and journey U1 count 16 skill groups and 7 procedures; today there are
    18 and 10. `SAU-003` lists the commands without `config`, `impact`, and
    `model-charts`.
  - `SAU-069` allows only a new last line for `check-specs`; `STA-067` adds checks.
  - `SAU-001`, `SAU-070`, `SAU-071`, and `SAU-073` to `SAU-075` describe the finished
    delivery of v3.1.0.

## 2026-12-25 Released in v5.0.0

- **Roadmap item:** RM-33, released in v5.0.0 (release commit 1b430b6).
- **Checks on the release content:** 568 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, and v4.2.0. The published
  tag was cloned, installed in an empty repository, and checked.
