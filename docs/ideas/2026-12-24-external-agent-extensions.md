---
title: External skills, plugins, and MCP servers are treated as dependencies
status: adopted
recorded: 2026-12-24
source: owner request for further v5.0.0 topics; review of public sources
roadmap: RM-18
---

## Problem or opportunity

Skills, plugins, hooks, and MCP servers from outside run with the authority of
the agent, and their text steers it. The standards cover the servers the company
builds and the threats at run time (`ANI-045`), but not how an external
extension is chosen, pinned, reviewed, and listed. The
[OWASP Agentic Skills Top 10](https://owasp.github.io/www-project-agentic-skills-top-10/top10.html)
names malicious skills, update drift, and missing governance among the risks.

## Proposal

Pin (`ABL-046`), review (`ABL-047`), and list (`ABL-048`) each external
extension.

## Decision

The owner adopted the idea on 2026-12-24 for v5.0.0, as a mandatory rule.

## Open questions

- Should the inventory get a schema, so that a check can compare it with the
  installed extensions?
