import { render, screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { ExperimentStatusFigure } from "@/components/dashboard/experiment-status-figure";
import { demoExperiments } from "@/data/demo-experiments";

describe("ExperimentStatusFigure", () => {
  it("counts all approved fixture statuses and provides accessible text", () => {
    render(<ExperimentStatusFigure experiments={demoExperiments} />);

    expect(
      screen.getByRole("heading", {
        level: 2,
        name: "Experiment status distribution",
      }),
    ).toBeInTheDocument();
    expect(
      screen.getByText(
        "SYNTHETIC DEMO DATA — NOT OFFICIAL COMPETITION RESULTS",
      ),
    ).toBeInTheDocument();

    const statusList = screen.getByRole("list", { name: "Status counts" });
    expect(within(statusList).getByLabelText("2 Queued experiments")).toBeInTheDocument();
    expect(within(statusList).getByLabelText("2 Running experiments")).toBeInTheDocument();
    expect(within(statusList).getByLabelText("4 Completed experiments")).toBeInTheDocument();
    expect(within(statusList).getByLabelText("2 Failed experiments")).toBeInTheDocument();
    expect(within(statusList).getByLabelText("2 Cancelled experiments")).toBeInTheDocument();
  });

  it("shows zero for approved categories without matching records", () => {
    const runningOnly = demoExperiments.filter(
      (experiment) => experiment.status === "running",
    );

    render(<ExperimentStatusFigure experiments={runningOnly} />);

    const statusList = screen.getByRole("list", { name: "Status counts" });
    expect(within(statusList).getByLabelText("2 Running experiments")).toBeInTheDocument();
    expect(within(statusList).getByLabelText("0 Queued experiments")).toBeInTheDocument();
    expect(within(statusList).getByLabelText("0 Completed experiments")).toBeInTheDocument();
    expect(within(statusList).getByLabelText("0 Failed experiments")).toBeInTheDocument();
    expect(within(statusList).getByLabelText("0 Cancelled experiments")).toBeInTheDocument();
  });
});
