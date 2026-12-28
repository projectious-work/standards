# The company standards: a project sees whether they arrive

## In short

The standards are the common rules for all projectious.work projects, for people and for AI agents. A project can now see
which of their skills agents use or miss, and which rules are broken and who notices it.

## What changes

| Topic | Before | After |
|---|---|---|
| Use of the skills | Unknown | Counted, with the cause when one was missed |
| Broken rules | Repaired and forgotten | Counted, with who found them |
| Skipped checks and exceptions | In several places | In one report |
| Improving the standards | From single cases | Also from numbers over many changes |

## What it looks like

![From the work to the improvement](diagrams/flow.toml)

## What you decide

| Point | What it means |
|---|---|
| One new ability | Nothing is removed, and no project has to use it. The release that brings it can be a minor one. |
| Off by default | Each project decides for itself, because the lines are as public as its history. |
| Numbers for a trend | Agents will forget lines. No number is a target, and none stops a merge or a release. |
| No central collection | Each project sees its own numbers. Nothing is sent to the standards or to anyone else. |
| Open decisions | None. |

## Promises

| Promise | Kept by |
|---|---|
| A project that does not switch it on keeps its files and rules. | `STS-056` |
| The lines name no person, no task, and no conversation. | `STS-056` |
| The tool counts and does not judge. | `STS-056` |

## The contract in prose

projectious.work runs many projects, and people and AI agents work in them. The standards give all of them the
same rules from one place. A project installs a released version and gets three things: the full rules, short
guides that agents load when they need them, and a small block that is always loaded. A tool checks that
nothing was changed by hand and that specifications are complete. A second script shows the history of a project as a
page.

The product guides, it does not police. It runs no service, needs no network, and contains no third-party text without
its source. Projects can tune selected values, choose their models per task, ask what depends on a rule before they
change it, get a readable page for each contract they have to approve, see which checks a step needs, have a release
checked before it gets its tag, have the tool check that a review left out no file, and start a new project from a
tried template. An organisation outside the company can start its own rules from it.

New in this version is a look at the effect. Rules, skills, and checks cost something: an agent reads them, and somebody
keeps them up to date. Whether they help was hard to say. A project can now switch on short records. Then the message of
each merge names the skills that an agent used, those that it missed and why, and the rules that were found broken.

The tool counts these lines over many changes. The learning run, which looks for mistakes that come back, reads the
counts and proposes improvements, for example a better description of a skill. A person decides, and a later release
brings the improvement to all projects.

How this works in detail stands in the contract for the records and the report, which is approved together with this one.
