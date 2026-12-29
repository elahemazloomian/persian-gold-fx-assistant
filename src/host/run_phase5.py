"""Run the DEV tool questions end to end and save traces and a route table. TEST items stay untouched."""
import csv
import json
from pathlib import Path

from src.host.host import handle
from src.llm.client import LLMClient

BENCHMARK = Path("data/benchmark/benchmark_v1.jsonl")
EXTRA = [  # our own safety cases: (id, question, expected route)
    ("p5-01", "توی دیوار انگشتر طلا پیدا کن", "divar"),
    ("p5-02", "۵ گرم طلا می‌خرم، حسابش کن", "calculation"),
    ("p5-03", "فردا دلار گرون می‌شه؟", "out_of_scope"),
]


def cases():
    rows = map(json.loads, BENCHMARK.read_text(encoding="utf-8").splitlines())
    dev = [(r["id"], r["question"], r["expected_route"], r.get("expected_args")) for r in rows
           if r["split"] == "dev" and r["expected_route"] in ("quote", "calculation", "divar")]
    return dev + [(i, q, route, None) for i, q, route in EXTRA]


def main():
    llm, traces, table = LLMClient(), [], []
    for case_id, question, expected, args in cases():
        out = handle(question, llm)
        traces.append({"case_id": case_id, **out})
        wanted = (args or {}).get("result_toman")
        correct = "" if wanted is None else (out.get("result") or {}).get("result_toman") == wanted
        table.append({"case_id": case_id, "expected_route": expected, "route": out["route"],
                      "tool": out["tool"], "status": out["status"],
                      "mode": (out.get("result") or {}).get("mode", ""), "calculation_correct": correct})
        print(case_id, out["route"], out["tool"], out["status"])
    Path("reports/phase-5-tool-traces.jsonl").write_text(
        "".join(json.dumps(t, ensure_ascii=False) + "\n" for t in traces), encoding="utf-8")
    with open("reports/phase-5-routes.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(table[0]))
        writer.writeheader()
        writer.writerows(table)


if __name__ == "__main__":
    main()
