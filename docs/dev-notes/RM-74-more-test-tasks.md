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
  again. Not tried yet: the sandbox of the skill trials with the real program.
