# AGENTS.md

Command line program in Go. `README.md` says how to run it.

- `internal/tasks` holds the rules and imports no other package of this module. `internal/files` reads and
  validates; `internal/cli` wires both and prints.
- The checks cover the files for this computer. A file with another build tag needs `go vet` with its `GOOS` or `-tags`.
- While you work: `sh scripts/check.sh`. Before a merge, commit and run `scripts/check merge > ../proof.txt`; the
  proof goes into the pull request and the squash message (`VER-068`).
