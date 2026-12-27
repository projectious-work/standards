---
title: Projects see whether the standards are followed
status: adopted
recorded: 2026-12-27
source: owner's request
roadmap: RM-72
---

## Problem or opportunity

The standards reach a project through skills, the always-on text, and checks. Nobody sees
how much arrives: which skills are used, which never, and which rules are broken anyway.
RM-52 tests whether a model picks the right skill from a list, and RM-64 whether one skill
improves a result. Neither looks at the daily work of a project. In a test by
[JetBrains](https://blog.jetbrains.com/ai/2026/07/ponytail-skill-claude-tested/) an agent
loaded an offered skill in none of ten sessions.

## Proposal

Five measurements. The first four look at a project, the last one at the standards.

| Measurement | Question | Source |
|---|---|---|
| Use of skills | Which skills are used, which never, which were missing? | entries by the skills, finished sessions |
| Results of checks | How many checkable rules hold at the first run? | project checks |
| Findings in reviews | Which violations does only a reviewer find? | review records, pull requests |
| Exceptions | Which rules are switched off or skipped most often? | `standards.toml`, skipped checks |
| Test tasks | Does an agent follow a standard without being told? | test suite in this repository |

The result counts more than the use: a skill can be loaded and ignored, and a rule can be
followed without its skill.

### Use of skills

- **Entry:** each generated skill gets one line that asks the agent to run a short command
  of `standards.py`. The command appends the date, the skill, the harness, and a random
  session identifier. It records no person, no task, and no text of the conversation.
- **Place:** not in `.standards/`. A file added there makes `standards.py check` fail with
  "vendored files modified", and the next `install` removes it. Candidate:
  `.agents/usage/`, one file per session, so that parallel branches do not conflict.
- **Limit:** the line is a request, so entries will be missing. The numbers show a trend.
- **Second source:** an agent can also open the standard without its skill and then never
  sees the line. The retrospective therefore counts loaded skills, opened skill files, and opened standards in the finished
  sessions, and says how many sessions it read. "Never used" is said only with that number.
- **Later, if the gaps matter:** a hook of the harness writes the entry without the agent.
  Claude Code runs [hooks](https://code.claude.com/docs/en/hooks) on tool calls; the page
  on [Codex hooks](https://learn.chatgpt.com/docs/hooks.md) names no event for skills. Both
  ask for trust in a project's hooks, so this does not replace the line.

### Skills that were missing

The [learning run](../../standards/agent-use.md#learning-run) and the retrospective
(`AUS-017`) get one more step:

1. Name the skills that fit the task and the changed files, before looking at the use.
2. Compare them with the skills and standards that were used.
3. Give each gap one cause: not offered, description did not fit, standard opened
   directly, overlooked, or left out on purpose.
4. Say whether the gap did harm, for example a rule that was broken. A gap without harm
   needs no measure.

Causes that come back lead to the usual proposals (`AUS-037`), such as a better
description. A skill that nobody needs over a long period is merged or removed.

### Results of checks

At a merge every check is green, so the final state says nothing. The first run of a change
counts: rules checked, rules broken, by rule ID. The trend per release shows whether agents
follow the rules or are only corrected by the checks. The report also names the share of the
rules that no program checks. This builds on the project checks (idea
`2026-12-27-project-checks-from-standards.md`) and on the runs per occasion (RM-70).

### Findings in reviews

Each finding names the rule ID and where it was found: check, review, or after the merge.
Rules that are often found late need a check (`ABL-025`) or a clearer text.

### Exceptions

A report lists the exceptions (`PRF-005`) and skipped checks per rule, with age and
expiry. One rule with exceptions in several projects is a sign that the rule is wrong.

### Test tasks as a test suite

Small tasks in this repository, each for rules of one standard, in an empty sample project:

- The task does not name the skill or the rule. A hidden grader checks the result
  (`ABL-044`), and control cases test the grader first (`ABL-055`).
- Several runs per task. The record holds the model, the version of the standards, the
  rules kept, the skills loaded, and the cost.
- A comparison without the standards shows which rules a model follows anyway (`ABL-056`).
- The suite needs a model, takes money, and varies from run to run. It is therefore not
  part of the normal tests. It runs before a major or minor release and for a new model.
- The measurement of `s-html-pages` in RM-64 is the pattern: 24 runs with four tasks.

### Order

1. Use of skills and the step for missing skills.
2. Test suite, first for the five standards with the most frequent work.
3. Report on exceptions.
4. Findings with rule IDs.
5. Results of checks, once the project checks exist.

No number becomes a target or a gate at first: whoever is measured by the number of loaded
skills loads them for the number.

## Decision

The owner asked on 2026-12-27 for the use of skills with a look back at missing ones, and on
the same day for the other four measurements, with the test tasks as a test suite in the
standards. A trend instead of an exact count is enough for a start. Release and details are
open.

## Open questions

- Are the usage files committed? Without that, sessions in the cloud lose them; with it,
  every work branch carries one more file.
- Is the entry on by default, or does a project switch it on in `standards.toml`? A public
  project would show how it works.
- Which project is the first trial? This repository is a poor one, because agents here open
  the standards themselves.
- What may one run of the test suite cost, and with which models?
- Does one report show all five measurements, or does each stay where its data is?
