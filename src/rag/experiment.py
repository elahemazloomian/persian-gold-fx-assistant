"""Shared pieces of E3 and E4: data, vector search, metrics, reports, rate-limit retry."""
import csv
import hashlib
import json
import math
import statistics
import time
from pathlib import Path

import httpx

from src.ingestion.evaluate_chunking import first_relevant_rank, metrics, relevant
from src.rag.compare_embeddings import CHUNKS, MODELS, embedders, load_items, ndcg_at_5

PROVIDER, LLM_MODEL = "groq", "openai/gpt-oss-120b"
E3_QUERIES = Path("reports/phase-4-e3-queries.json")


class Setup:
    def __init__(self):
        from fastembed import TextEmbedding

        raw = CHUNKS.read_bytes()
        self.sha = hashlib.sha256(raw).hexdigest()[:12]
        self.chunks = [c for c in map(json.loads, raw.decode("utf-8").splitlines())
                       if c["chunker_name"] == "structure"]
        self.items = load_items()
        passages, self.embed_query = embedders("e5", TextEmbedding(MODELS["e5"]))
        self.vectors = passages([c["text"] for c in self.chunks])
        self.norms = [math.sqrt(float(v @ v)) for v in self.vectors]

    def search(self, query, k):
        q = self.embed_query(query)
        scores = [float(q @ v) / n for v, n in zip(self.vectors, self.norms)]
        return [self.chunks[i] for i in sorted(range(len(scores)), key=lambda i: -scores[i])[:k]]

    def score(self, method, item, ranked, latency):
        total = sum(relevant(c, item) for c in self.chunks)
        return {"method": method, "id": item["id"], "group": item["group"],
                "rank": first_relevant_rank(ranked[:10], item),
                "ndcg_at_5": round(ndcg_at_5(ranked, item, total), 3), "latency_s": round(latency, 3),
                "top5": [c["chunk_id"] for c in ranked[:5]]}


def ask(llm, prompt, max_tokens, retries=6, wait=60):
    for attempt in range(retries + 1):
        try:
            return llm.chat(PROVIDER, LLM_MODEL, [{"role": "user", "content": prompt}],
                            temperature=0.0, max_tokens=max_tokens)
        except httpx.HTTPStatusError as error:
            if error.response.status_code != 429 or attempt == retries:
                raise
            print(f"  rate limit, waiting {wait}s ...", flush=True)
            time.sleep(wait)


def report(name, sha, results, methods):
    rows = []
    for method in methods:
        for group in ("original", "added", "all"):
            part = [r for r in results if r["method"] == method and group in (r["group"], "all")]
            rows.append({"method": method, "questions_group": group, "questions": len(part),
                         **metrics([r["rank"] for r in part]),
                         "ndcg_at_5": round(statistics.mean(r["ndcg_at_5"] for r in part), 3),
                         "median_query_s": round(statistics.median(r["latency_s"] for r in part), 3),
                         "missed_at_5": " ".join(r["id"] for r in part if not r["rank"] or r["rank"] > 5),
                         "chunks_sha256": sha})
    with open(f"reports/phase-4-{name}.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    Path(f"reports/phase-4-{name}-details.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in results), encoding="utf-8")
    for r in rows:
        print(r["method"], r["questions_group"], r["questions"], "R@3", r["recall_at_3"], "R@5", r["recall_at_5"],
              "MRR", r["mrr_at_10"], "nDCG@5", r["ndcg_at_5"], "sec", r["median_query_s"],
              "missed:", r["missed_at_5"] or "-")
    return {r["method"]: (r["ndcg_at_5"], r["mrr_at_10"]) for r in rows if r["questions_group"] == "all"}


def winner(scores, baseline):
    """Protocol rule: keep the simpler baseline unless another method is better by at least 0.05 nDCG@5."""
    better = {m: s for m, s in scores.items() if m != baseline and s[0] - scores[baseline][0] >= 0.05}
    return max(better, key=better.get) if better else baseline
