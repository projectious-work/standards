import { expect, test } from "vitest";

import { run, taskFile } from "./program.ts";

test("prints due tasks in UTC, the oldest first, equal ones in the order of the file", () => {
  const file = taskFile(`[
    {"title": "Second", "due": "2020-01-02T09:00:00Z"},
    {"title": "Third", "due": "2020-01-02T11:00:00.75+02:00"},
    {"title": "First", "due": "2020-01-01T09:00:00Z"},
    {"title": "Far", "due": "2999-01-01T09:00:00Z"}
  ]`);
  const { status, stdout } = run([file]);
  expect(stdout.split("\n")).toEqual([
    "2020-01-01T09:00:00Z  First",
    "2020-01-02T09:00:00Z  Second",
    "2020-01-02T09:00:00Z  Third",
    "",
  ]);
  expect(status).toBe(0);
});

test.each([
  ['[{"title": "Report", "due": "2020-01-01T09:00:00"}]', "0.due"],
  ['[{"title": "Report", "due": "2020-01-01T09:00Z"}]', "0.due"],
  ['[{"title": "Report", "due": "2020-02-30T09:00:00Z"}]', "0.due"],
  ['[{"title": "Report", "due": "0001-01-01T00:00:00+01:00"}]', "0.due"],
  ['[{"title": "Report", "due": 1577869200}]', "0.due"],
  ['[{"title": "", "due": "2020-01-01T09:00:00Z"}]', "0.title"],
  [String.raw`[{"title": "a\nb", "due": "2020-01-01T09:00:00Z"}]`, "0.title"],
  ['[{"title": "Report", "due": "2020-01-01T09:00:00Z", "done": true}]', "done"],
  ["no JSON", "cannot be read"],
])("names the invalid place in %s", (content, cause) => {
  const { status, stdout, stderr } = run([taskFile(content)]);
  expect(stderr).toContain("tasks.json: ");
  expect(stderr).toContain(cause);
  expect([status, stdout]).toEqual([1, ""]);
});

test("names a missing file", () => {
  const { status, stderr } = run(["none.json"]);
  expect(stderr).toContain("none.json: cannot be read");
  expect(status).toBe(1);
});

test("takes the file from the environment, and an empty list is valid", () => {
  const { status, stdout } = run([], taskFile("[]"));
  expect([status, stdout]).toEqual([0, ""]);
});

test.each([[[]], [["one", "two"]], [["--unknown"]]])("refuses the operands %j", (operands) => {
  expect(run(operands).status).toBe(2);
});
