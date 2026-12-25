# Phase 3 report: baseline RAG and system prompt
2026-12-25. 71 tests passed on Elahe's laptop.

- Design: docs/BASELINE_RAG.md, docs/PROMPT_DESIGN_RATIONALE.md, reports/phase-3-prompt-matrix.csv
- DEV only (9 answerable, 2 unanswerable, 1 injection probe): reports/phase-3-metrics.csv and phase-3-traces.jsonl
- Recall@5 0.889; the one miss (bm-003) is an evidence sentence split across two chunks.
- Answer review (by Claude, not yet confirmed by Elahe): reports/phase-3-answer-review.csv. Of 9 answers, 7 ok and 2 with minor faults. The separate demo question was wrong.

## Open
Human review of answers; benchmark items still marked reviewed=false; FaMTEB scores for E5 unverified; live clarify and conflicting-evidence cases untested; extra line breaks in article text. Test split not used.
