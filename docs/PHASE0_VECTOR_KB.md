# Phase 0: vector knowledge base prototype
2026-12-25. Store: Qdrant local (qdrant_data/, not in git). Model: paraphrase-multilingual-MiniLM-L12-v2, 384 dimensions, cosine.
Collections: kb_fixed, kb_structure. Each point keeps the full chunk metadata (source, date, hash), so every hit is traceable.
Retrieval examples: reports/phase-0-vector-retrieval.csv. Sample records: data/processed/chunks.sample.jsonl.
Observed: 4 of 5 answerable example queries found the right article in the top 3; the invoice query failed with a high score (0.64), so a high score does not mean correct. An unrelated query scored about 0.15.
