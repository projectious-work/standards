# RM-17 New package versions wait and new packages are looked up

## 2026-12-24 Implementation

- **Scope:** `SSC-031` and `SSC-032` in the supply chain standard.
- **Security fixes:** exempt, so that the wait never delays the deadlines of
  `SSC-028`.
- **Tool support differs:** npm, pnpm, Yarn, Bun, uv, pip, Poetry, Bundler, and
  Dependabot have a setting; in Cargo it is unstable, and Go has none (as of
  December 2026). The rule therefore allows a check in the pull request.
- **Version:** major (`STD-020`), because products must newly act.
- **No tool check:** `standards.py` does not verify the rules.

## 2026-12-25 Released in v5.0.0

- **Roadmap item:** RM-17, released in v5.0.0 (release commit 1b430b6).
- **Checks on the release content:** 568 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, and v4.2.0. The published
  tag was cloned, installed in an empty repository, and checked.
