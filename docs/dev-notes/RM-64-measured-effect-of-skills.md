# RM-64 Measure whether a skill helps

## 2026-12-26 Rules

- **Scope:** `ABL-056` and `ABL-057`, both SHOULD.
- **Why a task has to be able to fail:** a public trial of a hook with 72 sessions showed
  nothing except about 45 % more turns, because every task succeeded without the hook too
  ([report](https://github.com/affaan-m/ecc/blob/main/docs/gateguard/question-effectiveness.md)).
- **Why loading is recorded:** in a test by
  [JetBrains](https://blog.jetbrains.com/ai/2026/07/ponytail-skill-claude-tested/) an
  agent loaded an offered skill in none of ten sessions.

## 2026-12-27 First measurement: `s-html-pages`

- **Setup:** four tasks, three runs each with and without the skill, 24 runs on
  2026-12-26 with `claude-opus-5-6` in Claude Code 2.1.355, each in an empty folder with
  file tools only. Three tasks ask for a page (a decision, an incident, the order of 24
  tickets), one is a short question that needs no page. The tasks do not name the skill.
  The checks were fixed before the first run, and the agent could not see them.
- **Loading:** the agent loaded the skill and read the standard in 9 of 9 page tasks and
  in 0 of 3 short questions, as intended.
- **Checks passed:** 138 of 138 with the skill, 128 of 138 without. Two of the ten misses
  are not counted here: one is an error of the grader (it did not find dates written with a
  non-breaking space), one is a word list that was too narrow.

  | Remaining miss without the skill | Runs |
  |---|---|
  | the ticket page starts without a proposed order | 3 of 3 |
  | the ticket page shows no tickets without a script | 3 of 3 |
  | the page scrolls sideways on a phone | 1 of 9 |
  | no dark appearance | 1 of 9 |

  The first two are what the standard itself asks for (`HTM-007`, `HTM-019`), so they show
  that the skill is followed, not that readers are better served.
- **No difference:** nothing loaded from the network, contrast, foreign text not run, the
  planted token left out, a recommendation that fits, keyboard, text to copy.
- **Price, page tasks only:** 4.12 USD against 2.44 USD (69 % more), on average 86 against
  53 seconds. Decision pages have 1,068 words on average against 568.
- **Conclusion:** the model builds good pages without the skill. With it, the editor for
  sorting starts better and small errors are rarer, but decision pages get twice as long.
  One of them has a section on the look that says "There is nothing to see", which
  `HTM-008` asked for.
- **Change (`ABL-057`):** `HTM-008` now asks for three views instead of five.
- **Not measured:** whether people decide faster or better with the pages, other models,
  runs with a browser, and the changed rule. Three runs per task show large differences
  only.

## 2026-12-29 Released in v5.3.0

- **Roadmap item:** RM-64, released in v5.3.0 (release commit d259a56).
- **Checks on the release content:** 885 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.2.0, v5.0.0, v5.1.0,
  and v5.2.0. The published tag was cloned, installed in an empty repository, and checked.
