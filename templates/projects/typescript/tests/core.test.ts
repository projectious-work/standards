import { expect, test } from "vitest";

import { dueTasks, type Task } from "../src/core.ts";

const now = new Date("2026-01-05T12:00:00Z");
const task = (title: string, offset: number): Task => ({
  title,
  due: new Date(now.getTime() + offset),
});

test("due tasks come oldest first", async () => {
  const all = [task("now", 0), task("later", 1), task("old", -1)];
  const due = await dueTasks({ tasks: () => Promise.resolve(all) }, now);
  expect(due.map(({ title }) => title)).toEqual(["old", "now"]);
});
