# RM-42 Hard limits for unattended agents

## 2026-12-24 Implementation

- **Scope:** `BUD-024` to `BUD-027`.
- **No default for cost and calls:** useful values differ widely between tasks, so
  each run declares its own.
- **Five identical calls:** the value comes from Gemini CLI. It has not been measured
  here.
- **Exception:** where nothing can enforce the limits, the agent runs attended.
- **No tool check:** `standards.py` does not verify the limits.
