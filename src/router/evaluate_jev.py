"""Run the Jev router on the DEV cases and add its rows to the Phase 1 reports."""
import csv

from src.router.evaluate_rules import METRICS_CSV, ROUTES_CSV, load_cases
from src.router.jev_router import route_jev
from src.router.metrics import accuracy, confusion_matrix, macro_f1
from src.router.rules_router import ROUTES

CONFUSION_CSV = ROUTES_CSV.parent / "phase-1-confusion-jev.csv"
MAX_COST_USD = 0.01  # our own safety stop for one run


def replace_jev_rows(path, new_rows):
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames
        old = [row for row in reader if not row["router"].startswith("jev:")]
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(old + new_rows)


def run_cases(cases, route=route_jev, max_cost=MAX_COST_USD):
    results, spent = [], 0.0
    for case in cases:
        if spent >= max_cost:
            raise RuntimeError(f"stopped: spent {spent:.6f} USD, our cap is {max_cost}")
        result = route(case["question"])
        if not result["from_cache"]:
            spent += result["cost"]
        results.append(result)
    return results, spent


def main():
    cases = load_cases()
    results, spent = run_cases(cases)
    y_true = [c["expected_route"] for c in cases]
    y_pred = [r["route"] for r in results]
    name = f"jev:openrouter:{results[0]['model']}"
    acc, mf1 = accuracy(y_true, y_pred), macro_f1(y_true, y_pred, ROUTES)
    total = sum(r["cost"] for r in results)
    latency = sum(r["latency_s"] for r in results) * 1000 / len(results)
    print(name)
    print(f"accuracy={acc:.3f} macro_f1={mf1:.3f} invalid={y_pred.count('invalid')} "
          f"latency_ms={latency:.0f} cost_all_cases={total:.6f} spent_now={spent:.6f}")
    rows = []
    for case, r in zip(cases, results):
        correct = case["expected_route"] == r["route"]
        rows.append({"router": name, "case_id": case["id"], "question": case["question"],
                     "expected_route": case["expected_route"], "predicted_route": r["route"],
                     "correct": correct, "reason": f"confidence={r['confidence']}"})
        if not correct:
            print(f"  {case['id']} {case['expected_route']} -> {r['route']} confidence={r['confidence']}")
    replace_jev_rows(ROUTES_CSV, rows)
    replace_jev_rows(METRICS_CSV, [{
        "router": name, "test_set": "DEV set (own cases, NOT the shared benchmark)", "n": len(cases),
        "accuracy": round(acc, 3), "macro_f1": round(mf1, 3), "mean_latency_ms": round(latency, 1),
        "cost_usd": f"{total:.6f}", "notes": "one request per question; cost as reported by OpenRouter"}])
    columns = ROUTES + ["invalid"]
    matrix = confusion_matrix(y_true, y_pred, columns)
    with open(CONFUSION_CSV, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["true \\ predicted"] + columns)
        writer.writerows([[t] + [matrix[t][p] for p in columns] for t in ROUTES])


if __name__ == "__main__":
    main()
