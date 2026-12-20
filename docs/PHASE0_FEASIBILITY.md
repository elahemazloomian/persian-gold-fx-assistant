# Phase 0 Feasibility Report

Last updated: 2026-12-20. CONFIRMED = evidence exists in the repo. PARTIAL = started, gap remains. OPEN = not done.

## 1. Verdict
The project is feasible, with conditions: (a) the instructor must confirm which pages may be used, (b) one LLM API route must be chosen, (c) the Gmail draft check is still missing. Nothing found so far blocks the plan.

## 2. Task by task

| Phase 0 task | Status | Evidence | Gap |
|---|---|---|---|
| 1. MCP access: Divar | CONFIRMED | `reports/divar-tools.json`, `reports/phase-0-mcp-checks.csv` | Re-check date before final submission |
| 1. MCP access: Gmail draft-only | OPEN | none | Needs instructor route, OAuth key, test account |
| 2. Source register | PARTIAL | `docs/SOURCE_REGISTER.csv` | Permission evidence is "pending"; terms and API pages of TGJU unread |
| 2. Reproducible crawl with hash | CONFIRMED (3 TGJU pages) | `src/ingestion/crawl_sources.py`, `data/processed/crawl_records.jsonl`, 5 tests | Estjt not crawled yet; written permission still pending |
| 3. Vector KB proof of concept | PARTIAL | experiments 01-03, 3-record sample JSONL | Records are made up. Need real approved text, chunk IDs, retrieval CSV |
| 4. Price extraction | CONFIRMED (3 pages) | `src/tools/rate_extractor.py`, `reports/phase-0-rate-extraction.csv`, 28 passing tests in total, live runs on dollar, euro, geram18 | Estjt page not parsed; site time shows a date on some days |
| 5. Plan and architecture | PARTIAL | this folder | Review by instructor |
| 5. Shared benchmark review | OPEN | none | Need the shared benchmark files |
| 5. Model research | PARTIAL | `reports/model-benchmark-evidence.csv` (4 candidate rows, results still TO_FILL) | LLM, judge and Jev rows; Jev model card |

## 3. Technical findings
- TGJU profile pages expose the price, monetary unit, volume unit and last-trade text in the raw HTML, so no browser automation is needed (CONFIRMED on three pages).
- The site shows only a time of day. At about 19:59 it repeated in the morning and the evening, so age can only be given as a minimum after that hour (CONFIRMED). Hypothesis that the last update is around 20:00 each day is UNCONFIRMED.
- Rial versus Toman is a 10x risk. Unknown units are rejected, never converted.
- Chunking: sentence-based chunker with a hard maximum length and a one-sentence overlap that is dropped when it does not fit (6 tests).
- fastembed in my environment does not list BGE-M3. It does list multilingual-e5-large, jina-embeddings-v3, two paraphrase-multilingual models and bge-reranker-v2-m3.

- On 2026-12-20 (about 09:24 Tehran) all three pages showed a date (28 Azar) instead of a time. The parser answered "unknown" and warned, which is safe. When the site uses each format is UNCONFIRMED.
- The crawler checked robots.txt at run time for dollar, euro and geram18 and was allowed (CONFIRMED). This is not written permission.

## 4. Risks
| Risk | Effect | Mitigation |
|---|---|---|
| No written permission from TGJU or Estjt | Cannot use live pages | Approved fixtures, documented as such |
| No LLM API access from Iran | Router, generator, judge blocked | Rule router first; choose provider with instructor and classmates |
| Time (about 2 weeks plus extension) | Partial deliverables | Compressed plan in `docs/PROJECT_PLAN.md` |
| Site layout changes | Parser breaks | Fixtures plus tests; missing data returns "missing" |

## 5. Rule that guides every decision
No answer is better than a confident wrong answer.
