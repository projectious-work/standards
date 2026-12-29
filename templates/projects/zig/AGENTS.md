# AGENTS.md

Command line program in Zig. `README.md` says how to run it.

- `src/tasks.zig` holds the rules and imports no other file of this program. `files.zig` reads and validates;
  `main.zig` wires both and prints.
- The compiler version stands in `.tool-versions` and `build.zig.zon`; change both in one change of its own.
- The compiler sees only files that `src/main.zig` imports, directly or through others.
- While you work: `sh scripts/check.sh`. Before a merge, commit and run `scripts/check merge > ../proof.txt`; the
  proof goes into the pull request and the squash message (`VER-068`).
