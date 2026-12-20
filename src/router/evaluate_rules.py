"""Run the rule router on the DEV cases and write the Phase 1 report files."""
import csv
import json
import time
from pathlib import Path

from src.router.metrics import accuracy, confusion_matrix, f1_per_class, macro_f1
from src.router.rules_router import ROUTES, route_question

CASES = Path("data/dev/router_cases_dev.jsonl")
ROUTES_CSV = Path("reports/phase-1-routes.csv")
METRICS_CSV = Path("reports/phase-1-metrics.csv")
CONFUSION_CSV = Path("reports/phase-1-confusion-rules.csv")


def load_cases(path=CASES):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


if __name__ == "__main__":
    cases = load_cases()
    rows, y_true, y_pred, times = [], [], [], []
    for case in cases:
        start = time.perf_counter()
        result = route_question(case["question"])
        times.append((time.perf_counter() - start) * 1000)
        y_true.append(case["expected_route"])
        y_pred.append(result["route"])
        rows.append({"router": "rules", "case_id": case["id"], "question": case["question"],
                     "expected_route": case["expected_route"], "predicted_route": result["route"],
                     "correct": case["expected_route"] == result["route"], "reason": result["reason"]})

    ROUTES_CSV.parent.mkdir(parents=True, exist_ok=True)
    with open(ROUTES_CSV, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    acc, mf1 = accuracy(y_true, y_pred), macro_f1(y_true, y_pred, ROUTES)
    with open(METRICS_CSV, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["router", "test_set", "n", "accuracy", "macro_f1", "mean_latency_ms", "cost_usd", "notes"])
        writer.writerow(["rules", "DEV set (own cases, NOT the shared benchmark)", len(cases),
                         round(acc, 3), round(mf1, 3), round(sum(times) / len(times), 4), 0,
                         "transparent keyword rules"])

    matrix = confusion_matrix(y_true, y_pred, ROUTES)
    with open(CONFUSION_CSV, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["true \\ predicted"] + ROUTES)
        for t in ROUTES:
            writer.writerow([t] + [matrix[t][p] for p in ROUTES])

    print(f"accuracy={acc:.3f} macro_f1={mf1:.3f} n={len(cases)}")
    print("F1 per route:", {k: round(v, 2) for k, v in f1_per_class(y_true, y_pred, ROUTES).items()})
    print("wrong cases:")
    for row in rows:
        if not row["correct"]:
            print(" ", row["case_id"], row["expected_route"], "->", row["predicted_route"], "|", row["question"])
