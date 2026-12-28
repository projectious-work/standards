# Writing standards: nine promises that nobody needs any more are gone

## In short

This contract describes the help for writing standards: a command that creates a new standard in the right form,
one that starts a whole new set of rules, and checks that find what is missing. Some of its promises were kept long ago,
others stood in a second contract as well. They are removed, and outdated lists are corrected. The tool itself
does not change.

## What changes

| Topic | Before | After |
|---|---|---|
| Promises about the delivery of release v3.1.0 | Six, all kept long ago | None |
| Promises that another contract also makes | Three | None; the other contract keeps them |
| Number of guides for agents | Fixed at 16 groups and 7 procedures, although there are more | Not fixed; none from release v3.0.0 may get lost |
| Commands of the tool | Six missing in the list | All listed |
| Files of a new set of rules | Two missing in the list | All listed |
| Size of the contract | 79 promises, with a limit of 80 | 70 |

## What it looks like

A message of the checks, as today:

```text
error: standards/bundle.toml: file eu-obligations.md is in more than one on-demand list (s-architecture, s-security); fix: keep it in one
```

## What you decide

| Point | What it means |
|---|---|
| Nine promises are removed | Three still hold, because another contract makes them. Six described work that is finished; where its result has to last, a check keeps it. |
| The number of guides is free | A new guide needs no new version of this contract any more. |
| Open decisions | None. |

## Promises

| Promise | Kept by |
|---|---|
| A new standard passes the checks directly after it was created. | `SAU-034` |
| A new set of rules passes the checks without a change, and lists what its owner still has to decide. | `SAU-048` |
| If something is wrong, nothing is written. | `SAU-029`, `SAU-033` |

## The contract in prose

A standard is a text with a fixed form: numbered rules, a short version for agents, and certain sections, depending on
its kind. There are seven kinds, from engineering practice to language guide. Whoever writes one starts with an idea, and
a guide leads through five steps from there to the finished text.

One command creates the file from a template, registers it where the tool looks for it, and refreshes the guides for
agents. Decisions that are still open stand in the text as marked questions. The checks list them, and before a release
they count as errors. A second command starts a complete new set of rules for another organisation: with the
tool, the templates, and three short standards to fill in, but without a rule of ours.

The checks also find a standard that no guide mentions, a reference to a rule that does not exist, a rule that vanished
without a note, and a text that agents would always have to load although it is too long. Each message names the file,
the cause, and the repair. If a command cannot finish, it leaves everything as it was.

None of this changes. What goes away are sentences about a delivery that is finished and sentences that stood twice.
