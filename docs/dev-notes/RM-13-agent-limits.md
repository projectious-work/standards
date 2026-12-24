# RM-13 Limits for running agents that read untrusted content or check actions

## 2026-12-22 Implementation

- **Origin:** issue 66, proposals S3 and S4, decided by the owner on 2026-12-22.
- **Scope:** three new rules, `SDC-024`, `SDC-025`, and `ANI-072`, and a link from
  `ABL-024`. `SDC-004` and `ANI-038` keep their intent (`STD-018`).
- **Strength:** all are SHOULD, because not every environment can keep
  credentials outside, and a MUST needs a major release (`STD-020`).
- **Exception in `ANI-072`:** approval modes built into agent harnesses decide on
  the harness's own tool calls and are in use. Without the exception they would
  go against the rule.
- **Conflicting record:** a comment on issue 66 of 2026-12-22, 18:16 UTC, says
  that automatic approval by a model is allowed. The owner's later answer says
  never. The rule follows the later answer; the exception covers harnesses.
- **No tool check:** `standards.py` does not verify the three rules.

## 2026-12-24 Released in v4.2.0

- **Roadmap item:** RM-13, released in v4.2.0 (release commit 9c54661).
- **Checks on the release commit:** 362 tests, all passed; sample repositories
  upgraded from v3.4.0, v4.0.0, and v4.1.0. The published tag was cloned,
  installed in an empty repository, and checked.
