# standards-flags: overview (feature, v1)

Non-normative. Basis: `standards-architecture@v5`. Roadmap item RM-9; idea
`docs/ideas/2026-12-20-feature-flag-checks.md`.

## Approach

A repository that uses feature flags lists them in `flags.toml`, as `ARC-039` already asks. The tool
now reads that file. Mistakes in the file are errors. A removal date that has passed is a warning that
repeats in every check until someone removes the flag or renews the date. One new rule names the state
of a flag that nobody has switched.

## Decisions

- **An overdue flag is a warning everywhere** (owner, 2026-12-20), also in the release check. A check
  must not start to fail on a day when nobody changed anything.
- **Incomplete and duplicate entries are errors** (owner, 2026-12-20). They are mistakes in the file
  and do not depend on the date.
- **No maximum for removal dates** (owner, 2026-12-20). Renewing one is a normal reviewed change.
- **`default` is optional** (owner, 2026-12-20). Release and experiment flags are off without it; only
  an operational flag without it gets a warning, because for a kill switch off can be the dangerous
  state.
- **`default = "on"` for a release or experiment flag is an error.** It contradicts the new rule, and
  like a missing field it is a mistake in the file.
- **Own fields are allowed in an entry, unknown tables are not.** Existing registries may hold extra
  fields; a misspelled table would hide every flag in it.
- **Dates are quoted strings**, as in `standards.toml`.
- **The schema sits in the settings schema** (`$defs.flag_registry`), as the module map's does, because
  every bundle already holds that file.

## Risks

- `ARC-039` named the fields but no file format. A registry of another shape gets errors once and is
  converted by hand; the changelog of the release says so.
- `ARC-079` can require a change where a release flag is on by default today. The release that ships it
  chooses its version number under `STD-020`.

## Trace: architecture requirements to feature requirements

| STA | STF |
|---|---|
| `STA-058` | `STF-001` to `STF-012` |
| `STA-040`, `STA-046` | messages in `interfaces.toml` |
| `STA-051`, `STA-053` | `STF-002`, security section |
| `STS-041`, `STS-042` (concept) | `STF-005` to `STF-010`, `STF-013` to `STF-015` |
