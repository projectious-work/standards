---
title: Layered settings with a query command
status: adopted
recorded: 2026-12-19
source: owner, standards session
roadmap: RM-7
---

## Problem or opportunity

Values that a repository may want to tune (review rounds, parallel
sub-agents, function length, touch-target size) stand in rule prose. A
repository can change only the few that `standards.toml` knows, a profile
cannot bring its own defaults, and an agent has no command that tells it the
value in force.

## Proposal

Owner's idea: configurable elements in `.standards/`, merged from company
settings, profiles, and project settings, guarded by a schema, with a small
Go tool that returns the resolved configuration to an asking agent.

Suggested shape:

- Three layers, later wins: company defaults and profile defaults, vendored
  in `.standards/` and read-only; project values in `standards.toml`, because
  `.standards/` is verified against `lock.json` and replaced on reinstall.
- Each key has one owning rule, a schema entry, a default, and an override
  policy: `free`, `stricter-only`, or `locked`. Going below a
  `stricter-only` or `locked` value needs an exception (`PRF-005`).
- Two profiles that set one key differently resolve to the stricter value,
  or fail the check when the key has no order; never to the last one listed.
- `standards.py config [<key>] [--explain] [--json]` prints the resolved value
  and the layer it came from. `sync` writes the resolved values into the
  generated skills, so agents see them without a call.

## Decision

The owner decided on 2026-12-19: project values stay in `standards.toml`, and
the query is a command of `standards.py`, not a separate Go tool. Go would add
per-platform binaries, signing, and an SBOM, and consumers need Python for
`check` anyway.

## Open questions

Both are answered in `standards-settings@v1`:

- Which five to ten values come first? Nine numbers: three limits for agents,
  four deadlines for vulnerabilities, the interval of restore tests, and the
  size of touch targets. The function length stays in the linter configuration
  (`ARC-024`).
- Does the vendored bundle need a second, organisation-level layer for
  bundles made with `new-bundle`? No; such a bundle has its own list.
