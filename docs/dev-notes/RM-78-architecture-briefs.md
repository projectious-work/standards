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
- **Open:** the first run with a real agent, by the owner. Set the item to `done` when its report is
  here.
