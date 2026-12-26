# The company standards: a review can show that it left out no file

## In short

The standards are the common rules for all projectious.work projects, for people and for AI agents. Their tool
gets one more ability: it checks whether a code review accounts for every changed file.

## What changes

| Topic | Before | After |
|---|---|---|
| Which files a review covers | The reviewer decides, and nobody sees it | The tool lists them, and each needs an answer |
| A file that was left out | Not noticed | Named by the check |

## What it looks like

![A review that leaves out no file](diagrams/flow.toml)

## What you decide

| Point | What it means |
|---|---|
| One new ability | Nothing is removed, and nobody has to use it. The release that brings it is a minor version. |
| The tool does not judge | It says whether the review is complete, not whether the change is good. |
| Accepted risks | A reviewer can claim to have read a file, or can name a starting point that is too late. The tool shows the starting point, but cannot judge it. |
| Open decisions | None. |

## Promises

| Promise | Kept by |
|---|---|
| Between two commits, no changed file is left out of a checked review without being named. | `STS-052` |
| The tool does not claim that a file was read. | `STS-052` |

## The contract in prose

projectious.work runs many projects, and people and AI agents work in them. The standards give all of them the
same rules from one place. A project installs a released version and gets three things: the full rules, short
guides that agents load when they need them, and a small block that is always loaded. A tool checks that
nothing was changed by hand and that specifications are complete.

The product guides, it does not police. It runs no service, needs no network, and contains no third-party text
without its source. Projects can tune selected values, choose their models per task, ask what depends on a
rule before they change it, get a readable page for each contract they have to approve, and have a release checked before
it gets its tag. An organisation outside the company can start its own rules from it.

New in this version is help for reviews. Agents review much of the code now, and a long change tempts them to read only
a part. The tool takes the list of changed files from git, the reviewer says for each file whether it was reviewed or why
not, and the tool compares both. What is missing becomes visible. The judgment about the code stays with the reviewer, and
the decision to merge stays with the person who approves.
