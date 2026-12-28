# Each push, merge, and release runs the checks it needs

## In short

Today an agent has to remember which checks a change needs. A table now says it for each step, from a quick push to a
release. Each project can change this table. A proof in the history shows what ran.

## What changes

| Topic | Before | After |
|---|---|---|
| Which checks run | Spread over several rules, the agent has to remember them | One table for five steps, printed by a command |
| A quick fix for an older version | Not told apart from a release | Tests and compatibility, no performance measurement |
| Differences in a project | An exception for each rule | A line in the settings, or the simple variant `light` |
| Skipping a check once | An exception with an end date | A person decides, reason and name stay in the history |
| Proof that the checks ran | Free text in the pull request | Fixed lines that the tool compares with the files |
| Release tag | Does not look at the checks | Is set only with a complete proof, if the project uses the table |

## What it looks like

![The matrix in force](design/matrix.txt)

![A proof is checked](design/proof.txt)

![From the change to the release](diagrams/flow.toml)

## What you decide

| Point | What it means |
|---|---|
| The defaults of the table | They apply to every project that sets up the table and changes nothing. |
| The mandatory core | Your decision of 28 December. To change it for longer, a project needs a limited exception, which then opens the whole core. |
| The table can be removed | Then core and proof are gone, and the rules from before apply. |
| The variant `light` | Only credentials, format, tests, known vulnerabilities, and the packages are checked, also at a release. |
| A project without tests | It needs a limited exception, or it does not use the table. |
| What can be skipped once | At a merge all but the search for credentials, even the tests. At a release only checks outside the core. |
| A recommendation for now | Nobody has to use the table, so the release can stay a minor one. |
| Accepted risk | Someone can claim checks that never ran. The tool cannot see it. A project can also require the result at GitHub, without GitHub Actions. |
| Accepted risk: the check before a push can be bypassed | The merge runs the checks again. |
| Names in the history | Who lets a check be skipped stays in the history for good. A role is enough. |
| Open decisions | None. |

## Promises

| Promise | Kept by |
|---|---|
| A proof for other files does not count. | `STP-012` |
| No check that is due can be missing without being named. | `STP-013`, `STP-014` |
| A project that uses the table cannot weaken the core without an exception. | `STP-005` |
| The tool never runs programs of a project. | `STP-006` |
| Without the new table, everything stays as it is. | `STP-022` |

## The contract in prose

A small push does not need the same checks as a release. Until now the rules named the checks, but nowhere stood in
one place which of them belong to which step. An agent had to know it, and could forget it.

The standards now bring a table. Its columns are five steps: a push, a merge into the main line, a merge into an older
supported version, a release, and a release of an older version. Its rows are eleven checks. Each field says whether
the check always runs, only if the change touches its subject, or not at all. So a fix for an older version runs the
tests and looks at compatibility, but measures no performance and builds no packages.

A project changes single fields in its settings or takes the simple variant for small projects. Only a small core
needs an exception with a reason and an end date.

The checks themselves are run by a small program of the project, because only the project knows its tools. It asks the
tool which checks are due, runs them one after the other, and stops at the first failure. If all is well, it prints a
proof, except before a push: a few lines that name the step, the exact state of the files, and the result of each check. If a check did not
fit the change, the reason stands there. If a person decided to skip one, the name stands there too.

The tool then compares the proof with the table and with the files. A proof of yesterday does not count for today's
state. After the merge, the proof stands in the history. When a release gets its tag, the tool looks for it there, and
without it there is no tag.

Before a push, a small helper on the computer can start the checks on its own. It can be bypassed, so the merge and the
release are what counts.

The tool cannot see whether somebody wrote a proof without running anything. It makes gaps and exceptions visible; it
does not replace trust in those who work on the project.
