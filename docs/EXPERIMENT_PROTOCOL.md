# Phase 4 experiment protocol
Written 2026-12-25, before any Phase 4 run. Changes after a run are listed at the bottom with a reason.

## Fixed conditions
Corpus: data/processed/chunks.jsonl, structure chunker (record its hash in every run). DEV split only; the test split is run once, after all choices are made. Temperature 0. Each run logs model IDs, versions, latency, tokens, cost and errors.

## Questions
Existing DEV rag items plus dev_additions_draft.jsonl after human review. Additions were written by Claude; bm-047 was chosen because of a failure seen in Phase 3.

## Relevance and metrics
A chunk is relevant if it contains the evidence text. Retrieval (answerable items): Recall@3, Recall@5, MRR@10, nDCG@5 (binary). Also median latency.

## Experiments, in order (each keeps the previous winner)
| ID | Compare | Held fixed |
|---|---|---|
| E1 | multilingual-e5-large vs jina-embeddings-v3 (query/passage tasks), separate Qdrant collections | vector search, original query |
| E2 | vector vs BM25 (Persian normalization, k1=1.5, b=0.75) vs hybrid (RRF, k=60) | winner of E1 |
| E3 | original vs LLM-rewritten query | winner of E2 |
| E4 | no rerank vs bge-reranker-v2-m3-int8 vs LLM reranker | identical top-20 candidates |
| E5 | system-v1 vs system-v2 | identical top-5 evidence, same LLM |
| E6 | LLM judge (a different model family from the generator) vs human review | same answers |

## Selection rule
Highest nDCG@5, then MRR@10. Differences below 0.05 count as a tie; take the faster and simpler option.

## Answer review (E5, E6)
Scored 0/1/2 per answer: correctness vs reference, faithfulness to supplied chunks, citation support, Persian quality. Abstention is scored 0/1. Elahe reviews without seeing the judge scores; disagreements are inspected one by one.

## Limits
Small single-author benchmark; differences are indicative only.

## Changes after first run
None yet.

### Changes before E5 (written before the run)
- E6: because of the deadline, Elahe scores a blind fixed-seed sample of 10 judged answers instead of all.
- E5 rule: adopt v2 only if abstention on unanswerable items and the mean judge scores are not lower than v1.
