import { expect, test } from "@playwright/test";

test("experiment dashboard supports figures, search, filtering, sorting, and pagination", async ({
  page,
}) => {
  await page.goto("/experiments");

  await expect(
    page.getByRole("heading", { level: 1, name: "Experiment dashboard." }),
  ).toBeVisible();

  await expect(
    page.locator("header").getByText("SYNTHETIC DEMO DATA — NOT OFFICIAL COMPETITION RESULTS", { exact: true }),
  ).toBeVisible();

  await expect(
    page.getByRole("heading", {
      level: 2,
      name: "Experiment status distribution",
    }),
  ).toBeVisible();

  const durationRegion = page.getByRole("region", {
    name: "Synthetic experiment duration analysis",
  });

  await expect(
    durationRegion.getByText(
      "SYNTHETIC DEMO DATA — NOT OFFICIAL COMPETITION RESULTS",
    ),
  ).toBeVisible();

  await expect(
    page.getByRole("list", { name: "Status counts" }),
  ).toBeVisible();

  await expect(
    page.getByRole("heading", {
      level: 2,
      name: "Synthetic experiment duration analysis",
    }),
  ).toBeVisible();

  await expect(
    durationRegion.getByText("184.2s", { exact: true }),
  ).toBeVisible();

  await expect(
    page.getByRole("list", { name: "Experiment durations" }),
  ).toBeVisible();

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

  await search.click();
  await search.pressSequentially("EXP-101");

  await expect(
    page.getByRole("button", { name: "Clear search experiments" }),
  ).toBeVisible();

  await expect(table.getByText("EXP-101")).toBeVisible();
  await expect(table.getByText("EXP-102")).toHaveCount(0);
  await expect(page.getByText("Page 1 of 1")).toBeVisible();

  await page
    .getByRole("button", { name: "Clear search experiments" })
    .click();

  await statusFilter.selectOption("failed");

  await expect(table.getByText("EXP-103")).toBeVisible();
  await expect(table.getByText("EXP-109")).toBeVisible();
  await expect(table.getByText("EXP-101")).toHaveCount(0);
  await expect(page.getByText("Page 1 of 1")).toBeVisible();

  await page
    .getByRole("button", { name: "Clear experiment status" })
    .click();

  await page
    .getByRole("button", { name: "Sort by Experiment name" })
    .click();

  await expect(
    table.getByRole("columnheader", { name: /Experiment name/ }),
  ).toHaveAttribute("aria-sort", "ascending");

  await expect(table.getByRole("row").nth(1)).toContainText(
    "A/B comparison",
  );

  await page
    .getByRole("button", { name: "Sort by Experiment name" })
    .click();

  await expect(
    table.getByRole("columnheader", { name: /Experiment name/ }),
  ).toHaveAttribute("aria-sort", "descending");

  await expect(table.getByRole("row").nth(1)).toContainText(
    "Vision baseline",
  );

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

  await nextPage.click();
  await statusFilter.selectOption("failed");

  await expect(page.getByText("Page 1 of 1")).toBeVisible();

  await page
    .getByRole("button", { name: "Clear experiment status" })
    .click();

  await nextPage.click();
  await search.fill("EXP-101");

  await expect(page.getByText("Page 1 of 1")).toBeVisible();
});

test("experiment details dialog contains keyboard focus", async ({ page }) => {
  await page.goto("/experiments");

  const trigger = page.getByRole("button", {
    name: "View details for EXP-101",
  });
  await trigger.click();

  const dialog = page.getByRole("dialog", { name: "Vision baseline" });
  const closeButton = dialog.getByRole("button", {
    name: "Close experiment details",
  });

  await expect(dialog).toBeVisible();
  await expect(closeButton).toBeFocused();

  await page.keyboard.press("Tab");
  await expect(closeButton).toBeFocused();

  await page.keyboard.press("Shift+Tab");
  await expect(closeButton).toBeFocused();

  await page.keyboard.press("Escape");
  await expect(dialog).toHaveCount(0);
  await expect(trigger).toBeFocused();
});

test("experiment dashboard remains usable without mobile page overflow", async ({
  page,
}) => {
  const viewportWidth = 390;

  await page.setViewportSize({ width: viewportWidth, height: 844 });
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
  const scrollContainer = page.locator(".table-scroll");

  await expect(search).toBeVisible();
  await expect(statusFilter).toBeVisible();
  await expect(table).toBeVisible();
  await expect(scrollContainer).toBeVisible();

  await expect(
    page.getByRole("heading", {
      level: 2,
      name: "Experiment status distribution",
    }),
  ).toBeVisible();

  await expect(
    page.getByRole("heading", {
      level: 2,
      name: "Synthetic experiment duration analysis",
    }),
  ).toBeVisible();

  await expect(
    page.getByRole("region", {
      name: "Synthetic experiment duration analysis",
    }).getByText(
      "SYNTHETIC DEMO DATA — NOT OFFICIAL COMPETITION RESULTS",
    ),
  ).toBeVisible();

  await search.fill("EXP-101");
  await statusFilter.selectOption("completed");
  await expect(table.getByText("EXP-101")).toBeVisible();

  const dimensions = await scrollContainer.evaluate((element) => ({
    clientWidth: element.clientWidth,
    scrollWidth: element.scrollWidth,
    overflowX: getComputedStyle(element).overflowX,
  }));

  expect(dimensions.scrollWidth).toBeGreaterThan(dimensions.clientWidth);
  expect(dimensions.overflowX).toBe("auto");

  const documentWidth = await page.evaluate(
    () => document.documentElement.scrollWidth,
  );

  expect(documentWidth).toBeLessThanOrEqual(viewportWidth);
});
