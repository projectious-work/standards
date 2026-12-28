# Changes from standards-architecture@v14

Rationale: the text says only what holds today, and one specification owns each detail (roadmap item RM-48).

- Added: none.
- Changed: `STA-001` (names PyYAML, which the tool uses if it is installed), `STA-022` (names `standards.toml`, which
  `new-bundle` already creates), `STA-015` (`standards-authoring` fixes the sections of each kind, no longer the
  catalog of this specification). The kinds and their sections stay the same.
- Retired: none.

Files that differ from v14: `SPEC.toml` (version, status, `supersedes`, basis, `roadmap`, answers, views),
`requirements.md` (these requirements, what `detail` means, state and evidence in the threat table, title, basis
reference), `interfaces.toml` (without the labels for new and existing entries; kinds, skeletons, four formats, five
commands, and twelve checks name `standards-authoring` as `detail` instead of repeating it; `module.commands` also
uses `impact` and `theme`, and five signatures are corrected, as the code has them; header), `journeys.md` (title,
basis reference), `overview.md` (title, basis references, introduction, "Changes from v14" in place of "Changes from
v13", modules, runtime view, risks, open points, trace, release), `summary.md`, `diagrams/context.toml` and
`diagrams/container.toml` (nothing is marked as new), `diagrams/components.toml` (removed).
