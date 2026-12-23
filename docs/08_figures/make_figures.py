import csv
from collections import defaultdict, Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "05_experiments" / "source_data" / "tayef_demo"
STATUS_LABEL = "DEMO"

RUN_COLS = ["run_id", "run", "experiment_id", "experiment", "config", "id"]
MODEL_COLS = ["model", "model_api", "model_id"]
SCORE_COLS = ["score", "mean_score", "pass_rate", "passed", "success", "correct"]
COST_COLS = ["cost_usd", "cost", "total_cost", "usd", "total_tokens", "tokens", "runtime_s", "runtime", "latency_s"]
FAIL_COLS = ["taxonomy_code", "failure_code", "failure_type", "code", "category", "failure"]


def read_rows(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def pick(header, candidates):
    lower = {h.lower().strip(): h for h in header}
    for c in candidates:
        if c in lower:
            return lower[c]
    return None


def to_num(v):
    s = str(v).strip().lower()
    if s in ("true", "pass", "passed", "yes"):
        return 1.0
    if s in ("false", "fail", "failed", "no"):
        return 0.0
    return float(s)


def stamp(ax):
    ax.text(0.5, 0.5, STATUS_LABEL, transform=ax.transAxes, fontsize=44,
            color="red", alpha=0.18, ha="center", va="center", rotation=25)


def figure_score_vs_cost():
    rows = read_rows(DATA / "ledger.csv")
    if not rows:
        print("ledger.csv has no rows.")
        return
    header = list(rows[0].keys())
    run_c = pick(header, RUN_COLS)
    model_c = pick(header, MODEL_COLS)
    score_c = pick(header, SCORE_COLS)
    cost_c = pick(header, COST_COLS)
    print("ledger.csv columns:", header)
    if not (score_c and cost_c):
        print("Could not find score/cost columns. Send these column names to Claude.")
        return
    label_c = run_c or model_c
    scores, costs = defaultdict(list), defaultdict(list)
    for r in rows:
        try:
            key = r[label_c] if label_c else "all"
            scores[key].append(to_num(r[score_c]))
            costs[key].append(to_num(r[cost_c]))
        except (ValueError, KeyError):
            continue
    if not scores:
        print("No usable numeric rows in ledger.csv.")
        return
    xs, ys, labs = [], [], []
    for k in scores:
        xs.append(sum(costs[k]))
        ys.append(sum(scores[k]) / len(scores[k]))
        labs.append(str(k))
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(xs, ys, s=70)
    for x, y, lab in zip(xs, ys, labs):
        ax.annotate(lab, (x, y), textcoords="offset points", xytext=(5, 5), fontsize=7)
    ax.set_xlabel("Total cost (" + cost_c + ", summed per run)")
    ax.set_ylabel("Mean score (" + score_c + ")")
    ax.set_title("Score vs cost")
    ax.grid(True, alpha=0.3)
    stamp(ax)
    fig.tight_layout()
    fig.savefig(HERE / "fig2_score_vs_cost.png", dpi=150)
    plt.close(fig)
    print("Saved fig2_score_vs_cost.png")


def figure_failures():
    rows = read_rows(DATA / "failures.csv")
    if not rows:
        print("failures.csv has no rows.")
        return
    header = list(rows[0].keys())
    fail_c = pick(header, FAIL_COLS)
    print("failures.csv columns:", header)
    if not fail_c:
        print("Could not find the failure code column. Send these column names to Claude.")
        return
    counts = Counter(r[fail_c] for r in rows if r.get(fail_c))
    codes = sorted(counts)
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(codes, [counts[c] for c in codes])
    ax.set_xlabel("Failure (" + fail_c + ")")
    ax.set_ylabel("Count")
    ax.set_title("Failure breakdown")
    ax.grid(True, axis="y", alpha=0.3)
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    stamp(ax)
    fig.tight_layout()
    fig.savefig(HERE / "fig3_failure_breakdown.png", dpi=150)
    plt.close(fig)
    print("Saved fig3_failure_breakdown.png")


if __name__ == "__main__":
    figure_score_vs_cost()
    figure_failures()
