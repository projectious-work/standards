# The company standards: the contract says what holds today

## In short

The standards are the common rules for all projectious.work projects, for people and for AI agents. A review of all
contracts found places in this one that were true once and are not any more. This version corrects them. The
standards themselves stay as they are.

## What changes

| Topic | Before | After |
|---|---|---|
| Command that checks a review | Called planned | Described as it is: in use since release v5.1.0 |
| Limit for the text that agents always load | One place still named 900 words | Only the limit in force: 1,100 words |
| Script that shows the history of a project | Part of every release, but not in the contract | Named in the contract |
| Command that starts a new set of rules | Shown without the name and owner that it needs | Shown with both |
| Signed releases | Called out of scope | The owner can sign a release; the installation does not check the signature |

## What it looks like

The call that starts a new set of rules, as the contract shows it now:

```text
standards.py new-bundle ../acme --name acme --owner "Acme Ltd"
```

## What you decide

| Point | What it means |
|---|---|
| Only the description changes | No project has to do anything, and no program is changed for it. |
| The history script becomes part of the promise | It is in every release already. From now on a release without it would break the contract. |
| Open decisions | None. |

## Promises

| Promise | Kept by |
|---|---|
| A release contains the rules, the guides for agents, the tool, and the script for the history. | `STS-003` |
| An organisation outside the company can start its own rules with one command. | `STS-032` |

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

This version changes none of that. It only removes statements that had become wrong while the product grew.
