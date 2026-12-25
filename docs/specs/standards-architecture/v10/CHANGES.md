# Changes from standards-architecture@v9

Rationale: a release tag is set by a command that checks the merged release first (roadmap item RM-38).

- Added: `STA-069` (command `release-tag`), `STA-070` (how the tag is written).
- Changed: `STA-004` (names `STA-070` as the exception), `STA-050` (git writes a tag to its own directory).
- Retired: none.

Files that differ from v9: `SPEC.toml` (version, status, `supersedes`, basis, `roadmap`, sequence view), `requirements.md` (the requirements, threat table, secrets, cryptography, title, basis reference), `interfaces.toml` (module `releases`, module `commands`, `command.release-tag`, rule `determinism`, header), `journeys.md` (A15, table of the proofs, title, basis reference), `overview.md` (title, basis references, "Changes from v9" in place of "Changes from v8", modules, runtime view, D-19, one risk, trace, release), `summary.md`, `diagrams/context.mmd`, `diagrams/context.svg`, `diagrams/container.mmd`, `diagrams/container.svg` (the new command), `diagrams/release-tag.mmd`, `diagrams/release-tag.svg` (new), `diagrams/approval.mmd`, `diagrams/approval.svg` (removed; the diagram stays in v9 and in `standards-contract-review`).
