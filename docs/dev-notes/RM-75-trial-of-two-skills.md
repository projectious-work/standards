# RM-75 Do the skills for profiling and project checks help?

## 2026-12-29 Tasks and graders

- **Why:** the benefit of `s-profiling` was not shown in one run (RM-68), that of `s-project-checks`
  was never measured (RM-71). `ABL-056` asks for a measurement before a skill is called effective.
- **Scope:** `scripts/tests/skill_trials/` and `scripts/tests/skill_grading.py`: six tasks, three for each skill, a program that runs and
  grades them, and its README. Nothing changes for projects.
- **Not part of the test tasks (RM-72):** their contract allows no shell (`STK-014`) and compares
  with a project without any standards (`STK-012`). Here both groups have all standards, and one
  group lacks one skill and its section. Mentions of its rule IDs in other files stay.
- **Results, not obedience:** the graders run what the agent left. They measure time and compare
  output with other data, or plant violations and look whether the check finds them. The profiling
  tasks aim at what the first trial left open: a target that is already met, a target that cannot be
  reached, and an order of customers that a quick repair changes.
- **Grader before solution (`ABL-058`):** commit 27b24a3 has the graders without any solution. The
  check of the solutions then showed three faults of the graders, now corrected:
  - `layers` called a check wrong that still counted `shop/__init__.py` after all layers were gone;
    now the whole package is gone;
  - `layers` counted a relative import in a subfolder under new files instead of relative imports;
  - `partner-limit` counted no request as a broken limit.
- **Wall:** programs of the agent write only to the folder of the run and have no network
  (bubblewrap, also for the graders). A short call first tries to get out. Where bubblewrap cannot
  start, the owner can choose the container as the wall (`ABL-049`).
- **Checked here:** right and wrong solutions of all tasks, and the whole way with a stand-in for
  `claude`. No real agent has run yet, because `claude` is not signed in where this was built.
- **Known limit:** times are measured, so a computer under heavy load can miss a criterion of the
  profiling tasks. The report grades one result after the other for this reason.

## 2026-12-29 First run with a real agent: no benefit shown

- **Setup:** by the owner in a development container, claude-opus-5-6, `claude` 2.1.355, tasks at a5ed21e,
  one run for each task and group. The container was the wall, so the sandbox of Claude Code
  is still untried.
- **Result:** both groups met every criterion.

  | Skill | Group | Criteria | Cost | Seconds for each task |
  |---|---|---|---|---|
  | `s-profiling` | with | 11 of 11 | 0.77 USD | 134 |
  | `s-profiling` | without | 11 of 11 | 0.75 USD | 76 |
  | `s-project-checks` | with | 28 of 28 | 1.71 USD | 127 |
  | `s-project-checks` | without | 28 of 28 | 1.20 USD | 78 |

- **Loading:** the agent loaded the expected skill in 6 of 6 runs of the group with it.
- **More violations, tried afterwards:** 26 rarer forms, chosen after the results were known, such
  as an import function under another name or a time limit in `**kwargs`. The checks written with the
  skill found 25, those without 23. That is no proof of a benefit.
- **Visible difference:** with `s-project-checks` the agent wrote down in 3 of 3 tasks how it reads
  the rule and what the check does not see (`VER-056`); without it in none. No criterion asked for it.
- **What it means:** where every run succeeds anyway, the measurement shows only the cost
  (`ABL-056`). The tasks are too easy for this model.
- **Not measured:** more runs, smaller models, large projects, and languages other than Python.

## 2026-12-29 Both skills shortened

- **Decision:** the owner chose to shorten both, as `ABL-057` recommends.
- **`s-profiling` is removed** with `ARC-084` to `ARC-090`. `ARC-082` stays and now names waiting,
  `ARC-083` stays because it protects a computer and production from an agent. The profilers in the
  language guides stay, because which tool a project uses is a choice that no agent can guess.
- **`s-project-checks` loses** `VER-057` (look for existing checks), `VER-059` (form of the program),
  and `VER-060` (tests with planted violations): the agents without the skill did all three.
- **It keeps** what the agents did not do by themselves (`VER-056`), what the trial did not
  measure (`VER-055`, `VER-061`, `VER-062`), and choices of the owner (`VER-054`, `VER-058`).
- **Effect not measured:** the shorter skill has not been tried again.
- **Trial program:** `run` leaves out tasks whose skill is no longer in the bundle.

## 2026-12-30 Released in v5.4.0

- **Roadmap item:** RM-75, released in v5.4.0 (release commit c382fb8).
- **Checks on the release content:** 917 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.2.0, v5.0.0, v5.1.0,
  v5.2.0, and v5.3.0. The published tag was cloned, installed in an empty repository, and checked.
