# v3.2.0

> Minor release: architecture style decisions with s-architecture-decision, runtime-structure and performance rules, the realtime overlay for games and simulations, and an always-on budget of 1,100 words.


Minor release: architecture style decisions with `s-architecture-decision`,
runtime-structure and performance rules, the `realtime` overlay for games
and simulations, and an always-on budget of 1,100 words.

## Added

- Conditional overlay `realtime` (`PRF-037`, `PRF-038`; also in
  `repository-settings-v1`) and `realtime-simulation.md` (prefix `RTS`,
  `RTS-001` to `RTS-020`) for games and simulations: fixed simulation steps
  with interpolated rendering and a capped frame time, a documented update
  order with double buffering and deferred spawns, deterministic simulation
  for replays and netcode, an authoritative server, data-oriented layout,
  pools and spatial structures against measurements, sandboxed scripting,
  validated content, assets outside Git history, and headless tests. Read on
  demand by `s-architecture`. The style catalogue (`ASD-007`) gains a
  simulation-core style. Roadmap: RM-5.
- `architecture-style-decisions.md` (prefix `ASD`, `ASD-001` to `ASD-017`):
  choosing how a system is split into deployable units. Our own style
  catalogue (nine styles, ten characteristics, points), add-ons, an advisory
  complexity budget, the `architecture` front matter of the style ADR,
  revision triggers, and review checks with severities. Read on demand by
  `s-architecture`. Roadmap: RM-4.
- Procedure skill `s-architecture-decision` (Decide, Revise, Review),
  generated from `## Deciding an architecture style`.
- `ARC-069` (top three quality goals with quality-attribute scenarios),
  `ARC-070` (fitness functions in the local fast gate), `ARC-071` (Governance
  section in every ADR).
- Runtime-structure rules in the architecture standard (`ARC-060` to
  `ARC-065`): explicit dependencies (no singleton or service locator outside
  the composition root), explicit state machines, bounded queues with stated
  ordering and failure behaviour, observer lifetimes, undoable commands, and
  reproducible code. Performance rules (`ARC-066` to `ARC-068`): optimize
  only against a recorded measurement, every cache names its invalidation
  owner, and performance targets are quality-attribute scenarios. They draw
  on Nystrom's *Game Programming Patterns* (cited, not adapted). `s-architecture`
  covers them. Roadmap: RM-3.

## Changed

- The always-on budget (briefings plus all skill descriptions) rises from
  950 to 1,100 words (`limits.always_on_words` in `standards/bundle.toml`),
  so new skills can be described.
  Spec: standards@v2, standards-architecture@v2, standards-authoring@v2.


[GitHub release v3.2.0](https://github.com/projectious-work/standards/releases/tag/v3.2.0)


---
Source: https://projectious-work.github.io/standards/changelog/v3-2-0/index.md
