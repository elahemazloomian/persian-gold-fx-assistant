# Phase 4 report: controlled comparisons
2026-12-29. DEV only, 79 tests passed on Elahe's laptop. Protocol: docs/EXPERIMENT_PROTOCOL.md.

| Step | Result (nDCG@5, 20 answerable) | Kept |
|---|---|---|
| E1 embedding | e5 0.863, jina 0.759 | e5 |
| E2 search | vector 0.863, hybrid 0.789, BM25 0.713 | vector |
| E3 query | original 0.863, rewritten 0.804 | original |
| E4 rerank | none 0.863, LLM 0.876, cross-encoder 0.848 | none |

E5/E6 (judge qwen/qwen3.8-27b), 16 questions scored in both: correctness v1 1.875, v2 1.812; faithfulness 1.875, 1.812; citation 1.875, 1.875; Persian 2.0, 1.938. Abstention 0.833 for both (bm-047 fails). **system-v1 kept.**

## Open
Human review sheet not filled, so the judge is not yet validated. Benchmark is small and written by Claude; added questions scored higher than original ones. bm-003 evidence is split across chunks. Test split not used.
