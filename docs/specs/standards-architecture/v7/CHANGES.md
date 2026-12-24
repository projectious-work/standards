# Changes from standards-architecture@v6

Rationale: repositories tune selected values of the rules and agents read the value in force (roadmap item RM-7).

- Added: `STA-062` (list of settings as bundle data), `STA-063` (command `config` and check of the policy), `STA-064` (tuned numbers in the generated views).
- Changed: none. The security section names `GIT-050` and `GIT-074` in place of the retired `GIT-058`.
- Retired: none.

Files that differ from v6: `SPEC.toml` (version, status, `supersedes`, basis, `roadmap`), `requirements.md` (the three requirements, title, basis and rule references), `interfaces.toml` (modules `repository` and `views`, `format.setting-list`, `command.config`, `check.repo.setting-policy`, `check.lint.setting-list`, header), `journeys.md` (A12, title, basis reference), `overview.md` (title, basis references, "Changes from v6" in place of "Changes from v5", container view, D-14, D-15, trace).
