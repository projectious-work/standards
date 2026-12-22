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

### Three lists, merged per project

- **Base list**, shipped with the standards: the most important public
  models, frontier and open source. It names model families, not versions or
  prices, so that a new version needs no release of the standards. It starts
  with the current models, including the small and cheap ones, of Anthropic,
  DeepSeek, Google, Meta, MiniMax, Mistral, Moonshot, OpenAI, Qwen, Thinking
  Machines, and Z.ai.
- **Project list**, set by the project on top: any further model it wants
  considered, whatever the reason. A name is enough; the skill researches
  versions, prices, scores, and limits like for the base list.
- **Exclusion list**, set by the project: models, families, or providers it
  does not want, each with a reason. It wins over the other two lists. An
  excluded model is neither researched nor recommended.
- The project also states which models it can really use, including the limits
  of its agent harness. A model it cannot use is never recommended.

### Task types

Twelve types, so that the table stays readable. They group the 44 activities
of the briefing and add three types it lacks: 2D design, physics and
simulation, and presentations and office documents.

| Task type | Examples |
|---|---|
| Planning and architecture | plan a feature, an architecture decision, a migration |
| Coding | implement a specification, write tests, refactor |
| Debugging | find an unknown cause, fix a bug, repair a failing pipeline |
| Review and security | review a change, verify findings, a security review |
| Front end | build a web interface, check accessibility |
| Documentation | write a guide, release notes, a changelog |
| Research | search, compare and check sources, recommend |
| Coordination and operations | direct other agents, triage, release, incidents |
| 2D design | graphics, diagrams, illustrations |
| 3D design | models from reference views |
| Physics and simulation | simulate and check physical behavior |
| Presentations and office documents | slides, reports, spreadsheets |

### Focus of a project

A project names its focus, and changes it when the project moves on. The focus
decides which task types come first in the table and the charts and are
researched first, and how much each counts in the overall ranking. It does not
change which model is best for a single task type.

| Focus | Task types in front |
|---|---|
| `software` | planning, coding, debugging, review, front end |
| `research` | research, documentation, planning |
| `content` | documentation, presentations, research, 2D design |
| `design` | 2D design, 3D design, front end, physics and simulation |

A project can move single task types up or down, or switch them off. The word
is *focus*, because `repository.profiles` already means something else
(`PRF-002`).

### What a refresh does

1. Merge the lists and resolve each entry to its current version.
2. Fetch releases, retirements, prices, and scores, from official sources
   first. Each value carries its source and date. A value that is not found
   stays empty and is reported; it is never invented or taken from another
   version or reasoning level.
3. Update the table of task types, those of the focus first, each with a
   default model, its reasoning level, and a stronger fallback. A type without
   usable evidence says so and gets no recommendation.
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

Projects add their own models to the base list and can exclude models, and the
skill draws the charts. The base list comes from the briefing. The task types
follow the briefing and the owner's additions (2D, 3D, physics,
presentations), and a project weighs them by its focus.

The grouping into twelve types, the four focus names, and their contents are a
proposal, to be settled in the specification.

Not part of it: a separate recommendation for each of the briefing's 44
activities, automatic splitting of tasks, and running the recommended models.

## Open questions

- Who reviews the base list, and how often?
- Can a project name more than one focus, and what are the starting weights? The
  briefing proposes 60% coding, 30% research, and 10% documentation.
- Which public benchmarks fit 2D and 3D design, physics, and presentations?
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
