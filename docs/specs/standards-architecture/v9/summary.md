# The tool behind the standards: a page for approvals

## In short

The tool of the standards is one file that runs with Python and git, without a network. It gets a command that
makes the readable page, and a check that the readable parts are there.

## What changes

| Topic | Before | After |
|---|---|---|
| Command `spec-page` | None | Prints the readable page |
| Command `check-specs` | Checks the technical files and the security section | Also checks the summary, the pictures, and the fixed sections |
| Inside the tool | No part for reviews | One more building block, `review` |

![The owner, consumer maintainers, AI agents, and other organisations use the standards product. The product calls git on the same computer. The git host is not contacted.](diagrams/context.svg)

## To approve

| Point | What it means |
|---|---|
| Stricter check | A new contract without the new parts fails. So the next release is a major version, and each new contract takes more work. |
| Diagrams | The agent draws them, and the tool checks that a drawing fits its source. Drawing in the tool was rejected, because it needs a browser or a large library. |
| Page | It is not stored in the repository. It is made again when someone needs it. |
| Open questions | Three older ones on records, templates, and a licence. They do not affect this change. |
| Accepted risk | A page can be forged. So the approval names a fingerprint that anyone can check. |

## Promises

| Promise | Kept by |
|---|---|
| The tool still works without a network and without further programs. | `STA-001`, `STA-002` |
| The page runs nothing and loads nothing, whatever a contract contains. | `STA-066`, `STA-068` |
| Contracts approved earlier cause no new errors. | `STA-067` |

## The contract in prose

The standards product consists of texts and one tool. The texts are data: which rules, guides, and limits exist
is written in files, not in the program. The tool reads them, creates the guides for agents, installs a release
in another repository, and checks both. It is written as a tree of small modules and delivered as one
file, so that a repository only has to copy it.

It never opens a connection, never runs content of a repository, and never writes outside the place it was asked
to work on. The same input always gives the same output. Each error says where it is, what causes it, and how to
repair it.

The new page follows the same principles. The command reads the named versions, runs the checks, compares
each version with the one before, and prints an HTML document. If something is missing, it prints the
error and no page. Everything on the page counts as untrusted, because anyone who changes the repository can
write it. So the text is made harmless, images are only shown, and the browser is told to run and load nothing.
