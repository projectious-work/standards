# Changes from standards@v5

Rationale: repositories tune selected values of the rules and agents read the value in force (owner decision of 2026-12-19, roadmap item RM-7).

- Added: `STS-046` (settings with defaults, layers, and exceptions), `STS-047` (query of the value in force).
- Changed: none. The security section names `GIT-050` and `GIT-074` in place of the retired `GIT-058`.
- Retired: none.

Files that differ from v5: `SPEC.toml` (version, status, `supersedes`, `roadmap`), `requirements.md` (the two requirements, title, rule references), `interfaces.toml` (surface `settings`, command `config`, header), `journeys.md` (J12, title), `overview.md` (title, basis reference, section "Changes from v5" in place of "Changes from v4").
