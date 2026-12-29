# starter-app

Lists the tasks of a JSON file that are due.

```sh
go run . tasks.json
```

Without a file, the environment variable `STARTER_APP_FILE` names it. A task has a `title` and a time `due` with a
time zone:

```json
[{ "title": "Send the report", "due": "2026-01-05T09:00:00+01:00" }]
```

Checks while you work: `sh scripts/check.sh`. They need the version of golangci-lint in `.tool-versions` and a C
compiler, which the race detector uses.

Before a merge, commit and run the checks that `standards.toml` asks for; their proof goes into the pull request:

```sh
scripts/check merge > ../proof.txt
```

`git config core.hooksPath .githooks` lets each push of this clone search for credentials.

## Replace the example

This project started from a template. It is a small working program; put your own in its place:

1. Choose a licence and add its text as `LICENSE`.
2. If the module path in `go.mod` is not the address of your repository, change it there and in all imports.
3. Change the text above and `AGENTS.md`.
4. Replace the rules in `internal/tasks` first, together with their test.
5. Then replace the adapter in `internal/files` and the command line in `internal/cli`, with its test.
6. Run `go mod tidy` to remove dependencies that you no longer need.
7. Before the first release, add to `scripts/check` how to run `dependencies` (known vulnerabilities and licences)
   and `build`. Until then, `scripts/check release` fails.
8. Delete this section.
