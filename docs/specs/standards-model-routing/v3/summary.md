# The page for the choice of models begins with the answer

## In short

One command draws a page that shows which AI model does which type of task, and why. This page now begins with the
answer, and it has the look of your company.

## What changes

| Topic | Before | After |
|---|---|---|
| Beginning of the page | A question as heading, then links | The main result as heading, then a table |
| Reasons | Only in the data file | In the table, one for each type of task |
| Look | Fixed colors of the program | Colors, typefaces, and logo of your company, or a neutral look |
| Reminder | When the data changed | Also when the look changed |

## What it looks like

![The page with invented models](design/page.png)

![A chart with the same values](design/chart.png)

![The page with the look of an invented company](design/page-company.png)

## What you decide

| Point | What it means |
|---|---|
| The heading is a result | It names the model with the most types of tasks. This is a count, not a judgment of the model. |
| Charts keep questions as titles | A result as title was rejected, because a program could claim more than the data show. |
| Charts are out of date after the update | Each repository with such a page draws it once again. Until then a check reminds and does not fail. |
| No page without a valid look | An error in the file with the look, or in the settings that name it, stops the command. |

## Status

| Step | State | Deviation |
|---|---|---|
| Contract | in progress | none |
| Code and tests | done | Written before the approval, as a trial; not on the main line |
| Merge | not started | none |

## What you or others have to do

| Who | What to do |
|---|---|
| Whoever has such a page in a repository | Run the command once after the update |
| Everyone else | Nothing |

## Promises

| Promise | Kept by |
|---|---|
| All values, comparisons, and recommendations stay the same. | `STR-019`, `STR-025`, `STR-049` |
| The first thing you read is which model does which task. | `STR-060`, `STR-061` |
| The page needs no network and runs no program. | `STR-041`, `STR-056` |
| The same data and the same look give the same files. | `STR-031` |

## The contract in prose

A project can use many AI models, and they differ in price and quality. The standards help with the choice. An agent
collects prices and results of public tests, each with its source and date, and writes them into one file. A tool
checks this file and draws a page and two pictures from it. A person approves each change.

The tool compares models by quality and cost. A model is efficient if no other one is both better and at least as
cheap. Models whose weights are public and models whose weights are not form two groups, each with its own line. If the
project has measured results of its own, they count more than public tests. No missing value is guessed.

New is how the page begins. Its heading is the main result: which model is the default for the most types of tasks. A
table follows with the default, the stronger model for difficult cases, and the reason. Then come the overview of all
models, the charts, and the data, as before.

New is also the look. Colors, typefaces, and logo come from the file in which your company describes them, the same as
for the approval page. Without such a file, the page has a neutral look. The page names the look it was made with. If
the look or the data changes, a check reminds you to draw the page again. If the file with the look has an error, the
tool says so and writes nothing.
