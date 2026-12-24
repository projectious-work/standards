---
title: New package versions wait and new packages are looked up
status: adopted
recorded: 2026-12-24
source: owner request for further v5.0.0 topics; review of public sources
roadmap: RM-17
---

## Problem or opportunity

- Malicious releases of packages are often found within days. Of ten attacks
  examined in [one analysis](https://nesbitt.io/2026/03/04/package-managers-need-to-cool-down.html),
  eight had a window of less than a week. The standards ask for a review of
  updates, but not for a wait.
- Models invent package names, and attackers register them. A 2025 study found
  invented names in 5.2% of the samples of commercial models and 21.7% of those
  of open models
  ([summary](https://labs.cloudsecurityalliance.org/research/csa-research-note-slopsquatting-ai-supply-chain-20260419-csa/)).

## Proposal

- Versions wait seven days; security fixes do not (`SSC-031`).
- A new package is looked up in its registry before it is installed
  (`SSC-032`).

## Decision

The owner adopted the idea on 2026-12-24 for v5.0.0, as a mandatory rule.

## Open questions

- Is seven days the right wait? It is a starting value.
- Should `standards.py check` verify the setting of common package managers?
