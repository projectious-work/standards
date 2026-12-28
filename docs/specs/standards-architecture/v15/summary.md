# The tool behind the standards: each detail stands in one contract

## In short

This contract describes how the tool of the standards is built. Two contracts described the same formats, commands, and
checks, and some statements were out of date. Now each detail stands in one place, and for each protection against
attacks the contract says whether it exists. The tool itself does not change.

## What changes

| Topic | Before | After |
|---|---|---|
| Details of 31 formats, commands, checks, templates, and kinds of standards | In this contract and in the one for writing standards | Only in the one for writing standards |
| Protection against attacks | A list of measures, without saying whether they exist | For each of 17: whether it is met, and which test proves it |
| Label "new" | On parts that came many versions ago | Gone |
| Parts of each kind of standard | An open question since the first versions | Confirmed as they are in use |

## What it looks like

![What the product consists of](diagrams/container.toml)

## What you decide

| Point | What it means |
|---|---|
| Eight protections are only partly met | They are: the origin of a release, the proof of who changed something, the claim that a file was read, very large files, a malicious prototype, pages on a service with its own scripts, data files of the rulebook that are links to other files, and a history page of a repository with its own tool. The last two are new in this list. Links in the data files are followed today. For the history page the protection is in place, but no test proves it yet. |
| The parts of each kind of standard are confirmed | They are in use since release v3.1.0. The question goes off the list. |
| Two open questions stay | Whether the 25 decisions in this contract get records of their own, by the next major release. And which licence a new set of rules gets, before the first one outside the company. |

## Promises

| Promise | Kept by |
|---|---|
| The tool still works without a network and without further programs than git. | `STA-001`, `STA-002` |
| It writes nothing outside the place it was asked to work on. | `STA-050` |
| It never runs content of a repository. | `STA-053` |

## The contract in prose

The standards product consists of texts and one tool. The texts are data: which rules, guides, and limits
exist is written in files, not in the program. The tool reads them, creates the guides for agents, installs a
release in another repository, checks both, and makes pages for people. It is written as a tree of small modules and
delivered as one file, so that a repository only has to copy it. A second script shows the history of a repository.

The tool never opens a connection, never runs content of a repository, and never writes outside the place it was
asked to work on. Each error says where it is, what causes it, and how to repair it.

This contract names every part of the product and says who may use what. How a single ability works in detail stands
in a contract of its own, for example the one for the approval page or the one for releases. For the commands that
help to write standards this was not so: their details stood here as well. Two texts about one thing drift apart
sooner or later. So this version keeps the name and the purpose and points to the other contract for the rest.

The list of possible attacks now has two more columns. One says whether a protection is met, partly met, planned, or
out of scope. The other names the test that proves it. Nine of 17 protections are met, eight are partly met, and none
is only planned.
