# RM-14 Licence rules that fit what a repository passes on

## 2026-12-24 Implementation

- **Origin:** issues 74 and 75, proposals from two product repositories.
- **Scope:** one new rule, `SSC-030`, and `Unicode-3.0` in the examples of
  `SSC-008`. `SSC-007` to `SSC-013` keep their intent (`STD-018`).
- **Difference from the draft in issue 74:** the draft exempted any program
  obtained through "a package manager call". Read literally, that also exempts
  the declared dependencies of a published package, because the user's package
  manager fetches them. `SSC-030` therefore keeps every declared dependency in
  scope and exempts only separate programs.
- **Development dependencies:** they stay in scope, as the previous text could
  be read. Licences that restrict use, such as BUSL-1.1, also matter for tools
  that are never distributed.
- **Version:** minor (`STD-020`). The scope is stated more narrowly and one
  licence is added; no product must newly act.
- **No tool check:** `standards.py` does not verify the rules.

## 2026-12-24 Released in v4.2.0

- **Roadmap item:** RM-14, released in v4.2.0 (release commit 9c54661).
- **Checks on the release commit:** 362 tests, all passed; sample repositories
  upgraded from v3.4.0, v4.0.0, and v4.1.0. The published tag was cloned,
  installed in an empty repository, and checked.
