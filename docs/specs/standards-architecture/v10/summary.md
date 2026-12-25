# The tool behind the standards: a command for release tags

## In short

The tool of the standards is one file that runs with Python and git, without a network. It gets a command that
checks a merged release and then sets its tag, the mark with the version number.

## What changes

| Topic | Before | After |
|---|---|---|
| Command `release-tag` | None | Checks the release and sets the tag |
| Inside the tool | The form of a tag was part of the installation | One more building block, `releases` |
| Same input, same output | Without exception | A tag also holds the time at which git wrote it |

![The owner, consumer maintainers, AI agents, and other organisations use the standards product. The product calls git on the same computer. The git host is not contacted.](diagrams/context.svg)

## To approve

| Point | What it means |
|---|---|
| No publishing | The tool sets the tag only in the own copy. Publishing by the tool was rejected, because the tool works offline. |
| Named approval | The caller names who approved and where. Reading this from the git host was rejected, because it needs a network. |
| Name in the tag | The name of the person who approved becomes as public as the repository. |
| Open questions | Three older ones on records, templates, and a licence. They do not affect this change. |

## Promises

| Promise | Kept by |
|---|---|
| The tool still works without a network and without further programs. | `STA-001`, `STA-002` |
| A failed check never leaves a tag behind. | `STA-069` |
| Setting a tag runs no program from the repository. | `STA-070` |

## The contract in prose

The standards product consists of texts and one tool. The texts are data: which rules, guides, and limits
exist is written in files, not in the program. The tool reads them, creates the guides for agents, installs a
release in another repository, and checks both. It is written as a tree of small modules and delivered as one
file, so that a repository only has to copy it.

It never opens a connection, never runs content of a repository, and never writes outside the place it was
asked to work on. The same input always gives the same output. Each error says where it is, what causes it,
and how to repair it.

The new command follows the same principles. It reads only what git already holds in the own copy, so the caller
updates that copy first. It prints the result of each check. Only if none fails does it let git write the tag.
Git adds its usual data, the name of whoever sets the tag and the time, so two runs at different times do not
give the same tag. Small programs that git can start on its own, called hooks, are switched off for this step.
