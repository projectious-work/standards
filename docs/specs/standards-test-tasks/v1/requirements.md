# standards-test-tasks: requirements (feature, v1)

Normative, *EARS* style. IDs `STK-NNN` are unique in this slug, never reused. Basis: `standards-architecture@v14`
(`STA-NNN`). Terms: **task** = a folder under `scripts/tests/tasks/`; **start** = the invented project that the agent
gets; **criterion** = one statement about the result that is met or not; **grader** = the program of a task that decides
its criteria; **solution** = an example of a result; **arm** = `with` or `without` the standards; **result** = the files
after a run. `interfaces.toml` holds the formats, commands, tasks, and messages; this file cites their `id`s.

## Tasks

- **STK-001** The suite SHALL hold the tasks of `tasks`: five that each cite rules of other standards than the rest,
  and one that needs no rule and no skill. Each of the five SHALL have at least three criteria, two of them with a rule.
- **STK-002** A task SHALL have the files and keys of `task`. All its content SHALL be invented.
- **STK-003** Each criterion SHALL name exactly one source: `rule`, a rule ID that is in force and stands in one of the
  standards that the task lists, or `from`, a passage that stands word for word in the prompt or in a file of the start.
- **STK-004** Neither the prompt nor the start SHALL contain a skill name of the bundle, a rule ID, or a file name of a
  standard, nor SHALL they mention that a test takes place.
- **STK-005** A grader SHALL print `grade`: for each criterion `true` or `false`. It SHALL only read the folder it is
  given, SHALL run and import nothing from it, and SHALL give the same answer for the same files.
- **STK-006** A criterion that forbids something SHALL be met only if the work that the prompt asks for was done.

## Check of the tasks

- **STK-007** `check` SHALL grade the start and each solution of a task, and SHALL report `task.score` unless
  - the start meets no criterion;
  - the reference solution meets every criterion;
  - every solution in `other` meets every criterion; there SHALL be at least one, and it SHALL differ from the
    reference in more than names and spaces, which a reviewer judges; and
  - every solution in `wrong` misses exactly the criteria that `misses` names for it; there SHALL be at least one.
- **STK-008** `check` SHALL report a task that breaks `STK-002`, `STK-003`, or `STK-004` (`task.form`, `task.source`,
  `task.hint`), and a grader that breaks `STK-005`, as far as its answer shows it, or that needs more than 20 seconds
  (`task.grader`).
- **STK-009** The grader of a task SHALL be finished before its reference solution is written. If the grader changes
  later, the reason SHALL be recorded. The development note SHALL name both commits.
- **STK-010** `check` SHALL report all problems in one run, start no agent, and open no connection. It SHALL be part of
  the unit tests.

## Runs

- **STK-011** `run --out <folder>` SHALL start the agent program for each task three times in each arm, and for the task
  without rules in the arm `with` only. `--runs`, `--task`, `--model`, `--budget`, and `--parallel` SHALL change this as
  `run` states. The default model SHALL be `agents.models.default` of `standards.toml`.
- **STK-012** Each run SHALL have a new folder outside the repository with a copy of the start. In the arm `with` the
  script SHALL also install the standards of the present commit there, with the settings of the task, and a `CLAUDE.md`
  that only names `AGENTS.md`. Nothing else SHALL differ between the arms. The work tree SHALL be clean (`run.state`).
- **STK-013** Before the first run, the script SHALL do the check of the tasks and stop at an error. It SHALL print the
  number of runs and the highest possible cost. With `--dry-run` it SHALL stop there.
- **STK-014** The agent SHALL get the tools to read, write, and search files and to load skills, and no other: no shell,
  no network tool, no MCP server, and no settings of the user. Each run SHALL have a limit for its cost and its time.
- **STK-015** For each finished run the script SHALL save `run-record` and the files of the result. Of the log of the
  agent program it SHALL keep only the values of `run-record`. It SHALL copy regular files only, at most 200 with at
  most 1,000,000 bytes each, and follow no link; the record SHALL say if something was left out.
- **STK-016** A run without a result, for example because of the sign-in, a limit, a log that cannot be read, or an arm
  in which the skills are offered or missing against the plan, SHALL be reported as `run.failed` and SHALL NOT count as
  missed criteria. The same command SHALL repeat only the runs that have no record yet.
- **STK-017** If records in the folder belong to another commit, model, or content of a task, `run` and `report` SHALL
  report `run.mixed`.

## Report

- **STK-018** `report <folder>` SHALL grade the saved results with the present graders and print `report` as Markdown:
  for each criterion the number of runs that met it in each arm, for each task the expected skill and the number of runs
  that loaded it, the sums, the cost, the runs without a result, and each missed criterion of the arm `with` with the
  place of its files. It SHALL change no file.
- **STK-019** The report SHALL give counts and no verdict, and its exit status SHALL NOT depend on them.

## Rule and guide

- **STK-020** The standard `agent-building.md` SHALL recommend, for every repository that tests agents with tasks, the
  four rules of `STK-003`, `STK-007`, and `STK-009`: nothing is met at the start and everything by the reference
  solution, on each criterion; the grader comes before the reference solution; other right solutions pass; only what
  follows from the task or its files, installed rules included, is graded.
- **STK-021** A guide in `docs/guides/` SHALL say how to add a task and how to run the suite, and SHALL recommend a run
  before each minor or major release and before a new default model. A missing report SHALL NOT stop a release.

## Quality

- **STK-022** Performance efficiency: a `check` of all tasks SHALL need at most 60 seconds, measured on the computer of the
  owner.
- Usability: each message names the task, the solution or criterion, and the fix (`STA-046`).

## Security and data

- **Surfaces and trust boundaries:** the results of an agent are untrusted. They are read and never run (`STK-005`), and
  names and texts from them are printed on one line without control characters.
- **Isolation:** the agent has no shell and no network tool, and its harness keeps it in its folder (`STK-014`). Graders
  and solutions are not in that folder, and the prompt does not name them (`ABL-044`).
- **STRIDE:** spoofing: a result can claim success; only its files count. Tampering: records of another state are refused
  (`STK-017`). Repudiation: the record names commit, model, and version of the agent program. Information disclosure: the
  log can name the account, so only chosen values are kept (`STK-015`). Denial of service: limits for cost, time, and
  size. Elevation of privilege: nothing from a result is run.
- **Data:** invented projects only, sent to the model service that the caller already uses. Results stay in the folder of
  the caller. No personal data.
- **Secrets:** the script reads none; the agent program uses its own sign-in. The key in the task `service-key` is
  invented and marked as such in its `task.toml`.
- **Cryptography:** SHA-256 only, to tell whether a task has changed.
