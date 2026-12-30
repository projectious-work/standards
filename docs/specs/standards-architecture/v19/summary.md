# The tool behind the standards: it finds touched tests and checks

## In short

The tool of the standards is one file that runs with Python and git, without a network. Two of its commands learn more: one
names the tests and checks that a change touches, the other also asks the target branch which checks are due.

## What changes

| Topic | Before | After |
|---|---|---|
| Command `change-review` | Lists the changed files | Also lists touched tests and checks |
| Command `check-plan` | Reads the settings of the change | Can also read those of the target branch |
| What the tool reads of a change | Names of files | Also the text of the changed files |
| Data of the standards | Rules, checks, models, and others | One more file: how tests and settings look in each language |

## What it looks like

![What the product consists of](diagrams/container.toml)

![The modules that find touched tests and checks](diagrams/components.toml)

## What you decide

| Point | What it means |
|---|---|
| Patterns instead of a full analysis | One small program covers all 15 languages, without any package. It sees text, not meaning. |
| The tool reads changed files | Of their content it prints only names of tests and settings, marks, and numbers. |
| The contract is long | It has 83 promises to developers, and 80 are recommended. A split waits for the review before the next major release, because 14 other contracts cite their numbers. |
| Open questions | Two older ones, on records of decisions and on a licence. They do not affect this change. |

## Promises

| Promise | Kept by |
|---|---|
| Both commands write nothing and need no network. | `STA-002`, `STA-076`, `STA-078` |
| The tool never runs content of a project. | `STA-053` |
| A language with a guide but without patterns fails the check of the standards. | `STA-083` |

## The contract in prose

The standards product consists of texts and one tool. The texts are data: which rules, guides, and limits
exist is written in files, not in the program. The tool reads them, creates the guides for agents, installs a
release in another repository, checks both, and makes pages for people. It is written as a tree of small modules and
delivered as one file, so that a repository only has to copy it. A second script shows the history of a repository.

The tool never opens a connection, never runs content of a repository, and never writes outside the place it was
asked to work on. Each error says where it is, what causes it, and how to repair it.

To find a touched test, the command for reviews now reads the changed files, before and after. A real analysis would
need a parser for each language, and with it many packages. Instead the tool uses patterns: how the first line of a test
looks, how a test is skipped, how an assertion begins. They stand in a new data file with one entry for each language. When
the standards get a guide for another language, a check asks for its entry.

The command for the due checks learns to read the settings at two places, in the change and in the branch that it goes to.
For each check it takes the stronger value.

How the places, the answers, and the comparison work in detail stands in two contracts of their own, which are approved
together with this one. Everything else stays as it is.
