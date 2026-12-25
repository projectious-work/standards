---
title: Contracts that a person can read and approve quickly
status: adopted
recorded: 2026-12-25
source: owner, project thread of 2026-12-25
roadmap: RM-47
---

## Problem or opportunity

The owner approves every specification, but a version is written for the people and
agents who build it. The reader has to find the subject, the change, and the decision
in several files. Diagrams and screen designs are optional, so nobody notices when
one is missing.

## Proposal

- Each version starts with a summary in plain words: subject, change, approval,
  promises, and then the whole contract in prose.
- Each version shows the diagrams and screen designs that fit its kind, or says why
  one does not apply.
- Each request for approval comes with an HTML page that starts with this summary
  and the most important screens.

## Decision

The owner asked for it on 2026-12-25 for one of the next releases.

## Open questions

- Which release: v5.0.0, or a later major version? New specification versions must
  act on the rules, so a minor version does not fit.
