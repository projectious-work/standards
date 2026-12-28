# Changes from standards-authoring@v4

Rationale: each promise stands once and holds today (roadmap item RM-48).

- Added: none.
- Changed: `SAU-002` (names PyYAML, which the tool uses if it is installed), `SAU-003` (names the commands that other
  specifications own), `SAU-009` (`new-bundle` and `impact` read the manifest too), `SAU-010` (two causes that the
  tool already reports), `SAU-011` (no fixed number of skills), `SAU-018` (the wording of the description is free),
  `SAU-036` and `SAU-053` (only what they add to `STA-028` and `STA-030`), `SAU-039` (the catalog alone lists the
  files), `SAU-065` (lints of other specifications), `SAU-066` (two refusals that the architecture listed before),
  `SAU-069` (`STA-067` adds checks), `SAU-072` (without the finished change), `SAU-076` (names its quality
  characteristic).
- Retired, because another requirement says the same: `SAU-006` (`STA-040`, `format.finding`), `SAU-044` (`STA-025`),
  `SAU-052` (`STA-029`).
- Retired, because the delivery of release v3.1.0 is finished: `SAU-001`, `SAU-070` (`SAU-058` keeps the result),
  `SAU-071` (`SAU-059`), `SAU-073` (`SAU-015`, `SAU-016`), `SAU-074`, `SAU-075`.

Files that differ from v4: `SPEC.toml` (version, status, `supersedes`, basis, `roadmap`, answers, view),
`requirements.md` (these requirements, the terms finding and operational error, state and evidence in the threat
table, title, basis references, two headings), `interfaces.toml` (commands per mode, `format.finding`, the errors of
`install`, no `status` of `lint.rule-ids`, the requirements of `format.placeholder` and `command.new-bundle`, two
causes of `lint.manifest`, two files of `new-bundle`, the placement `on-demand-existing-key`; without the counts and
on-demand lists of the company and the wording of a description; header), `journeys.md` (U1, U2, U5, U6, U7, U9, table
of the proofs, title, basis reference), `overview.md` (rewritten with the required sections; trace), `summary.md`
(new).
