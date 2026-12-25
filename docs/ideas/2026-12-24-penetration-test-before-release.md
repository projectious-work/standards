---
title: Penetration test and security gate before a release
status: adopted
recorded: 2026-12-24
source: owner's feature list for v5.0.0
roadmap: RM-31
---

## Problem or opportunity

A release needs the full security test plan, which tests known classes one by
one. Nobody takes the view of an attacker or combines weaknesses.

## Proposal

A penetration test in the skill `s-security-test`, scaled to the changed
surfaces, and a gate for open findings (`SCT-022` to `SCT-025`).

## Decision

The owner adopted the idea on 2026-12-24 for v5.0.0.

## Open questions

- Which effort is reasonable for a small product? The first runs show it.
