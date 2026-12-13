# RM-1 Architecture diagram rules and skill

## 2026-12-13 Released in v3.1.0

- **Roadmap item:** RM-1, released in v3.1.0. Readers: maintainers of the
  standards and agents that draw diagrams.
- **Scope:** `## Diagrams` in the architecture standard (`ARC-051` to
  `ARC-058`) and the procedure `ARC-059`, generated as the skill
  `s-architecture-diagram`. The idea is
  `docs/ideas/2026-12-09-architecture-diagram-skill.md`.
- **Behavior and boundaries:** Mermaid by default; Structurizr only for
  multi-view C4 models. One view answers one question; every element cites
  its source; each diagram has a text alternative and passes a read-back
  test. Architecture decisions stay in `s-architecture`, UI charts in
  `s-ui-design`.
- **Decisions:** a direct change to the standards through the
  `s-standard-design` procedure, so the item has no specification
  (`specs: []`). Lessons from archify (see the idea) were taken as rules, not
  as a tool dependency. Five skill descriptions were shortened so the
  always-on briefings stay within the 950-word cap of
  `standards-architecture@v1` (now 934 words).
- **Tests:** `sync --check` exit 0; unit tests 280 OK (2 skipped). Tests
  cover the procedure count, the reworded descriptions, and the changed
  skill set.
- **Consequences:** a new generated skill; consumers run `standards.py sync`.
  No migration.
- **Follow-up:** the always-on cap is nearly used; raising it is planned in
  `standards-architecture@v2`.
