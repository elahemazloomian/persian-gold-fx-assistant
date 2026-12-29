#!/usr/bin/env bash
# E5 and E6. Safe to run again: finished LLM answers come from the cache.
export FASTEMBED_CACHE_PATH="$HOME/fastembed-cache"
export PYTHONPATH=.
grep -q "Changes before E5" docs/EXPERIMENT_PROTOCOL.md || cat >> docs/EXPERIMENT_PROTOCOL.md <<'NOTE'

### Changes before E5 (written before the run)
- E6: because of the deadline, Elahe scores a blind fixed-seed sample of 10 judged answers instead of all.
- E5 rule: adopt v2 only if abstention on unanswerable items and the mean judge scores are not lower than v1.
NOTE
{
  ~/gold-env/bin/python -m pytest -q && ~/gold-env/bin/python -m src.rag.compare_prompts &&
  cp reports/phase-4-human-review.md reports/phase-4-e5-answers.jsonl "$HOME/Downloads/"
} 2>&1 | tee "$HOME/Downloads/phase4_e5.txt"
