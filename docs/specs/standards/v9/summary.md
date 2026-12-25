# The company standards: release tags are checked before they are set

## In short

The standards are the common rules for all projectious.work projects, for people and for AI agents. Their tool
gets one more ability: it checks a finished release and then marks it with its version number, the tag.

## What changes

| Topic | Before | After |
|---|---|---|
| Setting a tag | By hand, after the merge | By a command that checks the release first |
| Wrong commit or missing changelog entry | Noticed later, or never | No tag, and a message with the cause |
| Who approved | Stands in a chat or pull request | Also stands in the tag |

![A person approves a release and it is merged. The tool compares the merged release with what was approved. If something is wrong, there is no tag, and the output names the cause and the repair. If all is in order, the tool sets the tag in the own copy with the name of the person who approved. A person or an agent with the right publishes it.](diagrams/flow.svg)

## To approve

| Point | What it means |
|---|---|
| One new ability | Nothing is removed, and nobody has to use it. The release that brings it is a minor version. |
| Publishing stays separate | The tool never publishes a tag. Someone with the right does that with one more command. |
| Accepted risk | The tool cannot know whether the named approval was given. The tag names person and place, so it can be looked up. |
| Corrections | The text called some commands planned that exist by now. Nothing about them changes. |
| Open decisions | None. |

## Promises

| Promise | Kept by |
|---|---|
| A tag is set only on a release that equals what was approved. | `STS-051` |
| A tag that exists is never moved or deleted. | `STS-051` |
| The tool publishes nothing. | `STS-051` |

## The contract in prose

projectious.work runs many projects, and people and AI agents work in them. The standards give all of them the
same rules from one place. A project installs a released version and gets three things: the full rules, short
guides that agents load when they need them, and a small block that is always loaded. A tool checks that
nothing was changed by hand and that specifications are complete.

The product guides, it does not police. It runs no service, needs no network, and contains no third-party text
without its source. Projects can tune selected values, choose their models per task, ask what depends on a
rule before they change it, and get a readable page for each contract they have to approve. An organisation
outside the company can start its own rules from it.

New in this version is the last step of a release. A tag marks the exact state that users receive, and it must
never change afterwards. So a mistake there is expensive. The tool now finds the merged release, compares it
with the state that a person approved, looks at version and changelog, and only then sets the tag. The tag
records who approved the release and where. It exists only in the copy of whoever ran the command, until
someone publishes it.
