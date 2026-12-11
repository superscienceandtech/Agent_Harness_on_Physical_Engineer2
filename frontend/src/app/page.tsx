import type { ReactNode } from "react";
const navigation = [
  { name: "Overview", href: "#overview", mark: "01" },
  { name: "Tasks", href: "#tasks", mark: "02" },
  { name: "Runs & Progress", href: "#runs", mark: "03" },
  { name: "Evaluation", href: "#evaluation", mark: "04" },
  { name: "Failure Analysis", href: "#failures", mark: "05" },
  { name: "Artifacts & Verification", href: "#artifacts", mark: "06" },
];

const metrics = [
  { label: "Total tasks", detail: "Task inventory" },
  { label: "Execution runs", detail: "Run activity" },
  { label: "Evaluation score", detail: "Verified results" },
  { label: "Open failures", detail: "Failure reports" },
];

function EmptyState({ title, children }: { title: string; children: string }) {
  return (
    <div className="empty-state" role="status">
      <span className="empty-mark" aria-hidden="true">—</span>
      <h4>{title}</h4>
      <p>{children}</p>
    </div>
  );
}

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
          <span className="brand-symbol" aria-hidden="true">P</span>
          <span><strong>PLE <b>VANGUARD</b></strong><small>ENGINEERING CONSOLE</small></span>
        </a>

        <div className="workspace-label"><span className="workspace-pip" /> COMPETITION WORKSPACE</div>
        <nav className="primary-nav" aria-label="Primary navigation">
          {navigation.map((item, index) => (
            <a key={item.href} href={item.href} className={`nav-link${index === 0 ? " is-active" : ""}`} aria-current={index === 0 ? "page" : undefined}>
              <span className="nav-index">{item.mark}</span><span>{item.name}</span>
            </a>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <p className="eyebrow">CONNECTION</p>
          <div className="connection-card"><span className="status-indicator" /><div><strong>API not connected</strong><small>Contract pending confirmation</small></div></div>
          <p className="sidebar-caption">PLE Vanguard <span>·</span> Frontend</p>
        </div>
      </aside>

      <div className="main-column">
        <header className="topbar">
          <div className="breadcrumbs"><span>Workspace</span><span aria-hidden="true">/</span><strong>Overview</strong></div>
          <div className="topbar-meta"><span className="live-indicator" /> DATA SOURCE <strong>NOT CONFIGURED</strong></div>
        </header>

        <div className="content-wrap">
          <section className="page-intro" aria-labelledby="page-title">
            <div>
              <p className="eyebrow">PLE VANGUARD <span className="eyebrow-divider">/</span> DASHBOARD</p>
              <h1 id="page-title">Engineering overview<span>.</span></h1>
              <p className="intro-copy">A clear view of tasks, execution runs, evaluation, and verification.</p>
            </div>
            <div className="date-chip"><span className="date-icon" aria-hidden="true">◷</span><span>Awaiting workspace data</span></div>
          </section>

          <section className="metric-grid" aria-label="Dashboard summary">
            {metrics.map((metric, index) => (
              <article className="metric-card" key={metric.label}>
                <div className="metric-top"><span>{metric.label}</span><span className="metric-index">0{index + 1}</span></div>
                <p className="metric-value" aria-label={`${metric.label}: unavailable`}>—</p>
                <div className="metric-foot"><span className="metric-foot-dot" />{metric.detail}<span className="unavailable">UNAVAILABLE</span></div>
              </article>
            ))}
          </section>

          <div className="section-heading"><div><p className="eyebrow">WORKSPACE ACTIVITY</p><h2>Monitor your project</h2></div><span className="data-note"><span className="status-indicator" /> Waiting for confirmed data source</span></div>

          <div className="panel-grid">
            <SectionCard id="tasks" eyebrow="TASKS" title="Task monitoring"><EmptyState title="No task data yet">Tasks will appear here once a confirmed data source is connected.</EmptyState></SectionCard>
            <SectionCard id="runs" eyebrow="RUNS & PROGRESS" title="Recent execution runs"><EmptyState title="No runs to display">Run status, model, latency, token usage, and cost will be shown when provided.</EmptyState></SectionCard>
            <SectionCard id="evaluation" eyebrow="EVALUATION" title="Evaluation results"><EmptyState title="No evaluation data yet">Scores and evaluation details will appear when verified results are available.</EmptyState></SectionCard>
            <SectionCard id="failures" eyebrow="FAILURE ANALYSIS" title="Failure reports"><EmptyState title="No failure reports yet">Failure types and related run references will appear when supplied.</EmptyState></SectionCard>
            <SectionCard id="artifacts" eyebrow="ARTIFACTS & VERIFICATION" title="Evidence and verification"><EmptyState title="No artifacts to review">Artifact, log, and verification references will appear when available.</EmptyState></SectionCard>
            <section className="panel data-panel" aria-labelledby="data-fields-title">
              <div className="panel-heading"><div><p className="eyebrow">DATA COVERAGE</p><h3 id="data-fields-title">Run record fields</h3></div><span className="field-count">FIELD INVENTORY</span></div>
              <p className="field-intro">The interface is prepared to present these values when the API contract is confirmed.</p>
              <ul className="field-list"><li>Task ID <span>Run ID</span></li><li>Model ID <span>Run status</span></li><li>Score <span>Runtime / latency</span></li><li>Input / output tokens <span>Token cost</span></li><li>Failure type <span>Artifact / log refs</span></li><li>Verification status</li></ul>
            </section>
          </div>

          <footer className="page-footer"><span>PLE VANGUARD <i>·</i> ENGINEERING DASHBOARD</span><span>Data will appear when an approved source is connected.</span></footer>
        </div>
      </div>
    </main>
  );
}


