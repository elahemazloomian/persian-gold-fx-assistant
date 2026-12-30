"""Baseline RAG: retrieve chunks from Qdrant, ask the LLM, validate citations, or abstain.

  python -m src.rag.rag_pipeline build          (index the structure chunks once)
  python -m src.rag.rag_pipeline ask "question"
"""
import json
import os
import sys
import time
from pathlib import Path

import httpx

from src.llm.client import LLMClient

EMBED_MODEL = "intfloat/multilingual-e5-large"
PROVIDER, LLM_MODEL = "groq", "openai/gpt-oss-120b"
CHUNKS = Path("data/processed/chunks.jsonl")
PROMPT = Path("prompts/system-v1.md")
COLLECTION = "kb_e5_structure"
TOP_K = 5
ABSTAIN_TEXT = "در منبع‌های موجود پاسخ مطمئنی برای این سؤال پیدا نکردم."


class Retriever:
    def __init__(self, embedder=None, client=None):
        if embedder is None:
            from fastembed import TextEmbedding
            embedder = TextEmbedding(EMBED_MODEL)
        if client is None:
            from qdrant_client import QdrantClient
            url = os.environ.get("QDRANT_URL")  # a server in Docker, a local folder otherwise
            client = QdrantClient(url=url) if url else QdrantClient(path="qdrant_data")
        self.embedder, self.client = embedder, client

    def embed(self, texts, kind):
        # E5 models expect the prefix "query: " or "passage: "
        return [v.tolist() for v in self.embedder.embed([f"{kind}: {t}" for t in texts])]

    def build(self, path=CHUNKS):
        from qdrant_client.models import Distance, PointStruct, VectorParams

        lines = Path(path).read_text(encoding="utf-8").splitlines()
        chunks = [c for c in map(json.loads, lines) if c["chunker_name"] == "structure"]
        vectors = self.embed([c["text"] for c in chunks], "passage")
        if self.client.collection_exists(COLLECTION):
            self.client.delete_collection(COLLECTION)
        self.client.create_collection(
            COLLECTION, vectors_config=VectorParams(size=len(vectors[0]), distance=Distance.COSINE))
        self.client.upsert(COLLECTION, points=[
            PointStruct(id=i, vector=v, payload=c) for i, (v, c) in enumerate(zip(vectors, chunks))])
        return len(chunks)

    def search(self, question, k=TOP_K):
        hits = self.client.query_points(COLLECTION, query=self.embed([question], "query")[0], limit=k).points
        return [{**h.payload, "score": round(h.score, 3)} for h in hits]


def build_messages(question, chunks, system=None):
    system = system or PROMPT.read_text(encoding="utf-8")
    sources = "\n".join(
        f'<source id="{c["chunk_id"]}" title="{c["source_title"]}" published="{c.get("published_at") or "unknown"}">\n'
        f'{c["text"].replace("<", "‹")}\n</source>' for c in chunks)
    return [{"role": "system", "content": system},
            {"role": "user", "content": f"{sources}\n\nسؤال: {question}"}]


def abstain(reason):
    return {"status": "abstain", "answer": ABSTAIN_TEXT, "citations": [], "reason": reason}


def parse_answer(text, chunks):
    """Never trust the model: bad JSON, unknown status or invented citations become abstention."""
    try:
        data = json.loads(text[text.index("{"):text.rindex("}") + 1])
        status, answer = data["status"], str(data.get("answer", "")).strip()
        cited = list(data.get("citations") or [])
    except (ValueError, KeyError, TypeError, AttributeError):
        return abstain("invalid_output")
    if status == "abstain":
        return abstain("model_abstained")
    if status not in ("answered", "clarify") or not answer:
        return abstain("invalid_output")
    if status == "clarify":
        return {"status": status, "answer": answer, "citations": [], "reason": None}
    supplied = {c["chunk_id"] for c in chunks}
    if not cited or any(c not in supplied for c in cited):
        return abstain("bad_citation")
    return {"status": status, "answer": answer, "citations": cited, "reason": None}


def generate(question, chunks, llm, wait=30, retries=3):
    if not chunks:
        return {**abstain("no_chunks"), "raw": "", "latency_s": 0, "from_cache": True}
    messages = build_messages(question, chunks)
    for attempt in range(retries + 1):
        try:
            reply = llm.chat(PROVIDER, LLM_MODEL, messages, temperature=0.0, max_tokens=1500)
            break
        except httpx.HTTPStatusError as error:  # 429 = too many requests per minute
            if error.response.status_code != 429 or attempt == retries:
                raise
            print(f"  rate limit, waiting {wait}s ...")
            time.sleep(wait)
    text = reply["text"] or ""
    return {**parse_answer(text, chunks), "raw": text,
            "latency_s": reply.get("latency_s"), "from_cache": reply.get("from_cache")}


def format_answer(result, chunks):
    lines = [result["answer"]]
    by_id = {c["chunk_id"]: c for c in chunks}
    for cid in result["citations"]:
        c = by_id[cid]
        date = (c.get("published_at") or "نامشخص")[:10]
        lines.append(f"- {c['source_title']} | {date} | {cid}\n  {c['source_uri']}")
    return "\n".join(lines)


def main():
    retriever = Retriever()
    if sys.argv[1] == "build":
        print("indexed chunks:", retriever.build())
        return
    question = sys.argv[2]
    chunks = retriever.search(question)
    result = generate(question, chunks, LLMClient())
    print(result["status"], result["reason"] or "")
    print(format_answer(result, chunks))


if __name__ == "__main__":
    main()
