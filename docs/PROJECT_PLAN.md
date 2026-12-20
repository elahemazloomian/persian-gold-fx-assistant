# Project Plan (individual)

Project: Persian gold and currency assistant (RAG + MCP tools + FastAPI + Docker). Owner: Elahe Mazloomian. Written 2026-12-20.

## 1. Scope
Answer concept questions from approved sources with citations; return latest rates with value, unit, source and time; calculate deterministically; search Divar on request; create Gmail drafts only after confirmation. It abstains or asks when evidence is missing.

## 2. Principles
1. No guessing: missing data is "missing", never zero.
2. Every answer states its source and time.
3. Unknown units are rejected.
4. Every claim in a report has evidence (test, CSV or log).
5. Secrets and raw pages stay out of git.

## 3. Phases and compressed schedule
Day numbers start at 2026-12-20 (Day 1). The deadline was extended by one week. Exact final date still to confirm.

| Day | Phase | Core deliverables |
|---|---|---|
| 1-2 | 0 | Planning docs, model research files, rate extractor CSV, crawl script, Gmail check, vector KB with real text |
| 3 | 1 | Route labels, rule baseline, Jev and LLM router comparison (LLM part waits for API) |
| 4-5 | 2 | Ingestion, two chunkers, chunk metadata, comparison report |
| 6-7 | 3 | Baseline RAG, system prompt, cited answers |
| 8-9 | 4 | Reduced experiments: two embeddings, three retrieval modes, rerankers, judge |
| 10-11 | 5 | Quote and calculator tools, Divar search, confirmed Gmail draft |
| 12-13 | 6 | FastAPI, cache, Docker, final evaluation |
| 14 | - | Final report and review |

## 4. Model plan (shortlist, not decisions)
| Role | Candidates | Where tested |
|---|---|---|
| Embedding | multilingual-e5-large, jina-embeddings-v3, paraphrase-multilingual-MiniLM (baseline) | Phase 4 on the shared benchmark |
| Cross-encoder reranker | bge-reranker-v2-m3, jina-reranker-v2-base-multilingual | Phase 4 |
| Router | rule baseline, LLM router, Jev classifier | Phase 1 |
| Generator, LLM reranker, judge | undecided, waiting for API route | Phases 3-4 |
Public benchmarks only make a shortlist; the decision uses project results.

## 5. Testing strategy
Unit tests for every tool (28 so far), a labeled benchmark for the router and retrieval, and a written rationale for each decision in `docs/DECISIONS_LOG.md`.

## 6. Definition of done
All required artifacts at the exact paths, tests passing, no secrets in git, every report states versions, date and how to reproduce.
