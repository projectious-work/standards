# Changes from standards-architecture@v9

Rationale: the page for an approval follows the content of the contract, with drawings made by the tool and a look
that a company can replace (roadmap item RM-47).

- Added: `STA-069` (rulebook), `STA-070` (drawings), `STA-071` (theme).
- Changed: `STA-022` (rulebook and theme in a new bundle), `STA-066` (no longer says that the tool only embeds images), `STA-067` (checks of the answers, the steps,
  and the drawings; no warning for a missing image), `STA-068` (drawings and themes).
- Retired: none.

Files that differ from v9: `SPEC.toml` (version, status, `supersedes`), `requirements.md` (the requirements, threat
table, title), `interfaces.toml` (modules `theme` and `drawing`, modules `review`, `specs`, and `repository`, three
formats, `command.spec-page`, `command.check-specs`, `command.new-bundle`, container `bundle`, checks, header),
`journeys.md` (A14, table of the proofs, title), `overview.md` ("Changes from v9", sections 5, 6, 9, and 11, trace,
title), `summary.md`.

The diagrams are drawings as data now. New: `diagrams/approval.toml`, `diagrams/container.toml`,
`diagrams/context.toml`, `diagrams/deployment.toml`, `diagrams/components.toml`; removed: `diagrams/approval.mmd`,
`diagrams/approval.svg`, `diagrams/container.mmd`, `diagrams/container.svg`, `diagrams/context.mmd`,
`diagrams/context.svg`, `diagrams/deployment.mmd`, `diagrams/deployment.svg`.
