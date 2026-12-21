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
