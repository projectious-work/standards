# The company standards: a weaker test or check no longer goes unnoticed

## In short

The standards are the common rules for all projectious.work projects, for people and for AI agents. Their tool now shows
when a change touches a test or a check, and a change can no longer switch off, in the table of the checks, what it has to pass.

## What changes

| Topic | Before | After |
|---|---|---|
| Weaker tests and checks | A rule asks for a second approval, nobody finds the place | The tool lists each place, and the review answers it |
| Checks that a change switches off | No longer asked for in the same change | Still due, because the target branch counts too |

## What it looks like

![From the change to the merge](diagrams/flow.toml)

## What you decide

| Point | What it means |
|---|---|
| Two abilities grow | Nothing is removed, and no project has to use them. The release that brings them can be a minor one. |
| The tool does not judge | It names the place. Whether a test got weaker is decided by a reviewer or by you. |
| Accepted risk | Not every trick can be seen in the text of a change. And the comparison with the target branch covers the table of the checks, not the program that runs them; the list for the review names that program. |
| Open decisions | None. |

## Promises

| Promise | Kept by |
|---|---|
| A removed or skipped test is named, in each language with a guide and named tests. | `STS-052` |
| A check that the target branch asks for stays due in the change that switches it off. | `STS-053` |
| A project that does not use the two commands keeps its rules. | `STS-052`, `STS-053` |

## The contract in prose

projectious.work runs many projects, and people and AI agents work in them. The standards give all of them the
same rules from one place. A project installs a released version and gets three things: the full rules, short
guides that agents load when they need them, and a small block that is always loaded. A tool checks that
nothing was changed by hand and that specifications are complete. A second script shows the history of a project as a
page.

The product guides, it does not police. It runs no service, needs no network, and contains no third-party text without
its source. Projects can tune selected values, choose their models per task, ask what depends on a rule before they
change it, get a readable page for each contract they have to approve, see which checks a step needs, have a release
checked before it gets its tag, have the tool check that a review left out no file, start a new project from a tried
template, and count how the standards are used. An organisation outside the company can start its own rules from it.

Tests and checks are what a person relies on who does not read every line. So it matters when a change makes them
weaker. An agent that wants a green result can repair the code, or it can change the test. Both look the same in the end.

Two abilities grow for this. The list for a review now also holds each test that was removed, skipped, or changed, each
changed setting of a check, and each comment that silences a warning. The reviewer answers each of them. And the table of
the checks is no longer read from the change alone: what the target branch asks for stays due until the change is
approved and merged.

How both work in detail stands in two contracts of their own, which are approved together with this one.
