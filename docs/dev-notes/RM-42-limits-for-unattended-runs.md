# RM-42 Hard limits for unattended agents

## 2026-12-24 Implementation

- **Scope:** `BUD-024` to `BUD-027`.
- **No default for cost and calls:** useful values differ widely between tasks, so
  each run declares its own.
- **Five identical calls:** the value comes from Gemini CLI. It has not been measured
  here.
- **Exception:** where nothing can enforce the limits, the agent runs attended.
- **No tool check:** `standards.py` does not verify the limits.

## 2026-12-25 Released in v5.0.0

- **Roadmap item:** RM-42, released in v5.0.0 (release commit 1b430b6).
- **Checks on the release content:** 568 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, and v4.2.0. The published
  tag was cloned, installed in an empty repository, and checked.
