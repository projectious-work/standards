import { parseArgs } from "node:util";

import { dueTasks } from "./core.ts";
import { jsonTaskFile, TaskFileError } from "./files.ts";

const program = "starter-app";
const fileVariable = "STARTER_APP_FILE";
const usageError = 2;

function fileFromArguments(): string | undefined {
  try {
    const { positionals } = parseArgs({ allowPositionals: true });
    return positionals.length > 1 ? undefined : (positionals[0] ?? process.env[fileVariable]);
  } catch {
    return undefined; // an unknown option
  }
}

async function main(): Promise<number> {
  const file = fileFromArguments();
  if (!file) {
    console.error(`usage: ${program} <file>  (default: $${fileVariable})`);
    return usageError;
  }
  try {
    for (const task of await dueTasks(jsonTaskFile(file), new Date())) {
      // Unlike console.log, this does not hide a full disk.
      process.stdout.write(`${task.due.toISOString().slice(0, 19)}Z  ${task.title}\n`);
    }
    return 0;
  } catch (error) {
    if (!(error instanceof TaskFileError)) throw error;
    console.error(`error: ${error.message}`);
    return 1;
  }
}

process.exitCode = await main();
