# RM-70 Checks for each step

## 2026-12-28 Matrix, command, and proof

- **Origin:** `docs/ideas/2026-12-27-checks-per-branch.md`. The owner decided that a small
  core stays mandatory and everything else is free.
- **Specifications:** `standards@v12`, `standards-architecture@v16`,
  `standards-check-matrix@v1`, `standards-release-tag@v2`.
- **Scope:** `VER-063` to `VER-071`, `standards/checks.toml`, the table `[checks]`, the module
  `src/standards_tool/checks/` with the command `check-plan`, the check `checks` of
  `release-tag`, and as first user this repository: `scripts/check` and
  `.githooks/pre-push`.
- **Own values here:** no tests at a push, because they take more than a minute.
- **What `scripts/check` does not see:** its docstring says it (`VER-056`). `secrets` finds
  keys with a known form only.
- **Time:** 0.3 seconds or less for each call in a repository of 20,000 files (`STP-023`).
- **Tests:** `scripts/tests/test_check_plan.py`, and L6 in `scripts/tests/test_release_tag.py`.
