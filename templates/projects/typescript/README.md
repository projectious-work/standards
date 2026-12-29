# starter-app

Lists the tasks of a JSON file that are due.

```sh
pnpm install --frozen-lockfile
node src/cli.ts tasks.json
```

`package.json` names the version of pnpm, and an older pnpm switches to it by itself. On macOS, pnpm 10 does so only
from 10.34.5 on.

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

1. Choose a licence and add its text as `LICENSE`.
2. Change the text above and `AGENTS.md`.
3. Replace the rules in `src/core.ts` first, together with `tests/core.test.ts`.
4. Then replace the adapter in `files.ts` and the command line in `cli.ts`, with `tests/cli.test.ts`.
5. Remove dependencies that you no longer need, for example `pnpm remove zod`.
6. Before the first release, add to `scripts/check` how to run `dependencies` (known vulnerabilities and licences)
   and `build`. Until then, `scripts/check release` fails.
7. Delete this section.
