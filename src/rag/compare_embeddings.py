"""E1: two embedding models, same structure chunks, same DEV questions, separate Qdrant collections."""
import csv
import hashlib
import json
import math
import statistics
import time
from pathlib import Path

from src.ingestion.evaluate_chunking import first_relevant_rank, metrics, relevant

CHUNKS = Path("data/processed/chunks.jsonl")
BENCHMARK = Path("data/benchmark/benchmark_v1.jsonl")
DRAFT = Path("data/benchmark/dev_additions_draft.jsonl")
SUMMARY = Path("reports/phase-4-e1-embeddings.csv")
DETAILS = Path("reports/phase-4-e1-details.jsonl")
MODELS = {"e5": "intfloat/multilingual-e5-large", "jina": "jinaai/jina-embeddings-v3"}


def ndcg_at_5(ranked, item, total_relevant):
    gain = sum(1 / math.log2(i + 1) for i, c in enumerate(ranked[:5], 1) if relevant(c, item))
    ideal = sum(1 / math.log2(i + 1) for i in range(1, min(total_relevant, 5) + 1))
    return gain / ideal if ideal else 0.0


def load_items():
    items = []
    for path, group in ((BENCHMARK, "original"), (DRAFT, "added")):
        for line in path.read_text(encoding="utf-8").splitlines():
            item = json.loads(line)
            if item["split"] == "dev" and item["expected_route"] == "rag" and item["answerable"]:
                items.append({**item, "group": group})
    return items


def embedders(key, model):
    if key == "e5":  # E5 needs the prefixes; Jina has its own query and passage tasks
        return (lambda t: list(model.embed([f"passage: {x}" for x in t])),
                lambda q: list(model.embed([f"query: {q}"]))[0])
    return (lambda t: list(model.passage_embed(t)), lambda q: list(model.query_embed([q]))[0])


def main():
    from fastembed import TextEmbedding
    from qdrant_client import QdrantClient
    from qdrant_client.models import Distance, PointStruct, VectorParams

    raw = CHUNKS.read_bytes()
    chunks = [c for c in map(json.loads, raw.decode("utf-8").splitlines()) if c["chunker_name"] == "structure"]
    items = load_items()
    client, rows, details = QdrantClient(path="qdrant_data"), [], []
    for key, name in MODELS.items():
        print("running", name, "...")
        embed_passages, embed_query = embedders(key, TextEmbedding(name))
        start = time.perf_counter()
        vectors = [v.tolist() for v in embed_passages([c["text"] for c in chunks])]
        index_s = time.perf_counter() - start
        collection = f"kb_{key}_structure"
        if client.collection_exists(collection):
            client.delete_collection(collection)
        client.create_collection(collection, vectors_config=VectorParams(size=len(vectors[0]), distance=Distance.COSINE))
        client.upsert(collection, points=[PointStruct(id=i, vector=v, payload=c)
                                          for i, (v, c) in enumerate(zip(vectors, chunks))])
        results = []
        for item in items:
            start = time.perf_counter()
            hits = client.query_points(collection, query=embed_query(item["question"]).tolist(), limit=10).points
            latency = time.perf_counter() - start
            ranked = [h.payload for h in hits]
            r = {"model": name, "id": item["id"], "group": item["group"],
                 "rank": first_relevant_rank(ranked, item),
                 "ndcg_at_5": round(ndcg_at_5(ranked, item, sum(relevant(c, item) for c in chunks)), 3),
                 "latency_s": round(latency, 3), "top5": [c["chunk_id"] for c in ranked[:5]]}
            results.append(r)
        details += results
        for group in ("original", "added", "all"):
            part = [r for r in results if group in (r["group"], "all")]
            rows.append({"model": name, "questions_group": group, "questions": len(part),
                         **metrics([r["rank"] for r in part]),
                         "ndcg_at_5": round(statistics.mean(r["ndcg_at_5"] for r in part), 3),
                         "median_query_s": round(statistics.median(r["latency_s"] for r in part), 3),
                         "index_s": round(index_s, 1), "chunks": len(chunks),
                         "chunks_sha256": hashlib.sha256(raw).hexdigest()[:12]})
    with open(SUMMARY, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    DETAILS.write_text("".join(json.dumps(d, ensure_ascii=False) + "\n" for d in details), encoding="utf-8")
    for r in rows:
        print(r["model"].split("/")[1], r["questions_group"], r["questions"], "R@3", r["recall_at_3"],
              "R@5", r["recall_at_5"], "MRR", r["mrr_at_10"], "nDCG@5", r["ndcg_at_5"], "sec", r["median_query_s"])


if __name__ == "__main__":
    main()
