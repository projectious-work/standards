# Test tasks show whether agents follow the standards

## In short

Agents get the standards, but nobody knows how often they follow them on their own. A set of six small tasks now shows
it: an agent works on each of them with and without the standards, and a program checks the results.

## Key figures

| Figure | What it says |
|---|---|
| 6 tasks | Five for the most common kinds of work, and one that needs no rule |
| 33 runs | Three for each task, with and without the standards |
| About 12 US dollars | Estimated cost of one complete run |
| About 15 minutes | Estimated time of one complete run |

## What changes

| Topic | Before | After |
|---|---|---|
| Do agents follow the standards? | A guess | Counted for each rule, with and without the standards |
| Do agents load the right skill? | Tested with a list to choose from | Seen during real work |
| Is a test task fair? | Up to its author | Checked by a program, without cost |
| Rules for test tasks | One good and one bad example | Four rules, also for other projects |

## What it looks like

![The report](design/report.txt)

![Before a run](design/dry-run.txt)

![From the task to the report](diagrams/flow.toml)

## What you decide

| Point | What it means |
|---|---|
| Cost | About 12 US dollars for each complete run, 33 at most. You start it yourself. |
| When it runs | Recommended before each release with new features and before a new standard model. A missing run stops no release. |
| Where it runs | On your computer, because the agent program is not signed in in the cloud. |
| No target value | The report counts and does not judge. A target would tempt people to write the standards for the test. |
| Accepted limit: programs are not started | The check reads the files of a result. It does not see whether a program works. |
| Accepted risk: chance | Three runs show large differences only. |
| Only one agent program | Claude Code. Others can follow. |
| Second part | The statistics on skills, exceptions, and findings in projects get a contract of their own. |
| Open decisions | None. |

## Costs

| What | Once | Per month | Basis |
|---|---|---|---|
| One complete run | about 12 US dollars | 0 US dollars | 0.46 dollars with and 0.27 dollars without the standards for each run, measured on 26 December 2026 with other tasks |

## Promises

| Promise | Kept by |
|---|---|
| Doing nothing earns no point, and a right solution earns all. | `STK-007` |
| A right solution that differs from the example passes too, as far as it is known. | `STK-007`, `STK-018` |
| Agents are measured only by what they could know. | `STK-003` |
| The highest possible cost is shown before anything starts. | `STK-013` |
| A failed run does not count as a mistake of the agent. | `STK-016` |
| Nothing that an agent wrote is started on your computer. | `STK-005` |

## The contract in prose

The standards reach agents as short guides, called skills, and as a few lines that are always loaded. Whether an agent
uses them during its work was measured only once, for a single skill.

The new suite holds small projects with invented content and an everyday request, such as "write down this idea so that
it is not lost". The request mentions neither a rule nor a skill. One group of agents gets the project with the standards
installed, exactly as a real project has them. The other group gets the same project without them. Afterwards a small
program for each task looks at the files and says which rules were kept.

Such tests easily go wrong, so four rules protect them. The untouched project must fail on every point, and the example
solution must pass on every point. The checking program is written before the example solution, so that it does not
merely describe it. Other right solutions must pass too. And only what an agent could learn from the request, the
project, or the installed standards is checked. A command tests this for all tasks, without an agent and without cost,
each time the standards are tested.

The runs themselves cost money. The script therefore names the number of runs and the highest sum first. Each agent works
in a folder of its own, without a command line, and the checking programs are out of its reach. Interrupted runs can be
continued.

The report shows for each rule how often it was kept with and without the standards. A rule that is kept without them
needs less text. A rule that is missed with them needs a better skill or an automatic check. Missed points are listed with
their files, because the checking program may be wrong, too. What follows from the numbers is decided by a person.
