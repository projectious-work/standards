# starter-app

Lists the tasks of a JSON file that are due.

```sh
pnpm install --frozen-lockfile
node src/cli.ts tasks.json
```

Without a file, the environment variable `STARTER_APP_FILE` names it. A task has a `title` and a time `due` with a
time zone:

```json
[{ "title": "Send the report", "due": "2026-01-05T09:00:00+01:00" }]
```

Checks before a merge: `sh scripts/check.sh`.

## Replace the example

This project started from a template. It is a small working program; put your own in its place:

1. Choose a licence and add its text as `LICENSE`.
2. Change the text above and `AGENTS.md`.
3. Replace the rules in `src/core.ts` first, together with `tests/core.test.ts`.
4. Then replace the adapter in `files.ts` and the command line in `cli.ts`, with `tests/cli.test.ts`.
5. Remove dependencies that you no longer need, for example `pnpm remove zod`.
6. Delete this section.
