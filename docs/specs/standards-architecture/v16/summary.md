# The tool behind the standards: a command for the checks that are due

## In short

The tool of the standards is one file that runs with Python and git, without a network. It gets a command that says
which checks a push, a merge, or a release needs and compares the proof of a project with them.

## What changes

| Topic | Before | After |
|---|---|---|
| Command `check-plan` | None | Prints the checks that are due and compares a proof |
| Command `release-tag` | Does not look at the checks | Also needs a proof if the project uses the table |
| Inside the tool | Sixteen building blocks | One more, for the checks |
| Files that the tool reads | The repository, and files named for a page or a review | Also the proof that the caller names |

## What it looks like

![What the product consists of](diagrams/container.toml)

## What you decide

| Point | What it means |
|---|---|
| The tool starts no check | It never runs programs of a project. Each project has an entry point of its own for that. |
| The table is data | It can change in a later release without a change of the program. |
| Accepted risk | The tool cannot see whether a check really ran. |
| Open questions | Two older ones, on records of decisions and on a licence. They do not affect this change. |

## Promises

| Promise | Kept by |
|---|---|
| The tool still works without a network and without further programs than git. | `STA-001`, `STA-002` |
| It never runs content of a repository, also not the entry point for the checks. | `STA-053`, `STA-078` |
| The command writes nothing. | `STA-078` |

## The contract in prose

The standards product consists of texts and one tool. The texts are data: which rules, guides, and limits
exist is written in files, not in the program. The tool reads them, creates the guides for agents, installs a
release in another repository, checks both, and makes pages for people. It is written as a tree of small modules and
delivered as one file, so that a repository only has to copy it. A second script shows the history of a repository.

The tool never opens a connection, never runs content of a repository, and never writes outside the place it was
asked to work on. Each error says where it is, what causes it, and how to repair it.

The new command follows the same principles. A table in the standards says which check belongs to which step, and the
settings of a project can change it. The command reads both and prints what is due. The project runs the checks with its
own program and writes down the results. The command then compares them with the table, and with the state of the files
that git names. The command that sets release tags uses the same comparison.

How a single ability works in detail stands in a contract of its own. For this one there are two: the contract for the
table and the proof, and the one for release tags. Everything else stays as it is.
