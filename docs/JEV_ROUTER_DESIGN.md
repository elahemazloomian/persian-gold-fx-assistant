# Jev router design (Phase 1)
Date: 2026-12-22. Status: measured on DEV cases only; final router choice is open.

## Role
The router is a classifier. It selects the system path and never answers the domain question.

| Route | Meaning |
|---|---|
| rag | explain a gold or currency concept |
| quote | current market rate of a named asset |
| calculation | compute a value from numbers |
| divar | sellers' listings; an asking price is never an official quote |
| clarification | information needed to act is missing |
| out_of_scope | prediction, buy/sell advice, or another topic |

## Interface (src/router/jev_router.py)
- One request per question to OpenRouter's Decisions API: state = the question, one `choice` question whose criteria are the six routes (same meanings as the LLM router prompt).
- Unknown choice = `invalid` (counted as an error, never guessed). Answers are cached; one run stops at 0.01 USD.
- `confidence` is recorded but is NOT treated as a calibrated probability. No threshold is used yet.

## Model card summary
- Jev by TypeSafe AI, released 2026-09-15: a hosted "decision model" returning typed choices with probabilities, not text.
- Version used: typesafe/jev-1.16-20261216 (resolved from the alias ~typesafe/jev-latest; the alias can move).
- Architecture details are not fully published and weights cannot be downloaded.
- Paid: input tokens are billed, output is free. Our 36 cases cost 0.000338 USD.
- Docs: https://openrouter.ai/docs/guides/community/jev

## Public evidence (shortlist only, not project results)
- https://github.com/ArmanJR/Jev-Persian-Benchmark : Persian choice accuracy 239/240 (Jev 1.13.0). Synthetic, authored and reviewed by one model.
- https://github.com/4nt0ineB/typed-decision-bench : 60 intents, 85% English and 84% French (Jev 1.13.0). No Persian.
- https://arxiv.org/abs/2610.00346 : reports that an in-scope threshold still accepted 0.310 of out-of-scope requests.

## Options considered
| Option | For | Against |
|---|---|---|
| A. Jev via OpenRouter (chosen for the comparison) | the model the project names; very cheap | paid, external service, text leaves the machine |
| B. Laya multilingual on the laptop | free, offline | a substitute, not Jev; public Persian results much lower than Jev |
| C. Larger open decision models | no per-call cost | heavy for a GTX 1650 |

## DEV results (n=36, own cases)
| Router | accuracy | macro-F1 |
|---|---|---|
| rules | 0.861 | 0.860 |
| Jev 1.16 | 0.917 | 0.914 |
| gpt-oss-120b | 0.944 | 0.943 |
| qwen3.8-27b | 0.944 | 0.941 |
| nemotron-3-ultra | 0.944 | 0.944 |
| gemma-4-31b-it | 0.972 | 0.972 |

## Limitations
Small self-written set; rules and labels were written by the same side; one case difference = 0.028; LLMs were asked 12 questions at a time, Jev one at a time.

## Open
Run all routers unchanged on the shared benchmark; study confidence of right and wrong answers; fallback when the service is down (rules).
