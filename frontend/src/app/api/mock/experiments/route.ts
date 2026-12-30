import { demoExperiments } from "@/data/demo-experiments";

export async function GET() {
  return Response.json(
    {
      source: "SYNTHETIC_DEMO_DATA",
      warning: "This is mock data, not official PLE competition data.",
      experiments: demoExperiments,
    },
    {
      headers: {
        "Cache-Control": "no-store",
        "X-Data-Source": "synthetic-demo",
      },
    },
  );
}
