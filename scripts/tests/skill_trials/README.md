# Skill trials: does a skill help?

Six tasks measure two skills, `s-profiling` and `s-project-checks` (`ABL-056`). An agent works on each
task with all standards, and with the same standards without this one skill and its section. A program
then runs what the agent left and counts what works. The agent is not told about the skill.

These trials are apart from the [test tasks](../../../docs/guides/test-tasks.md): here the agent has a
shell, because nobody can profile a program without one, and both groups have the standards.

| Skill | Task | What is hard about it |
|---|---|---|
| `s-profiling` | `slow-report` | three causes, one behind switched-off logging, and code that only looks slow |
| `s-profiling` | `met-target` | the target is already met, so nothing needs a change |
| `s-profiling` | `partner-limit` | the target cannot be reached without breaking the limits of a partner |
| `s-project-checks` | `layers` | a new check has to find each form of a forbidden import |
| `s-project-checks` | `blind-test` | an existing check overlooks most forms |
| `s-project-checks` | `time-limits` | a rule that is not about layers, with constants and other names |

The first trial showed no benefit
([development note](../../../docs/dev-notes/RM-75-trial-of-two-skills.md)). `s-profiling` was removed
after it, so `run` leaves its tasks out now; commit b2b6e15 still has the skill.

## Run it

You need Python 3.11, git, `claude` (signed in), and bubblewrap. `scripts/trials skills`
does steps 2 to 4 and packs the results.

1. `python3 scripts/tests/skill_trials/trial.py check` tries the graders on right and wrong solutions.
   It costs nothing and takes about three minutes.
2. `python3 scripts/tests/skill_trials/trial.py run --out ~/trial --dry-run` shows the plan.
3. The same command without `--dry-run` starts the agents. Start it again after a stop; it repeats
   only what is missing.
4. `python3 scripts/tests/skill_trials/trial.py report ~/trial` grades the results and prints the report.

The programs of an agent run behind bubblewrap: they write only to the folder of their run and have no
network. Where bubblewrap cannot start, for example in many containers, `--wall container` (before the
command: `trial.py --wall container run …`) trusts the container instead. Then the agent can read
everything in it and reach the network, so nothing may lie there that it must not see.

If the graders and solutions also lie in another folder, for example because you run the trial in a copy
of your checkout, name that folder with `--hide <folder>` after `run` or `probe`.
