# A review shows which tests and checks a change touches

## In short

Whoever changes code can also make a test or a check weaker, by mistake or to get a green result. The command for reviews
now lists each such place, in all languages that the standards support, and asks for an answer.

## What changes

| Topic | Before | After |
|---|---|---|
| Removed, skipped, or changed tests | The reviewer has to notice them | Listed with their names |
| Settings of linters and other checks | One changed file among many | Listed as a place of their own |
| Comments that silence a warning | Hidden in the code | Counted and listed |
| Second approval for a weaker test | Asked for by a rule, nobody checks | The record names who approved it |
| List of changed files, findings, questions | In the record | As before |

## What it looks like

![The empty record](design/empty.txt)

![A complete record](design/complete.txt)

![From the change to the checked record](diagrams/flow.toml)

## What you decide

| Point | What it means |
|---|---|
| Every place needs an answer | Either "harmless" with a reason, or "approved" with a reason and a name. Without it, the check of the record fails. |
| "Harmless" needs no second approval | Most changes to tests are ordinary work. In a trial with 13 public projects, about every fourth change touched a test or a check. |
| All 15 languages from the start | Your decision of 30 December. HTML, Dockerfile, YAML, and Markdown have no tests of their own; there, settings and silenced warnings are found. |
| Still a recommendation | Projects should use the command for reviews, but do not have to. |
| Accepted risk: tricks | The tool compares text. It does not see every trick, for example code outside the tests that always says yes, or a style of tests that its data does not know. The standard lists the known gaps. |
| Accepted risk: careless answers | A reviewer can write "harmless" without looking, and the tool cannot see whether the author answered alone. The reason then stands in the pull request, where you can read it. |
| Very large files | A file over one million characters is not compared. The list then says "not read", and that needs an answer too. |
| Open decisions | None. |

## Promises

| Promise | Kept by |
|---|---|
| A test that disappears from the change is named, in every language with named tests. | `STC-016`, `STC-018` |
| A place cannot be deleted from the record without being noticed. | `STC-021` |
| New tests, moved tests, and other spacing cause no extra work. | `STC-017`, `STC-023` |
| Between the two commits that the output names, no changed file is left out without being named. | `STC-004`, `STC-008`, `STC-011` |
| The command changes nothing, runs nothing, and contacts no server. | `STC-012` |

## The contract in prose

An agent that has to get the tests to pass has two ways. It can repair the code, or it can change the test. The second way
is sometimes right, for example when the wanted behavior changed. But it looks the same in the result: everything is
green.

The standards already say that a weaker test needs the approval of somebody who did not write it. Until now that
somebody had to discover the place in a long change.

The command for reviews now does this search. It compares each changed file before and after. Is a test gone? Is it
skipped now? Does it check less than before? Did a line of it change? Were the settings of a linter, the program that
starts the checks, or a hook touched? Is there a new comment that silences a warning? Each of these places is written into
the record, with the names of the tests.

The tool gives no verdict, because the text does not show the intention. The reviewer answers: harmless, and why; or
approved, by whom, and why. The check of the record looks for the places again, so none of them can be deleted from
it. The summary for the pull request lists all of them.

How a test looks in each language is written in a data file of the standards. If a language is added later, its entry has
to be added too, and the tool says so if it is missing.

The rest stays as it was: the list of files comes from git, each file needs an answer, findings name a concrete case, and
a record of an older state does not count.
