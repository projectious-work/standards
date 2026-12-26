# Changes from standards-architecture@v13

Rationale: a code review can show that it left out no file (roadmap item RM-62).

- Added: `STA-076` (command `change-review`).
- Changed:  `STA-051` (the tool also reads the record that the caller names).
- Retired: none.

Files that differ from v13: `SPEC.toml` (version, status, `supersedes`, basis, `roadmap`, answers, views), `requirements.md` (the requirements, threat table, title, basis reference), `interfaces.toml` (module `changes`, module `commands`, `command.change-review`, format `review-record`, header), `journeys.md` (A16, table of the proofs, title, basis reference), `overview.md` (title, basis references, "Changes from v13" in place of "Changes from v12", modules, runtime view, D-25, one risk, open points, trace), `summary.md`, `diagrams/context.toml`, `diagrams/container.toml` (what is new), `diagrams/components.toml` (new).
