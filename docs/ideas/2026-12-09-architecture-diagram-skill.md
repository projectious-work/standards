---
title: Rules and a skill for architecture diagrams
status: adopted
recorded: 2026-12-09
source: owner, standards-authoring session
roadmap: RM-1
---

## Problem or opportunity

The standards ask for diagrams but do not say how to make them.
`ARC-047` requires *C4-Diagrams* views, `SPL-020` allows a `diagrams/`
folder in a specification, and `VER-014` asks for diagrams as evidence.
There is no rule on notation, tooling, source format, review, or
accessibility, and no skill that guides an agent through drawing one, so
diagrams differ between repositories and drift from the code.

## Proposal

A `Diagrams` section in the architecture standard (one owner, `ARC`) with a
`### Procedure` that becomes a skill `s-architecture-diagram`:

- diagrams as code, in a text source reviewed like code (Mermaid by default,
  because hosts render it; Structurizr DSL or PlantUML only where Mermaid
  cannot express the view); rendered images only where a surface cannot
  render the source;
- the views and when each is needed: C4 context, container and component;
  sequence for a flow across containers; deployment; state for a lifecycle;
  entity-relationship for persisted data;
- each diagram has a title, a scope, a legend for non-obvious notation, and
  element names from the ubiquitous language and the interface catalog;
- accessibility: a text alternative, no meaning carried by colour alone,
  legible in light and dark themes;
- freshness: a diagram changes in the same change as the structure it
  shows, and the review checks it against the code or the specification;
- source evidence: each key element cites where it comes from (file and
  line range at a pinned revision, or a specification requirement ID);
  arrows are cited on the element that owns them;
- honest content: unresolved points are written beside the claim; a
  configuration value or label never becomes a service nobody observed;
  configured, injected, stubbed, and durable components are told apart;
  conditions and gates sit on the arrow they affect; arrow labels state
  action, protocol, direction, and whether the call is asynchronous;
- the procedure: pick the view from the question it answers, draw it from
  the specification or the code, check every element and arrow against the
  source, read the diagram back (answer the original question from the
  diagram alone, ideally by a fresh reviewer), add the text alternative,
  place it (`docs/specs/<slug>/vN/` or `docs/`); stop when every
  responsibility asked for is covered by a source, not at a node count;
- the report states the abstraction level, what was left out, missing
  evidence, and whether the rendering was looked at.

Lessons from studying archify (github.com/tt-a1i/archify, Apache-2.0, read
2026-12-09; not adopted): per-element source citations, the read-back test,
the stop rule, labelled conditions, and the honest report come from there.
Not taken: its proprietary JSON diagram format and interactive HTML viewer
(not reviewable as a diff), its browser render pipeline, and its explainer
and video features.

## Open questions

- Mermaid as the only default, or Structurizr DSL for C4 models with
  several views? Suggested: Mermaid; Structurizr only where one model must
  yield several C4 views.
- Is the agent allowed to check rendering itself (for example `mmdc`), or is
  that a host-side step? Suggested: an optional local syntax check without
  network, never required.
- Does `VER-014` evidence need the rendered image, or is the source enough?
  Suggested: the source with its citations is the evidence; a rendered image
  only where a surface cannot render the source (for example a README SVG).
