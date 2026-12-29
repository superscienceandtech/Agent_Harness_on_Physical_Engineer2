import type { ReactNode } from "react";
import type { DashboardDataState } from "@/lib/dashboard-state";

type ErrorDashboardState = Extract<DashboardDataState<unknown>, { status: "error" }>;
type PartialDashboardState = Extract<DashboardDataState<unknown>, { status: "partial" }>;

export interface LoadingStateProps {
  label?: string;
}

export interface ErrorStateProps {
  state: ErrorDashboardState;
}

export interface EmptyStateProps {
  title: string;
  children: ReactNode;
}

export interface PartialDataNoticeProps {
  state: PartialDashboardState;
}

export function LoadingState({ label = "Loading data" }: LoadingStateProps) {
  return (
    <div
      className="empty-state dashboard-state dashboard-state-loading"
      role="status"
      aria-live="polite"
      aria-busy="true"
    >
      <span className="dashboard-state-mark" aria-hidden="true">…</span>
      <h4>{label}</h4>
      <p>Please wait while this information loads.</p>
    </div>
  );
}

export function ErrorState({ state }: ErrorStateProps) {
  return (
    <div className="empty-state dashboard-state dashboard-state-error" role="alert">
      <span className="dashboard-state-mark" aria-hidden="true">!</span>
      <h4>Unable to load data</h4>
      <p>{state.userMessage}</p>
    </div>
  );
}

export function EmptyState({
  title,
  children,
}: EmptyStateProps) {
  return (
    <div className="empty-state" role="status">
      <span className="empty-mark" aria-hidden="true">—</span>
      <h4>{title}</h4>
      <p>{children}</p>
    </div>
  );
}

export function PartialDataNotice({ state }: PartialDataNoticeProps) {
  return (
    <div
      className="empty-state dashboard-state dashboard-state-partial"
      role="status"
      aria-live="polite"
    >
      <span className="dashboard-state-mark" aria-hidden="true">i</span>
      <h4>Some data may be missing</h4>
      <p>{state.userNotice}</p>
    </div>
  );
}
