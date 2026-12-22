# Model selection
Updated: 2026-12-22. Evidence rows: reports/model-benchmark-evidence.csv. Public rankings are only a shortlist.

| Role | Candidates | Project result | Status |
|---|---|---|---|
| Router (Jev) | jev-1.16 | DEV accuracy 0.917 | measured on DEV |
| Router (LLM) | gpt-oss-120b, qwen3.8-27b, gemma-4-31b-it, nemotron-3-ultra | 0.944 to 0.972 | measured on DEV; public evidence missing |
| Embedding | bge-m3, Tooka-SBERT, Hakim; in fastembed: multilingual-e5-large, jina-embeddings-v3 | none | open (bge-m3 is not in our fastembed) |
| Reranker (cross-encoder) | bge-reranker-v2-m3 | none | open |
| Reranker (LLM), generator, judge | not chosen | none | open; generator and judge from different families |

No final model is selected yet. Selection needs the shared Persian benchmark.
