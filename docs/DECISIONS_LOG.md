# Decisions log

- Unknown unit is rejected, never converted: a 10x price error would be silent.
- We store our own retrieval time, because the site only shows a time of day.
- Stale means older than 15 minutes (exactly 15 is still allowed); tests include this boundary.
- Raw HTML snapshots stay out of git (data/raw is ignored): the site restricts copying its content.
- Prices come from crawling a single page per item, with our own bot name and no mass crawling (class decision; site terms and web service still to read).
- Missing or unknown data is reported as missing; the assistant never answers with a guessed number.

## Decision: free LLM providers only, one cached client (2026-12-20)
- Choice: no paid API. One OpenAI-compatible client (src/llm/client.py) for Requesty, Groq and OpenRouter free tiers.
- Reasons: budget; the three providers share one API format; free quotas are small (OpenRouter 50 per day), so every answer is cached on disk and a daily cap stops us early.
- Roles: embeddings and cross-encoder reranker stay local (no quota). LLM router, generator and judge use the API; generator and judge come from different model families.
- Open: Iran access to each provider is unconfirmed; the model for each role is chosen by measured results on the project cases.

## Decision: LLM router candidates and batching (2026-12-22)
- Candidates: gpt-oss-120b and qwen3.8-27b (Groq), gemma-4-31b-it and nemotron-3-ultra (Requesty). All answered a one-question smoke test.
- OpenRouter free models left out for now: both returned HTTP 429 (cause unconfirmed).
- 12 questions per request to save quota; latency per question is therefore an average, not a single-call latency.
- DEV results only guide development; they are not official.

## Decision: use the official Jev model, paid per request (2026-12-22)
- Options: (A) TypeSafe Jev via OpenRouter, paid; (B) open model Laya on the laptop; (C) larger open models.
- Choice: A (Elahe's decision: learn the model the project asks for). One test request cost about 0.000009 USD.
- Fallback: B, clearly labelled as a substitute, if A stops working.

## Decision: permissions and test account (2026-12-22)
- Crawling permission: we review each site's robots file and terms ourselves and give reasons in the report (as reported by Elahe).
- Open conflict: TGJU robots allows the pages, but the page footer restricts copying content. Terms pages must be read before collecting text.
- Gmail: use a test account, drafts only, enforced by our Host.

## Finding: source terms (2026-12-22)
- TGJU terms (https://www.tgju.org/terms, item 18): no copying or use of content, prices or data without written agreement. We have none.
- Estjt: robots.txt returned 200 and showed no rules; no copy restriction found on the home and about pages (keyword check only). This is not a written permission.

## Decision: keep using TGJU for this class project (2026-12-22)
- Elahe's decision. Known risk: TGJU terms item 18 requires written agreement; we do not have it.
- Limits: read a price only when asked, show the source, no TGJU text in the knowledge base.

## Decision: keep using TGJU for this class project (2026-12-22)
- Elahe's decision. Known risk: TGJU terms item 18 requires written agreement; we do not have it.
- Limits: read a price only when asked, show the source, no TGJU text in the knowledge base.

## Update: source permission (2026-12-22)
- As reported by Elahe: the instructor obtained permission from the source site(s). This replaces the open terms conflict.
- To confirm for the report: which sites and the date of the permission.

## Decision: write our own benchmark (2026-12-25)
- No shared benchmark was provided (Elahe asked classmates).
- Evidence is exact corpus text, so both chunkers are judged fairly. Dev and test splits are separate.

## Decision: baseline models (2026-12-25)
- Embedding intfloat/multilingual-e5-large (local), generation openai/gpt-oss-120b (Groq). Public Persian scores for E5 still to be checked.
- system-v1 stays unchanged after the run; fixes go to system-v2 so both can be compared.

## Decision: Phase 4 winners (2026-12-29)
Embedding multilingual-e5-large, vector search, original query, no reranker, system-v1 (v2 did not score higher).
