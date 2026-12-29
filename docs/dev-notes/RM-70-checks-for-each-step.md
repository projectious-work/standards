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
- **Tests:** `scripts/tests/test_check_plan.py`, `scripts/tests/test_check_script.py`, and L6
  in `scripts/tests/test_release_tag.py`.
- **For RM-72:** the module also offers `skipped_checks` (`standards-architecture@v18`); the
  command `adherence` will use it.
- **Review:** another agent (Opus 5.6) read 32 of 33 changed files and skipped the generated
  one. 13 findings: 1 high, 4 medium, 8 low. The high one: a second run after the merge
  compared the commit with itself and left out every check with the value `changed`. All are
  fixed, except that an accepted proof with letters outside ASCII cannot be printed when
  Python is set to ASCII output; other commands have the same limit. The corrections were not
  reviewed again.
- **Not tested:** macOS, partial clones, and signed tags.

## 2026-12-29 The project templates follow the matrix

- **Origin:** the overview of `standards-project-templates@v1` leaves this to the later one of
  RM-69 and RM-70. The contract stays: `scripts/check.sh` without an argument is the same gate.
- **Scope:** one `scripts/check`, equal in all eight templates, the table `[checks]` with the
  preset `light`, `.githooks/pre-push`, and `check.sh` with the parts `lint` and `tests`.
- **Left to the project:** `dependencies` and `build` at a release. Which programs fit depends
  on what the project ships. Until they are added, `scripts/check release` fails; the README
  of each template says so.
- **What it does not see:** a password in a sentence, and credentials below `.standards/`.
- **Tests:** `EntryPointTest` in `scripts/tests/test_new_project.py`, with a replaced
  `check.sh`.
- **Trial on 2026-12-29** (Linux): `check-templates.py` passed for all eight languages, and a
  project of each got an accepted proof for a merge with real numbers. The trial script does
  not run `scripts/check` itself, because the contract fixes its steps (`SPT-015`).

## 2026-12-29 Released in v5.3.0

- **Roadmap item:** RM-70, released in v5.3.0 (release commit d259a56).
- **Checks on the release content:** 885 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.2.0, v5.0.0, v5.1.0,
  and v5.2.0. The published tag was cloned, installed in an empty repository, and checked.
