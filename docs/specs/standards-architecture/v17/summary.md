# The tool behind the standards: a command that starts a project

## In short

The tool of the standards is one file that runs with Python and git, without a network. It gets a command that makes a
new project from a template. A second script, which stays with us, tries the templates before each release.

## What changes

| Topic | Before | After |
|---|---|---|
| Command `new-project` | None | Copies the template of a language, puts in the name, and installs the standards |
| Templates in the standards repository | For new standards and rule sets | Also a working example for each of eight languages |
| Script `check-templates.py` | None | Creates projects, runs their checks, and plants a mistake |
| Settings of a project | No place for libraries | A table that names the chosen libraries |

## What it looks like

![What the product consists of](diagrams/container.toml)

## What you decide

| Point | What it means |
|---|---|
| The tool stays offline | It copies files and starts no program except git. The user installs the packages. |
| The trial is apart from the tool | It needs a network and runs downloaded programs. No project gets this script. |
| Projects get no templates | An installed copy of the standards does not become larger. |
| Accepted risk | The trial runs packages with the rights of the person who starts it. |
| Open questions | Two older ones, on records of decisions and on a licence. They do not affect this change. |

## Promises

| Promise | Kept by |
|---|---|
| The tool still works without a network and without further programs than git. | `STA-001`, `STA-002`, `STA-080` |
| The new command writes only into the new folder and removes its files if it fails. | `STA-050`, `STA-079` |
| It runs nothing from a template. | `STA-079` |
| A wrong language or topic in the table of libraries is reported. | `STA-044` |

## The contract in prose

The standards product consists of texts and one tool. The texts are data: which rules, guides, and limits
exist is written in files, not in the program. The tool reads them, creates the guides for agents, installs a
release in another repository, checks both, and makes pages for people. It is written as a tree of small modules and
delivered as one file, so that a repository only has to copy it. A second script shows the history of a repository.

The tool never opens a connection, never runs content of a repository, and never writes outside the place it was
asked to work on. Each error says where it is, what causes it, and how to repair it.

The new command follows the same principles. It asks git which files belong to the template, writes them into the new
folder with the name of the project, and then does what the installation of the standards already does. Which languages
exist follows from the folders, so a ninth language needs no change of the program.

Whether a template still works can only be seen by building it. That needs compilers, packages, and a network, so it is
not a task for the tool. A script of its own does it, and only the standards repository has it.

How the command, the templates, and the trial work in detail stands in a contract of its own, which is approved together
with this one. Everything else stays as it is.
