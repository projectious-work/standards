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
