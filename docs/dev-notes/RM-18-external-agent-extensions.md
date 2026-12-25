# RM-18 External skills, plugins, and MCP servers are treated as dependencies

## 2026-12-24 Implementation

- **Scope:** a new section `## External extensions` in the agent building
  standard with `ABL-046` to `ABL-048`.
- **Reuse:** licence, purpose, and waiting time come from the supply chain
  standard and are linked, not restated.
- **Remote MCP servers:** they cannot be pinned, so the reviewed tool list is
  recorded and a change needs a new review.
- **Not covered:** functions the harness provider ships itself, because the
  repository cannot review or pin them one by one.
- **Version:** major (`STD-020`), because products must newly act.
- **No tool check:** `standards.py` does not verify the rules.

## 2026-12-25 Released in v5.0.0

- **Roadmap item:** RM-18, released in v5.0.0 (release commit 1b430b6).
- **Checks on the release content:** 568 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, and v4.2.0. The published
  tag was cloned, installed in an empty repository, and checked.
