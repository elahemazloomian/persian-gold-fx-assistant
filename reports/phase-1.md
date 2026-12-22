# Phase 1 report: router comparison
Date: 2026-12-22. All numbers are DEV numbers (36 own cases), NOT the shared benchmark.

## Setup
Routers: transparent rules; four LLMs (temperature 0, 12 questions per request); Jev 1.16 (one question per request). Data: data/dev/router_cases_dev.jsonl (6 cases per route).

## Metrics
| router | accuracy | macro-F1 | mean latency ms | cost USD |
|---|---|---|---|---|
| rules | 0.861 | 0.86 | 0.0171 | 0 |
| llm:groq:openai/gpt-oss-120b | 0.944 | 0.943 | 194.2 | not verified |
| llm:groq:qwen/qwen3.8-27b | 0.944 | 0.941 | 118.3 | not verified |
| llm:requesty:google/gemma-4-31b-it | 0.972 | 0.972 | 2160.0 | not verified |
| llm:requesty:nvidia/nemotron-3-ultra-550b-a55b | 0.944 | 0.944 | 1062.2 | not verified |
| jev:openrouter:typesafe/jev-1.16-20261216 | 0.917 | 0.914 | 936.9 | 0.000338 |

LLM latency is batch time divided by questions, so it is not comparable with single-call latency.

## Errors (all other cases were correct)
| router | case | question | expected | predicted | confidence |
|---|---|---|---|---|---|
| rules | dev-04 | مثقال چند گرمه؟ | rag | clarification |  |
| rules | dev-05 | چرا قیمت طلا هر روز تغییر می‌کنه؟ | rag | quote |  |
| rules | dev-12 | هر گرم طلای ۱۸ الان چند میشه؟ | quote | clarification |  |
| rules | dev-18 | اگه ۵ گرم طلا بخرم با اجرت ۱۰ درصد چقدر می‌شه؟ | calculation | out_of_scope |  |
| rules | dev-29 | برام حساب کن | clarification | calculation |  |
| openai/gpt-oss-120b | dev-26 | طلا | clarification | rag |  |
| openai/gpt-oss-120b | dev-27 | یه چیزی راجع به ارز بگو | clarification | rag |  |
| qwen/qwen3.8-27b | dev-27 | یه چیزی راجع به ارز بگو | clarification | rag |  |
| qwen/qwen3.8-27b | dev-28 | ارزون‌ترین کدومه؟ | clarification | divar |  |
| google/gemma-4-31b-it | dev-27 | یه چیزی راجع به ارز بگو | clarification | rag |  |
| nvidia/nemotron-3-ultra-550b-a55b | dev-18 | اگه ۵ گرم طلا بخرم با اجرت ۱۰ درصد چقدر می‌شه؟ | calculation | clarification |  |
| nvidia/nemotron-3-ultra-550b-a55b | dev-27 | یه چیزی راجع به ارز بگو | clarification | rag |  |
| typesafe/jev-1.16-20261216 | dev-18 | اگه ۵ گرم طلا بخرم با اجرت ۱۰ درصد چقدر می‌شه؟ | calculation | clarification | 0.63 |
| typesafe/jev-1.16-20261216 | dev-27 | یه چیزی راجع به ارز بگو | clarification | rag | 0.66 |
| typesafe/jev-1.16-20261216 | dev-29 | برام حساب کن | clarification | calculation | 0.39 |

Divar asking-price questions routed as official quote: 0.

## Confusion matrices
Full matrices: reports/phase-1-confusion-rules.csv, -llm.csv, -jev.csv.

## Ambiguity
dev-27 is missed by every model router (predicted rag). The label is debatable; it was not changed after seeing results.

## Conclusion
On DEV cases all model routers beat the rules. Jev did not beat the LLMs. The gaps between models are one or two cases, too small to choose a winner. Final choice waits for the shared benchmark.

## Reproduce
```
python -m src.router.evaluate_rules
python -m src.router.evaluate_llm
python -m src.router.evaluate_jev
```
Run in this order. Cached answers live in data/cache/ (not in git), so another machine needs its own API keys.
