# AGENTS.md

Command line program in C. `README.md` says how to run it.

- `src/tasks.c` holds the rules and includes no other header of this program. `files.c` reads and validates;
  `main.c` wires both and prints.
- Public names have the prefix `app_`. A new source file goes into `CMakeLists.txt`.
- Every source file includes `banned.h` last.
- While you work: `sh scripts/check.sh`. Before a merge, commit and run `scripts/check merge > ../proof.txt`; the
  proof goes into the pull request and the squash message (`VER-068`).
