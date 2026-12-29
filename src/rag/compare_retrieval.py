"""E2: vector search (E5) vs BM25 (word matching) vs hybrid (both, fused with RRF)."""
import csv
import hashlib
import json
import math
import re
import statistics
import time
from collections import Counter
from pathlib import Path

from src.ingestion.evaluate_chunking import first_relevant_rank, metrics, relevant
from src.rag.compare_embeddings import CHUNKS, MODELS, embedders, load_items, ndcg_at_5

SUMMARY = Path("reports/phase-4-e2-retrieval.csv")
DETAILS = Path("reports/phase-4-e2-details.jsonl")
LETTERS = str.maketrans("يك۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "یک01234567890123456789")


def tokens(text):
    """Same spelling for Arabic/Persian letters and digits; half-space removed."""
    return re.findall(r"\w+", text.translate(LETTERS).replace("\u200c", "").lower())


class BM25:
    def __init__(self, texts, k1=1.5, b=0.75):
        self.docs = [Counter(tokens(t)) for t in texts]
        self.lengths = [sum(d.values()) for d in self.docs]
        self.average = sum(self.lengths) / len(self.lengths)
        self.df = Counter(w for d in self.docs for w in d)
        self.k1, self.b = k1, b

    def rank(self, question):
        n, words = len(self.docs), set(tokens(question))

        def score(i):
            norm = self.k1 * (1 - self.b + self.b * self.lengths[i] / self.average)
            return sum(math.log(1 + (n - self.df[w] + 0.5) / (self.df[w] + 0.5))
                       * self.docs[i][w] * (self.k1 + 1) / (self.docs[i][w] + norm)
                       for w in words if w in self.docs[i])

        scores = [score(i) for i in range(n)]
        return [i for i in sorted(range(n), key=lambda i: -scores[i]) if scores[i] > 0]


def rrf(rankings, k=60):
    """Reciprocal Rank Fusion: each list gives a chunk 1/(k + its position)."""
    total = Counter()
    for ranking in rankings:
        for position, index in enumerate(ranking, 1):
            total[index] += 1 / (k + position)
    return [index for index, _ in total.most_common()]


def main():
    from fastembed import TextEmbedding

    raw = CHUNKS.read_bytes()
    chunks = [c for c in map(json.loads, raw.decode("utf-8").splitlines()) if c["chunker_name"] == "structure"]
    items = load_items()
    embed_passages, embed_query = embedders("e5", TextEmbedding(MODELS["e5"]))
    vectors = embed_passages([c["text"] for c in chunks])
    norms = [math.sqrt(float(v @ v)) for v in vectors]
    bm25 = BM25([c["text"] for c in chunks])

    def vector_rank(question):
        q = embed_query(question)
        scores = [float(q @ v) / n for v, n in zip(vectors, norms)]
        return sorted(range(len(chunks)), key=lambda i: -scores[i])

    methods = {"vector": vector_rank, "bm25": bm25.rank,
               "hybrid": lambda q: rrf([vector_rank(q)[:20], bm25.rank(q)[:20]])}
    rows, details = [], []
    for method, search in methods.items():
        results = []
        for item in items:
            start = time.perf_counter()
            ranked = [chunks[i] for i in search(item["question"])[:10]]
            latency = time.perf_counter() - start
            results.append({"method": method, "id": item["id"], "group": item["group"],
                            "rank": first_relevant_rank(ranked, item),
                            "ndcg_at_5": round(ndcg_at_5(ranked, item, sum(relevant(c, item) for c in chunks)), 3),
                            "latency_s": round(latency, 4), "top5": [c["chunk_id"] for c in ranked[:5]]})
        details += results
        for group in ("original", "added", "all"):
            part = [r for r in results if group in (r["group"], "all")]
            missed = " ".join(r["id"] for r in part if not r["rank"] or r["rank"] > 5)
            rows.append({"method": method, "questions_group": group, "questions": len(part),
                         **metrics([r["rank"] for r in part]),
                         "ndcg_at_5": round(statistics.mean(r["ndcg_at_5"] for r in part), 3),
                         "median_query_s": round(statistics.median(r["latency_s"] for r in part), 4),
                         "missed_at_5": missed, "chunks_sha256": hashlib.sha256(raw).hexdigest()[:12]})
    with open(SUMMARY, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    DETAILS.write_text("".join(json.dumps(d, ensure_ascii=False) + "\n" for d in details), encoding="utf-8")
    for r in rows:
        print(r["method"], r["questions_group"], r["questions"], "R@3", r["recall_at_3"], "R@5", r["recall_at_5"],
              "MRR", r["mrr_at_10"], "nDCG@5", r["ndcg_at_5"], "missed:", r["missed_at_5"] or "-")


if __name__ == "__main__":
    main()
