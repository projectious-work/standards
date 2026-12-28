import { spawnSync } from "node:child_process";
import { mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const fileVariable = "STARTER_APP_FILE";

/** Writes a task file into a new folder of the system for temporary files; returns its path. */
export function taskFile(content: string): string {
  const file = join(mkdtempSync(join(tmpdir(), "tasks-")), "tasks.json");
  writeFileSync(file, content);
  return file;
}

/** Runs the program with operands and with a value for the variable that names the file. */
export function run(operands: string[], variable = "") {
  const env = { ...process.env, [fileVariable]: variable };
  return spawnSync(process.execPath, ["src/cli.ts", ...operands], { encoding: "utf8", env });
}
