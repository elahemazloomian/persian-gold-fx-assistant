"""Run LLM routers on the DEV cases and add their rows to the Phase 1 reports.
Run evaluate_rules first: it rewrites the reports with the rules rows only."""
import csv
import time

import httpx

from src.llm.client import BadKey, LLMClient, MissingKey, QuotaExceeded
from src.router.evaluate_rules import METRICS_CSV, ROUTES_CSV, load_cases
from src.router.llm_router import route_batch
from src.router.metrics import accuracy, confusion_matrix, macro_f1
from src.router.rules_router import ROUTES

CONFUSION_CSV = ROUTES_CSV.parent / "phase-1-confusion-llm.csv"
BATCH = 12
MODELS = [
    ("groq", "openai/gpt-oss-120b"),
    ("groq", "qwen/qwen3.8-27b"),
    ("requesty", "google/gemma-4-31b-it"),
    ("requesty", "nvidia/nemotron-3-ultra-550b-a55b"),
]


def make_batches(items, size=BATCH):
    return [items[i:i + size] for i in range(0, len(items), size)]


def evaluate(client, provider, model, cases, wait=65):
    predictions, seconds, tokens = [], 0.0, 0
    for batch in make_batches(cases):
        questions = [case["question"] for case in batch]
        try:
            labels, answer = route_batch(client, provider, model, questions)
        except httpx.HTTPStatusError as error:
            if error.response.status_code != 429:
                raise
            print(f"  rate limit, waiting {wait} s and trying once more")
            time.sleep(wait)
            labels, answer = route_batch(client, provider, model, questions)
        predictions += labels
        seconds += answer["latency_s"]
        tokens += (answer.get("usage") or {}).get("total_tokens", 0)
    return predictions, seconds, tokens


def replace_llm_rows(path, new_rows):
    """Keep every non-LLM row already in the report, then add the LLM rows."""
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames
        old = [row for row in reader if not row["router"].startswith("llm:")]
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(old + new_rows)


def main():
    cases, client = load_cases(), LLMClient()
    y_true = [case["expected_route"] for case in cases]
    columns = ROUTES + ["invalid"]
    route_rows, metric_rows, matrix_rows = [], [], []
    for provider, model in MODELS:
        name = f"llm:{provider}:{model}"
        print(name)
        try:
            y_pred, seconds, tokens = evaluate(client, provider, model, cases)
        except (httpx.HTTPError, QuotaExceeded, MissingKey, BadKey) as error:
            print(f"  SKIPPED ({type(error).__name__}: {str(error)[:120]})")
            continue
        acc, mf1 = accuracy(y_true, y_pred), macro_f1(y_true, y_pred, ROUTES)
        print(f"  accuracy={acc:.3f} macro_f1={mf1:.3f} invalid={y_pred.count('invalid')} tokens={tokens}")
        for case, predicted in zip(cases, y_pred):
            correct = case["expected_route"] == predicted
            route_rows.append({"router": name, "case_id": case["id"], "question": case["question"],
                               "expected_route": case["expected_route"], "predicted_route": predicted,
                               "correct": correct, "reason": ""})
            if not correct:
                print(f"    {case['id']} {case['expected_route']} -> {predicted}")
        metric_rows.append({"router": name, "test_set": "DEV set (own cases, NOT the shared benchmark)",
                            "n": len(cases), "accuracy": round(acc, 3), "macro_f1": round(mf1, 3),
                            "mean_latency_ms": round(seconds * 1000 / len(cases), 1), "cost_usd": "",
                            "notes": f"batches of {BATCH}; latency = batch time / questions; "
                                     f"{tokens} tokens; billing not verified"})
        matrix = confusion_matrix(y_true, y_pred, columns)
        matrix_rows += [[name, t] + [matrix[t][p] for p in columns] for t in ROUTES]

    replace_llm_rows(ROUTES_CSV, route_rows)
    replace_llm_rows(METRICS_CSV, metric_rows)
    with open(CONFUSION_CSV, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["router", "true \\ predicted"] + columns)
        writer.writerows(matrix_rows)


if __name__ == "__main__":
    main()
