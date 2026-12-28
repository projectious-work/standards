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

## Options with pros and cons

The question was how a result is judged.

### Read the files only (recommended)

A small program for each task looks at the files that the agent left.

- For: Nothing that an agent wrote is started on your computer
- For: Needs nothing but Python
- Against: Does not see whether a program works
- Against: Some rules cannot be tested this way
- Safety: high
- Effort: medium

### Run the result in a container

The program of the agent is started in a closed environment and tried out.

- For: Shows whether a program works
- For: Fewer right solutions are rejected by mistake
- Against: Needs a container program on every computer that runs the suite
- Against: Errors of the environment look like errors of the agent
- Safety: medium
- Effort: high

### Let a second model judge

Another model reads the result and gives points.

- For: Can judge texts and design
- Against: Judges differently each time
- Against: Needs a check of its own and costs more
- Safety: high
- Effort: medium

## What you decide

| Point | What it means |
|---|---|
| Cost | About 12 US dollars for each complete run, 33 at most with the default settings. Failed attempts that are repeated cost extra. |
| Where and when | You start it on your computer, because the agent program is not signed in in the cloud. Recommended before releases with new features and before a new standard model. A missing run stops no release. |
| No target value | The report counts and does not judge. A target would tempt people to write the standards for the test. |
| Accepted limit | The check does not see whether a program works. Starting the results in a container and a second model as judge were rejected. |
| Accepted risk: chance | Three runs show only large differences. |
| Accepted risk: a right solution is rejected | The report shows where to look. |
| Accepted risk: other files | The agent program refuses other folders, and the script drops a run that got around it. A stricter mode exists, but it does not load skills. |
| No foreign tool | The four rules come from a research project of NVIDIA; its program is not used. |
| Only Claude Code | Others can follow. |
| Second part | Statistics from real projects get a contract of their own. |
| Open decisions | None. |

## Data

| Data | Kept for | About people |
|---|---|---|
| Files that the agent wrote in invented projects | Until you delete the folder | No. An agent could invent or insert a name, so look before you publish a result |
| Skills loaded, cost, duration, and version | Until you delete the folder | No |

## What you or others have to do

| Who | What to do |
|---|---|
| You | Start the first run on your computer and send the report. Delete the folder when you no longer need it. |
| Projects | Nothing |

## Costs

| What | Once | Per month | Basis |
|---|---|---|---|
| One complete run | about 12 US dollars | 0 US dollars | 0.46 dollars with and 0.27 dollars without the standards for each run, measured on 26 December 2026 with other tasks. With one release a month it is about 12 US dollars a month |

## Promises

| Promise | Kept by |
|---|---|
| Doing nothing earns no point, and a right solution earns all. | `STK-007` |
| A right solution that differs from the example passes too, as far as it is known. | `STK-007`, `STK-018` |
| Each point that is checked names the rule or the passage of the request that it comes from. | `STK-003` |
| A checking program that overlooks a broken rule is found. | `STK-007` |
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
in a folder of its own, without a command line. The checking programs are not in that folder, and the agent program refuses
access to others. Interrupted runs can be
continued.

The report shows for each rule how often it was kept with and without the standards. A rule that is kept without them
needs less text. A rule that is missed with them needs a better skill or an automatic check. Missed points are listed with
their files, because the checking program may be wrong, too. What follows from the numbers is decided by a person.
