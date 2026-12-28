# AGENTS.md

Command line program in C++. `README.md` says how to run it.

- `src/tasks.cpp` holds the rules and includes no other header of this program. `files.cpp` reads and validates;
  `main.cpp` wires both and prints.
- Public names have the namespace `app`. A new source file goes into `CMakeLists.txt`.
- `sh scripts/check.sh` passes before every merge.
