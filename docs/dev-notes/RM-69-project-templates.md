# RM-69 New projects start from a template for their language

## 2026-12-28 Templates, guides, and the choice of libraries

- **Origin:** `docs/ideas/2026-12-27-project-templates-per-language.md`.
- **Contracts:** `standards-project-templates@v1`, `standards@v13`,
  `standards-architecture@v17`.
- **Scope:** the command `new-project`, eight templates below `templates/projects/`, the
  script `scripts/check-templates.py`, the guides `cpp` and `web`, tables of libraries by
  topic in five guides, and `[libraries.<language>]` in `standards.toml`.
- **Trial of the templates** (Linux, 4 virtual cores): every template passed its checks
  under three names and with the installed standards, and each planted mistake was found.
  C++ takes about three minutes, the others less than one.
- **Creating a project** took 1.2 to 1.7 seconds for each language on the same machine;
  the limit of `SPT-024` is 10 seconds.
- **What the trial found:**

  | Language | Finding | Now |
  |---|---|---|
  | TypeScript | typescript-eslint 8.76.0 refuses TypeScript 7.1.2 | both versions side by side (`LNG-TS-023`) |
  | TypeScript | `eslint-plugin-import` does not support ESLint 10 | `eslint-plugin-import-x` |
  | Go | `goimports` had no pinned version | a `tool` line in `go.mod` |
  | Rust | the lockfile held `syn` and `proc-macro2` from the last two days | both set back; Cargo 1.100 now waits 7 days itself |
  | C | clang-tidy reported every `fprintf` and `memcpy` | that check is off |
  | C, C++ | `run-clang-tidy` also read downloaded libraries | clang-tidy gets the files from git |
  | Zig | the compiler refuses a renamed package with the old fingerprint | `new-project` computes it |

- **Independent review:** two other agents read the implementation. They found no blocker,
  11 major and 19 minor points. Fixed, among others: a failure now removes only what the
  command itself created; Go accepted times that are not RFC 3339; Rust refused the last
  day of the year 9999; Python printed years before 1000 without zeros; the web tests now
  open every page; pnpm, uv, and GoogleTest were out of date. The tests now also notice the
  changes that the reviewers planted.
- **Titles:** the examples refuse control characters in a title, because the contract asks
  for one line for each task.
- **Versions:** on 2026-12-28 every locked package was at least 7 days old, checked in the
  registries. Kept back: Rust stays at 1.100.1, because 1.101.0 is from 2026-12-24;
  `@types/node` stays at 22, the oldest Node.js that the template supports.
- **Not in the templates:** a licence for the project, because its owner chooses it, and a
  second kind of start such as a web service.
- **Known limits:** the check scripts of Go, Rust, and Zig read the syntax of every file, but
  compile only those that the program reaches; the AGENTS.md of these templates says so. A
  tracked file that was deleted but not staged stops the check of C, C++, and Zig with a
  message about a missing file. The trial ran on Linux only; macOS and Windows were not
  tried.
- **Version:** a minor release is enough. Nothing binds an existing project (`LNG-007`,
  `LNG-016`).

## 2026-12-29 Licences, known vulnerabilities, and macOS

- **Vulnerabilities:** none known in the 352 locked packages, asked at npm, PyPI, and the
  exports of OSV for crates.io and Go. No source lists GoogleTest.
- **Licences:** all packages fit the table of `SSC-007`. Three packages of the web template
  are under MIT-0, which `SSC-008` now names. The reviews of MPL-2.0 and of one package under
  CC-BY-3.0 are in `scripts/package-reviews.toml`. None of these packages is shipped with a
  project.
- **C on macOS:** the headers of Apple define `strcpy` and three others as macros, and
  `banned.h` failed on them. It now removes these macros first; the functions stay banned.
- **TypeScript without an agent:** Vitest prints colours into a pipe, except when an agent
  runs it. So `scripts/check` could not read the number of tests and refused every merge of
  a person. All earlier trials were run by agents. It now runs without colours, tried with an
  empty environment; the other templates pass there too.
- **How macOS was tried:** on Linux, with `zig cc` and the headers of Apple that it brings
  (C, C++, Zig), `cargo clippy`, `go vet`, and the list of Python packages for macOS. No run
  on a Mac yet.

## 2026-12-29 Versions before the release

- **Updated (`LNG-017`):** `golang.org/x/telemetry` in the Go template and `hookified` in the
  lockfile of TypeScript. All other packages and tools were already the
  newest that `SSC-031` allows; checked in the registries on 2026-12-29.
- **Kept back because of the wait of 7 days:** Rust 1.101.0 (2026-12-24), pnpm 12.31.0,
  typescript-eslint 8.79.0, `eslint-plugin-jsdoc` 65.10.4, `eslint-plugin-import-x` 4.20.5, and
  stylelint 18.3.0. `@types/node` stays at 22, the oldest Node.js that the template supports.
- **Trial:** `check-templates.py` passed for all eight languages on Linux.

## 2026-12-29 Released in v5.3.0

- **Roadmap item:** RM-69, released in v5.3.0 (release commit d259a56).
- **Checks on the release content:** 885 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.2.0, v5.0.0, v5.1.0,
  and v5.2.0. The published tag was cloned, installed in an empty repository, and checked.

## 2026-12-29 Versions before the release after v5.3.0

- **Updated (`LNG-017`):** `pygments` 2.21.1 in the lockfile of Python; `eslint-plugin-jsdoc` 65.9.2 and
  `tinybench` 6.2.6 in TypeScript. All other packages and tools were already the newest that
  `SSC-031` allows; checked in the registries on 2026-12-29.
- **Kept back because of the wait of 7 days:** Rust 1.101.0, `syn` 3.0.12, `proc-macro2` 1.0.113, pnpm
  12.31.0, typescript-eslint 8.79.0, `eslint-plugin-jsdoc` 65.11.0, `eslint-plugin-import-x` 4.20.5, and
  stylelint 18.3.0. `@types/node` stays at 22, the oldest Node.js that the template supports.
- **Trial:** `check-templates.py` passed for all eight languages on Linux.

## 2026-12-30 Versions before the release after v5.4.0

- **Security fix:** `minimatch` 11.0.25 and its part `@isaacs/nonrecursive-glob-match` 1.1.13 in
  TypeScript, both from 2026-12-25, because of GHSA-p9q2-3w37-w9wr. `SSC-031` allows that without
  the wait; the difference in the source code to the versions before was read and holds only the fix and its
  surroundings. pnpm refuses them until 2027-01-01, so `pnpm-workspace.yaml` names both
  as exceptions. Remove the list with the next update of the versions.
- **Updated (`LNG-017`):** `eslint-plugin-jsdoc` 65.9.3 and `magic-string` 1.5.3 in TypeScript,
  `stylelint` 18.3.0 in HTML and CSS. All other packages and tools were already the newest that
  `SSC-031` allows; checked in the registries on 2026-12-30.
- **Kept back because of the wait of 7 days:** Rust 1.101.0, `syn`, `proc-macro2`, pnpm 12.31.0,
  typescript-eslint 8.79.0, `eslint-plugin-jsdoc` 65.12.0, and `eslint-plugin-import-x` 4.20.5.
  `@types/node` stays at 22, the oldest Node.js that the template supports.
- **Trial:** `check-templates.py` passed for all eight languages on Linux.
