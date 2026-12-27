# RM-63 Look for existing code before writing new code

## 2026-12-26 Rules

- **Scope:** `ARC-081`, SHOULD. Validation, error handling, security, accessibility, and
  tests are excepted from saving code.
- **Evidence from outside:** three measurements of a whole skill that contains this order
  found 53 %, 56 %, and 15 % fewer lines, the last one not significant and with an older
  version, and no measurable loss of correctness
  ([author](https://github.com/DietrichGebert/ponytail/blob/main/benchmarks/results/2026-10-07-agentic.md),
  [Upstash](https://upstash.com/blog/ponytail-claude-code-benchmark),
  [JetBrains](https://blog.jetbrains.com/ai/2026/07/ponytail-skill-claude-tested/)).
  They do not measure this single rule.

## 2026-12-27 Released in v5.1.0

- **Roadmap item:** RM-63, released in v5.1.0 (release commit 4cd59d4).
- **Checks on the release content:** 697 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, v4.2.0, and v5.0.0. The
  published tag was cloned, installed in an empty repository, and checked.
