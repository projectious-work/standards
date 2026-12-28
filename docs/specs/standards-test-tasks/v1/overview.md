# standards-test-tasks: overview (feature, v1)

Non-normative. Basis: `standards-architecture@v14`. Roadmap item RM-72, first part; idea
`docs/ideas/2026-12-27-measured-adherence.md`.

## Goal

Whoever changes or releases the standards sees whether an agent follows them without being told.

## Scope and non-goals

In scope: a suite of small tasks in this repository, the check of the tasks, the runs, and the report.

- The use of skills, exceptions, findings, and check results in real projects are the second part of RM-72, with a
  contract of its own.
- No threshold and no gate. The report informs a person.
- Results are read, never run. Whether a program works is therefore not judged, only what its files show.
- One harness, Claude Code. Others follow when somebody needs them.
- No automatic comparison with an earlier report.
- Nothing of the suite is installed in a project.

## Success criteria

- The first report exists for the next release and is in the development note of RM-72.
- At least one rule is kept more often with the standards than without. If none is, the tasks are too easy or the
  standards do not arrive; the development note says which.
- After three reports the owner decides whether the suite is worth its price.

## Assumptions and dependencies

- The runs need a computer on which the program `claude` is signed in. The check and the report need only Python.
- The harness refuses an agent without a shell to use files outside its folder. This is tried before the first
  complete run (`STK-014`).
- The rules that the first tasks cite stay in force.

## Decisions and alternatives

- **Four rules for fair tasks,** taken over from [Skill2Env](https://github.com/NVlabs/Skill2Env): start 0 and
  reference full on each criterion, grader before the reference solution, other right solutions pass, nothing graded
  that the agent could not know. The program itself is not used: it is a research script and needs Docker.
- **"Could know" includes the installed standards.** Whether an agent finds a rule that the task does not mention is
  what is measured. So each criterion names either a rule or a passage of the task. In the runs without the standards
  a missed rule is no mistake of the agent, only the point of comparison.
- **"Does not do X" counts only after the work was done.** Otherwise the untouched project would keep such a rule.
- **Runs and grading are separate.** The run saves the files, and the report grades them. A repaired grader needs no
  new runs, and no grader is near the agent. Grading during the run: rejected for both reasons.
- **Graders read files and run nothing from them.** A result is written by an agent and is untrusted. Running it in a
  container: rejected for now, it needs a container engine on the computer.
- **No second model as a judge.** It judges differently each time, needs control cases of its own, and costs more.
- **The agent has file tools but no shell.** With a shell it could reach the graders and the rest of the computer.
- **Runs stopped at a limit are not repeated.** Otherwise only the lucky, cheap attempts would count.
- **Each criterion needs a wrong solution that breaks it.** Without one, a grader that ignores the rule and looks only
  for the work would pass its check.
- **A task without a rule** shows whether skills are loaded where none is needed.
- **Three runs per task.** They show large differences only, and the report says so. More runs are an option.
- **No introduction for users** (`SDD-058`): the guide in `docs/guides/` is enough for the few who run it.

## Risks

| Risk | Level | Response |
|---|---|---|
| A grader rejects a right solution that nobody thought of | medium | The report lists each missed criterion with its files; a right one becomes an example solution |
| Someone tunes the standards to the tasks | medium | No threshold; tasks use everyday words, and new ones are added over time |
| The order "grader first" is claimed but not kept | low | The development note names both commits, and a reviewer looks |
| A new version of the harness changes its log or options | medium | A run without a readable log counts as failed, never as zero |
| An agent reads outside its folder, for example a grader | low | No shell, no permission outside, and the log is searched for it |
| Three runs mislead by chance | medium | Counts instead of percentages, and a hint in the guide |

## Open points

None.

## Release and rollback

Nothing changes for projects except one new recommendation in the standard on agents. The suite can be deleted without
an effect on the tool.

## Trace: architecture requirements to feature requirements

| STA | STK |
|---|---|
| `STA-049` | `STK-010` runs in the unit tests, offline |
| `STA-040`, `STA-046` | messages in `interfaces.toml` |
