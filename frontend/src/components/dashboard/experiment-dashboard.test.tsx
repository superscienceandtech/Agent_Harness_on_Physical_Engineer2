
import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { ExperimentDashboard } from "@/components/dashboard/experiment-dashboard";
import { demoExperiments } from "@/data/demo-experiments";

describe("ExperimentDashboard", () => {
  it("uses unique table keys when experiment IDs are duplicated", () => {
    const consoleError = vi
      .spyOn(console, "error")
      .mockImplementation(() => undefined);

    try {
      const duplicateExperiment = demoExperiments[0];
      render(
        <ExperimentDashboard
          dataState={{
            status: "success",
            data: [
              duplicateExperiment,
              {
                ...duplicateExperiment,
                name: "Duplicate experiment row",
              },
            ],
          }}
        />,
      );

      expect(
        screen.getByRole("table", { name: "Synthetic experiment list" }),
      ).toBeInTheDocument();
      expect(
        screen.getAllByText("EXP-101").length,
      ).toBeGreaterThanOrEqual(2);
      expect(
        consoleError.mock.calls.some((args) =>
          args.some((arg) => String(arg).includes("same key")),
        ),
      ).toBe(false);
    } finally {
      consoleError.mockRestore();
    }
  });

  it("searches, filters, sorts, paginates, and opens details", async () => {
    const user = userEvent.setup();
    render(
      <ExperimentDashboard
        dataState={{ status: "success", data: demoExperiments }}
      />,
    );

    expect(screen.getAllByText("SYNTHETIC DEMO DATA — NOT OFFICIAL COMPETITION RESULTS")).toHaveLength(3);
    expect(screen.getByText("Page 1 of 3")).toBeInTheDocument();
    expect(
      screen.getByRole("heading", {
        level: 2,
        name: "Experiment status distribution",
      }),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("heading", {
        level: 2,
        name: "Synthetic experiment duration analysis",
      }),
    ).toBeInTheDocument();

    const search = screen.getByRole("searchbox", {
      name: "Search experiments",
    });
    await user.type(search, "EXP-101");
    const table = screen.getByRole("table", {
      name: "Synthetic experiment list",
    });
    expect(within(table).getByText("EXP-101")).toBeInTheDocument();
    expect(within(table).queryByText("EXP-102")).not.toBeInTheDocument();

    await user.clear(search);
    await user.selectOptions(
      screen.getByRole("combobox", { name: "Experiment status" }),
      "failed",
    );
    expect(screen.getAllByText("Failed").length).toBeGreaterThan(0);
    const filteredTable = screen.getByRole("table", {
      name: "Synthetic experiment list",
    });
    expect(within(filteredTable).queryByText("EXP-101")).not.toBeInTheDocument();

    await user.click(
      screen.getByRole("button", { name: "Clear experiment status" }),
    );
    await user.click(
      screen.getByRole("button", { name: "Sort by Experiment name" }),
    );

    const sortedTable = screen.getByRole("table", {
      name: "Synthetic experiment list",
    });
    expect(within(sortedTable).getAllByRole("row")[1]).toHaveTextContent(
      "A/B comparison",
    );

    await user.click(screen.getByRole("button", { name: "Next page" }));
    expect(screen.getByText("Page 2 of 3")).toBeInTheDocument();

    await user.click(
      screen.getByRole("button", { name: "View details for EXP-108" }),
    );
    expect(
      screen.getByRole("dialog", { name: "Retrieval sanity" }),
    ).toBeInTheDocument();

    await user.click(
      screen.getByRole("button", { name: "Close experiment details" }),
    );
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });

  it("shows no-results feedback and resets pagination when search or filters change", async () => {
    const user = userEvent.setup();
    render(
      <ExperimentDashboard
        dataState={{ status: "success", data: demoExperiments }}
      />,
    );

    await user.click(screen.getByRole("button", { name: "Next page" }));
    expect(screen.getByText("Page 2 of 3")).toBeInTheDocument();

    await user.selectOptions(
      screen.getByRole("combobox", { name: "Experiment status" }),
      "failed",
    );

    expect(screen.getByText("Page 1 of 1")).toBeInTheDocument();

    const search = screen.getByRole("searchbox", {
      name: "Search experiments",
    });
    await user.type(search, "no-such-experiment");

    expect(screen.getByText("No experiments match")).toBeInTheDocument();
    expect(
      screen.getByText(
        "Try a different search or clear the selected status filter.",
      ),
    ).toBeInTheDocument();

    const emptyState = screen.getByRole("status");
    await user.click(
      within(emptyState).getByRole("button", {
        name: "Clear search and filters",
      }),
    );

    expect(screen.queryByText("No experiments match")).not.toBeInTheDocument();
    expect(screen.getByText("Page 1 of 3")).toBeInTheDocument();
  });

  it("contains dialog focus, closes with Escape, and restores focus to its trigger", async () => {
    const user = userEvent.setup();
    render(
      <ExperimentDashboard
        dataState={{ status: "success", data: demoExperiments }}
      />,
    );

    const trigger = screen.getByRole("button", {
      name: "View details for EXP-101",
    });
    await user.click(trigger);

    const dialog = screen.getByRole("dialog", { name: "Vision baseline" });
    const closeButton = within(dialog).getByRole("button", {
      name: "Close experiment details",
    });
    expect(closeButton).toHaveFocus();

    await user.tab();
    expect(closeButton).toHaveFocus();
    await user.tab({ shift: true });
    expect(closeButton).toHaveFocus();

    await user.keyboard("{Escape}");
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    expect(trigger).toHaveFocus();
  });

  it("shows loading, error, empty, partial, and invalid states", async () => {
    const user = userEvent.setup();
    const onRetry = vi.fn();
    const { rerender } = render(
      <ExperimentDashboard dataState={{ status: "loading" }} />,
    );
    expect(screen.getByText("Loading experiments")).toBeInTheDocument();

    rerender(
      <ExperimentDashboard
        dataState={{
          status: "error",
          userMessage: "The data source is unavailable.",
        }}
        onRetry={onRetry}
      />,
    );
    expect(screen.getByRole("alert")).toHaveTextContent(
      "The data source is unavailable.",
    );

    expect(onRetry).not.toHaveBeenCalled();
    await user.click(screen.getByRole("button", { name: "Try again" }));
    expect(onRetry).toHaveBeenCalledTimes(1);

    rerender(
      <ExperimentDashboard dataState={{ status: "empty" }} />,
    );
    expect(screen.getByText("No experiments available")).toBeInTheDocument();

    rerender(
      <ExperimentDashboard
        dataState={{
          status: "partial",
          data: demoExperiments,
          userNotice: "Some experiment records may be missing.",
        }}
      />,
    );
    expect(
      screen.getByText("Some experiment records may be missing."),
    ).toBeInTheDocument();

    rerender(
      <ExperimentDashboard
        dataState={{ status: "success", data: [{ id: "invalid" }] }}
      />,
    );
    expect(screen.getByRole("alert")).toHaveTextContent(
      "Invalid experiment data",
    );

    rerender(
      <ExperimentDashboard
        dataState={{
          status: "success",
          data: [
            {
              id: "EXP-INVALID-DURATION",
              name: "Invalid duration",
              status: "failed",
              createdAt: "2026-11-02T09:15:00.000Z",
              durationMs: "100",
            },
          ],
        }}
      />,
    );
    expect(screen.getByRole("alert")).toHaveTextContent(
      "Invalid experiment data",
    );
  });

  it("renders a negative duration as invalid in the listing and details", async () => {
    const user = userEvent.setup();
    const negativeDuration = {
      ...demoExperiments[0],
      id: "EXP-NEGATIVE",
      name: "Negative duration",
      durationMs: -100,
    };

    render(
      <ExperimentDashboard
        dataState={{ status: "success", data: [negativeDuration] }}
      />,
    );

    const table = screen.getByRole("table", {
      name: "Synthetic experiment list",
    });
    expect(within(table).getByText("Invalid")).toBeInTheDocument();

    await user.click(
      screen.getByRole("button", {
        name: "View details for EXP-NEGATIVE",
      }),
    );
    expect(screen.getByRole("dialog")).toHaveTextContent("Invalid");
  });
});
