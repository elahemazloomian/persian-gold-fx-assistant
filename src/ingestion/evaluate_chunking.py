"""Compare the two chunkers (with and without the title in the embedded text) on DEV questions only."""
import csv
import json
import statistics
from pathlib import Path

import numpy as np

from src.ingestion.build_kb import MODEL, load_documents, make_chunks
from src.ingestion.chunkers import STRATEGIES

BENCHMARK = Path("data/benchmark/benchmark_v1.jsonl")
REPORT = Path("reports/phase-2-chunking.csv")


def squash(text):
    return " ".join(text.split())


def relevant(chunk, item):
    return chunk["document_id"] in item["gold_document_ids"] and any(
        squash(e) in squash(chunk["text"]) for e in item["evidence"])


def first_relevant_rank(ranked, item):
    return next((i for i, chunk in enumerate(ranked, 1) if relevant(chunk, item)), None)


def metrics(ranks):
    """A question whose evidence is in no chunk has rank None and counts as a miss."""
    n = len(ranks)
    return {"recall_at_3": round(sum(1 for r in ranks if r and r <= 3) / n, 3),
            "recall_at_5": round(sum(1 for r in ranks if r and r <= 5) / n, 3),
            "mrr_at_10": round(sum(1 / r for r in ranks if r and r <= 10) / n, 3)}


def main():
    from fastembed import TextEmbedding

    items = [json.loads(line) for line in BENCHMARK.read_text(encoding="utf-8").splitlines()]
    items = [i for i in items if i["split"] == "dev" and i["answerable"] and i["evidence"]]
    documents, model, rows = load_documents(), TextEmbedding(MODEL), []
    source_chars = sum(len(squash(d["text"])) for d in documents)

    def embed(texts):
        vectors = np.array(list(model.embed(texts)))
        return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)

    queries = embed([i["question"] for i in items])
    for strategy in STRATEGIES:
        chunks = [c for d in documents for c in make_chunks(d, strategy)]
        sizes = [c["chunk_size_chars"] for c in chunks]
        for with_title in (False, True):
            texts = [f"{c['source_title']}\n{c['text']}" if with_title else c["text"] for c in chunks]
            scores = queries @ embed(texts).T
            ranks = [first_relevant_rank([chunks[j] for j in np.argsort(-row)], item)
                     for row, item in zip(scores, items)]
            lost = [i["id"] for i in items if not any(relevant(c, i) for c in chunks)]
            missed = [i["id"] for i, r in zip(items, ranks) if not r or r > 3]
            row = {"chunker": strategy, "title_in_embedding": with_title, "questions": len(items),
                   "chunks": len(chunks), "size_min": min(sizes), "size_median": statistics.median(sizes),
                   "size_max": max(sizes), "redundancy": round(sum(sizes) / source_chars - 1, 3),
                   "evidence_cut": len(lost), **metrics(ranks), "missed_at_3": " ".join(missed)}
            rows.append(row)
            print(strategy, "title" if with_title else "plain", {k: row[k] for k in
                  ("chunks", "recall_at_3", "recall_at_5", "mrr_at_10", "evidence_cut", "redundancy")})
            print("   missed@3:", row["missed_at_3"] or "-")
    with open(REPORT, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
