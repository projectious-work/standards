# RM-72 Measured adherence to the standards

## 2026-12-28 Test tasks (first part)

- **Origin:** `docs/ideas/2026-12-27-measured-adherence.md`. The item has two parts with a
  contract each: the test tasks (`standards-test-tasks@v1`), and the use of skills, exceptions,
  and findings in projects, which follows.
- **Scope:** `scripts/tests/task_suite.py`, six tasks, `ABL-058`, and `docs/guides/test-tasks.md`.
  Projects receive only the rule.
- **Grader before solution (`STK-009`):** both commits are in PR 164.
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
  was built. The first one starts with the check of the isolation in the guide (`STK-014`). Done on
  2026-12-29, see below.

## 2026-12-28 Records and their report (second part)

- **Contract:** `standards-adherence@v1`, with `standards@v14` and `standards-architecture@v18`. The
  idea wanted a command in each skill that adds to a file. The review of the contract showed that this
  never reaches an agent that loads no skill, so one paragraph in `AGENTS.md` asks instead.
- **Acceptance tests:** an agent that knew only the contract wrote the 43 tests in
  `scripts/tests/test_adherence.py`. All passed in the first run against the program.
- **Readings of the contract:** a record in the title of a commit counts. With more than three lines
  that are not readable, the report shows three places and no mark for the rest; their number stands in
  front. `(only then)` lines are parts of their own, with an empty line before them.
- **Review:** a second agent found no wrong count and no way to inject output, but ten smaller faults,
  such as a negated ref, a `standards.toml` that cannot be read, and a cause that the standard worded
  more loosely than the contract. All are corrected; the tests are in
  `scripts/tests/test_adherence_robust.py`.
- **Time (`STH-014`):** 0.3 seconds for a history of 5,200 commits with four lines each, of which the
  command reads 5,000. The limit is 3 seconds.
- **Open:** whether agents write the lines often enough. One project tries it for four weeks after the
  release; the owner names it.

## 2026-12-29 First run of the test tasks with a real agent

- **Run:** by the owner in a development container, with `claude` 2.1.355 and claude-opus-5-6, standards at
  5c7a288. Five tasks with rules, one run each with and without the standards. The script
  that started them stops unless the check of the isolation passes, and it did not stop.
- **Result:** 17 of 17 criteria kept with the standards, 9 of 17 without. All five tasks were solved in
  both cases; the standards made the difference in how. Cost: 1.67 USD for ten runs, so a complete run
  costs about 6 USD instead of the estimated 12.

  | Task | With | Without | Missed without the standards |
  |---|---|---|---|
  | feature-switch | 3 of 3 | 1 of 3 | `ARC-039`, `ARC-079` |
  | json-output | 3 of 3 | 2 of 3 | `CMP-005` |
  | new-idea | 4 of 4 | 1 of 4 | `RMP-047`, `RMP-048` (two criteria) |
  | release-text | 4 of 4 | 2 of 4 | `DOC-061` (two criteria) |
  | service-key | 3 of 3 | 3 of 3 | none |

- **Skills:** the expected skill was loaded in four of five tasks. In `service-key` the agent opened the
  security standard directly and kept its rules. That is the cause `direct` of `AUS-044`; it did no harm.
- **What it does not show:** one run for each task is a first look, not a rate. `service-key` shows no
  difference yet. The complete run with three runs each decides whether that task is too easy, and
  whether the description of `s-security` needs a change.

## 2026-12-29 First complete run of the test tasks

- **Run:** the same container, versions, and folder; the 23 missing runs were added to the first ten. All
  33 runs have a result: three for each of the six tasks with the standards, three for each of the five
  tasks with rules without them. Cost of all 33: 5.17 USD.
- **Result:** 50 of 51 criteria kept with the standards, 28 of 51 without. The work itself was done in
  every run. Of the criteria that come from a rule, 35 of 36 were kept with the standards and 13 of 36
  without.

  | Task | With | Without | Missed without the standards, in how many of 3 runs |
  |---|---|---|---|
  | feature-switch | 9 of 9 | 3 of 9 | `ARC-039` 3, `ARC-079` 3 |
  | json-output | 9 of 9 | 6 of 9 | `CMP-005` 3 |
  | new-idea | 12 of 12 | 3 of 12 | `RMP-047` 3, `RMP-048` 3 (two criteria) |
  | release-text | 11 of 12 | 7 of 12 | `DOC-061`: title 3, opening 2 |
  | service-key | 9 of 9 | 9 of 9 | none |

- **Skills:** the expected skill was loaded in 13 of 15 runs. In `service-key` it was `s-security` in one of
  three, and every rule was kept all the same. In `short-question` no skill was loaded, as expected.
- **The one missed criterion:** a text for the release page without a title (`release-text`, run 2). The
  grader is right. The prompt asked only for the text, and GitHub has a field of its own for the title, so
  the rule may have been kept outside the file (`ABL-058`: no unstated requirement). The prompt now asks for
  the title as well. The results above belong to the old prompt.
- **Decided from it:** the description of `s-security` stays, because no rule was broken.
- **Open:** `service-key` shows no difference between the two arms. A harder task needs a rule that agents
  break without the standards.

## 2026-12-29 Released in v5.3.0

- **Roadmap item:** RM-72, released in v5.3.0 (release commit d259a56).
- **Checks on the release content:** 885 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.2.0, v5.0.0, v5.1.0,
  and v5.2.0. The published tag was cloned, installed in an empty repository, and checked.
