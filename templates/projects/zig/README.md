# starter-app

Lists the tasks of a JSON file that are due.

```sh
zig build run -- tasks.json
```

Without a file, the environment variable `STARTER_APP_FILE` names it. A task has a `title` and a time `due` in UTC:

```json
[{ "title": "Send the report", "due": "2026-01-05T09:00:00Z" }]
```

Checks while you work: `sh scripts/check.sh`. They need the version of Zig in `.tool-versions`.

Before a merge, commit and run the checks that `standards.toml` asks for; their proof goes into the pull request:

```sh
scripts/check merge > ../proof.txt
```

`git config core.hooksPath .githooks` lets each push of this clone search for credentials.

## Replace the example

This project started from a template. It is a small working program; put your own in its place:

1. Choose a licence and add its text as `LICENSE`.
2. Change the text above and `AGENTS.md`.
3. Replace the rules in `src/tasks.zig` first; their tests are in the same file.
4. Then replace the adapter in `files.zig` and the command line in `main.zig`, with `tests/cli.sh`.
5. Before you publish this as a package, delete the line `fingerprint` in `build.zig.zon` and run `zig build`: it
   names a new, random value. The present one follows from the name, so another project of this name has the same.
6. Before the first release, add to `scripts/check` how to run `dependencies` (known vulnerabilities and licences)
   and `build`. Until then, `scripts/check release` fails.
7. Delete this section.
