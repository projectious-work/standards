---
title: Limit what each AI service may receive
status: adopted
recorded: 2026-12-24
source: review of public sources on agent tools, requested by the owner
roadmap: RM-40
---

## Problem or opportunity

`ABL-015` lists the AI services of a repository and `SDC-010` defines data classes,
but nothing connects the two. A listed service could receive customer data although
nobody decided that. Masking tools have gaps: the documentation of K8sGPT says that
its anonymization does not cover events.

## Proposal

Each service names its highest data class (`SDC-026`), confidential data needs an
approval or masking (`SDC-027`), and masking names its gaps (`SDC-028`).

## Decision

The owner adopted the idea on 2026-12-24 for v5.0.0.

## Open questions

- Should `standards.py` compare the names in `service_data_class` with `ai_services`?
