
import type { ReactNode } from "react";
import Link from "next/link";
import { ActiveSectionNav } from "@/components/active-section-nav";
import { EmptyState } from "@/components/dashboard-ui-states";

const metrics = [
  { label: "Total tasks", detail: "Task inventory" },
  { label: "Execution runs", detail: "Run activity" },
  { label: "Evaluation score", detail: "Verified results" },
  { label: "Open failures", detail: "Failure reports" },
];

function SectionCard({
  id,
  eyebrow,
  title,
  children,
}: {
  id: string;
  eyebrow: string;
  title: string;
  children: ReactNode;
}) {
  return (
    <section className="panel" id={id} aria-labelledby={`${id}-title`}>
      <div className="panel-heading">
        <div>
          <p className="eyebrow">{eyebrow}</p>
          <h3 id={`${id}-title`}>{title}</h3>
        </div>
        <span className="panel-dot" aria-hidden="true" />
      </div>
      {children}
    </section>
  );
}

export default function Home() {
  return (
    <main className="dashboard-shell" id="overview">
      <aside className="sidebar" aria-label="Dashboard sidebar">
        <a className="brand" href="#overview" aria-label="PLE Vanguard home">
          <span className="brand-mark">P</span>
          <span>
            <strong>PLE VANGUARD</strong>
            <small>ENGINEERING WORKSPACE</small>
          </span>
        </a>

        <div className="workspace-label">
          <p className="eyebrow">WORKSPACE</p>
          <span>Competition dashboard</span>
        </div>

        <ActiveSectionNav />

        <div className="sidebar-bottom">
          <p className="eyebrow">CONNECTION</p>
          <div className="connection-card">
            <span className="status-indicator" />
            <div>
              <strong>API not connected</strong>
              <small>Contract pending confirmation</small>
            </div>
          </div>
          <p className="sidebar-caption">
            PLE <span>·</span> PHASE 01
          </p>
        </div>
      </aside>

      <div className="main-column">
        <header className="topbar">
          <div className="breadcrumbs">
            <span>Workspace</span>
            <span aria-hidden="true">/</span>
            <strong>Overview</strong>
          </div>
          <div className="topbar-meta">
            <span className="live-indicator" />
            DATA SOURCE <strong>NOT CONFIGURED</strong>
          </div>
        </header>

        <div className="content-wrap">
          <section className="page-intro" aria-labelledby="page-title">
            <div>
              <p className="eyebrow">
                PLE VANGUARD <span className="eyebrow-divider">/</span> DASHBOARD
              </p>
              <h1 id="page-title">
                Engineering overview<span>.</span>
              </h1>
              <p className="intro-copy">
                A clear view of tasks, execution runs, evaluation, and
                verification.
              </p>
              <Link className="experiments-demo-link" href="/experiments">
                Explore synthetic experiment demo
              </Link>
            </div>
            <div className="date-chip">
              <span className="date-icon" aria-hidden="true">
                ◷
              </span>
              <span>Awaiting workspace data</span>
            </div>
          </section>

          <section className="metric-grid" aria-label="Dashboard summary">
            {metrics.map((metric, index) => (
              <article className="metric-card" key={metric.label}>
                <div className="metric-top">
                  <span>{metric.label}</span>
                  <span className="metric-index">0{index + 1}</span>
                </div>
                <p
                  className="metric-value"
                  aria-label={`${metric.label}: unavailable`}
                >
                  —
                </p>
                <div className="metric-foot">
                  <span className="metric-foot-dot" />
                  {metric.detail}
                  <span className="unavailable">UNAVAILABLE</span>
                </div>
              </article>
            ))}
          </section>

          <div className="section-heading">
            <div>
              <p className="eyebrow">WORKSPACE ACTIVITY</p>
              <h2>Monitor your project</h2>
            </div>
            <span className="data-note">
              <span className="status-indicator" />
              Waiting for confirmed data source
            </span>
          </div>

          <div className="panel-grid">
            <SectionCard
              id="tasks"
              eyebrow="TASK STATUS"
              title="Task monitoring"
            >
              <EmptyState title="No task data yet">
                Task identity and status will appear when an approved data
                source is connected.
              </EmptyState>
            </SectionCard>

            <SectionCard
              id="runs"
              eyebrow="RUN PROGRESS"
              title="Execution progress"
            >
              <EmptyState title="No run data yet">
                Execution lifecycle and progress information will appear when
                confirmed run data is available.
              </EmptyState>
            </SectionCard>

            <SectionCard
              id="evaluation"
              eyebrow="EVALUATION"
              title="Evaluation results"
            >
              <EmptyState title="No evaluation data yet">
                Verified scores and evaluation details will appear when
                approved results are available.
              </EmptyState>
            </SectionCard>

            <SectionCard
              id="failures"
              eyebrow="FAILURE ANALYSIS"
              title="Failure reports"
            >
              <EmptyState title="No failure reports yet">
                Failure information and related run references will appear
                when supplied by a confirmed data source.
              </EmptyState>
            </SectionCard>

            <SectionCard
              id="artifacts"
              eyebrow="ARTIFACT VIEW"
              title="Artifacts and logs"
            >
              <EmptyState title="No artifacts to review">
                Artifact references and log availability will appear when
                verified evidence is provided.
              </EmptyState>
            </SectionCard>

            <SectionCard
              id="verification"
              eyebrow="VERIFICATION VIEW"
              title="Verification evidence"
            >
              <EmptyState title="No verification data yet">
                Verification status and supporting evidence will appear when
                confirmed records are available.
              </EmptyState>
            </SectionCard>

            <section
              className="panel data-panel"
              aria-labelledby="data-fields-title"
            >
              <div className="panel-heading">
                <div>
                  <p className="eyebrow">DATA COVERAGE</p>
                  <h3 id="data-fields-title">Candidate record fields</h3>
                </div>
                <span className="field-count">NOT AN API SCHEMA</span>
              </div>
              <p className="field-intro">
                Candidate information only. Final fields depend on the
                approved API contract.
              </p>
              <ul className="field-list">
                <li>
                  Task ID <span>Run ID</span>
                </li>
                <li>
                  Task status <span>Run status</span>
                </li>
                <li>
                  Evaluation score <span>Runtime / latency</span>
                </li>
                <li>
                  Input / output tokens <span>Token cost</span>
                </li>
                <li>
                  Failure type <span>Artifact / log refs</span>
                </li>
                <li>Verification status</li>
              </ul>
            </section>
          </div>

          <footer className="page-footer">
            <span>
              PLE VANGUARD <i>·</i> ENGINEERING DASHBOARD
            </span>
            <span>
              Data will appear when an approved source is connected.
            </span>
          </footer>
        </div>
      </div>
    </main>
  );
}
