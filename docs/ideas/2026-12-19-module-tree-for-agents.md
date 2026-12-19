---
title: Modular design that keeps AI agents effective, in configurable levels
status: adopted
recorded: 2026-12-19
source: owner, standards session
roadmap: RM-8
---

## Problem or opportunity

Agents work best when an edit needs few, known facts. The architecture
standard already asks for *Hexagonal Architecture*, bounded contexts, deep
modules, module APIs, and acyclic dependencies (`ARC-006` to `ARC-016`) and
for fitness functions (`ARC-070`), but:

- `standards.py check` does not verify that the fitness functions exist;
- modules are one flat level: nothing says how a module is split further,
  where shared code lives, or when to stop;
- specifications do not name the modules a feature touches, so an agent reads
  more than it needs; and
- every application gets the same rules, whatever its size.

What the research supports (read on 2026-12-19; mostly preprints):

- Structure is what agents break: dependency control passed in 2 of 46
  attempts, and 13% of results passed the tests but broke the intended
  structure ([NITR](https://arxiv.org/abs/2603.27745)).
- Executable checks beat prose: 88% against 67% compliance
  ([ContextCov](https://arxiv.org/abs/2603.00822)); 71.8% against 43.8%
  passed on tasks with long instructions
  ([CodeSpec](https://arxiv.org/abs/2607.26777)).
- Having the facts coupled to an edit decides the outcome; an outdated
  standard is worse than none
  ([Coherence Debt](https://arxiv.org/abs/2608.16630)).
- Parallel sub-agents gain 1 to 5 points at up to 3.8 times the cost, and
  breaks come mainly from edits to coupled code
  ([Lyu et al.](https://arxiv.org/abs/2611.33893)).

What speaks against simply adding stricter rules:

- Cleaner code left the pass rate unchanged and saved about 7% of input
  tokens; splitting complex code into helpers saved none
  ([minimal pairs](https://arxiv.org/abs/2605.20049)).
- Structural requirements in the prompt lower pass rates
  ([Constraint Decay](https://arxiv.org/abs/2605.06445)), and asking for
  modules yields files without cohesion
  ([AI-Generated Smells](https://arxiv.org/abs/2605.02741)).
- Newer models divide code better on their own, so fixed size limits age.
- No study found tests module size, interface width, or a nested module tree
  directly.

Theory behind a tree: Parnas, Clements, and Weiss, "The Modular Structure of
Complex Systems" (1985), organise hundreds of modules as a tree with a module
guide, so that a reader finds the relevant ones; Simon, "The Architecture of
Complexity" (1962), on near-decomposability; Sangal et al. (OOPSLA 2005), a
hierarchy over a dependency matrix with design rules. Limit: Tarr et al.
(ICSE 1999), concerns that cut across any single decomposition.

## Proposal

A repository chooses one modularization level:

| Level | What applies |
|---|---|
| `none` | No modularization rules. For scripts, documentation, and prototypes. |
| `minimal` | *Hexagonal Architecture* and *Domain-Driven Design*: ports and adapters, inward dependencies, bounded contexts with explicit APIs. |
| `advanced` | `minimal` plus the module tree below. |

The owner wants the level configurable per project. The value belongs in
`standards.toml`, with its default and schema in the vendored `.standards/`,
because `.standards/` is verified against `lock.json` and replaced on
reinstall (decision on RM-7, `2026-12-19-layered-settings.md`).

### The module tree (`advanced`)

The tree describes ownership; dependencies are a second, restricted graph on
top of it.

1. Each module hides one decision that can change on its own.
2. Outsiders see only a module's public API; its submodules are private.
3. Siblings use each other only through those APIs and never in a cycle, at
   any level.
4. Shared code lives at the lowest common parent of its users; general code
   goes into a small, declared foundation module.
5. Each level is small enough to check that its parts do not overlap and that
   nothing is missing.

Stop splitting when a part would not change independently, its interface would
be nearly as complex as its content, it cannot be tested through its own API,
or it needs its parent's internals.

### Effect along the chain

- **Concept:** names the capabilities and what each one owns.
- **Architecture:** holds a machine-readable module map as a tree: hidden
  decision, public API, allowed dependencies, and owner of each module.
- **Feature:** names the modules it touches and the architecture sections it
  needs; crossing many modules triggers a design review, not a ban.
- **Plan:** every interface between work packages has one owner; tightly
  coupled work stays with one agent.
- **Code:** boundary checks are generated from the map and run in the local
  fast gate (`VER-017`). Change spread and file size are warnings only.

Candidate tools: Go `internal/` directories, Rust `pub(super)` and
`pub(in path)`, import-linter and Tach for Python, dependency-cruiser for
TypeScript, ArchUnit for Java, Bazel visibility. Tools enforce a tree; they
do not decide the right one, which stays a design decision.

### Pilot

`scripts/standards.py` has 163 top-level functions and classes and no call
cycles; about 78% of their lines have one owner below `main`, and 47 of them
are shared across branches. Split it along that tree and run the same agent
tasks before and after: success, tokens, and broken tests. Consumers receive
one file, so the split needs a bundling step.

## Open questions

- Which level is the default? The `minimal` rules apply to every application
  today, so `none` would relax them and `advanced` would add to them.
- Does `none` also drop the fitness functions of `ARC-070`?
- May one part of a repository use a higher level than the rest?
- Does the tool generate the checks for each language, or only verify that
  they exist? The product is not a policy engine (`STS-007`) and needs only
  Python and git (`STS-024`).
- Does the pilot show a benefit large enough for `advanced`?
