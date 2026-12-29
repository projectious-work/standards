import { AxeBuilder } from "@axe-core/playwright";
import { expect, test } from "@playwright/test";
import { readdirSync } from "node:fs";

const wcag22aa = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"];
const site = new URL("../site/", import.meta.url);
const pages = readdirSync(site, { recursive: true }).filter((path) => path.endsWith(".html"));

for (const path of pages) {
  test(`${path} has no accessibility finding and no sideways scrolling`, async ({ page }) => {
    await page.goto(new URL(path, site).href);
    const { violations, passes } = await new AxeBuilder({ page }).withTags(wcag22aa).analyze();
    expect(violations).toEqual([]);
    expect(passes.length).toBeGreaterThan(0);
    const overflow = await page.evaluate(
      () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
    );
    expect(overflow).toBe(0);
  });
}

test("lists the tasks with their due time", async ({ page }) => {
  await page.goto(new URL("index.html", site).href);
  const tasks = page.getByRole("listitem");
  await expect(tasks).toHaveCount(2);
  await expect(tasks.first()).toContainText("5 January 2026, 09:00 UTC");
});
