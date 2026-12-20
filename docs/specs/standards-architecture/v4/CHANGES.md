# Changes from standards-architecture@v3

Rationale: repositories choose a modularization level, and the tool's own source becomes the first module tree; the single file passed the limit of 3,500 lines that v3 set (roadmap item RM-8).

- Added: `STA-054` to `STA-056` (source tree, build, and its boundary checks), `STA-057` (check of the module map).
- Changed: `STA-001` (the shipped tool is one file).
- Retired: none.

Files that differ from v3: `SPEC.toml` (version, status, `supersedes`, basis, `roadmap`), `requirements.md` (the five requirements, title, basis references), `interfaces.toml` (containers, modules, `format.module-map`, `check.repo.module-map`, header), `journeys.md` (A8, A9, title, basis reference), `overview.md` (title, basis references, sections 2, 4, 5, 7, 9, 10, trace, "Changes from v3").
