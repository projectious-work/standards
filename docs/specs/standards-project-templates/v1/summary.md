# A new project starts with working tools and recommended libraries

## In short

Whoever starts a project copies settings by hand today and has to choose each library alone. A new command creates a
small working project with tests and checks in one of eight languages. For five languages the
guides name one recommended library for each topic, such as dates or databases, and every project can choose another.

## What changes

| Topic | Before | After |
|---|---|---|
| Start of a project | Empty folder; settings copied from a guide | One command; the checks pass from the start |
| Languages with a template | None | Python, TypeScript, Go, Rust, Zig, C, C++, and HTML with CSS |
| Guides | None for C++ and for HTML with CSS | One for each; assembly is a section of the guides for C and C++ |
| Libraries | A short list without topics | For Python, TypeScript, Go, Rust, and C++ a table by topic with one default and the alternatives; C and Zig keep their short list |
| Another library than recommended | Needs a reason each time | One line in the settings of the project |
| Tools that no longer fit together | Noticed in the next project | Noticed before each release, because every template is tried out |

## What it looks like

![A new project](design/new-project.txt)

![The choice of libraries](design/libraries.txt)

![From the command to the first change](diagrams/flow.toml)

## Options with pros and cons

### Templates in the repository of the standards (recommended)

You chose this way on 28 December 2026.

- For: a guide and its template change together and carry one version.
- Against: this repository gets eight small programs that have to be kept up to date.
- Effort: medium

### One repository per language

Each template has a repository of its own, as the one for MCP servers has.

- For: a button on GitHub creates the project.
- Against: each change of a guide needs a second change elsewhere, and nobody notices when it is forgotten.
- Effort: high

### Copier

A program for templates that can also update existing projects.

- For: later changes of a template reach projects that already exist.
- Against: every project depends on one more program.
- Effort: medium

## What you decide

| Point | What it means |
|---|---|
| Free use of the template code | Projects need not name us (licence 0BSD). Otherwise each would carry our notice. |
| One template per language | A small command line program, and a static page for HTML with CSS. More only when a project misses them. |
| Not in this version | No repositories of their own, and no program that updates existing projects. The changelog says what they should copy. |
| A recommendation | New projects should start from a template, but do not have to. |
| Check of the choice | The tool does not check whether the code really uses the chosen library. |
| TypeScript | The linter does not support version 7 yet. The guide names an arrangement of two versions until it does. |
| Accepted effort | Before each release, eight templates are updated and tried. This needs a network and all eight toolchains. |
| Accepted risk: weaknesses | A template can hold a version with a known weakness until the next release. |
| Accepted risk: the trial | It runs packages from the network with the rights of the person who starts it. |
| Accepted risk: Zig | Projects of the same name get the same package number until someone renews it. |
| Open decisions | None. |

## Promises

| Promise | Kept by |
|---|---|
| The checks of a new project pass before the first own line, whatever its name. | `SPT-015`, `SPT-025` |
| The checks really find mistakes: each template is also tried with a planted one. | `SPT-015` |
| The command overwrites nothing. If it fails, it removes what it created and names anything that it could not remove. | `SPT-003`, `SPT-006` |
| The command opens no connection and starts no package manager. | `SPT-007` |
| A project can replace every recommended library without asking, unless the guide advises against the new one. | `SPT-018`, `SPT-019` |
| The rules on safety and licences apply to a library that a project chose, too. | `SPT-019` |

## The contract in prose

The standards say which tools a language uses, but a new project still begins with an empty folder. Somebody copies the
settings, looks for versions that fit together, and picks libraries. Agents do the same each time, and each time a
little differently.

Now one command does it. It gets a folder, a language, and a name. It copies the template of the language, puts in the
name, installs the standards, and says which two commands come next: install the packages, run the checks. The template
is not a skeleton with gaps. It is a small program that reads a list of tasks and prints those that are due, with
tests. It shows where rules, files, and the command line belong. Then the example is replaced by the real thing.

For HTML with CSS the example is a page with the same list. Its checks also look at accessibility, at a narrow and a
wide screen, and at light and dark colors.

The guides for Python, TypeScript, Go, Rust, and C++ get a table: for each topic one library that is the default, and others that are fine too. A project that
wants another one writes it into its settings, and agents follow it. Nobody has to give a reason. What stays are the
rules that protect: a library must exist, come from the right people, have a licence that fits, and must not be brand
new. Libraries that a guide tells to avoid still need an exception.

A template gets old when nobody uses it. That is not a theory: during the trial it came out that the current versions
of two tools in the TypeScript guide do not work together. So before each release the versions are
updated. Then a script creates projects from every template, runs their checks, plants a mistake, and expects the checks to find it.
