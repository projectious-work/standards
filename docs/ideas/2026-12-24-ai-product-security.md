---
title: Security rules and red-team runs for products with AI models
status: adopted
recorded: 2026-12-24
source: owner's feature list for v5.0.0
roadmap: RM-30
---

## Problem or opportunity

The standards cover agents that work on a repository and operations offered to
agents, but not a product with its own AI model, such as a chat assistant or a
search over documents. OWASP lists the
[ten main risks](https://genai.owasp.org/2026/08/03/owasp-genai-llm-top-10-2026)
of 2026.

## Proposal

Rules for the product (`SEC-038` to `SEC-046`) and a red-team run with a
versioned corpus (`SCT-026`).

## Decision

The owner adopted the idea on 2026-12-24 for v5.0.0.

## Open questions

- Is five runs per case enough? It is a starting value.
