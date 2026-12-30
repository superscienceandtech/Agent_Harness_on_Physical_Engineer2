import { render, screen, within } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { ExperimentDurationFigure } from "@/components/dashboard/experiment-duration-figure";
import { classifyExperimentDuration } from "@/lib/experiment-duration";
import { demoExperiments } from "@/data/demo-experiments";
import type { Experiment } from "@/types/experiment";

const experiment = (durationMs: unknown): Experiment =>
  ({
    id: "EXP-TEST",
    name: "Duration test",
    status: "completed",
    createdAt: "2026-11-02T09:15:00.000Z",
    durationMs,
  }) as Experiment;

describe("experiment duration classification", () => {
  it("accepts finite non-negative durations and zero", () => {
    expect(classifyExperimentDuration(184200)).toBe("valid");
    expect(classifyExperimentDuration(0)).toBe("valid");
  });

  it("classifies null, undefined, and missing values as unavailable", () => {
    expect(classifyExperimentDuration(null)).toBe("unavailable");
    expect(classifyExperimentDuration(undefined)).toBe("unavailable");

    const missing = { ...experiment(undefined) };
    delete (missing as Partial<Experiment>).durationMs;
    render(<ExperimentDurationFigure experiments={[missing]} />);
    expect(screen.getByText("Unavailable")).toBeInTheDocument();
  });

  it("classifies negative, non-finite, and unsupported values as invalid", () => {
    for (const value of [
      -1,
      Number.NaN,
      Number.POSITIVE_INFINITY,
      "100",
      true,
      {},
      [],
    ]) {
      expect(classifyExperimentDuration(value)).toBe("invalid");
    }
  });

  it("renders fixture durations as seconds with valid and unavailable counts", () => {
    render(<ExperimentDurationFigure experiments={demoExperiments} />);

    expect(
      screen.getByRole("heading", {
        level: 2,
        name: "Synthetic experiment duration analysis",
      }),
    ).toBeInTheDocument();
    expect(
      screen.getByText(
        "SYNTHETIC DEMO DATA — NOT OFFICIAL COMPETITION RESULTS",
      ),
    ).toBeInTheDocument();
    expect(
      screen.getByLabelText("8 valid durations"),
    ).toBeInTheDocument();
    expect(
      screen.getByLabelText("4 unavailable durations"),
    ).toBeInTheDocument();
    expect(
      screen.getByLabelText("0 invalid durations"),
    ).toBeInTheDocument();

    const durationList = screen.getByRole("list", {
      name: "Experiment durations",
    });
    expect(
      within(durationList).getByLabelText(
        "Vision baseline, EXP-101, 184.2s",
      ),
    ).toBeInTheDocument();
  });

  it("displays zero as valid 0.0s", () => {
    render(<ExperimentDurationFigure experiments={[experiment(0)]} />);
    expect(screen.getByLabelText("1 valid durations")).toBeInTheDocument();
    expect(screen.getByLabelText("Duration test, EXP-TEST, 0.0s")).toBeInTheDocument();
  });

  it("uses unique keys when experiment IDs are duplicated", () => {
    const consoleError = vi
      .spyOn(console, "error")
      .mockImplementation(() => undefined);

    render(
      <ExperimentDurationFigure
        experiments={[experiment(1000), experiment(2000)]}
      />,
    );

    expect(screen.getByLabelText("2 valid durations")).toBeInTheDocument();
    expect(
      consoleError.mock.calls.some((args) =>
        args.some((arg) =>
          String(arg).includes("same key"),
        ),
      ),
    ).toBe(false);

    consoleError.mockRestore();
  });

  it("shows a clear empty state when no valid durations exist", () => {
    render(
      <ExperimentDurationFigure
        experiments={[experiment(null), experiment(-100)]}
      />,
    );

    expect(screen.getByText("No valid experiment durations")).toBeInTheDocument();
    expect(
      screen.getByText(
        "There are no finite, non-negative duration values to plot.",
      ),
    ).toBeInTheDocument();
  });

  it("renders invalid-duration counts alongside valid and unavailable counts", () => {
    render(
      <ExperimentDurationFigure
        experiments={[
          experiment(1000),
          experiment(null),
          experiment(-100),
          experiment(Number.NaN),
        ]}
      />,
    );

    expect(screen.getByLabelText("1 valid durations")).toBeInTheDocument();
    expect(
      screen.getByLabelText("1 unavailable durations"),
    ).toBeInTheDocument();
    expect(screen.getByLabelText("2 invalid durations")).toBeInTheDocument();
  });
});
