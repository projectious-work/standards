# Changes from standards@v2

Rationale: repositories differ in size and risk, so each one chooses how strictly its code is modularized (owner decisions of 2026-12-19 and 2026-12-20, roadmap item RM-8).

- Added: `STS-039` (levels `none`, `minimal`, `advanced`; default `minimal`), `STS-040` (check of the declared module tree).
- Changed: `STS-003` (the tool is shipped as one file; its source may have several).
- Retired: none.

Files that differ from v2: `SPEC.toml` (version, status, `supersedes`, `roadmap`), `requirements.md` (the three requirements, title), `interfaces.toml` (settings key, surface `module-map`, header), `journeys.md` (J9, title), `overview.md` (title, basis reference, section "Changes from v2").
