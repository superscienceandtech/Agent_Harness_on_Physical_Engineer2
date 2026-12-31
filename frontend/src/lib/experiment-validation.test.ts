import { describe, expect, it } from "vitest";
import { isExperiment, isExperimentArray } from "@/lib/experiment-validation";

const validExperiment = {
  id: "EXP-VALID",
  name: "Valid experiment",
  status: "completed",
  createdAt: "2026-11-02T09:15:00.000Z",
};

describe("experiment validation", () => {
  it("accepts null optional metadata as unavailable", () => {
    expect(
      isExperiment({
        ...validExperiment,
        model: null,
        dataset: null,
        description: null,
      }),
    ).toBe(true);
  });

  it("accepts undefined optional metadata", () => {
    expect(
      isExperiment({
        ...validExperiment,
        model: undefined,
        dataset: undefined,
        description: undefined,
      }),
    ).toBe(true);
  });

  it("accepts string optional metadata", () => {
    expect(
      isExperiment({
        ...validExperiment,
        model: "Synthetic model",
        dataset: "Synthetic dataset",
        description: "Synthetic description",
      }),
    ).toBe(true);
  });

  it("rejects invalid runtime types for each optional metadata field", () => {
    for (const field of ["model", "dataset", "description"] as const) {
      for (const invalidValue of [123, {}, []]) {
        expect(
          isExperiment({
            ...validExperiment,
            [field]: invalidValue,
          }),
        ).toBe(false);
      }
    }
  });

  it("validates experiment arrays without changing unrelated fields", () => {
    expect(isExperimentArray([validExperiment])).toBe(true);
    expect(
      isExperimentArray([
        validExperiment,
        { ...validExperiment, id: "", name: "Missing ID" },
      ]),
    ).toBe(false);
  });
});
