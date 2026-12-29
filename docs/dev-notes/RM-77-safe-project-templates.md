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
  for C and C++ now tells clang-tidy where the headers of Apple are; this line has not run
  on a Mac.
- **Test on a Mac:** `bash scripts/macos-test.sh` from a clean checkout. The company has no CI
  (`VER-002`), so a person runs it. It brings its own programs, pinned by checksum in
  `scripts/macos-tools/` and at least 7 days old on 2026-12-29, and writes only to the folder
  `trial-results/macos` of the checkout, which git ignores. With `SELFTEST=1` it runs on Linux,
  where it was tried. Not run on a Mac yet.
