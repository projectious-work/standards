# A project sees whether the standards arrive

## In short

Projects install the standards, but nobody sees whether agents use them. Where a project switches it on, agents add a
few short lines to the message of a merge, and a command counts them: which skills were used or missed, and which
rules were broken.

## What changes

| Topic | Before | After |
|---|---|---|
| Which skills are used | Unknown | A line for each skill, counted over many changes |
| Skills that would have helped | Nobody asks | The agent looks back before the merge and names the cause |
| Broken rules | Repaired and forgotten | Counted, with who found them: a check, a review, or somebody later |
| Skipped checks and exceptions | In several places | In the same report |
| Default | Nothing is recorded | The same; a project switches it on with one line |

## What it looks like

![The report](design/report.txt)

![The lines of one change](design/message.txt)

![From the work to the report](diagrams/flow.toml)

## Options with pros and cons

The question was where an agent notes which skills it used.

### In the message of the merge (recommended)

The text that every agent reads asks for the lines, and the agent writes them before the merge.

- For: Reaches everyone who has the project, also from the cloud
- For: Also seen by an agent that found no skill
- For: No further file and no conflict between two agents
- For: The proof of the checks already stands there
- Against: Work that is never merged leaves no trace
- Against: The agent has to remember the skills until the merge
- Safety: high
- Effort: low

### In a file of the project

Each skill asks for a short command that adds an entry to a file. This was the first idea.

- For: The entry is made at once
- For: Work without a merge is seen too
- Against: Who found no skill is never asked
- Against: One more file for each session in every branch
- Against: Lost in the cloud if nobody commits it
- Safety: medium
- Effort: medium

### By a hook of the agent program

The program itself notes each skill, without the agent.

- For: Nothing is forgotten
- Against: Each project has to trust programs that start on their own
- Against: Not every agent program offers it for skills
- Safety: medium
- Effort: high

## What you decide

| Point | What it means |
|---|---|
| Lines in the merge instead of a file | Differs from your first idea, a command in each skill that writes a statistics file. It also reaches agents that load no skill. |
| Off by default | In a public project, everyone could see which rules were broken. So each project decides for itself. |
| Longer text for every agent | About 55 more words, only where it is switched on. They come on top of the limit of 1,100 words. |
| No target | Nobody has to reach a number, and no merge waits for it. Otherwise skills are loaded for the number only. |
| Accepted risk | Agents will forget lines. The report shows how many changes have none; the rest is a trend. |
| Known holes in security | They get no line until they are disclosed, because the history can be public. |
| Open decision | Which project tries it first, for four weeks. You decide within four weeks after the release. |

## Promises

| Promise | Kept by |
|---|---|
| Without the setting, nothing changes. | `STH-001`, `STH-002` |
| The lines name no person, no task, and no conversation. | `STH-004` |
| Of a message, the report shows only names of skills, rules, and checks, and the fixed causes, never free text. | `STH-015` |
| The report never calls a skill unused without saying how many changes have no lines. | `STH-009` |
| No number stops a merge or a release. | `STH-007`, `STH-012` |
| The command changes nothing and sends nothing. | `STH-013` |

## The contract in prose

The standards reach a project in three ways: a short text that is always there, skills that an agent loads when they
fit, and programs that check rules. Whether this works in daily work has been a guess. In an outside study, an
agent was offered a skill in ten sessions and never loaded it.

A project can now switch on records. Then the short text that is always there gets one more paragraph. It asks the
agent to name the skills it loaded in the message of the merge. Before the merge, the agent also looks back. It first
decides which skills would have fitted the change, and only then compares them with those it used. For each one that
was missed it gives a cause: the skill was not offered, was left out on purpose, the rule was opened directly, the
description did not fit, or it was overlooked.

The agent also names each rule that was broken on the way, and who found it. A rule that a program finds costs little. A
rule that only a review finds, or somebody weeks later, needs a check of its own or a clearer text.

One command counts all of this over many changes. It adds the checks that somebody skipped and the exceptions that a
project has, with their end dates. It gives numbers and no grade. Because lines will be missing, it always says how many
changes have none.

The learning run, which looks for mistakes that come back, reads the report too. When a skill is missed again and again
and this did harm, it proposes a remedy, most often a better description. A person decides on each proposal.
