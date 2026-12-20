# Changes from standards@v3

Rationale: forgotten feature flags leave old code behind, and nothing reported them (owner decisions of 2026-12-20, roadmap item RM-9).

- Added: `STS-041` (check of the flag registry; an overdue flag is a warning), `STS-042` (safe state of a flag).
- Changed: none.
- Retired: none.

Files that differ from v3: `SPEC.toml` (version, status, `supersedes`, `roadmap`), `requirements.md` (the two requirements, title), `interfaces.toml` (surface `flag-registry`, header), `journeys.md` (J10, title), `overview.md` (title, basis reference, section "Changes from v3" in place of "Changes from v2").
