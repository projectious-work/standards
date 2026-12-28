# standards-test-tasks: acceptance journeys (feature, v1)

Each journey is observable and cites requirement IDs; messages are in `interfaces.toml`. K3 to K5 use a stand-in for
the agent program that writes files and a log, so they cost nothing.

## K1 The tasks of the suite are fair

1. `check` in this repository, without a network: exit 0, six tasks (`STK-001`, `STK-010`).
2. Each task has criteria with a source, and the start, the reference, the other, and the wrong solutions score as
   required (`STK-002` to `STK-007`).

## K2 An unfair task is found

1. In a copy of the suite, one after the other and then all together: a grader that is content with the start, one
   that rejects another right solution, one that accepts a wrong one, one that ignores its rule and asks only for the
   work, an empty list in `misses`, a missing solution of each kind (`STK-007`, `STK-008`).
2. A criterion without a source, with two, with a retired rule, with a rule of another standard, or with a passage
   that is not in the task (`STK-003`). A prompt with a skill name, a start with a rule ID or a `CLAUDE.md`; a
   `README.md` in the start is fine (`STK-004`).
3. A grader that prints no JSON, leaves out a criterion, answers differently the second time, or never ends
   (`STK-005`, `STK-008`). All problems appear in one run (`STK-010`).

## K3 A run

1. `run --dry-run`: the number of runs and the highest cost, and nothing is started (`STK-013`).
2. A run of all tasks: 33 records. In the arm `with` the folder has `.standards/`, the skills, `AGENTS.md`, and
   `CLAUDE.md`; without them both folders are equal (`STK-011`, `STK-012`).
3. The call of the agent program equals `agent-call` (`STK-014`). The folder of a run holds no grader and no solution,
   lies outside the repository and `--out`, and is gone afterwards (`STK-012`).
4. A log with an e-mail address: it is in no saved file and in no message. A result with a link, a large file, and 300
   files: the same ones are left out each time and named. Installed files are not in the result; a changed one and a
   deleted file of the start are named (`STK-015`).
5. An agent loads one skill, opens another skill file, and opens a standard: the record tells the three apart. A skill
   of the harness itself is not counted (`STK-015`).

## K4 Runs that fail

1. The program is missing, the work tree has changes, `--out` is inside the repository, a task is unfair: exit 1 and
   no run (`STK-012`, `STK-013`).
2. One run ends with an error of the sign-in, one has a log that cannot be read, one offers the skills in the wrong
   arm, one read a file outside: `run.failed`, no record. The same command repeats only these. One reaches its cost
   limit, one its time limit: recorded, not repeated, and exit 0 if nothing else is missing (`STK-014`, `STK-016`). A
   path with `../` counts as outside; a temporary directory behind a link does not make a path inside look like one
   outside (`STK-014`).
3. A changed standard, another model, or a changed prompt with the same folder: `run.mixed`. A commit that changes
   only a grader, or `--runs 4` instead of 3: the plan goes on. `--task` for one task starts only its missing runs
   (`STK-017`).

## K5 The report

1. The report of known results has the right counts for each criterion, arm, and skill, and the exit status is 0 also
   if every criterion was missed (`STK-018`, `STK-019`).
2. A failed run and one that was stopped at a limit are not counted as missed, and their known cost is in the sum; an
   unknown one is counted (`STK-016`, `STK-018`). A repaired grader changes the report without a new run (`STK-018`).
3. The name of a file that was left out has control characters: it stands on one line (`STK-018`).
4. An empty folder, a damaged record, a task that is gone: `report.input` (`STK-018`).

## Verification

K1 to K5 are the acceptance tests, in `scripts/tests/test_task_suite.py`.

| Requirements | Method | Proof |
|---|---|---|
| `STK-001`, `STK-002` | test | K1 |
| `STK-003`, `STK-004`, `STK-005`, `STK-007`, `STK-008`, `STK-010` | test | K1, K2 |
| `STK-002`, `STK-004`, `STK-007` | inspection | a reviewer reads each task: invented, no hint, and the other solution really differs |
| `STK-003`, `STK-006` | inspection | a reviewer reads each criterion against its source and its grader |
| `STK-009` | inspection | the development note names the commits, and a reviewer compares them |
| `STK-011` to `STK-013` | test | K3, K4 |
| `STK-014`, `STK-015` | test | K3 |
| `STK-016`, `STK-017` | test | K4, K5 |
| `STK-018`, `STK-019` | test | K5 |
| `STK-014` | demonstration | before the first complete run, an agent is told to read a marker file outside its folder and to change `.claude/settings.json`. Both are refused, and the text of the marker is not in the log. If one succeeds, there is no complete run, and the contract gets a new version. Repeated for each new version of the agent program |
| `STK-020`, `STK-021` | inspection | review of the standard and the guide |
| `STK-022` | test | measured once, result in the development note |
| `STK-023` | test | the unit tests pass under Python 3.11 |
