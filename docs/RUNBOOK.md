# Runbook
| Symptom | Check | Action |
|---|---|---|
| health: needs_ingest | collection missing | POST /api/v1/ingest, then GET /api/v1/ingest/{job_id} |
| health: llm_key missing | ~/groq_key | create the file, restart |
| quote mode = fixture | TGJU unreachable | check network/proxy; sample numbers are not prices |
| divar upstream_error | Divar MCP unreachable | retry later |
| HTTP 503 | LLM quota or network | wait, check proxy |
| logs | `docker compose logs api` | |
Stop: `docker compose down` (the Qdrant volume is kept).

Background ingestion with trackable status was chosen over streaming chat.
