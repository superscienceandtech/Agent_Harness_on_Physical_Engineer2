
# PLE Vanguard Figure Draft Specification

**Owner:** Hirdi — Frontend Lead
**Milestone:** Figure Drafts — December 2026
**Status:** Draft — synthetic data only; no official competition visualization approved.

## 1. Purpose

This document defines candidate figures for the PLE Vanguard frontend.

The current experiment fixture contains synthetic demonstration records. These figures are intended only to review possible visualization structures and frontend presentation.

They must not be interpreted as official competition results, benchmark findings, or verified runtime measurements.

## 2. Current data availability

The existing experiment type provides these fields:

- `id`
- `name`
- `status`
- `createdAt`
- `durationMs`
- `model`
- `dataset`
- `description`

The current fixture contains 12 synthetic experiment records.

Available fields support status distribution, known-duration comparison, and metadata grouping.

The current data does not provide approved values for:

- Model accuracy or benchmark scores
- Token usage
- API cost
- Official evaluation results
- Verified runtime performance
- Failure categories or detailed failure metrics

Do not invent these values or infer them from unrelated fields.

## 3. Proposed figure drafts

### Figure 1 — Experiment Status Distribution

**Purpose:** Show the distribution of synthetic experiment records by status.

**Data:** `status`

**Calculation:**
- Count records for each available experiment status.
- Include queued, running, completed, failed, and cancelled categories.
- Derive counts from the fixture rather than hardcoding displayed totals.
- Handle missing or invalid status values without silently assigning a valid status.

**Suggested presentation:** Bar chart or accessible category summary.

**Limitations:** Counts describe only the current synthetic fixture. They do not represent official competition progress or system reliability.

### Figure 2 — Experiment Duration Comparison

**Purpose:** Compare the recorded durations of synthetic experiments with valid duration values.

**Data:** `id`, `name`, `durationMs`

**Calculation:**
- Include only finite, non-negative duration values.
- Exclude null, undefined, missing, negative, or invalid duration values.
- Never treat a missing duration as zero.
- Keep the original duration unit explicit.
- Make excluded or unavailable duration values clear to users.

**Suggested presentation:** Horizontal bar chart.

**Limitations:** The values are synthetic fixture data, not verified runtime benchmarks. Do not use this figure to claim model speed, system performance, or competition performance.

### Figure 3 — Model and Dataset Grouping

**Purpose:** Show how synthetic experiment records are grouped by available model or dataset metadata.

**Data:** `model`, `dataset`

**Calculation:**
- Group records by their available metadata.
- Represent missing values as "Unspecified" only for display.
- Do not infer missing model or dataset values.

**Suggested presentation:** Grouped counts or a simple category summary.

**Limitations:** This is metadata grouping only. It must not imply model quality, accuracy, or dataset effectiveness. The current fixture has 12 unique models and 12 unique datasets across 12 experiments, producing only singleton groups. Defer implementation until repeated model or dataset groups exist in an approved data source; do not fabricate or duplicate records to make the chart appear useful.

## 4. Proposed placement

**Page:** `/experiments`

- Place Figure 1 after the existing experiment summary metric cards.
- Place Figure 2 immediately after Figure 1.
- Keep the existing experiment listing after the figure section.
- Defer Figure 3 until repeated model or dataset groups exist in an approved data source.

Figures 1 and 2 must remain visibly identified as synthetic demo visualizations and must not be presented as official competition results.

## 5. Figure implementation requirements

Before implementation:
- Confirm the intended page and placement.
- Keep synthetic figures separate from official dashboard metrics.
- Display a visible "Synthetic demo data — not official competition results" warning near every figure.
- Use clear titles, labels, and units.
- Provide accessible text descriptions or equivalent summaries.
- Handle empty, unavailable, and invalid data states.
- Ensure figures remain readable on mobile and desktop.
- Avoid misleading axes, unnecessary precision, and unsupported comparisons.
- Do not add a charting dependency until the implementation approach is reviewed.

## 6. Integration constraints

- Do not connect figures to an unapproved backend endpoint.
- Do not invent API response fields or DTOs.
- Do not treat synthetic fixture data as live competition data.
- Live-data integration remains blocked until Yousuf approves the API contract and Rafi confirms backend/runtime behavior.
- Revisit these drafts when approved experiment and evaluation data become available.

## 7. Review checklist

- [x] Figure purpose and data fields reviewed.
- [x] Proposed calculation rules checked against available fixture fields.
- [x] Synthetic-data limitations documented.
- [x] Figure placement documented.
- [x] Figure 3 implementation deferred until useful repeated groups exist.
- [x] Responsive and accessibility requirements documented.
- [x] API integration approval requirements documented.

### Review scope and remaining work

- Figure 1 — Experiment Status Distribution: implemented. Status counts are derived from the experiment records and covered by calculation tests.
- Figure 2 — Experiment Duration Comparison: implemented. It includes finite, non-negative duration values, excludes missing or invalid values rather than treating them as zero, and reports included/excluded records.
- Both implemented figures use synthetic experiment data and display a warning that the data is not official competition results.
- Figure 3 remains deferred because the current fixture has only singleton model and dataset groups.
- Responsive tests and keyboard interaction checks have been performed. A complete accessibility audit, including a comprehensive color-contrast review, remains pending.
- This review records the current implementation status; it does not mean that live API integration or official competition visualizations are implemented or approved.
