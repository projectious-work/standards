# standards-test-tasks: requirements (feature, v1)

Normative, *EARS* style. IDs `STK-NNN` are unique in this slug, never reused. Basis: `standards-architecture@v14`
(`STA-NNN`). Terms: **task** = a folder under `scripts/tests/tasks/`; **start** = the invented project that the agent
gets; **criterion** = one statement about the result that is met or not; **grader** = the program of a task that
decides its criteria; **solution** = an example of a result; **arm** = `with` or `without` the standards; **result** =
the files of the start as the agent left them, and the files it added, without those that the script installed.
`interfaces.toml` holds the formats, commands, tasks, and messages; this file cites their `id`s.

## Tasks

- **STK-001** The suite SHALL hold the tasks of `tasks`: five that each cite rules of other standards than the rest,
  and one that needs no rule and no skill. Each of the five SHALL have at least three criteria, two of them with a
  rule, and one with a source in the task that is met as soon as the requested work is done.
- **STK-002** A task SHALL have the files and keys of `task`. All its content SHALL be invented.
- **STK-003** Each criterion SHALL name exactly one source: `rule`, a rule ID that is in force and stands in one of
  the standards that the task lists, or `from`, a passage that stands word for word in the prompt or in a file of the
  start.
- **STK-004** Neither the prompt nor the start SHALL contain a skill name of the bundle, a rule ID, or the name of a
  standard's file except `README.md`. They SHALL NOT mention that a test takes place. The start SHALL contain no
  `.claude`, `.mcp.json`, `.standards`, `.agents`, `CLAUDE.md`, `AGENTS.md`, or `standards.toml`.
- **STK-005** A grader SHALL print `grade`: for each criterion `true` or `false`. It SHALL only read the folder it is
  given, SHALL run and import nothing from it, and SHALL give the same answer for the same files.
- **STK-006** A criterion that forbids something SHALL be met only if the work that the prompt asks for was done.

## Check of the tasks

- **STK-007** `check` SHALL grade the start and each solution of a task, and SHALL report `task.score` unless
  - the start meets no criterion;
  - the reference solution meets every criterion;
  - every solution in `other` meets every criterion; there SHALL be at least one, and it SHALL differ from the
    reference in more than names and spaces;
  - every solution in `wrong` misses exactly the criteria that `misses` names for it, at least one; and
  - each criterion is named in `misses` by at least one wrong solution; for a criterion with a `rule`, by one that
    meets at least one other criterion.
- **STK-008** `check` SHALL report a task that breaks `STK-002`, `STK-003`, or `STK-004` (`task.form`, `task.source`,
  `task.hint`), and a grader that breaks `STK-005`, as far as its answer shows it, or that needs more than 20 seconds
  (`task.grader`).
- **STK-009** The grader of a task SHALL be finished before its reference solution is written. If the grader changes
  later, the reason SHALL be recorded. The development note SHALL name the pull request and both commits in it.
- **STK-010** `check` SHALL report all problems in one run, start no agent, and open no connection. It SHALL be part
  of the unit tests.

## Runs

- **STK-011** `run --out <folder>` SHALL start the agent program for each task three times in each arm, and for the
  task without rules in the arm `with` only. The options of `run` SHALL change this as the catalog states. The default
  model SHALL be `agents.models.default` of `standards.toml`.
- **STK-012** Each run SHALL have a new folder in the temporary directory of the system, not below `--out` and not in
  the repository, and the script SHALL delete it after the run. It SHALL hold a copy of the start. In the arm `with`
  the script SHALL also write `standards.toml` from the settings of the task and a `CLAUDE.md` with the one line
  `@AGENTS.md`, and install the standards of the present commit with `install <folder> --allow-unreleased`. Nothing
  else SHALL differ between the arms. The work tree SHALL be clean (`run.state`).
- **STK-013** Before the first run, the script SHALL do the check of the tasks and stop at an error. It SHALL print
  the number of runs that are missing, their highest possible cost, and what the folder has cost so far. With
  `--dry-run` it SHALL stop there, and SHALL then not need the agent program.
- **STK-014** The agent program SHALL be called as `agent-call` states: tools to read, write, and search files and to
  load skills, and no other; no shell, no network tool, no MCP server, no settings of the user; a limit for cost and
  time. If the log shows a successful access of a file tool outside the folder of the run, the run SHALL have no
  result (`left its folder`). Paths SHALL be taken from `file_path`, `path`, and an absolute or `..` `pattern` of
  Glob, made absolute against the folder of the run, and compared after links are resolved on both sides; a call
  without a path is inside.
