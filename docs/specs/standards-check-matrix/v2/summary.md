# A change can no longer switch off its own checks in the table

## In short

A table in each project says which checks a merge needs. Until now a change could switch off a check in that table and be
merged without it. Now the table of the branch that it goes to counts too, and the stronger value wins.

## What changes

| Topic | Before | After |
|---|---|---|
| A branch switches off a check | It is not asked for in the same change | It still has to pass there, and the output names it |
| A branch removes the whole table | No check is asked for | The checks of the target branch are due |
| A branch makes a check stronger | Counts at once | As before |
| The five steps, the eleven checks, and their defaults | In the table | As before |

## What it looks like

![A branch switches off a check](design/target.txt)

![A proof is checked](design/proof.txt)

![From the change to the release](diagrams/flow.toml)

## What you decide

| Point | What it means |
|---|---|
| Weakening stays possible | A project may still change its table. The change that does so passes the old checks once more. After your approval, the new values hold for the changes that follow. |
| If the check itself is broken | You can let it be skipped once, with a reason and a name, as before. |
| Projects have to add one option | The program that starts the checks passes the name of the target branch. New projects from the templates have it. |
| Release tags stay as they are | They look at the proof of the release, without a comparison. If a release branch removed the table and nobody checked its merge with the new option, the tag would be set without a proof. |
| Accepted risk: a broken target | If the settings of the target branch cannot be read, nothing is compared, so that a repair can be merged. The output says so. |
| Accepted risk: the program itself | The comparison looks at the table, not at the program that runs the checks. A change that makes this program check less is not stopped here. The command for reviews names it as a place that needs an answer. |
| Accepted risk: the first table | A project that adds its first table may choose fewer checks than the default. Only its own values count. |
| Accepted risk: the option is missing | Without the name of the target branch, nothing is compared. The output says so. |
| Accepted risk: the defaults | A change of the default table inside the standards themselves is not compared. It is reviewed like any other file. |
| Open decisions | None. |

## Promises

| Promise | Kept by |
|---|---|
| With the new option, a check that the table of the target branch asks for stays due in the change that switches it off. | `STP-025` |
| Each weaker value is named, also when the proof is accepted. | `STP-026` |
| Without the new option, the same checks are due as before. The output says that nothing was compared. | `STP-007`, `STP-028` |
| A proof for other files does not count. | `STP-012` |
| The tool never runs programs of a project. | `STP-006` |

## The contract in prose

Each project can choose which checks run before a push, a merge, and a release. The choice stands in a file of the project,
so a change can edit it like any other file. That is wanted: a project has to be able to change its mind.

But there was a gap. The tool read the choice from the change itself. Whoever switched off the linter in a branch did not
have to run the linter for that branch. The proof was complete, because the check was no longer asked for. Only a small core,
the search for credentials and the tests, was protected.

Now the tool can be told where the change goes. It then reads both tables, the one of the change and the one of the target
branch, and takes the stronger value for each check. If the target says "always" and the change says "never", the check is due.
The tool says so in one line, when it lists the checks and when it accepts the proof. So the person who approves sees it
without reading the settings.

After the merge, the new value holds. The next change no longer needs the check. In this way a weaker rule is a decision
that somebody has seen, not a side effect.

A change that makes the checks stronger needs nothing special. A project that has no table yet can add its first one,
and only that one counts. Everything else, the steps, the checks, the proof, and the way to skip a check once, stays as it
was.
