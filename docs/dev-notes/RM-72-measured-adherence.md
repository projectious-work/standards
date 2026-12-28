# RM-72 Measured adherence to the standards

## 2026-12-28 Test tasks (first part)

- **Origin:** `docs/ideas/2026-12-27-measured-adherence.md`. The item has two parts with a
  contract each: the test tasks (`standards-test-tasks@v1`), and the use of skills, exceptions,
  and findings in projects, which follows.
- **Scope:** `scripts/tests/task_suite.py`, six tasks, `ABL-058`, and `docs/guides/test-tasks.md`.
  Projects receive only the rule.
- **Grader before solution (`STK-009`):** both commits are in the pull request of this change.
  c123ece has the graders without any solution, 2fc5205 adds the solutions.
- **Acceptance tests:** an agent that knew only the contract wrote the 28 tests. In the first run 26
  passed. The two others showed that the program stored the number of runs for each arm instead of
  one number for each task, as the contract says; the program was corrected, not the tests.
- **Not tried yet:** a run with a real agent, because the program `claude` is not signed in where this
  was built. The first one starts with the check of the isolation in the guide (`STK-014`).
