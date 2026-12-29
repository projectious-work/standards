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
