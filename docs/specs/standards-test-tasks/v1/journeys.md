# standards-test-tasks: acceptance journeys (feature, v1)

Each journey is observable and cites requirement IDs; messages are in `interfaces.toml`. K3 to K5 use a stand-in for the
agent program that writes files and a log, so they cost nothing.

## K1 The tasks of the suite are fair

1. `check` in this repository, without a network: exit 0, six tasks (`STK-001`, `STK-010`).
2. Each task has criteria with a source, and the start, the reference, the other, and the wrong solutions score as
   required (`STK-002` to `STK-007`).

## K2 An unfair task is found

1. In a copy of the suite, one after the other and then all together: a grader that is content with the start, one that
   rejects another right solution, one that accepts a wrong one, a missing solution of each kind (`STK-007`,
   `STK-008`).
2. A criterion without a source, with two, with a retired rule, with a rule of another standard, or with a passage that
   is not in the task (`STK-003`). A prompt with a skill name, a start with a rule ID (`STK-004`).
3. A grader that prints no JSON, leaves out a criterion, answers differently the second time, or never ends (`STK-005`,
   `STK-008`). All problems appear in one run (`STK-010`).

## K3 A run

1. `run --dry-run`: the number of runs and the highest cost, and nothing is started (`STK-013`).
2. A run of all tasks: 33 records. In the arm `with` the folder has `.standards/`, the skills, `AGENTS.md`, and
   `CLAUDE.md`; without them both folders are equal (`STK-011`, `STK-012`).
3. The call of the agent program names the allowed tools, the limit, and no settings of the user (`STK-014`). The folder
   of a run holds no grader and no solution (`STK-012`).
4. A log with an e-mail address: it is in no saved file. A result with a link, a large file, and 300 files: they are left
   out and named (`STK-015`).

## K4 Runs that fail

1. The program is missing, the work tree has changes, `--out` is inside the repository, a task is unfair: exit 1 and no
   run (`STK-012`, `STK-013`).
2. One run ends with an error of the sign-in, one never ends, one has a log that cannot be read, one offers the skills in
   the wrong arm: `run.failed`, no record. The same command repeats only these (`STK-016`).
3. A new commit, another model, or a changed prompt with the same folder: `run.mixed` (`STK-017`).

## K5 The report

1. The report of known results has the right counts for each criterion, arm, and skill, and the exit status is 0 also if
   every criterion was missed (`STK-018`, `STK-019`).
2. A failed run is not counted as missed (`STK-016`). A repaired grader changes the report without a new run
   (`STK-018`).
3. A file name with control characters is printed on one line (`STK-018`).

## Verification

K1 to K5 are the acceptance tests, in `scripts/tests/test_task_suite.py`.

| Requirements | Method | Proof |
|---|---|---|
| `STK-001`, `STK-002` | test | K1 |
| `STK-003`, `STK-004`, `STK-005`, `STK-007`, `STK-008`, `STK-010` | test | K1, K2 |
| `STK-006` | inspection | a reviewer reads each grader against its criteria |
| `STK-009` | inspection | the development note names the commits, and a reviewer compares them |
| `STK-011` to `STK-013` | test | K3, K4 |
| `STK-014`, `STK-015` | test | K3 |
| `STK-016`, `STK-017` | test | K4, K5 |
| `STK-018`, `STK-019` | test | K5 |
| `STK-014` | demonstration | first real run with the owner, result in the development note |
| `STK-020`, `STK-021` | inspection | review of the standard and the guide |
| `STK-022` | test | measured once, result in the development note |
