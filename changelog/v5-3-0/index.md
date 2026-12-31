# v5.3.0

> Minor release: new projects start from a template for their language, each push, merge, and release can say which checks it needs, and the use of the standards can be counted.


Minor release: new projects start from a template for their language, each push, merge,
and release can say which checks it needs, and the use of the standards can be counted.
Everything new is optional for existing projects. There is nothing to migrate.

## Added

- `standards.py adherence [--since <ref>]` counts, over many merges, which skills were used or
  missed and why, which rules were found broken and by whom, and which checks were skipped,
  and lists the exceptions of `standards.toml`. It gives counts and no verdict.
  Specifications: `standards@v14`, `standards-architecture@v18`, `standards-adherence@v1`.
  Roadmap: RM-72.
- Setting `adherence.record`, off by default: with `true`, `AGENTS.md` asks agents for the lines
  that `adherence` counts. Before going back to an older release, remove the table
  `[adherence]`. Roadmap: RM-72.
- `AUS-043` to `AUS-045`: which lines a merge holds, how an agent looks for missed skills, and
  that no count is a target. `AUS-046`: a learning run reads the counts. Roadmap: RM-72.
- Section `Checks for each step` with `VER-063` to `VER-071`: one table says which checks a
  push, a merge, and a release need, on `main` and on `lts/*`. A repository can change it in
  the new table `[checks]` of `standards.toml`, take the preset `light`, or have a person
  skip a check once. A small core stays: credentials, tests, and dependencies at a release.
  Setting it up is recommended; without the table nothing changes. Roadmap: RM-70.
- Command `check-plan`: it prints the checks that are due and compares a proof of them with
  the table and the exact files. It runs no check. Roadmap: RM-70.
- `release-tag` with the option `--proof`: in a repository with the table `[checks]`, a
  release gets its tag only with a complete proof, which then stands in the tag.
  Roadmap: RM-70.
- `ABL-058`: four checks show whether a task for testing agents is fair, before its results
  count. Roadmap: RM-72.
- Six test tasks for the standards themselves: `scripts/tests/task_suite.py` lets an agent
  work on them with and without the standards and counts which rules it keeps. The guide is
  `docs/guides/test-tasks.md`; projects do not receive the suite. Roadmap: RM-72.
- Skill `s-profiling` with `ARC-082` to `ARC-090`: it leads from the question to a
  repeatable measurement, the bottleneck in the own code, one change at a time, and the
  proof of the gain. Waiting is looked for as well as processor time. Roadmap: RM-68.
- Section `Profiling` in the guides for Python (`LNG-PY-023`, `LNG-PY-024`), TypeScript
  (`LNG-TS-021`, `LNG-TS-022`), Go (`LNG-GO-018` to `LNG-GO-020`), Rust (`LNG-RS-017` to
  `LNG-RS-019`), Zig (`LNG-ZIG-016`, `LNG-ZIG-017`), C (`LNG-C-020` to `LNG-C-022`), and SQL
  (`LNG-SQL-014`): one established profiler for each kind of measurement. Roadmap: RM-68.
- Skill `s-project-checks` with `VER-054` to `VER-062`: it leads an agent from the
  standards and settings of a repository to a small check program that fits this
  repository, proves it with planted violations, and says what it does not cover.
  Roadmap: RM-71.
- `REF-015`: a refactoring should leave the existing tests unchanged, and a git command
  shows it. `REF-016` lists smells of agent-written code; `VER-053` asks reviews to look
  for both. Roadmap: RM-73.
- `LNG-PY-020` to `LNG-PY-022`: Ruff limits nesting and branches, reports the import of
  an avoided library such as `requests`, and reports times without a time zone.
  Roadmap: RM-73.
- Command `new-project`: from a checkout of the standards, it creates a small working
  project in Python, TypeScript, Go, Rust, Zig, C, C++, or HTML with CSS, with the tools of
  the guide, tests, one check script, and the installed standards. The templates are under
  the licence 0BSD. `LNG-009` recommends the command. Roadmap: RM-69.
