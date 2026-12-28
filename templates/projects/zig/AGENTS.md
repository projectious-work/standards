# AGENTS.md

Command line program in Zig. `README.md` says how to run it.

- `src/tasks.zig` holds the rules and imports no other file of this program. `files.zig` reads and validates;
  `main.zig` wires both and prints.
- The compiler version stands in `.tool-versions` and `build.zig.zon`; change both in one change of its own.
- `sh scripts/check.sh` passes before every merge.
