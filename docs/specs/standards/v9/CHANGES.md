# Changes from standards@v8

Rationale: a release tag is set by a command that checks the merged release first (roadmap item RM-38).

- Added: `STS-051` (check a merged release and set its tag).
- Changed: `STS-028` (names the four values that the command `new-standard` needs, as it already works),
  `STS-032` (no longer planned).
- Retired: none.

Files that differ from v8: `SPEC.toml` (version, status, `supersedes`, `roadmap`, answers, view), `requirements.md` (the requirements, title), `interfaces.toml` (command `release-tag`, status and usage of commands that exist by now, header), `journeys.md` (J15, J7 step 4, J5 and J8 without "planned", table of the proofs, title), `overview.md` (title, basis reference, section "Changes from v8" in place of "Changes from v7", one risk, release and rollback), `summary.md`, `diagrams/flow.toml` (new, from the approved release to its tag), `diagrams/flow.mmd`, `diagrams/flow.svg`, `diagrams/context.mmd`, `diagrams/context.svg` (removed; drawings are data now, and the context has not changed).
