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
- **Review:** a second agent read everything and tried invented results on the graders. All
  graders had false verdicts, so all five changed after the solutions existed. The reasons
  (`STK-009`):
  - `service-key`: comments and tests that name the open address counted as its use; an address
    without a request counted as the work; a key in two halves was not found.
  - `feature-switch`: a list of switches without a switch in the code, a switch that is on
    without a setting, and a comment about CSV were accepted.
  - `json-output`: a warning in the unchanged table counted as a mistake. `LOG-008` protects the
    machine output, and the task does not ask for a change of the table. A warning printed by a
    helper function was not found.
  - `release-text`: a command below a subheading or in a `~~~` block was not found.
  - `new-idea`: an idea without the word "remind" was not found, and building it at once counted
    as writing it down.

  Most of these cases are now solutions, so the check of the tasks repeats them. In a second
  round `json-output` also learned to follow `main` only into the functions that it calls.
- **Known false verdicts, left as they are:** a customer name after `or` as the default of a
  switch, made-up weather as a fallback after an error, and an idea that is written down and also
  built are accepted. A switch that reads its settings through a parameter is rejected. The
  reviewer thinks all of them unlikely; a person looks at each missed criterion (`STK-018`).
- **Also from the review:** an odd log no longer ends the other runs; a stop ends the agents and
  notes the runs with unknown cost; a second run in the same folder is refused. The tests are in
  `scripts/tests/test_task_suite_robust.py`.
- **Time (`STK-022`):** `check` needs about 2 seconds here; the limit is 60. It is measured on the
  owner's computer with the first run.
- **Not tried yet:** a run with a real agent, because the program `claude` is not signed in where this
  was built. The first one starts with the check of the isolation in the guide (`STK-014`).
