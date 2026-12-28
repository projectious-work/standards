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

At most 1000 tasks and 200 bytes for each title fit.

Checks before a merge: `sh scripts/check.sh`. They need the programs in `.tool-versions`.

## Replace the example

This project started from a template. It is a small working program; put your own in its place:

1. Choose a licence and add its text as `LICENSE`.
2. Change the text above and `AGENTS.md`.
3. Replace the rules in `src/tasks.c` and `include/app/tasks.h` first, together with `tests/test_tasks.c`.
4. Then replace the adapter in `files.c` and the command line in `main.c`, with `tests/cli.sh`.
5. Keep the prefix `app_`, or change it in all files at once.
6. Delete this section.
