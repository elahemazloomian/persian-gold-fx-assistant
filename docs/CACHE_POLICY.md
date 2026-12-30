# Cache policy
| Cache | Key | TTL | Stored only when |
|---|---|---|---|
| Knowledge answer | normalized question + hash of corpus, prompt, embedding and LLM names | 24 h | status is answered |
| Quote | arguments | 60 s | live and ok |
| Divar | arguments | 120 s | live, ok or no_results |

Calculations are not cached (instant and deterministic). Errors, abstentions and sample data are never cached. A cached result keeps its original retrieval time. Re-ingestion clears the cache. The cache is in memory and empties on restart.
