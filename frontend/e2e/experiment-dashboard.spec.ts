import { expect, test } from "@playwright/test";

test("experiment dashboard supports browser-level search, filtering, and pagination", async ({
  page,
}) => {
  await page.goto("/experiments");

  const search = page.getByRole("searchbox", {
    name: "Search experiments",
  });
  const statusFilter = page.getByRole("combobox", {
    name: "Experiment status",
  });
  const table = page.getByRole("table", {
    name: "Synthetic experiment list",
  });

  await expect(search).toBeVisible();
  await expect(statusFilter).toBeVisible();
  await expect(page.getByText("Page 1 of 3")).toBeVisible();

  // Search for a specific experiment using sequential keyboard input.
  await search.click();
  await search.pressSequentially("EXP-101");

  // Confirm React state has updated before checking filtered rows.
  await expect(
    page.getByRole("button", { name: "Clear search experiments" }),
  ).toBeVisible();

  await expect(table.getByText("EXP-101")).toBeVisible();
  await expect(table.getByText("EXP-102")).toHaveCount(0);
  await expect(page.getByText("Page 1 of 1")).toBeVisible();

  // Clear search and filter by status.
  await page
    .getByRole("button", { name: "Clear search experiments" })
    .click();

  await statusFilter.selectOption("failed");

  await expect(table.getByText("EXP-103")).toBeVisible();
  await expect(table.getByText("EXP-109")).toBeVisible();
  await expect(table.getByText("EXP-101")).toHaveCount(0);
  await expect(page.getByText("Page 1 of 1")).toBeVisible();

  // Clear filter and verify pagination in both directions.
  await page
    .getByRole("button", { name: "Clear experiment status" })
    .click();

  const pagination = page.getByRole("navigation", {
    name: "Table pagination",
  });

  const nextPage = pagination.getByRole("button", {
    name: "Next page",
  });

  const previousPage = pagination.getByRole("button", {
    name: "Previous page",
  });

  await nextPage.click();
  await expect(page.getByText("Page 2 of 3")).toBeVisible();

  await expect(previousPage).toBeEnabled();
  await previousPage.scrollIntoViewIfNeeded();
  await previousPage.click();

  await expect(page.getByText("Page 1 of 3")).toBeVisible();

  // Changing a filter from another page resets pagination.
  await nextPage.click();
  await statusFilter.selectOption("failed");

  await expect(page.getByText("Page 1 of 1")).toBeVisible();
});

test("experiment table scrolls within its container on mobile", async ({
  page,
}) => {
  const viewportWidth = 390;

  await page.setViewportSize({ width: viewportWidth, height: 844 });
  await page.goto("/experiments");

  const table = page.getByRole("table", {
    name: "Synthetic experiment list",
  });
  const scrollContainer = page.locator(".table-scroll");

  await expect(table).toBeVisible();
  await expect(scrollContainer).toBeVisible();

  const dimensions = await scrollContainer.evaluate((element) => ({
    clientWidth: element.clientWidth,
    scrollWidth: element.scrollWidth,
    overflowX: getComputedStyle(element).overflowX,
  }));

  expect(dimensions.scrollWidth).toBeGreaterThan(
    dimensions.clientWidth,
  );
  expect(dimensions.overflowX).toBe("auto");

  const documentWidth = await page.evaluate(
    () => document.documentElement.scrollWidth,
  );

  expect(documentWidth).toBeLessThanOrEqual(viewportWidth);
});

test("experiment dashboard displays both synthetic figures and their data summaries", async ({
  page,
}) => {
  await page.goto("/experiments");

  await expect(
    page.getByRole("region", { name: "Synthetic experiment figures" }),
  ).toBeVisible();

  await expect(
    page.getByText(
      "Synthetic demo data — not official competition results.",
    ),
  ).toBeVisible();

  const statusFigure = page.getByRole("heading", {
    level: 2,
    name: "Experiment status distribution",
  });

  const durationFigure = page.getByRole("heading", {
    level: 2,
    name: "Experiment duration comparison",
  });

  await expect(statusFigure).toBeVisible();
  await expect(durationFigure).toBeVisible();

  await expect(
    page.getByRole("img", {
      name: /queued: 2, running: 2, completed: 4, failed: 2, cancelled: 2/i,
    }),
  ).toBeVisible();

  await expect(
    page.getByRole("img", {
      name: /EXP-101/i,
    }),
  ).toBeVisible();

  await expect(
    page.getByText(
      /8 included; 4 unavailable or invalid duration values excluded/i,
    ),
  ).toBeVisible();
});
