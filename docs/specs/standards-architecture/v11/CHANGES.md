# Changes from standards-architecture@v10

Rationale: a release tag is set by a command that checks the merged release first (roadmap item RM-38).

- Added: `STA-072` (command `release-tag`), `STA-073` (how the tag is written).
- Changed: `STA-004` (names `STA-073` as the exception), `STA-050` (git writes a tag to its own directory).
- Retired: none.

Files that differ from v10: `SPEC.toml` (version, status, `supersedes`, basis, `roadmap`, answers, views), `requirements.md` (the requirements, threat table, secrets, cryptography, title, basis reference), `interfaces.toml` (module `releases`, module `commands`, `command.release-tag`, rule `determinism`, header), `journeys.md` (A15, table of the proofs, title, basis reference), `overview.md` (title, basis references, "Changes from v10" in place of "Changes from v9", modules, runtime view, D-22, one risk, trace, release), `summary.md`, `diagrams/context.toml`, `diagrams/container.toml`, `diagrams/components.toml` (the new command), `diagrams/release-tag.toml` (new), `diagrams/approval.toml` (removed; the drawing stays in v10).
