# RM-77 The project templates are safe to start from

## 2026-12-29 Check of the locked packages, and macOS

- **Origin:** the owner asked for it on 2026-12-29, after the templates of RM-69.
- **Scope:** `scripts/check-packages.py` with `scripts/package-reviews.toml`, and the check
  `dependencies` of `scripts/check`, which calls it at a release and whenever a template
  changes. No contract changes: the script is part of the runner of this repository and
  not of the tool, which still opens no connection (`STA-002`).
- **Why no finished scanner:** each one covers only some of the five sources, or needs a
  program per language. The script needs Python only and reads the licence table from the
  standard itself, so the two cannot differ.
- **Sources:** npm and PyPI for both questions; the packages themselves for the licences of
  crates, Go modules, and GoogleTest; the exports of OSV for vulnerabilities of crates, Go
  modules, and the Go toolchain.
- **What it does not see:** its docstring says it (`VER-056`).
- **Result on 2026-12-29:** 352 packages, no finding, in about 10 seconds. A first version
  reported `GO-2022-0493` for `golang.org/x/sys` by mistake; the comparison of versions is
  corrected and has a test with this entry.
- **macOS:** on Linux, C, C++, and Zig compile for macOS with `zig cc`, and clippy and
  `go vet` pass for it. This found the fault in `banned.h` that RM-69 repaired. `check.sh`
  for C and C++ now tells clang-tidy where the headers of Apple are.
- **Test on a Mac:** `bash scripts/macos-test.sh` from the clone that a person has. The company has no CI
  (`VER-002`), so a person runs it. It brings its own programs, pinned by checksum in
  `scripts/macos-tools/` and at least 7 days old on 2026-12-29, and writes only to the folder
  `tmp/macos` of the clone, which git ignores. With `SELFTEST=1` it runs on Linux,
  where it was tried.

## 2026-12-29 First run on a Mac

- **Run:** commit `bc98e6d`, Apple silicon, macOS 27.3.1, Apple clang 21. 12 of 17 checks passed:
  C, C++, Go, Python, Rust, and Zig, each with its template and the check matrix.
- **TypeScript and web, four checks:** the test brought pnpm 10.33.2, which switches to the pnpm
  12.30.1 of `package.json`. pnpm 12 puts a script without a shebang there until its own setup
  has run. Linux starts it with a shell, macOS answers `ENOEXEC`. This also happens to people:
  pnpm 10.28.0 to 10.34.4 failed in a trial on Linux that forbids the fallback; 10.34.5, 11.0.0,
  12.29.0, and newer ones worked. The READMEs now say it, and the test brings pnpm 12.30.1 and Node.js 24.
- **`standards-merge`, one check:** newer git packs a repository in the background after
  a commit. The test copied it at the same time, and folders vanished. git 2.55 does this on Linux
  too, git 2.43 does not. The tests now switch it off (`maintenance.auto`); no product code copies
  a repository.
- **Found on the way:** one test made a tag with the name `HEAD`, which git 2.55 refuses. All 916
  tests now pass with git 2.43 and with git 2.55.
- **Wish of the owner:** scripts that they run work in their clone, also with uncommitted changes,
  and write to `tmp/` there.

## 2026-12-29 Second run on a Mac

- **Run:** commit `d83a773`, only TypeScript, web, and the checks of this repository. The four
  checks of the two templates passed, so every template has passed on a Mac.
- **`standards-merge`, one test:** `test_odd_names` wrote a file whose name is not UTF-8. macOS refuses
  such a name. The test now puts it only into the index of git; the tool reads names from there.
- **One run shows everything:** `scripts/check` stopped at the first class that failed, so the two
  runs said nothing certain about the classes after it. It now runs all classes and names every
  one that fails.
- **Looked for more of the kind:** on Linux with names refused as on macOS, a temporary folder
  behind a symbolic link, git 2.55, and no administrator rights, only this one of 916 tests failed.
  No two files of a test differ only in upper and lower case.
- **Not tried on a Mac:** the browser checks of the approval page (`risk`), and the checks of a
  release (`platforms`, `build`). Tests that need PyYAML are skipped there; they run on Linux.

## 2026-12-29 Third run on a Mac

- **Run:** commit `ff511a8`, only the checks of this repository. 117 of 118 test classes passed;
  three tests that need PyYAML were skipped.
- **The one test that failed:** `test_request_that_is_no_file` linked to `/etc/hostname` as a file
  outside the repository. A Mac has no such file, so the tool rightly reported a link to nothing.
  The tool does the same on both systems; the test now makes the file itself. No other test reads a
  file of the system.
- **Not run on a Mac since:** this one test.

## 2026-12-30 Released in v5.4.0

- **Roadmap item:** RM-77, released in v5.4.0 (release commit c382fb8).
- **Checks on the release content:** 917 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.2.0, v5.0.0, v5.1.0,
  v5.2.0, and v5.3.0. The published tag was cloned, installed in an empty repository, and checked.
