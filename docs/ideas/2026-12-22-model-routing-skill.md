---
title: A skill keeps each project's choice of models per task current
status: adopted
recorded: 2026-12-22
source: owner, standards session; the owner's briefing on model comparison and task routing (v3)
roadmap: RM-11
---

## Problem or opportunity

`BUD-015` asks for the cheapest model that does a task reliably, and
`ABL-015` makes a repository declare its models. Nothing helps a repository
to find out which model that is:

- Models, prices, and scores change within weeks, so a choice made once is
  soon outdated, and nothing reports that.
- A general ranking does not know which models a project can use, or that it
  prefers a certain model, for example because it hosts the model itself.
- People cannot see at a glance which model does which task, and why.

## Proposal

An on-demand skill (working name `s-model-routing`) that researches the
models a project can use and proposes which model takes which task.

### Two lists, merged per project

- **Base list**, shipped with the standards: the most important public
  models, frontier and open source. It names model families, not versions or
  prices, so that a new version needs no release of the standards.
- **Project list**, set by the project on top: any further model it wants
  considered, whatever the reason. A name is enough; the skill researches
  versions, prices, scores, and limits like for the base list.
- The project also states which models it can really use, including the limits
  of its agent harness. A model it cannot use is never recommended.

### What a refresh does

1. Merge both lists and resolve each entry to its current version.
2. Fetch releases, retirements, prices, and scores, from official sources
   first. Each value carries its source and date. A value that is not found
   stays empty and is reported; it is never invented or taken from another
   version or reasoning level.
3. Update a table of about eight frequent task types, each with a default
   model, its reasoning level, and a stronger fallback.
4. Redraw the charts, and open a pull request that says what changed and why.

### Charts

Drawn from the project's data file, as files in the repository that open
without a server:

- **Pareto chart:** quality against cost. A point is a model at one reasoning
  level. The efficient ones are marked, and so are the models the project
  uses, with their tasks.
- **Matrix:** task types against models, with default, fallback, and the
  basis of each choice.

Each chart shows its date and what its axes measure. Token price and cost per
task never share an axis: until costs per task exist, the chart is labelled as
a price view.

## Decision

The owner adopted the idea on 2026-12-22 with these conditions:

1. **Procedure here, data in the project.** The standards ship the skill and
   the base list; prices, scores, and recommendations live in a file of the
   project (working name `models.toml`).
2. **A reminder, not a timer.** A skill does not start itself.
   `standards.py check` warns when the file is older than a limit, for example
   30 days. A person or a scheduled agent then starts the refresh.
3. **The skill proposes, a person approves.** It never changes the models or
   services declared under `ABL-015` without that approval.
4. **Benchmarks are only a start.** Each recommendation says whether it rests
   on public benchmarks or on the project's own results, which grow from the
   records of `BUD-020`. The goal is the cost per accepted task.

Projects add their own models to the base list, and the skill draws the
charts.

Not part of it: the briefing's catalog of 44 activities, automatic splitting
of tasks, and running the recommended models.

## Open questions

- Which model families are on the base list, and who reviews it how often?
- Can a project remove entries of the base list, or only add to it?
- Which eight task types come first?
- How does `models.toml` relate to `agents.models` in `standards.toml`, so that
  no model is declared twice (`STD-013`)?
- Which sources may a refresh use, and do their terms allow storing the values
  in a public repository?
- What does the skill do where no public price exists, as for a self-hosted
  model: ask for the project's own cost, or leave the model out of the Pareto
  chart?
- Which format do the charts have (SVG, HTML, or both), and does a script of
  the bundle draw them, so that the same data gives the same picture?
- How does the skill stay clear of other routing tools that a repository uses
  (`STD-014`)?
