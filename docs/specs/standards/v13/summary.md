# The company standards: a new project starts from a template

## In short

The standards are the common rules for all projectious.work projects, for people and for AI agents. They now also hold a
small working project for each of eight languages. For languages with many libraries, they recommend one for most topics.

## What changes

| Topic | Before | After |
|---|---|---|
| Start of a project | An empty folder and the rules | A working example with tests, checks, and the rules |
| Libraries | Short lists | For languages with many libraries, one default for each topic |
| Another library | Needs a reason | A line in the settings of the project |
| Before a release | The rules are checked | Each template is tried out too |

## What it looks like

![From the template to the project](diagrams/flow.toml)

## What you decide

| Point | What it means |
|---|---|
| Two new abilities | Nothing is removed, and no project has to use them. The release that brings them can be a minor one. |
| The templates are part of the product | They have to be updated and tried before each release. This takes time, a network, and the programs of eight languages. |
| No later updates | A project that exists does not follow its template. The changelog names what it should copy. |
| Accepted risk | A template can hold a version with a known weakness until the next release. |
| Open decisions | None. |

## Promises

| Promise | Kept by |
|---|---|
| Once its packages are installed, the checks of a new project pass, and they find mistakes. | `STS-054` |
| A project can choose another library without asking, unless the guide advises against it. | `STS-055` |
| The rules on security and licences also apply to a chosen library. | `STS-055` |

## The contract in prose

projectious.work runs many projects, and people and AI agents work in them. The standards give all of them the
same rules from one place. A project installs a released version and gets three things: the full rules, short
guides that agents load when they need them, and a small block that is always loaded. A tool checks that
nothing was changed by hand and that specifications are complete. A second script shows the history of a project as a
page.

The product guides, it does not police. It runs no service, needs no network, and contains no third-party text
without its source. Projects can tune selected values, choose their models per task, ask what depends on a
rule before they change it, get a readable page for each contract they have to approve, see which checks a step needs,
have a release checked before it gets its tag, and have the tool check that a review left out no file. An organisation
outside the company can start its own rules from it.

New in this version is the beginning of a project. The rules said which tools to use, but everyone put them together
alone. Now one command copies a small program that already has tests and checks, and installs the rules beside it. The
example is then replaced by the real thing. There is a template for Python, TypeScript, Go, Rust, Zig, C, C++, and HTML
with CSS.

The guides also say which library to take, for example for dates or for a database. That is a recommendation. A project
that knows better writes its choice into its settings. The rules that protect stay: a library must be the real one, have
a fitting licence, and not be brand new.

Templates get old. So before each release every one is tried, once as it is and once with a planted mistake. How this
works in detail stands in the contract for the templates, which is approved together with this one.
