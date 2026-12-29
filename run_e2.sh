#!/usr/bin/env bash
# E2 in one step: run the tests, run the comparison, save everything to one file in Downloads.
export FASTEMBED_CACHE_PATH="$HOME/fastembed-cache"
export PYTHONPATH=.
{
  ~/gold-env/bin/python -m pytest -q && ~/gold-env/bin/python -m src.rag.compare_retrieval
} 2>&1 | tee "$HOME/Downloads/phase4_e2.txt"
