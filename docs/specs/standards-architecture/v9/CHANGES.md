# Changes from standards-architecture@v8

Rationale: the person who approves a contract understands it quickly (roadmap item RM-47).

- Added: `STA-066` (command `spec-page`), `STA-067` (checks of summary and views), `STA-068` (safe page).
- Changed: `STA-045` (names `STA-067` as the exception), `STA-051` (files named for `spec-page`), `STA-046`,
  `STA-047`, `STA-048`, `STA-049` (name their quality characteristic).
- Retired: none.

Files that differ from v8: `SPEC.toml` (version, `supersedes`, basis, `roadmap`, views), `requirements.md` (the requirements, threat table, title, basis reference), `interfaces.toml` (module `review`, modules `commands` and `specs`, `command.spec-page`, `command.check-specs`, eight checks, header), `journeys.md` (A14, table of the proofs, title, basis reference), `overview.md` (title, basis references, "Changes from v8" in place of "Changes from v7", diagrams moved to files, runtime view, D-17, D-18, trace, required sections with levels for the risks, open questions as a table), `summary.md`, `diagrams/context.mmd`, `diagrams/context.svg`, `diagrams/container.mmd`, `diagrams/container.svg`, `diagrams/approval.mmd`, `diagrams/approval.svg`, `diagrams/deployment.mmd`, `diagrams/deployment.svg` (new).
