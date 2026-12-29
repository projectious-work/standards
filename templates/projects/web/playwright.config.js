import { defineConfig } from "@playwright/test";

// A Chromium that is already installed, for computers that cannot download one.
const executablePath = process.env.CHROMIUM_PATH;

export default defineConfig({
  testDir: "tests",
  forbidOnly: true,
  use: executablePath ? { launchOptions: { executablePath } } : {},
  projects: ["light", "dark"].flatMap((colorScheme) =>
    [320, 1280].map((width) => ({
      name: `${colorScheme}-${width}`,
      use: { colorScheme, viewport: { width, height: 800 } },
    })),
  ),
});
