# Earlier models show how good a new model is

## In short

The chart of AI models shows quality and price. Now well-known earlier models stand beside the quality axis. You see at
a glance that a cheap new model is, for example, almost as good as Claude Opus 5.

## What changes

| Topic | Before | After |
|---|---|---|
| Quality in the chart | A number from 0 to 100 | The number, and earlier models at their height |
| Earlier models | Not in the chart | Up to two earlier versions each of Opus, Sonnet, and GPT |
| Quality axis | Begins just below the weakest current model | Begins just below the weakest earlier model |
| Recommendations | From current models | The same |

## What it looks like

![The chart for debugging with earlier models](design/chart.png)

![The chart for coding, with names that lie close together](design/chart-close.png)

## Options with pros and cons

### Names and dotted lines (recommended)

The name stands left of the axis, and a dotted line runs through the chart.

- For: You see directly between which earlier models a new one lies.
- Against: The chart has more lines.
- Exact comparison: yes

### Names only

The names stand left of the axis, without lines.

- For: The chart stays calmer.
- Against: Far from the axis, the height is hard to compare.
- Exact comparison: no

### Earlier models as normal points

They stand in the chart with their price.

- For: No new kind of mark.
- Against: The chart fills up with models that nobody chooses any more.
- Exact comparison: yes

## What you decide

| Point | What it means |
|---|---|
| The families are Opus, Sonnet, and GPT, two versions each | You check this list before each larger release, together with the providers. |
| Earlier models are never recommended | They have no price in the chart and do not move the lines of efficient models. |
| Accepted risk: no marks in the chart for all task types for now | An earlier model needs a result for every type of task there, and none has them. The page names the models that are missing. |

## Status

| Step | State | Deviation |
|---|---|---|
| Contract | in progress | none |
| Code and tests | done | Written before the approval, as a trial; not on the main line |
| Merge | not started | none |

## Promises

| Promise | Kept by |
|---|---|
| You can place a new model beside earlier ones you know. | `STR-064` |
| Recommendations and the lines of efficient models stay the same. | `STR-063` |
| No test result is invented for an earlier model. | `STR-064`, `STR-065` |
| Charts without earlier models do not change. | `STR-055` |

## The contract in prose

A project can use many AI models, and they differ in price and quality. The standards help with the choice. An agent
collects prices and results of public tests, each with its source and date, and writes them into one file. A tool
checks this file and draws a page and two pictures from it. A person approves each change.

The tool compares models by quality and cost. A model is efficient if no other one is both better and at least as
cheap. Models whose weights are public and models whose weights are not form two groups, each with its own line. If the
project has measured results of its own, they count more than public tests. No missing value is guessed.

The page begins with the main result: which model is the default for the most types of tasks. A table follows with the
default, the stronger model for difficult cases, and the reason. Then come the overview of all models, the charts, and
the data. Colors, typefaces, and logo come from the file in which your company describes them; without one, the page has
a neutral look. If the look or the data changes, a check reminds you to draw the page again.

New are the earlier models. A number such as 47 says little on its own. That is why the chart of quality and token price
now shows models you may know from earlier work. Their names stand left of the quality axis, with their result, and a
dotted line runs through the chart at that height. If two names would overlap, they move apart; the lines stay where they
belong.

An earlier model is only a yardstick. It is never recommended, it has no price in the chart, and it does not change the
comparison of the current models. When an agent collects data, it looks for up to two earlier versions each of Claude
Opus, Claude Sonnet, and GPT. The same rules apply as for all results: each has its source and date, and nothing is
estimated. If an earlier model lacks a result that a chart needs, it has no mark there, and the page says so.
