---
title: Unattended agents run in a limited environment
status: adopted
recorded: 2026-12-24
source: owner request for further v5.0.0 topics; review of public sources
roadmap: RM-19
---

## Problem or opportunity

An agent that no person watches can damage files outside its task or loosen its
own limits, by mistake or because untrusted content misled it. `SDC-024` and
`SDC-025` cover credentials and network, but not files and configuration.
[NVIDIA's guidance](https://developer.nvidia.com/blog/practical-security-guidance-for-sandboxing-agentic-workflows-and-managing-execution-risk)
calls limits on writes outside the workspace and on configuration files
mandatory.

## Proposal

- The environment limits writes to the workspace (`ABL-049`).
- The agent cannot change its own configuration (`ABL-050`).
- Further isolation is recommended (`ABL-051`).

## Decision

The owner adopted the idea on 2026-12-24 for v5.0.0, with
`ABL-049` and `ABL-050` as mandatory rules.

## Open questions

- Which settings of common harnesses meet the rules? A guide could list them.
