# RM-62 Reviews that account for every changed file

## 2026-12-26 Rules

- **Scope:** `VER-048` to `VER-052`, all SHOULD. A security review keeps its own steps.
- **Finding without a case:** it becomes a question instead of vanishing.
- **Command:** the list and the check of the record come later as a command of
  `standards.py`; it changes the tool and therefore needs specifications first.
- **Not tried yet:** no review has used the rules.
- **Skill choice:** the descriptions of `s-release-engineering` and `s-evidence` now name
  code review and converted documents. A sub-agent without other files (Opus 5.6) chose
  the expected skill in 66 of 66 sample tasks, two of them new.

## 2026-12-26 Command

- **Scope:** the command `standards.py change-review`, the module
  `src/standards_tool/changes/`, and the recommendation in `VER-048`.
- **Specifications:** `standards@v10`, `standards-architecture@v14`,
  `standards-change-review@v1`.
- **Own call of git:** `git_exact` in `foundation` keeps every byte of a file name, ignores
  local replacements and grafts, and lets git fetch nothing. The general helper `git`
  reads text and turns a carriage return in a name into a line feed; two files then became
  one entry. Commands that use the helper still have this limit.
- **Time:** 0.4 seconds for each call, with 2,000 changed of 20,000 files (`STC-015`).
- **Moved:** `printed` from `impact` to `foundation`.
- **Not tested:** Windows, macOS, and versions of git other than 2.43.
- **First review with the command (1 of 10):** another agent (Opus 5.6) reviewed this
  implementation with it: 17 files, 16 reviewed, 1 skipped as generated, no gap in the
  first check, 14 findings (1 medium, 10 low, 3 info). 13 are fixed. Accepted: a record
  made to be slow, of 5 MB with deeply nested names, takes about a minute to read. The
  caller names the record, and a lower limit needs a new version of the contract.
- **Message not in the contract:** a damaged commit that names a file twice stops the
  command ("git lists a file twice"). The next version of the contract should list it.
- **For the next version of the contract too:** a file whose name consists of blanks only can
  never count as reviewed, because a required text must not be blank (F17 in RM-31).
- **Open:** the next ten reviews show whether the check finds gaps.
- **Tests:** `scripts/tests/test_change_review.py`.

## 2026-12-27 Released in v5.1.0

- **Roadmap item:** RM-62, released in v5.1.0 (release commit 4cd59d4).
- **Checks on the release content:** 697 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, v4.2.0, and v5.0.0. The
  published tag was cloned, installed in an empty repository, and checked.
