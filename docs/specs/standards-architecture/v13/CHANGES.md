# Changes from standards-architecture@v12

Rationale: the reader of an approval page can try, set, and order things on it (roadmap item RM-55).

- Added: `STA-075` (script of the page, prototypes in a frame).
- Changed: `STA-066` (when a page has a script), `STA-067` (two more messages), `STA-068` (which scripts the policy allows, `--hosted`), `STA-069` (a rulebook may leave out the new parts).
- Retired: none.

Files that differ from v12: `SPEC.toml` (version, `supersedes`, `roadmap`, answers, views), `requirements.md` (the requirements, threat table, title), `interfaces.toml` (module `review`, `command.spec-page`, formats `prototype` and `values`, checks `specs.values` and `specs.prototype`, header), `journeys.md` (A14, table of the proofs, title), `overview.md` (title, "Changes from v12" in place of "Changes from v11", D-24, three risks, open points, trace, release), `summary.md`, `CHANGES.md`, `diagrams/context.toml`, `diagrams/container.toml` (what is new).
