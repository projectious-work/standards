---
title: Decide, revise, and review a system's architecture style against a budget
status: adopted
recorded: 2026-12-13
source: owner, plan for an architecture decision and review skill
roadmap: RM-4
---

## Problem or opportunity

The architecture standard governs the inside of a deployable unit (ports and
adapters, modules, ADRs), but nothing governs choosing how a system is split
into units: layered or modular monolith, service-based, event-driven,
microservices. Teams pick distributed styles they cannot carry, and nobody
notices when an accepted choice no longer fits.

## Proposal

A procedure skill `s-architecture-decision`, generated from a new section of
the architecture standard (`ARC`), with three modes:

- **Decide** for a new system, or a feature that adds a deployable unit:
  compute an advisory complexity budget, rank style options by fit and cost,
  and draft an ADR.
- **Revise** when a trigger fires (team size, a top-three characteristic
  changes, a major incident, a yearly check): re-estimate and supersede the
  ADR when the choice changes.
- **Review** of an existing repository: detect the actual style and its cost,
  and report findings (distributed monolith, boundary drift, layer skipping,
  ADR gaps, stale decisions) with severities to the ticket system
  (`RMP-035`), aligned with `s-security-review`; *ATAM* where a full
  trade-off analysis is needed. Review never changes code.

Parts:

- Style catalogue: an informative table with our own 1–5 ratings, informed by
  Richards and Ford, not copied, marked "first guess, calibrate", plus one
  on-demand reference page per style.
- Budget = (team + operations + horizon + scale) × risk, Fibonacci points,
  computed by the agent with its working shown; no script, never a CI gate.
  Going over budget needs an ADR saying why.
- The inputs and the choice live in the front matter of the style ADR in
  `docs/adrs/` (`ARC-048`), with a `reviewed` date.
- `ARC-046`: the architecture specification ranks its top three quality
  goals (*ISO/IEC 25010*, *Quality Attribute Scenario*).
- New rule: fitness functions; module-boundary and cycle checks run as local
  gates (import-linter, dependency-cruiser, arch-go).
- `ARC-048`: each ADR has a Governance part saying how compliance is
  checked.

Integration with the runtime-structure idea
(`2026-12-13-runtime-structure-patterns.md`): see its proposal; Review mode
checks those rules, and the catalogue gets a simulation-core page.

The new skill description needs about 30 always-on words; the cap of 950
leaves 16. Prerequisite: raise the cap to 1,100 (RM-2).

## Open questions

- Calibration of the ratings and points: first on this company's own
  repositories in Review mode, before the section is final.
- Whether machine validation of the ADR front matter becomes its own idea.
