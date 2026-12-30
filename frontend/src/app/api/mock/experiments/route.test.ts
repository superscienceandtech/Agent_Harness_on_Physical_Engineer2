import { describe, expect, it } from "vitest";
import { GET } from "./route";
import { demoExperiments } from "@/data/demo-experiments";

describe("GET /api/mock/experiments", () => {
  it("returns synthetic demo experiments with the correct metadata", async () => {
    const response = await GET();
    const data = await response.json();

    expect(response.status).toBe(200);
    expect(response.headers.get("Cache-Control")).toBe("no-store");
    expect(response.headers.get("X-Data-Source")).toBe("synthetic-demo");

    expect(data.source).toBe("SYNTHETIC_DEMO_DATA");
    expect(data.warning).toContain("not official PLE competition data");
    expect(data.experiments).toEqual(demoExperiments);
    expect(data.experiments).toHaveLength(12);
  });

  it("returns the expected experiment status distribution", async () => {
    const response = await GET();
    const data = await response.json();

    const statuses = ["completed", "running", "failed", "cancelled", "queued"];

    const counts = Object.fromEntries(
      statuses.map((status) => [
        status,
        data.experiments.filter(
          (experiment: { status: string }) => experiment.status === status,
        ).length,
      ]),
    );

    expect(counts).toEqual({
      completed: 4,
      running: 2,
      failed: 2,
      cancelled: 2,
      queued: 2,
    });
  });
});
