# RM-12 Checks and evaluations that show what they really covered

## 2026-12-22 Implementation

- **Origin:** issue 66, a review of 13 agent sources by the portfolio
  coordination. No text or code was taken from the sources, and this repository
  did not check their claims.
- **Scope:** three new rules, `VER-045`, `ABL-044`, and `SEC-037`. They are new
  IDs, because `VER-001`, `ABL-037`, and `SEC-001` keep their intent
  (`STD-018`).
- **Strength:** all are SHOULD. As MUST they would ask products to act and need
  a major release (`STD-020`).
- **Not included:** the proposals on credentials and network of a running agent
  and on model-based approval. They are the open idea
  `docs/ideas/2026-12-22-limits-for-running-agents.md` and need a decision by
  the owner.
- **No tool check:** `standards.py` does not verify the three rules.

## 2026-12-22 Released in v4.1.0

- **Roadmap item:** RM-12, released in v4.1.0 (release commit dcfd05a).
- **Checks on the release commit:** 362 tests, 360 passed, 2 skipped; sample
  repositories upgraded from v3.3.0, v3.4.0, and v4.0.0. The published tag was
  cloned, installed in an empty repository, and checked.
