/**
 * Provisional UI state model for dashboard data.
 * This is intentionally independent of any backend response schema.
 */
export type DashboardDataState<T> =
  | { status: "loading" }
  | { status: "error"; message: string }
  | { status: "empty" }
  | { status: "partial"; data: T; notice: string }
  | { status: "success"; data: T };
