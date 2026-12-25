# Phase 2 report: ingestion, chunking, metadata
2026-12-25. Commit 47e7c9e. 63 tests passed on Elahe's laptop.

- Pipeline: docs/INGESTION_PIPELINE.md
- Comparison: docs/CHUNKING_EXPERIMENTS.md and reports/phase-2-chunking.csv
- Metadata: docs/CHUNK_METADATA_SCHEMA.json; every chunk is validated while building.
- Chosen for Phase 3: structure chunker, 350 characters, title not embedded.

## Open
Benchmark items are not yet human reviewed; extra line breaks in article text; OCR transcription awaits visual confirmation.

## Reproduce
`PYTHONPATH=. python -m src.ingestion.build_kb` then `PYTHONPATH=. python -m src.ingestion.evaluate_chunking`
