# The company standards: each step runs the checks it needs

## In short

The standards are the common rules for all projectious.work projects, for people and for AI agents. They now say in one
table which checks a push, a merge, and a release need. A project can change the table, and a proof shows what ran.

## What changes

| Topic | Before | After |
|---|---|---|
| Which checks belong to which step | Spread over several rules | One table, printed by the tool |
| Wishes of a project | An exception for each rule | A setting, except for a small core |
| Whether the checks ran | Free text, compared by nobody | A proof that the tool compares with the table and the files |

## What it looks like

![From the change to the release](diagrams/flow.toml)

## What you decide

| Point | What it means |
|---|---|
| One new ability | Nothing is removed, and no project has to use it. The release that brings it can be a minor one. |
| The tool runs no checks | Each project has a small program for that. The tool says what is due and compares the result. |
| The table can be removed | Then the core and the proof are gone too, and the rules from before apply again. |
| Accepted risk | Someone can write a proof for checks that never ran. The tool cannot see that. |
| Open decisions | None. |

## Promises

| Promise | Kept by |
|---|---|
| A project that uses the table gets a release tag only with a complete proof. | `STS-053` |
| While a project uses the table, it cannot switch off the small core without an approved exception. | `STS-053` |
| A project that does not use the table keeps its rules. | `STS-053` |

## The contract in prose

projectious.work runs many projects, and people and AI agents work in them. The standards give all of them the
same rules from one place. A project installs a released version and gets three things: the full rules, short
guides that agents load when they need them, and a small block that is always loaded. A tool checks that
nothing was changed by hand and that specifications are complete. A second script shows the history of a project as a
page.

The product guides, it does not police. It runs no service, needs no network, and contains no third-party text
without its source. Projects can tune selected values, choose their models per task, ask what depends on a
rule before they change it, get a readable page for each contract they have to approve, have a release checked before
it gets its tag, and have the tool check that a review left out no file. An organisation outside the company can start
its own rules from it.

New in this version is a table of checks. A quick fix does not need what a release needs, but until now an agent had to
know the difference. The table says it for five steps, and each project can adapt it. Only a small core stays mandatory:
the search for credentials, the tests, and the check of dependencies before a release. The project runs the checks and
gets a proof, which the tool compares with the table and with the files. The decision to merge or to release stays with
the person who approves.
