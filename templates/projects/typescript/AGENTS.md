# AGENTS.md

Command line program in TypeScript, run by Node.js without a build. `README.md` says how to run it.

- `src/core.ts` holds the rules and imports no other module of this program. `files.ts` reads and validates;
  `cli.ts` wires both and prints.
- `sh scripts/check.sh` passes before every merge.
- typescript-eslint does not support TypeScript 7 yet. So `tsc` comes from `@typescript/native`, and the package
  `typescript` is version 6, which only the linter uses. Remove this arrangement when the linter supports 7.
