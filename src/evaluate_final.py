"""Final evaluation on the TEST split. Run it ONCE, after all choices are fixed."""
import csv
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from src.host.host import handle
from src.ingestion.evaluate_chunking import BENCHMARK, first_relevant_rank
from src.llm.client import LLMClient
from src.rag.rag_pipeline import Retriever, generate

TRACES = Path("reports/final-traces.jsonl")
METRICS = Path("reports/final-metrics.csv")


def ratio(values):
    return round(sum(values) / len(values), 3) if values else ""


def main():
    if METRICS.exists():
        sys.exit("The test split was already evaluated. It is not run twice.")
    items = [json.loads(line) for line in BENCHMARK.read_text(encoding="utf-8").splitlines()]
    items = [i for i in items if i["split"] == "test"]
    retriever, llm, traces = Retriever(), LLMClient(), []
    for item in items:
        out = handle(item["question"], llm)
        trace = {"id": item["id"], "expected_route": item["expected_route"], **out,
                 "run_at": datetime.now(timezone.utc).isoformat()}
        if item["expected_route"] == "rag":
            trace["answerable"] = item["answerable"]
            if out["status"] == "use_rag":
                chunks = retriever.search(item["question"])
                result = generate(item["question"], chunks, llm)
                cited = [c for c in chunks if c["chunk_id"] in result["citations"]]
                trace.update(status=result["status"], answer=result["answer"], citations=result["citations"],
                             evidence_rank=first_relevant_rank(chunks, item) if item["answerable"] else None,
                             cited_gold=any(c["document_id"] in item["gold_document_ids"] for c in cited))
        wanted = (item.get("expected_args") or {}).get("result_toman")
        if wanted is not None:
            trace["calculation_correct"] = (out.get("result") or {}).get("result_toman") == wanted
        traces.append(trace)
        print(item["id"], out["route"], trace["status"])
        time.sleep(15)  # free per-minute token limit

    rag = [t for t in traces if "answerable" in t]
    yes = [t for t in rag if t["answerable"]]
    no = [t for t in rag if not t["answerable"]]
    answered = [t for t in yes if t["status"] == "answered"]
    rows = [("test_questions", len(traces)),
            ("route_accuracy", ratio([t["route"] == t["expected_route"] for t in traces])),
            ("calculation_correct", ratio([t["calculation_correct"] for t in traces if "calculation_correct" in t])),
            ("evidence_recall_at_5", ratio([bool(t.get("evidence_rank")) for t in yes])),
            ("answered_when_answerable", ratio([t["status"] == "answered" for t in yes])),
            ("cited_gold_when_answered", ratio([t.get("cited_gold", False) for t in answered])),
            ("abstained_when_unanswerable", ratio([t["status"] == "abstain" for t in no]))]
    TRACES.write_text("".join(json.dumps(t, ensure_ascii=False) + "\n" for t in traces), encoding="utf-8")
    with open(METRICS, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerows([("metric", "value"), *rows])
    for name, value in rows:
        print(f"{name}: {value}")


if __name__ == "__main__":
    main()
