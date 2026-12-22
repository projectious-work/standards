---
title: Evidence-led work when a result must match something that exists
status: adopted
recorded: 2026-12-20
source: owner, standards session; review of the public plugin blender-anything
roadmap: RM-10
---

## Problem or opportunity

Much agent work rebuilds or describes something that already exists: a
migration, a UI rebuilt from screenshots, reverse engineering, a performance
analysis, research. The result can look right while parts of it are invented,
and the reader cannot tell which.

The standards cover pieces of this, but no method:

- `COM-009` flags unverified claims in messages, not in the delivered result.
- `AUS-023` lists unverified claims in a handover.
- `SDC-007` requires synthetic fixtures, not fixtures with a known answer.
- The [refactoring standard](../../standards/refactoring.md) adds
  characterization tests, but only for code behind a public boundary.

The plugin [blender-anything](https://github.com/TiElixir/blender-anything/tree/8469b2a9404c86e91ce37c18ca13325ec6aaa247)
(MIT, read at commit `8469b2a` on 2026-12-20, not run) rebuilds a filmed place
in 3D and shows such a method in practice:

- It measures first and models second, so that later questions have an answer
  that can be checked.
- It labels every object `measured`, `estimated`, or `guessed`, with the basis
  and, where known, the error. Objects without a label appear in the same
  table, so nothing invented hides.
- It puts the result beside the original, lists the differences, and changes
  one group of things per round.
- Its tests use made-up scenes with known answers and realistic mistakes, and
  check that the stated errors are honest.
- It compares a person's edited file with its own last version before
  replacing it.
- It names early the cases the method does not fit.

What speaks against copying it as it is:

- It publishes no comparison with and without the skill, so its benefit is
  not shown.
- Its two skill evaluations are graded by a model, and the known answers lie
  in the same folder as the input, where an agent may find them.
- Its scope is 3D scenes. A project that needs those can install the plugin.

## Proposal

A standard of kind `practice` with about eight to ten rules, and an on-demand
skill (working name `s-evidence`). It takes the method, not text or code, from
the plugin. Draft content:

1. **Fit:** before starting, say whether the method suits the task, and name
   the parts it does not suit.
2. **Reference:** name what the result must match, and keep an unchanged copy
   or a fixed version of it.
3. **Measure first:** collect the facts that decide the structure before
   building; take a second, independent source where one exists.
4. **Label:** each part of the result is `measured`, `estimated`, or
   `guessed`, with its basis and, for numbers, its error. A guess is never
   reported as a measurement, and unlabelled parts are listed.
5. **Compare:** put result and reference side by side, list the differences
   before calling the work done, and change one group of things per round.
6. **Known answers:** test a measuring tool on synthetic cases whose answer is
   known, with realistic errors, and keep the answers away from the agent
   under test.
7. **People's edits:** before replacing a generated file, find out what people
   changed in it and carry that over.
8. **Report:** main results with their errors, what is estimated or guessed,
   and the remaining differences.

Examples of the labels outside 3D work:

| Work | `measured` | `estimated` | `guessed` |
|---|---|---|---|
| Migration | behavior seen in a test against the old system | read from its code, not run | no source found |
| UI from screenshots | size read from the image at a known scale | typical size of such a control | a state no screenshot shows |
| Performance | profiler result with its spread | calculated from the algorithm | expected, not checked |

### Trial before release

Run three or four real tasks of different kinds with and without the skill,
with the same model and prompt and at least two repeats each. Compare wrong
claims presented as fact, differences from the reference that were not
reported, correctness against hidden answers, and tokens. Release the standard
only if it reduces wrong or hidden claims at an acceptable cost, because every
skill description adds words to each session.

### Input from a review of agent sources

Issue 66 (2026-12-22) adds three points for the draft:

- **Two more labels for research:** `cited` (a source says so, not checked) and
  `inferred` (follows from other statements).
- **A correct source does not prove the claim.** The method asks whether the
  cited passage supports the statement.
- **State what was examined:** "not found" differs from "absent", and "read"
  differs from "run".

For the trial, `ABL-044` applies: the answers and graders stay out of reach of
the agent under test.

## Decision

The owner adopted the idea on 2026-12-22, on the condition that its release
depends on the trial above: without a shown reduction of wrong or hidden
claims at an acceptable cost, the standard is not released.

## Open questions

- Is this a standard of its own, or an extension of agent use
  (`agent-use.md`) and agent communication? `STD-013` allows one owner per
  topic.
- When does it apply: only to work with an existing reference, or also to
  research and analysis without one?
- Where do the labels live: a table in the pull request, a file beside the
  result, or both?
- Do three labels suffice, or does research also need `cited`?
- Should carrying over people's edits become an always-on rule instead,
  because it protects work in every task?
- Which tasks, and what token budget, does the trial get?
