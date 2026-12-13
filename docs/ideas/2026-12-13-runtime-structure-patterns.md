---
title: Runtime-structure rules and a real-time overlay from Game Programming Patterns
status: adopted
recorded: 2026-12-13
source: owner, standards session (review of Nystrom, Game Programming Patterns)
roadmap: RM-3
---

## Problem or opportunity

The architecture standard governs boundaries, modules, and code conventions,
but not how a running unit is structured: global access points, implicit
state, event queues, observers, undo, and determinism. These are the defects
that Robert Nystrom's *Game Programming Patterns* (2014,
<https://gameprogrammingpatterns.com/>) dissects, and most of them are not
specific to games. The book's text is CC BY-NC-ND 4.0, so the standards cite
its chapters and state rules in their own words; nothing is adapted from it.

The company also wants to build games and simulations. For those, frame
loops, fixed time steps, data layout, and spatial queries decide whether the
product works at all, and no standard covers them.

## Proposal

Three tiers, each owned by one standard:

1. **Runtime structure** (all software): a new section in the architecture
   standard (`ARC`), about six rules.
   - Dependencies are explicit; no *Singleton* or service locator outside the
     composition root.
   - Lifecycles with more than two states are explicit state machines
     (*Finite State Machine*); statecharts where states nest.
   - Queues and buses state their bound, ordering, and behaviour on overflow
     and failure.
   - Observers unsubscribe with the lifetime of their subject or listener.
   - Mutating user actions are commands with an inverse, or are marked
     not undoable.
   - Code that must replay or be tested deterministically reads no wall
     clock, unordered iteration, or unseeded randomness (with `VER-010`).
2. **Measure first** (all software): two or three rules in the application
   profiles standard (`PRF`) or the architecture standard, whichever owns
   performance: pools, caches, spatial indexes, and data-layout changes need a
   recorded measurement; every cache names its invalidation rule and owner.
3. **Real-time overlay** (games and simulations): a new conditional overlay
   `realtime` in `application-profiles.md` and a new standard read on demand
   through `s-architecture`: fixed simulation step with decoupled rendering
   and a capped frame time, double buffering, a defined update order,
   entity-component-system and data-oriented layout where measurements
   justify them, choosing a spatial partition, and embedded scripting through
   a sandboxed runtime (Lua, WebAssembly) instead of a home-made interpreter.

Left out: Prototype, Subclass Sandbox, Flyweight, and Update Method as
general rules; they are superseded or too narrow.

Integration with the architecture decision skill
(`2026-12-13-architecture-decision-skill.md`): one owner, `ARC`, and four
seams, not one merged item.

- Review mode of `s-architecture-decision` checks the runtime-structure
  rules and reports them with its other findings.
- The fitness-function rule serves both: boundary and cycle checks, and a
  check that only the composition root resolves services.
- The style catalogue gets a page for a simulation core (fixed-step loop,
  components), chosen when time behaviour or determinism is a top-three
  characteristic; the event-driven page cites the queue rules.
- Both use the same quality vocabulary (*ISO/IEC 25010*, *Quality Attribute
  Scenario*); the overlay states its frame budget as a scenario.

They stay separate roadmap items because they differ in size and risk: the
runtime rules need no new skill and no word budget, so they can ship before
the decision skill.

## Open questions

- Does "measure first" belong in `PRF` or in `ARC`? Owner of performance
  rules to be confirmed when writing the brief.
- Name of the overlay: `realtime` or `simulation`.
- Whether the real-time standard needs its own skill later, or stays on
  demand.
