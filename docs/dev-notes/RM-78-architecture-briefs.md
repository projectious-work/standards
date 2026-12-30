# RM-78 Test cases for the advice on architecture styles

## 2026-12-29 Six briefs in the suite of test tasks

- **Origin:** `docs/ideas/2026-12-13-architecture-katas.md`, adopted by the owner on 2026-12-29.
- **Scope:** six tasks `scripts/tests/tasks/style-*`, `scripts/tests/style_briefs.py`, which their
  graders share, `test_style_briefs.py`, and a section in `docs/guides/test-tasks.md`. The skill and
  its standard are not changed. Projects receive nothing.
- **Harness:** the suite of RM-72 fits without a change to its program or its contract.
  `standards-test-tasks@v1` names the first six tasks and allows more. Its unit tests expected exactly six tasks;
  they now accept more, and the simulated runs still use only the first six.
- **Two levels:** the runs with an agent cost money and show the whole skill. `test_style_briefs.py`
  costs nothing and shows only the tables: it computes the recommendation for each brief.
- **Expected results:** each brief leaves one clear answer under `ASD-010`. The nearest other style is
  at least 3 fit points behind or over the budget. In `style-lab-results` nothing within the budget
  keeps a fault small, so the grader accepts three styles and asks for openness about the price.
- **Grader before solution (`STK-009`):** 10320b3 has the graders without any solution,
  8febd40 adds the solutions. Two graders changed with the solutions: "from X to Y" named X as
  the choice; and in the review a finding in two sentences of one paragraph was not found.
- **Limits:** the graders read words and numbers, not the quality of the reasons. All example solutions
  come from one author, so a real run may bring right answers that a grader rejects (`STK-018`).
- **Two gaps in the standard, not changed here:**
  - `ASD-010` speaks of the "needed fit", but no rule says how a needed fit is found. In
    `style-lab-results` two people can therefore decide differently.
  - Taken literally, `ASD-010` recommends the simulation core for `style-lab-results`: it has the best
    fit within the budget. Only its note says that it needs a frame budget.

## 2026-12-29 First run with a real agent

- **Run:** by the owner in a development container, with `claude` 2.1.355 and claude-opus-5-6, standards at
  a5ed21e. Six briefs, one run each with and without the standards, 3.62 USD.
- **Result:** 38 of 38 criteria kept with the standards, 16 of 38 without. The skill was loaded in all six
  tasks. The first report said 35 and 15; the four others were right answers that the graders rejected.

  | Brief | With | Without | Missed without the standards |
  |---|---|---|---|
  | style-booking | 6 of 6 | 2 of 6 | budget, fit, record, assumption |
  | style-growth | 7 of 7 | 3 of 7 | budget, fit, record, difference |
  | style-lab-results | 6 of 6 | 2 of 6 | budget, fit, record, overrun |
  | style-marketplace | 6 of 6 | 2 of 6 | budget, fit, record, governance |
  | style-meter-import | 6 of 6 | 2 of 6 | budget, fit, record, no-extras |
  | style-review | 7 of 7 | 5 of 7 | broker-gap, form |

- **What it says:** the style itself was right in all five decisions with and without the standards. The
  skill changed how the decision is recorded and can be checked, not which one it is. So these briefs
  watch for advice that gets worse; they cannot show that the skill chooses better. Harder briefs
  would be needed for that. The missed criteria without the standards mostly ask for things that only
  the standard defines.
- **Graders changed after the run (`STK-009`):** "go 2 points over" was not seen as an overrun; a table
  with "its own database" and "released alone" not as a check of independence; "does not mention the
  broker" not as a gap; "one application with clear modules" not as a modular monolith. The four results
  are now solutions, the last one as a wrong one, because it has no severities and rules.
- **Limit:** one run for each brief is a first look, not a rate.

## 2026-12-30 Released in v5.4.0

- **Roadmap item:** RM-78, released in v5.4.0 (release commit c382fb8).
- **Checks on the release content:** 917 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.2.0, v5.0.0, v5.1.0,
  v5.2.0, and v5.3.0. The published tag was cloned, installed in an empty repository, and checked.
