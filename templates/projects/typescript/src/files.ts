import { readFile } from "node:fs/promises";

import { z } from "zod";

import type { Task, TaskSource } from "./core.ts";

const msPerSecond = 1000;
const withSeconds = /T\d{2}:\d{2}:\d{2}/;

/** A time with a zone and seconds. What is smaller than a second is cut off. */
const Time = z.iso
  .datetime({ offset: true })
  .regex(withSeconds, "needs seconds")
  .transform((text) => new Date(Math.floor(Date.parse(text) / msPerSecond) * msPerSecond))
  .refine((time) => time.getUTCFullYear() > 0 && time.getUTCFullYear() < 10_000, "year");

/** One line of text without control characters. */
const Title = z.string().regex(/^\P{Cc}+$/u, "needs one line of text");

const Records = z.array(z.strictObject({ title: Title, due: Time }));

/** The task file is missing or not valid. */
export class TaskFileError extends Error {
  override name = "TaskFileError";
}

/** Returns a task source that reads one JSON file on each call. */
export function jsonTaskFile(path: string): TaskSource {
  return {
    async tasks(): Promise<readonly Task[]> {
      let content: unknown;
      try {
        content = JSON.parse(await readFile(path, "utf8"));
      } catch (error) {
        throw new TaskFileError(`${path}: cannot be read`, { cause: error });
      }
      const result = Records.safeParse(content);
      if (!result.success) {
        const issue = result.error.issues[0];
        const place = issue?.path.join(".") ?? "";
        throw new TaskFileError(`${path}: ${place}: ${issue?.message ?? "not valid"}`, {
          cause: result.error,
        });
      }
      return result.data;
    },
  };
}
