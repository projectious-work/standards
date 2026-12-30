# Changes from standards-check-matrix@v1

Rationale: a branch could switch off a check in its own settings, and its proof was accepted without it (roadmap item
RM-79).

- Added: `STP-025` to `STP-028` (comparison with the target branch).
- Changed: `STP-007`, `STP-008`, `STP-009`, `STP-010` (option `--base`), `STP-013` (cells in force), `STP-014` (output),
  `STP-016` (why a release tag needs no target), `STP-018`, `STP-019` (entry point and merge use the option).
- Retired: none.

Files that differ from v1: `SPEC.toml`, `requirements.md`, `interfaces.toml` (command, output, four messages),
`journeys.md` (P4, P6, table of the proofs), `overview.md`, `summary.md`, `design/target.txt` (new, in place of
`design/matrix.txt`), `design/proof.txt`, and `diagrams/flow.toml`. The default matrix is the same.
