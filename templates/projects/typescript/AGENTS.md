# AGENTS.md

Command line program in TypeScript, run by Node.js without a build. `README.md` says how to run it.

- `src/core.ts` holds the rules and imports no other module of this program. `files.ts` reads and validates;
  `cli.ts` wires both and prints.
- While you work: `sh scripts/check.sh`. Before a merge, commit and run `scripts/check merge > ../proof.txt`; the
  proof goes into the pull request and the squash message (`VER-068`).
- typescript-eslint does not support TypeScript 7 yet. So `tsc` comes from `@typescript/native`, and the package
  `typescript` is version 6, which only the linter uses. Remove this arrangement when the linter supports 7.
