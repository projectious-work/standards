---
title: Stop unattended agents at fixed limits
status: adopted
recorded: 2026-12-24
source: review of public sources on agent tools, requested by the owner
roadmap: RM-42
---

## Problem or opportunity

The budget standard limits sub-agents, reviews, and repairs, but not the cost and the
length of one run. An unattended agent that is stuck can spend money until somebody
notices. Several tools already have such limits: Omnigent has policies for cost and
tool calls, and Gemini CLI detects repeated identical calls.

## Proposal

A cost limit and a maximum number of tool calls (`BUD-024`), a stop after five
identical calls (`BUD-025`), enforcement by the environment (`BUD-026`), and an honest
end state (`BUD-027`).

## Decision

The owner adopted the idea on 2026-12-24 for v5.0.0.

## Open questions

- Should the standards give default numbers for cost and tool calls once runs have
  been measured?
