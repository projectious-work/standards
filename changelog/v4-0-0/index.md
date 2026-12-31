# v4.0.0

> Major release: feature flags are checked and off by default.


Major release: feature flags are checked and off by default. A product with
release or experiment flags must act on `ARC-079`; a repository without
feature flags has nothing to do. See *Migration*.

## Added

- `check` and `sync --check` read the feature flag registry `flags.toml` when
  it exists. Incomplete or duplicate entries, and release or experiment flags
  with `default = "on"`, are errors. A flag past its `remove-by` date is a
  warning, also with `--release`. A repository without the file sees no
  change. Roadmap: RM-9.
  Spec: standards@v4, standards-architecture@v5, standards-flags@v1.
- **Breaking:** `ARC-079`: release and experiment flags are off in production
  until they are switched on deliberately; an operational flag states its safe
  default.

## Changed

- `ARC-039` fixes the format of `flags.toml`: one `[[flag]]` table per flag,
  quoted dates, and an optional `default`. A registry of another shape is
  converted once by hand.

## Migration

Only for a repository with feature flags:

1. Write `flags.toml` in the format of `ARC-039`, or convert the existing file.
2. Turn off by default every release and experiment flag that is on by
   default, or remove the flag and its old code if the feature is released
   (`ARC-041`).
3. State in `default` the safe state of each operational flag.
4. Run `.standards/standards.py check` and fix the errors it reports.


[GitHub release v4.0.0](https://github.com/projectious-work/standards/releases/tag/v4.0.0)


---
Source: https://projectious-work.github.io/standards/changelog/v4-0-0/index.md
