---
title: Look for existing code before writing new code
status: adopted
recorded: 2026-12-26
source: review of the public repository ponytail, requested by the owner
roadmap: RM-63
---

## Problem or opportunity

`ARC-005` asks for the simplest design, but does not say where to look first. Agents
write helpers and components that the repository or the platform already has.

## Proposal

One rule with a fixed order (`ARC-081`): no code, the repository, the standard library or
platform, an installed dependency, then the least new code.

## Decision

The owner adopted the idea on 2026-12-26 for v5.1.0.

## Open questions

- How large is the effect in our own projects? `ABL-056` says how to measure it.
