# The tool behind the standards: a command that counts how they are used

## In short

The tool of the standards is one file that runs with Python and git, without a network. It gets a command that counts,
from the history of a project, which skills were used or missed and which rules were found broken.

## What changes

| Topic | Before | After |
|---|---|---|
| Command `adherence` | None | Prints counts for skills, rules, and skipped checks, and lists the exceptions |
| Text that every agent reads | The short rules | One more paragraph, only where a project switches it on |
| Inside the tool | Seventeen building blocks | One more, for the records |
| Messages of merges that the tool reads | The titles, and the full text of one that the caller names | Also the full text of up to 5,000 |

## What it looks like

![What the product consists of](diagrams/container.toml)

![The modules that count the records](diagrams/components.toml)

## What you decide

| Point | What it means |
|---|---|
| The tool only reads | Agents write the lines into the message of a merge. The tool keeps no statistics of its own. |
| The contract is long | It has 82 promises to developers, and 80 are recommended. A split waits for the review before the next major release, because 14 other contracts cite their numbers. |
| Accepted risk | Lines can be missing or wrong. The tool cannot see that; it says how many changes have none. |
| Open questions | Two older ones, on records of decisions and on a licence. They do not affect this change. |

## Promises

| Promise | Kept by |
|---|---|
| Without the setting, the tool writes the same files as before. | `STA-081` |
| The command writes nothing and needs no network. | `STA-002`, `STA-082` |
| It never judges: the result does not depend on the numbers. | `STA-082` |

## The contract in prose

The standards product consists of texts and one tool. The texts are data: which rules, guides, and limits
exist is written in files, not in the program. The tool reads them, creates the guides for agents, installs a
release in another repository, checks both, and makes pages for people. It is written as a tree of small modules and
delivered as one file, so that a repository only has to copy it. A second script shows the history of a repository.

The tool never opens a connection, never runs content of a repository, and never writes outside the place it was
asked to work on. Each error says where it is, what causes it, and how to repair it.

The new command follows the same principles. It asks git for the messages of the merged changes, looks for lines of a
fixed form, and counts them. It reads at most the newest 5,000 changes, so it stays fast in a large project. The proof
of the checks already stands in the same messages, so skipped checks are counted from there.

The text that every agent reads is generated anyway. Where a project switches the records on, it gets one more paragraph
that asks for the lines. Everywhere else the files stay the same to the last byte.

How the lines, the report, and the look back at missed skills work in detail stands in a contract of its own, which is
approved together with this one. Everything else stays as it is.
