# starter-app

Lists the tasks of a text file that are due.

```sh
cmake --preset release
cmake --build --preset release
build/release/starter-app tasks.txt
```

Without a file, the environment variable `STARTER_APP_FILE` names it. Each line of the file has a time in UTC, a space,
and a title:

```text
2026-01-05T09:00:00Z Send the report
```

Checks before a merge: `sh scripts/check.sh`. They need the programs in `.tool-versions`. The first run downloads GoogleTest, pinned by its
hash.

## Replace the example

This project started from a template. It is a small working program; put your own in its place:

1. Choose a licence and add its text as `LICENSE`.
2. Change the text above and `AGENTS.md`.
3. Replace the rules in `src/tasks.cpp` and `include/app/tasks.hpp` first, together with `tests/tasks_test.cpp`.
4. Then replace the adapter in `files.cpp` and the command line in `main.cpp`, with `tests/files_test.cpp` and `tests/cli.sh`.
5. Keep the namespace `app`, or change it in all files at once.
6. Delete this section.
