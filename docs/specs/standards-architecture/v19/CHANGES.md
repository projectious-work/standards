# Changes from standards-architecture@v18

Rationale: a change that weakens a test or a check no longer goes unnoticed (roadmap item RM-79).

- Added: `STA-083` (the patterns for tests and checks are data of the bundle).
- Changed: `STA-076` (the review record also names touched tests and checks, so the tool reads the changed files), `STA-078`
  (comparison with the target branch), `STA-051` (what the record may show of a file).
- Retired: none.

Files that differ from v18: `SPEC.toml` (version, `supersedes`, basis, `roadmap`, answers, views), `requirements.md` (the
requirements, two threats, title), `interfaces.toml` (module `changes`, `command.change-review`, `command.check-plan`,
`format.safeguards`, `check.lint.safeguards`, header), `journeys.md` (A16, A17, table of the proofs, title, basis
reference), `overview.md` (title, basis references, introduction, "Changes from v18" in place of "Changes from v17",
runtime view, D-30, two risks, open points, release, trace), `summary.md`, `diagrams/context.toml` and
`diagrams/container.toml` (what is new), `diagrams/components.toml` (new content).
