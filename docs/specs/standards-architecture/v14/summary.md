# The tool behind the standards: a command for reviews

## In short

The tool of the standards is one file that runs with Python and git, without a network. It gets a command that lists
the files of a change and checks whether the record of a review accounts for all of them.

## What changes

| Topic | Before | After |
|---|---|---|
| Command `change-review` | None | Prints an empty review record and checks a filled-in one |
| Inside the tool | Fifteen building blocks | One more, for changes |
| Files that the tool reads | The repository, and files named for an approval page | Also the review record that the caller names |

## What it looks like

![What the product consists of](diagrams/container.toml)

## What you decide

| Point | What it means |
|---|---|
| The tool starts no reviewer | It would then depend on one agent product and need a network. Agents and people start the tool instead. |
| No list of callers | The reviewer has to look for the places that use a changed function. The tool would need a parser for each language. |
| Accepted risk | The tool cannot see whether somebody read a file. |
| Open questions | Three older ones on records, templates, and a licence. They do not affect this change. |

## Promises

| Promise | Kept by |
|---|---|
| The tool still works without a network and without further programs. | `STA-001`, `STA-002` |
| The list of files comes from git, not from the reviewer. | `STA-076` |
| The command writes nothing and prints no content of the changed files. | `STA-076` |

## The contract in prose

The standards product consists of texts and one tool. The texts are data: which rules, guides, and limits
exist is written in files, not in the program. The tool reads them, creates the guides for agents, installs a
release in another repository, checks both, and makes pages for people. It is written as a tree of small modules and
delivered as one file, so that a repository only has to copy it.

It never opens a connection, never runs content of a repository, and never writes outside the place it was
asked to work on. Each error says where it is, what causes it, and how to repair it.

The new command follows the same principles. It asks git which files differ between two commits and prints a record with
one entry for each. The reviewer, an agent or a person, fills it in. When the command checks the record, it asks git once
more and compares. So the proof does not rest on what the reviewer remembered to list.

What the record contains is described in the contract for this command. Everything else stays as it is.
