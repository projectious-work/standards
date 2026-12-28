# Changes from standards-release-tag@v1

Rationale: a release needs the proof of its checks (roadmap item RM-70).

- Added: `STL-021` (check `checks`, option `--proof`).
- Changed: `STL-001` (the option), `STL-015` (the tag holds the proof), `STL-019` (a release of an older
  line is tagged from a checkout of that line).
- Retired: none.

Files that differ from v1: `SPEC.toml` (version, status, `supersedes`, basis, `roadmap`, answers, views),
`requirements.md` (these requirements, terms, security section, title, basis), `interfaces.toml` (the option, the check, both
outputs, header), `journeys.md` (L6, table of the proofs, title), `overview.md` (title, basis, "Changes from v1", scope,
success criteria, decisions, one risk, release, trace), `summary.md`, `design/tag-set.txt`, `design/check-fails.txt`,
`diagrams/flow.toml` (ten checks).
