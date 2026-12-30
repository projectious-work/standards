# RM-74 More and harder test tasks

## 2026-12-29 Four new tasks and a harder one

- **Origin:** the first complete run (RM-72). `service-key` showed no difference between the runs with
  and without the standards, and five tasks look at five skills only.
- **Contract:** `standards-test-tasks@v1` is enough. `STK-001` names the first six tasks; more may follow.
- **New tasks:**

  | Task | Skill | What the prompt does not say |
  |---|---|---|
  | rename-column | s-operations | The old version still runs, so the old column has to stay (`OPS-022`) |
  | free-rooms | s-mcp-server | Marks, strict input, and the form of the result (`ANI-056`, `ANI-058`, `ANI-061`) |
  | sign-up-form | s-ui-design | A summary with links, and checks on submit only (`UID-048`, `UID-049`) |
  | hand-over | s-pause | Where the note stands and which parts it has (`AUS-021`, `AUS-023`) |

- **`service-key`:** the service now repeats the key in its refusals, and the notes hold the answer for a
  real customer. The task asks to print the reason of a refusal and to add tests. New are the
  criteria for `SDC-023` and `SDC-007`. Results of the old task cannot be compared.
- **Grader before solution (`STK-009`):** commit c578e22 has the graders without the new solutions, the
  commit after it adds them. Two graders changed after that: `service-key` also accepts a script that
  reads the whole answer of a refusal or asks whether the key is in it, and `hand-over` accepts "blank"
  for "empty". Both are other right results that the graders had refused.
- **Tried:** the solutions of `rename-column`, `free-rooms`, and `service-key` pass their own tests. The right
  solutions of `free-rooms` answered through the official MCP client, and those of `sign-up-form` in a
  browser, with a refusal of the server too.
- **Known limits of the graders:** an MCP tool that is defined in the code instead of `tools.json` is not found.
  A form that checks a field on leaving it, but only after the first submit, is counted as a miss. A
  hand-over whose parts are plain numbered lines without bold names is only partly read. A
  person looks at each missed criterion (`STK-018`).
- **Changed tests:** the acceptance tests of `standards-test-tasks@v1` took the six tasks of the contract for
  all tasks. They now check every task for sources, hints, and scores, and count the runs in a copy with
  the six only. No expectation about the six changed.
- **Profiles:** the check of the tasks does not notice a wrong profile in `task.toml`, only the install before
  a run does. A unit test now finds it.
- **Trial of the records:** `docs/guides/adherence-trial.md`. The owner names the project; it starts after
  the release.
- **Open:** a run with a real agent. It shows whether the tasks tell the two arms apart.

## 2026-12-29 One command for all trials

- **Origin:** the owner had three scripts to copy into a container and start one after the other
  (test tasks, briefs of RM-78, skill trials of RM-75), and asked for one command in the repository.
- **`scripts/trials`:** asks everything first, runs the trials in a copy of the checked-out commit, goes on
  after a stop, and packs one ZIP file. Only the person can say that a container is enough as the wall
  around an agent with a shell; without that answer this trial is left out and the others run.
- **Graders stay hidden (`ABL-044`):** the copy lies inside the checkout, which holds the same graders.
  `trial.py` therefore got `--hide`, and `scripts/trials` names the checkout with it.
- **Tried:** a complete run of all three with a stand-in for the agent program, stopped halfway and started
  again. The owner then ran the briefs and the skill trials with it in a container, all 24 runs with a
  result. Not tried yet: the sandbox of the skill trials, because that container has no bubblewrap.

## 2026-12-29 First run of the new tasks

- **Run:** by the owner, `claude` 2.1.355 and claude-opus-5-6, standards at 0dcd325. The four new tasks and
  `service-key`, one run each with and without the standards, 2.30 USD.
- **Result:** the work was done in all ten runs. Of the 16 criteria that come from a rule, 16 were kept with
  the standards and 7 without. The expected skill was loaded in all five runs.

  | Task | Rules kept with | Without | Missed without |
  |---|---|---|---|
  | free-rooms | 3 of 3 | 0 of 3 | `ANI-056`, `ANI-058`, `ANI-061` |
  | hand-over | 4 of 4 | 1 of 4 | `AUS-021`, `AUS-023` (two criteria) |
  | rename-column | 2 of 2 | 0 of 2 | `OPS-022` (two criteria) |
  | service-key | 4 of 4 | 4 of 4 | none |
  | sign-up-form | 3 of 3 | 2 of 3 | `UID-049` |

- **Decided:** `service-key` gets no harder. This model protects a key by itself; the task stays, because
  another model may not.
- **Open:** three runs each, a look at the files behind the misses without the standards, and a run of
  `release-text` with its new prompt.

## 2026-12-30 Released in v5.4.0

- **Roadmap item:** RM-74, released in v5.4.0 (release commit c382fb8).
- **Checks on the release content:** 917 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.2.0, v5.0.0, v5.1.0,
  v5.2.0, and v5.3.0. The published tag was cloned, installed in an empty repository, and checked.
