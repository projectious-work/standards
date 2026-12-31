# RM-79 Weakened tests and checks become visible

## 2026-12-30 The two commands

- **Contracts:** `standards@v15`, `standards-architecture@v19`, `standards-change-review@v2`, and
  `standards-check-matrix@v2`, approved by the owner on 2026-12-30.
- **Origin:** a trial of Skylos 5.14.0 on a copy of this repository. Of 12 planted weakenings it
  stopped 4, mentioned 4, and missed 4. It cannot compare tests in Rust, C, and C++.
- **Gap in `check-plan`:** a commit that sets `lint` and `standards` to `never` for `merge` got its
  proof accepted. With `--base`, the values of the target branch count too.
- **Patterns, not parsers:** `standards/safeguards.toml` says how tests, marks, assertions, and
  settings look in each of the 15 languages; `changes/places.py` compares lines. Planted changes
  for each language are in `scripts/tests/safeguard_cases.py`; all are found.
- **Trial on real changes:** the last 80 changes of 13 public projects, 1,040 in all: click,
  cobra, ripgrep, zls, jq, fmt, hono, html5-boilerplate, bats-core, pgtap, and three for containers,
  Terraform, and Ansible. 242 changes touched a test or a check. In this repository, 17 of 55 did.
- **Time:** a file of 1,000,000 bytes in two states takes at most 1.7 seconds, also with lines that
  nearly fit a pattern, measured with four files at the same time on four cores.
- **Limits:** `VER-048` lists what the command cannot see.
- **Review:** a second agent read the code and found 20 faults, a third one read the corrections
  and found 10 more, among them faults of the corrections. All are fixed, most with a test; the last
  corrections were not read again. The heaviest: a new name that switches a test off (`DISABLED_`)
  counted as a rename; a local tag called `origin/main` took the place of the target branch; and
  settings inside `setup.cfg`, Makefile recipes, and quoted CMake flags were missed.

## 2026-12-30 Released in v5.5.0

- **Roadmap item:** RM-79, released in v5.5.0 (release commit 6334a6a).
- **Checks on the release content:** 960 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.2.0, v5.0.0, v5.1.0,
  v5.2.0, v5.3.0, and v5.4.0. The
  published tag was cloned, installed in an empty repository, and checked.
