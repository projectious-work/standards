# Changes from standards-architecture@v15

Rationale: each push, merge, and release runs the checks it needs (roadmap item RM-70).

- Added: `STA-077` (table of checks as data of the bundle, check of the setting), `STA-078` (command `check-plan`).
- Changed: `STA-051` (the tool also reads the proof that the caller names).
- Retired: none.

Files that differ from v15: `SPEC.toml` (version, `supersedes`, basis, `roadmap`, answers, views), `requirements.md` (the
requirements, one threat, title, basis reference), `interfaces.toml` (module `checks`, uses of `commands`, `releases`, and
`repository`, `command.check-plan`, option `--proof` of `command.release-tag`, two formats, two checks, header),
`journeys.md` (A17, table of the proofs, title, basis reference), `overview.md` (title, basis references, introduction,
"Changes from v15" in place of "Changes from v14", modules, runtime view, D-26, one risk, open points, release, trace),
`summary.md`, `diagrams/context.toml` and `diagrams/container.toml` (what is new), `diagrams/components.toml` (new).
