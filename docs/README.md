# PLE Vanguard

**Agent Harness on Physical Engineering's Last Exam (PLE)**

PLE Vanguard is a team project focused on building and evaluating an agent harness for physical-engineering problem-solving tasks.

## Repository Structure

```text
Agent_Harness_on_Physical_Engineer2/
├── docs/
│   └── README.md  # Project documentation hub
├── frontend/
│   ├── README.md  # Frontend setup and development guide
│   └── ...        # Next.js application and frontend documentation
└── verification/  # Verification strategy, checklists and evidence
```

For detailed documentation, start with the documentation hub under `docs/`.

## Frontend

The frontend provides the project dashboard and experiment views.

### Tech Stack

- Next.js
- React
- TypeScript
- CSS
- Playwright
- Vitest

### Getting Started

Requirements:
- Node.js
- pnpm

```bash
git clone https://github.com/superscienceandtech/Agent_Harness_on_Physical_Engineer2.git

cd Agent_Harness_on_Physical_Engineer2/frontend

pnpm install
pnpm dev
```

Open `http://localhost:3000` in your browser.

## Testing

Run the end-to-end test suite:

```bash
cd frontend
pnpm exec playwright test
```

Run a focused test file:

```bash
pnpm exec playwright test e2e/experiment-dashboard.spec.ts
```

## Data Integrity

- Synthetic demo data must always be identified as synthetic.
- Synthetic experiment results must never be presented as official competition results.
- Do not invent benchmark results, metrics or evidence.
- API integration must follow the team's API contract approval process.
- Never commit passwords, tokens or private credentials.

## Contribution Workflow

All new work should follow this workflow:

1. Sync with `upstream/main`.
2. Create a feature branch.
3. Implement the change.
4. Run relevant tests and QA checks.
5. Commit and push the feature branch.
6. Open a Pull Request targeting `main`.
7. Address review feedback.
8. Merge only after approval and required checks pass.

Direct pushes to `main` should be avoided.

## Team Documentation

The `docs/` directory is the project's documentation hub. It contains project knowledge, architecture notes, runbooks, experiment records, evidence, research sources and handover materials.

The `verification/` directory contains verification-related documentation and checklists.

## Project Status

This repository is under active development. Features, integrations and evaluation results should be considered complete only when supported by implementation evidence, test results and the required team approvals.

---

**Repository:** [superscienceandtech/Agent_Harness_on_Physical_Engineer2](https://github.com/superscienceandtech/Agent_Harness_on_Physical_Engineer2)
