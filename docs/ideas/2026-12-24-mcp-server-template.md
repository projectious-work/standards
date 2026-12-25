---
title: Template for new MCP servers
status: adopted
recorded: 2026-12-24
source: owner's feature list for v5.0.0
roadmap: RM-35
---

## Problem or opportunity

The rules and the procedure for MCP servers exist (`ANI-053` to `ANI-071`), but
each server starts from an empty directory.

## Proposal

A template with SDK, tests, evaluation, and packaging that meets the rules from
the first commit.

## Decision

The owner adopted the idea on 2026-12-24 for a release after v5.0.0.

Python comes first, because it is the language of the company tools. The template
lives in its own repository, because `STS-008` keeps MCP servers out of the standards.
