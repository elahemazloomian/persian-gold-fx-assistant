#!/usr/bin/env bash
# E3 then E4. Safe to run again: finished LLM answers come from the cache.
export FASTEMBED_CACHE_PATH="$HOME/fastembed-cache"
export PYTHONPATH=.
{
  ~/gold-env/bin/python -m pytest -q &&
  ~/gold-env/bin/python -m src.rag.compare_rewrite &&
  ~/gold-env/bin/python -m src.rag.compare_rerank
} 2>&1 | tee "$HOME/Downloads/phase4_e3_e4.txt"
