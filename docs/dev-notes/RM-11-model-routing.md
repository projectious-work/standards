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
- **Open for the release:** journey M7, a real refresh; see the next entry.

## 2026-12-22 First real refresh (journey M7)

- **Input from the owner:** focus `software`; the models of a Claude Code
  subscription, and for testing GPT-6.3 Astra and GPT-6.2 Sol; no own models,
  no exclusions. Other providers of the base list were left out on that
  instruction.
- **Result:** `models.toml` with six models, six benchmarks, and routes for 7
  of 12 task types. Sonnet 5.6 is the default for coding, debugging, review,
  research, and physics; Opus 5.6 is its fallback, and the default for
  operations and 3D design. Planning, front end, documentation, 2D design, and
  office documents have no route: no usable public score was found.
- **Values left out because of the source's terms (`MRT-008`):** Artificial
  Analysis and the leaderboard of FrontierCode. The FrontierCode scores come
  from Anthropic's own publications.
- **Limits of the evidence:** the scores for review, research, and 3D design
  were measured by Anthropic on its own models. The review score was measured
  with safeguards off. Coding and debugging rest on the same benchmark.
- **Finding 1, token price and task cost differ:** Anthropic's system card
  gives USD 1.28 per FrontierCode task for Opus 5.6 at `low` and USD 1.61 for
  Sonnet 5.6 at `xhigh`, although Sonnet has half the token price. `MRT-012`
  compares token prices, so it cannot see this. Own results (`MRT-020`)
  correct it; a later version could store the published cost of a task.
- **Finding 2, the chart of all task types is empty:** it needs one model and
  level with a score in every covered task type. Real sources publish
  different levels per benchmark. The charts per task type are filled.

## 2026-12-22 Released in v4.1.0

- **Roadmap item:** RM-11, released in v4.1.0 (release commit dcfd05a).
- **Checks on the release commit:** 362 tests, 360 passed, 2 skipped; sample
  repositories upgraded from v3.3.0, v3.4.0, and v4.0.0. The published tag was
  cloned, installed in an empty repository, and checked.

## 2026-12-22 Refresh every two weeks in this repository

- **Decision of the owner:** 30 days are too long here. `models.toml` sets
  `max-age-days = 14`, so the next refresh is due after 2027-01-05.
- **Unchanged:** the default of 30 days for other projects (`MRT-015`).
