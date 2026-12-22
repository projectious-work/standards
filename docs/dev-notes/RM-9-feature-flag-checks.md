# RM-9 Checked feature flags that start off

## 2026-12-20 Implementation

- **Decisions (owner, 2026-12-20):** an overdue flag is a warning, also in the
  release check; incomplete and duplicate entries are errors; removal dates
  have no maximum; `default` is optional, with a warning for an operational
  flag without one.
- **Scope:** `src/standards_tool/repository/flags.py`, the schema
  `$defs.flag_registry`, `ARC-039`, `ARC-041`, and the new rule `ARC-079`.
  Specifications: `standards@v4`, `standards-architecture@v5`,
  `standards-flags@v1`.
- **Tests:** `scripts/tests/test_flags.py` compares every message with the
  interface catalog of the specification.
- **Open for the release:** `ARC-079` may require products to act where a
  release flag is on by default today, so the release chooses between a minor
  and a major version under `STD-020`.

## 2026-12-22 Released in v4.0.0

- **Roadmap item:** RM-9, released in v4.0.0 (release commit 77d6a5a).
- **Decision (owner, 2026-12-22):** a major version, because `ARC-079` is a
  rule products must newly act on (`STD-020`).
- **Tests:** at the release commit, `sync --check --release --base v3.4.0`
  exits 0. On the identical release branch, `build-standards.py --check`
  exits 0, `check-specs` ok, 317 unit tests OK (2 skipped). Trial upgrades of
  a small sample repository from v2.3.0, v3.3.0, and v3.4.0 passed `check`; no
  real product was upgraded.
- **Consequences:** a repository with feature flags follows *Migration* in the
  changelog; one without flags has nothing to do.
