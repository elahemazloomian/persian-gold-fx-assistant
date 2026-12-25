# Baseline RAG (Phase 3)
Run date: 2026-12-25.

## Flow
question -> E5 "query:" embedding -> Qdrant `kb_e5_structure` (top 5) -> prompts/system-v1.md + sources tagged with chunk_id -> LLM (JSON) -> code validation -> answer with title, date, URL, or abstention.

## Components
| Part | Choice | Reason / limit |
|---|---|---|
| Chunks | structure, 350 chars, 70 chunks | best DEV retrieval in Phase 2 |
| Embedding | intfloat/multilingual-e5-large (local, fastembed) | multilingual retrieval model, runs free and offline. Its FaMTEB (arXiv 2502.11571) scores are NOT yet verified by us; compared in Phase 4 |
| Store | Qdrant local | project stack |
| LLM | openai/gpt-oss-120b on Groq, temperature 0 | free tier; 0.944 on our DEV routing set (that measures routing, not answering) |

## Code guarantees (not prompt rules)
Invalid JSON, unknown status, empty answer, missing or unsupplied citation -> abstention. A citation check does not prove that the cited text supports the answer.

## Run
`PYTHONPATH=. python -m src.rag.rag_pipeline build`, then `... rag_pipeline ask "..."`, `... -m src.rag.evaluate_rag`.

## Authorization
The index holds only the Phase 2 corpus (5 Estjt articles incl. the OCR page, own table PDF, own note). No live rates or Divar listings.
