# Changes from standards-architecture@v11

Rationale: every page that the tool makes has the look of the company (roadmap item RM-51).

- Added: `STA-074` (`git-graph.py` takes the look from `standards.py`).
- Changed: `STA-061` (the theme is a further input of the charts), `STA-071` (which pages use the theme, that each names it, and that unreadable settings give no page), `STA-068` (the history page runs its own script).
- Retired: none.

Files that differ from v11: `SPEC.toml` (version, status, `supersedes`, `roadmap`, answers, views), `requirements.md` (the requirements, threat table, title), `interfaces.toml` (container `history-script`, modules `theme` and `models`, `command.model-charts`, `theme.settings`, header), `journeys.md` (A11, A14, table of the proofs, title), `overview.md` (title, "Changes from v11" in place of "Changes from v10", runtime view, D-23, one risk, open points, trace, release), `summary.md`, `diagrams/context.toml`, `diagrams/container.toml` (the new use of the theme), `diagrams/components.toml` and `diagrams/release-tag.toml` (removed; the drawings stay in v11).
