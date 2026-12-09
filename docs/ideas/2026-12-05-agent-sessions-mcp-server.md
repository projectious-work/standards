---
title: MCP server for external agent sessions
status: open
recorded: 2026-12-05
source: owner, v3.0.0 planning session
---

## Problem or opportunity

An orchestrating agent (Claude Code) cannot hand work to models from other
providers in a controlled way. A local MCP server could start and steer
external agent sessions (runtime OpenCode, models through OpenRouter) on
demand.

## Proposal

Build the server as a product of its own, in its own repository, under these
standards (spec-driven cycle, `ANI-053` to `ANI-071`, `s-mcp-server`). It has
no tie to this repository: no `standards.toml` setting, no generated
configuration, no catalog entry here.

## Open questions

- Repository name.
- Which session operations the first version offers.
