# RM-11 A current choice of models per task in each project

## 2026-12-22 Implementation

- **Decisions (owner, 2026-12-22):** twelve task types; a base list of twelve
  providers; a list of own models and a list of exclusions per project; a
  focus per project that can change. A person approves every refresh.
- **Scope:** the standard `model-routing.md` (`MRT-001` to `MRT-020`) with the
  skill `s-model-routing`, the bundle data `model-routing.toml`, the schema
  `model-routing-v1.schema.json`, the tool module `models`, and the command
  `model-charts`. Specifications: `standards@v5`,
  `standards-architecture@v6`, `standards-model-routing@v1`.
- **Bounds beyond the interface catalog:** the schema refuses amounts, scores,
  and counts above 10^15, so that every value can be drawn.
- **Tests:** `scripts/tests/test_models.py` follows the journeys M1 to M6 and
  compares messages with the interface catalog of the specification. The page
  was checked in a browser at widths of 360 and 1200 pixels, light and dark:
  no request, no script, and no WCAG A or AA violation found by axe-core. No
  screen reader was used.
- **Open for the release:** journey M7, a real refresh, has not run. It needs
  a project's focus and accesses, and a person's approval.
