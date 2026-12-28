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

- **Versions:** on 2026-12-28 every locked package was at least 7 days old (checked
  in their registries). Rust stays at 1.100.1, because 1.101.0 is from 2026-12-24.
- **Not in the templates:** a licence for the project, because its owner chooses it, and a
  second kind of start such as a web service.
- **Known limits:** no second agent has reviewed the implementation; the Zig example accepts a list of small numbers where a text belongs,
  because the JSON reader of the standard library does. The trial ran on Linux only;
  macOS and Windows were not tried.
- **Version:** a minor release is enough. Nothing binds an existing project.
