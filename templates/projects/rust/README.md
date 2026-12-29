# starter-app

Lists the tasks of a JSON file that are due.

```sh
cargo run --locked -- tasks.json
```

Without a file, the environment variable `STARTER_APP_FILE` names it. A task has a `title` and a time `due` with a
time zone:

```json
[{ "title": "Send the report", "due": "2026-01-05T09:00:00+01:00" }]
```

Checks while you work: `sh scripts/check.sh`.

Before a merge, commit and run the checks that `standards.toml` asks for; their proof goes into the pull request:

```sh
scripts/check merge > ../proof.txt
```

`git config core.hooksPath .githooks` lets each push of this clone search for credentials.

## Replace the example

This project started from a template. It is a small working program; put your own in its place:

1. Choose a licence, add its text as `LICENSE`, and name it as `license` in `Cargo.toml`.
2. Change `description` in `Cargo.toml`, the text above, and `AGENTS.md`.
3. Replace the rules in `src/core.rs` first; their test is in the same file.
4. Then replace the adapter in `files.rs` and the command line in `main.rs`, with `tests/cli.rs`.
5. Remove dependencies that you no longer need: `cargo remove jiff`.
6. Before the first release, add to `scripts/check` how to run `dependencies` (known vulnerabilities and licences)
   and `build`. Until then, `scripts/check release` fails.
7. Delete this section.
