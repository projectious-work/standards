# AGENTS.md

Command line program in Go. `README.md` says how to run it.

- `internal/tasks` holds the rules and imports no other package of this module. `internal/files` reads and
  validates; `internal/cli` wires both and prints.
- `sh scripts/check.sh` passes before every merge.
