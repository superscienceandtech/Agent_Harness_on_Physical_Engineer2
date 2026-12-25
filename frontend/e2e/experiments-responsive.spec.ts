import { expect, test } from "@playwright/test";

const viewports = [
  { width: 320, height: 800 },
  { width: 390, height: 844 },
  { width: 520, height: 800 },
  { width: 521, height: 800 },
  { width: 700, height: 900 },
  { width: 760, height: 900 },
  { width: 761, height: 900 },
  { width: 900, height: 900 },
  { width: 901, height: 900 },
];

for (const viewport of viewports) {
  test(`experiment dashboard remains responsive at ${viewport.width}px`, async ({
    page,
  }) => {
    await page.setViewportSize(viewport);
    await page.goto("/experiments");

    await expect(
      page.getByRole("heading", {
        level: 1,
        name: "Experiment dashboard.",
      }),
    ).toBeVisible();

    await expect(
      page.getByRole("region", {
        name: "Synthetic experiment summary",
      }),
    ).toBeVisible();

    await expect(
      page.getByRole("region", {
        name: "Synthetic experiment figures",
      }),
    ).toBeVisible();

    await expect(
      page.getByRole("heading", {
        name: "Experiment listing",
      }),
    ).toBeVisible();

    const dimensions = await page.evaluate(() => ({
      viewportWidth: window.innerWidth,
      documentWidth: document.documentElement.scrollWidth,
    }));

    expect(dimensions.documentWidth).toBeLessThanOrEqual(
      dimensions.viewportWidth,
    );
  });
}

test("experiment details dialog remains usable on a narrow viewport", async ({
  page,
}) => {
  await page.setViewportSize({ width: 320, height: 640 });
  await page.goto("/experiments");

  await page.getByRole("button", {
    name: "View details for EXP-101",
  }).click();

  const dialog = page.getByRole("dialog", {
    name: "Vision baseline",
  });

  await expect(dialog).toBeVisible();

  const dimensions = await dialog.evaluate((element) => ({
    clientHeight: element.clientHeight,
    scrollHeight: element.scrollHeight,
    viewportHeight: window.innerHeight,
    bottom: element.getBoundingClientRect().bottom,
  }));

  expect(dimensions.bottom).toBeLessThanOrEqual(
    dimensions.viewportHeight,
  );

  expect(dimensions.clientHeight).toBeLessThanOrEqual(
    dimensions.viewportHeight,
  );
});

test("experiment details dialog scrolls internally when content overflows", async ({
  page,
}) => {
  await page.setViewportSize({ width: 320, height: 640 });
  await page.goto("/experiments");

  await page.getByRole("button", {
    name: "View details for EXP-101",
  }).click();

  const dialog = page.getByRole("dialog", {
    name: "Vision baseline",
  });

  await expect(dialog).toBeVisible();

  const scrollState = await dialog.evaluate((element) => {
    const content = element.querySelector(".details-list");

    if (!content) {
      throw new Error("Dialog details content not found");
    }

    (content as HTMLElement).style.minHeight = "900px";

    const styles = window.getComputedStyle(element);
    const initialScrollHeight = element.scrollHeight;
    const clientHeight = element.clientHeight;

    element.scrollTop = element.scrollHeight;

    return {
      overflowY: styles.overflowY,
      initialScrollHeight,
      clientHeight,
      finalScrollTop: element.scrollTop,
    };
  });

  expect(scrollState.overflowY).toBe("auto");

  expect(scrollState.initialScrollHeight).toBeGreaterThan(
    scrollState.clientHeight,
  );

  expect(scrollState.finalScrollTop).toBeGreaterThan(0);
});