- Language guides for C++ (`cpp`, `LNG-CPP`) and for HTML and CSS (`web`, `LNG-WEB`), and
  a section on assembly in the guides for C (`LNG-C-023` to `LNG-C-025`) and C++.
  Roadmap: RM-69.
- `[libraries.<language>]` in `standards.toml`: a project names its own library for a
  topic, without a reason or an approval (`LNG-016`). Go back to an older release only
  after removing this table and the languages `cpp` and `web`. Roadmap: RM-69.
- The project templates follow the table of checks: `scripts/check <occasion>` prints the
  proof, with the preset `light`, and a hook searches each push for credentials.
  `scripts/check.sh` stays the command for daily work. A new project adds its checks of
  dependencies and artifacts before its first release. Roadmap: RM-70.
- `LNG-017` and `LNG-018`: the templates are updated and tried before each release of the
  standards. `LNG-TS-023`: how TypeScript 7 works together with typescript-eslint.
  Roadmap: RM-69.

## Changed

- `SSC-008` names MIT-0 (MIT without the duty to keep the notice) as a permissive licence.
  Roadmap: RM-69.
- `VER-017`, `VER-018`, and `VER-020` ask only for the checks in force where a repository
  has the table `[checks]` (`VER-064`). `GIT-036`, `GIT-075`, and `GIT-077` name the proof.
  Roadmap: RM-70.
- The guides for Python, TypeScript, Go, and Rust list their libraries by topic, with one
  default each (`LNG-004`). New defaults, among others: HTTPX2 in place of HTTPX, FastAPI,
  Fastify, axum, Alembic, Polars, and jiff. Existing choices stay as they are
  (`LNG-016`). `LNG-RS-020` keeps thiserror, anyhow, and tokio outside the table.
  Roadmap: RM-69.
- `LNG-TS-018` is checked by `eslint-plugin-import-x`, because `eslint-plugin-import` does
  not support ESLint 10. `LNG-TS-006`: `tsc` comes from TypeScript 7. `LNG-GO-004` and
  `LNG-GO-008`: `go.mod` pins `goimports`, and the gate calls `go tool goimports`. `LNG-C-006` leaves out a
  check that reports every `fprintf`, and `LNG-C-009` also covers new files. `LNG-RS-003`:
  Cargo 1.100 can wait 7 days for new versions itself. Roadmap: RM-69.
- `LNG-007` and `LNG-014`: check scripts and the configuration that a guide asks for need
  no declared language, and the owner may ask for a guide early. A repository that already
  has C++ or HTML and CSS may declare the new guides later. Roadmap: RM-69.
- `LNG-002` and `LNG-003`: a language guide also names the profiler of its language. A
  committed choice of a repository stays as it is (`LNG-008`). Roadmap: RM-68.
- `ARC-070`: a fitness function may be a check of the repository's own instead of a
  further tool. Roadmap: RM-71.
- `LNG-PY-005`: the starting rule set of Ruff also has `C901`, `DTZ`, and `TID251`. A
  committed configuration stays as it is (`LNG-008`). Roadmap: RM-73.
- `LNG-PY-011`: OR-Tools is an allowed library for scheduling, assignment, routing, and
  packing problems.
- `HTM-008`: a page for a decision always shows open points, risks, and the decision;
  before and after and the look only when they say something new. The first measurement of
  the skill `s-html-pages` showed pages twice as long, partly with empty sections.
  Roadmap: RM-64.

## Fixed

- The tool no longer follows a symlink that leads out of the repository, in the standards,
  the templates, a specification, `AGENTS.md`, or the files it searches. If the standards contain such a link,
  each command names it and stops. Before, text of the target could get into a message, a
  generated skill, or a new set of rules. Roadmap: RM-48.


[GitHub release v5.3.0](https://github.com/projectious-work/standards/releases/tag/v5.3.0)


---
Source: https://projectious-work.github.io/standards/changelog/v5-3-0/index.md
