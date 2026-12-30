"""FastAPI service.   PYTHONPATH=. uvicorn src.api.main:app --port 8000"""
import hashlib
import json
import threading
import uuid

import httpx
from fastapi import BackgroundTasks, FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from src.api.cache import TTLCache
from src.host import host
from src.host.gmail_draft import SERVER_JS, create_draft
from src.llm.client import BadKey, LLMClient, MissingKey, QuotaExceeded
from src.rag import rag_pipeline as rag
from src.router.rules_router import normalize

KNOWLEDGE_TTL, QUOTE_TTL, DIVAR_TTL = 24 * 3600, 60, 120
HTTP_CODE = {"invalid_request": 422, "rate_limited": 429, "upstream_error": 502, "missing": 502, "refused": 422}

app = FastAPI(title="Persian Gold and FX Assistant", version="1.0")
cache = TTLCache()
jobs = {}
_retriever, _lock = None, threading.Lock()


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ChatIn(Strict):
    question: str = Field(min_length=2, max_length=500)


class QuoteIn(Strict):
    asset: str
    mode: str = "auto"


class CalculateIn(Strict):
    operation: str
    inputs: dict[str, float]


class DivarIn(Strict):
    query: str = Field(min_length=2, max_length=80)
    city: str = Field(min_length=1)
    category: str | None = None
    min_price_toman: float | None = Field(default=None, ge=0)
    max_price_toman: float | None = Field(default=None, ge=0)
    limit: int = Field(default=5, ge=1, le=10)
    mode: str = "auto"


class DraftIn(Strict):
    to: list[str]
    subject: str
    body: str
    confirm: bool = False


def retriever():
    global _retriever
    with _lock:
        if _retriever is None:
            _retriever = rag.Retriever()
    return _retriever


def versions():
    """Changes when the corpus, prompt or models change, so old cached answers are not reused."""
    blob = rag.CHUNKS.read_bytes() + rag.PROMPT.read_bytes() + (rag.EMBED_MODEL + rag.LLM_MODEL).encode()
    return hashlib.sha256(blob).hexdigest()[:16]


def reply(result):
    return JSONResponse(result, status_code=HTTP_CODE.get(result.get("status"), 200))


def cached_tool(tool, arguments, ttl):
    """Only successful LIVE results are cached: never errors, never sample data."""
    key = (tool, json.dumps(arguments, sort_keys=True, ensure_ascii=False))
    hit = cache.get(key)
    if hit:
        return {**hit, "cache": "hit"}
    result = host.execute(tool, arguments)
    if result.get("status") in ("ok", "no_results") and result.get("mode") == "live":
        cache.put(key, result, ttl)
    return {**result, "cache": "miss"}


@app.exception_handler(QuotaExceeded)
@app.exception_handler(MissingKey)
@app.exception_handler(BadKey)
@app.exception_handler(httpx.HTTPError)
def upstream_failed(request, error):
    return JSONResponse({"status": "upstream_error", "message": type(error).__name__}, status_code=503)


@app.post("/api/v1/chat")
def chat(body: ChatIn):
    key = ("chat", normalize(body.question), versions())
    hit = cache.get(key)
    if hit:
        return {**hit, "cache": "hit"}
    llm = LLMClient()
    out = host.handle(body.question, llm)
    answer = {"status": out["status"], "route": out["route"], "answer": out["answer"], "sources": [],
              "tool": out["tool"], "tool_latency_s": out.get("tool_latency_s")}
    if out["status"] == "use_rag":
        chunks = retriever().search(body.question)
        result = rag.generate(body.question, chunks, llm)
        by_id = {c["chunk_id"]: c for c in chunks}
        answer.update(status=result["status"], answer=result["answer"], sources=[
            {"chunk_id": i, "title": by_id[i]["source_title"], "url": by_id[i]["source_uri"]}
            for i in result["citations"]])
        if result["status"] == "answered":
            cache.put(key, answer, KNOWLEDGE_TTL)
    return {**answer, "cache": "miss"}


@app.post("/api/v1/quote")
def quote(body: QuoteIn):
    return reply(cached_tool("get_quote", body.model_dump(), QUOTE_TTL))


@app.post("/api/v1/calculate")
def calculate(body: CalculateIn):
    return reply(host.execute("calculate", body.model_dump()))


@app.post("/api/v1/divar/search")
def divar_search(body: DivarIn):
    return reply(cached_tool("search_ads", body.model_dump(exclude_none=True), DIVAR_TTL))


@app.post("/api/v1/email-draft")
def email_draft(body: DraftIn):
    if not body.confirm:
        return JSONResponse({"status": "confirmation_required",
                             "message": "Send again with confirm=true. Nothing was created."}, status_code=409)
    result = create_draft(body.to, body.subject, body.body, ask=lambda _: "تایید", show=lambda _: None)
    return reply(result)


def run_ingestion(job_id):
    try:
        jobs[job_id] = {"status": "running"}
        jobs[job_id] = {"status": "done", "indexed_chunks": retriever().build()}
        cache.clear()
    except Exception as error:  # the job must report failure, not disappear
        jobs[job_id] = {"status": "failed", "message": type(error).__name__}


@app.post("/api/v1/ingest", status_code=202)
def ingest(background: BackgroundTasks):
    job_id = uuid.uuid4().hex[:8]
    jobs[job_id] = {"status": "queued"}
    background.add_task(run_ingestion, job_id)
    return {"job_id": job_id, **jobs[job_id]}


@app.get("/api/v1/ingest/{job_id}")
def ingest_status(job_id: str):
    if job_id not in jobs:
        return JSONResponse({"status": "unknown_job"}, status_code=404)
    return {"job_id": job_id, **jobs[job_id]}


def check_qdrant():
    try:
        return "ready" if retriever().client.collection_exists(rag.COLLECTION) else "needs_ingest"
    except Exception:
        return "unavailable"


@app.get("/health")
def health():
    """Readiness only: no keys, paths or secrets."""
    try:
        LLMClient().read_key(rag.PROVIDER)
        key = "present"
    except (MissingKey, BadKey):
        key = "missing"
    qdrant = check_qdrant()
    return {"status": "ok" if qdrant == "ready" and key == "present" else "degraded", "qdrant": qdrant,
            "llm_key": key, "gmail_server": "installed" if SERVER_JS.exists() else "not_installed",
            "cache": {"hits": cache.hits, "misses": cache.misses}}
