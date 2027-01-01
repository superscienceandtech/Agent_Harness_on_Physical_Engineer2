import { expect, test } from "@playwright/test";

test("main dashboard loads with its primary content", async ({ page }) => {
  await page.goto("/");

  await expect(
    page.getByRole("heading", { level: 1, name: "Engineering overview." }),
  ).toBeVisible();
  await expect(
    page.getByRole("navigation", { name: "Primary navigation" }),
  ).toBeVisible();
  await expect(
    page.getByRole("heading", { name: "Monitor your project" }),
  ).toBeVisible();
});

test("experiments route displays its synthetic-data label", async ({ page }) => {
  await page.goto("/experiments");

  await expect(
    page.getByRole("heading", { level: 1 }),
  ).toContainText("Experiment dashboard");
  await expect(
    page.locator("header").getByText("SYNTHETIC DEMO DATA — NOT OFFICIAL COMPETITION RESULTS", { exact: true }),
  ).toBeVisible();
});
