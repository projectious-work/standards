---
title: Acceptance tests are tested before they count
status: adopted
recorded: 2026-12-25
source: review of agent instructions from outside the company, requested by the owner
roadmap: RM-57
---

## Problem or opportunity

The spec-driven cycle has the acceptance tests reviewed only after integration
(`SDD-043`). A test that checks too little passes, and nobody looks at it before then.

## Proposal

Two rules: an independent comparison of the tests with the contract (`SDD-056`), and one
run without the implementation in which they have to fail for the right reason (`SDD-057`).

## Decision

The owner adopted the idea on 2026-12-25 for v5.1.0.

## Open questions

- None.
