# Changes from standards@v10

Rationale: the text says only what holds today (roadmap item RM-48).

- Added: none.
- Changed: `STS-003` (names the script `git-graph.py`, which every release already contains), `STS-032` (names the
  options that `new-bundle` needs).
- Retired: none.

Files that differ from v10: `SPEC.toml` (version, status, `supersedes`, `roadmap`, answers, no view),
`requirements.md` (the two requirements, title; in the security section the accepted risk of `install`, signatures,
and the pointer to the threat model), `interfaces.toml` (no entry has a `status` any more, usage of `sync`, surface
`history-page`, option `--hosted` of `spec-page`, setting `theme.file`, header), `journeys.md` (J8, title),
`overview.md` (title, "Changes from v10" in place of "Changes from v9", the pointer to the architecture, release and
rollback, without the section "Decisions of 2026-12-06 reflected here"), `summary.md`, `diagrams/flow.toml` (removed).
