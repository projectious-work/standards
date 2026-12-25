# RM-23 Checks that report how much they checked

## 2026-12-24 Implementation

- **Origin:** `VER-045` became mandatory in RM-16, and the checks of
  `standards.py` did not meet it.
- **Scope:** `sync --check`, `check`, and `check-specs` end with the number of
  items they checked (`SAU-078`) and fail when they found nothing (`SAU-079`).
- **No specifications:** a repository without `docs/specs/` passes `check-specs`,
  and the last line gives the reason. An empty `docs/specs/` fails.
- **Compatibility:** the counts extend the existing last line. A script that
  compares the whole line must be adapted; exit codes are unchanged.
- **Spec:** standards-authoring@v4.