- **STK-015** For each run that ended with success or at a limit the script SHALL save `run-record` and the result. Of
  the log it SHALL keep only the values that `log-values` names. It SHALL copy regular files only, in the order of
  their paths, at most 200 with at most 1,000,000 bytes each, and follow no link. The record SHALL name what was left
  out, which files of the start were deleted, and which installed files were changed. `record.json` SHALL be written
  last; a folder without it SHALL be replaced.
- **STK-016** A run that reaches its limit for cost or time SHALL be recorded with this ending and its files, SHALL be
  counted apart, not graded, and SHALL NOT be repeated. A run without a result for another reason SHALL be reported as
  `run.failed` with a cause from the list there, never with text of the log, and stored as `failure`. The same command
  SHALL repeat only these. Neither kind SHALL count as missed criteria. An access outside the folder and skills in the
  wrong arm SHALL take precedence over a limit.
- **STK-017** `run` SHALL write `plan` and SHALL report `run.mixed` if the folder has a plan for other standards,
  another model or limit, or another content of a task; more tasks or more runs SHALL extend the plan. A plan SHALL
  never shrink; `run` SHALL start only the missing runs of the tasks and numbers that were asked for. `report` SHALL
  report `run.mixed` if a task has changed since. A commit that changes only graders or solutions SHALL NOT be a
  difference.

## Report

- **STK-018** `report <folder>` SHALL grade the saved results with the present graders and print `report` as Markdown:
  for each criterion the number of graded runs that met it in each arm; for each task the expected skill, the number
  of runs that loaded it, and the number that opened one of its standards; the sums; the cost, with failed runs; the
  planned runs that were stopped at a limit or have no result; each run with files that were left out; and each missed
  criterion of the arm `with` with the place of its files. If the cost of an attempt is unknown, each sum of costs,
  also in `STK-013`, SHALL say `at least` and the number of such attempts. The head SHALL name every version of the
  agent program and every model that the records name. It SHALL change no file. A folder without a plan, a damaged
  record, and a task that no longer exists SHALL be `report.input`.
- **STK-019** The report SHALL give counts and no verdict, and its exit status SHALL NOT depend on them.

## Rule and guide

- **STK-020** The standard `agent-building.md` SHALL recommend, for every repository that tests agents with tasks, the
  four rules of `STK-003`, `STK-007`, and `STK-009`: nothing is met at the start and everything by the reference
  solution, on each criterion; the grader comes before the reference solution; other right solutions pass; only what
  follows from the task or its files, installed rules included, is graded.
- **STK-021** A guide in `docs/guides/` SHALL say how to add a task and how to run the suite, SHALL say that personal
  data is removed from a result before it becomes a solution, and SHALL recommend a run before each minor or major
  release and before a new default model. A missing report SHALL NOT stop a release.

## Quality

- **STK-022** Performance efficiency: a `check` of all tasks SHALL need at most 60 seconds, measured on the computer
  of the owner.
- **STK-023** Portability: script and graders SHALL need only Python 3.11 with its standard library, git, and for
  `run` the agent program.
- Usability: each message names the task, the solution or criterion, and the fix (`STA-046`).

## Security and data

- **Surfaces and trust boundaries:** the results of an agent are untrusted. They are read and never run (`STK-005`),
  and names and texts from them are printed on one line without control characters.
- **Isolation:** the agent has no shell and no network tool. Its harness allows file tools outside the folder only
  after a question, which nobody answers; the script also looks for such an access in the log (`STK-014`). Graders and
  solutions are not in the folder (`ABL-044`). The stricter mode of the harness (`--restricted`) cannot be used: it
  does not load the skills of a project.
- **STRIDE:** spoofing: a result can claim success; only its files count. Tampering: records of another state are
  refused (`STK-017`). Repudiation: the record names commit, model, and version of the agent program. Information
  disclosure: the log can name the account, so only chosen values are kept (`STK-015`). Denial of service: limits for
  cost, time, and size. Elevation of privilege: nothing from a result is run.
- **Data:** invented projects only, sent to the model service that the caller already uses. Results stay in the folder
  of the caller. The script stores no account data. An agent could still write a name into a result, so the guide says
  to look through a result before it becomes a solution of the suite (`STK-021`).
- **Secrets:** the script reads none; the agent program uses its own sign-in. The key in the task `service-key` is
  invented and marked as such in its `task.toml`.
- **Cryptography:** SHA-256 only, to tell whether a task has changed.
