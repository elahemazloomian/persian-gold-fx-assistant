# Ingestion pipeline (Phase 2)
Updated 2026-12-25.

## Sources
| Source | How | Count |
|---|---|---|
| Estjt articles | WordPress API, robots check, 3 s delay (src/ingestion/fetch_estjt.py) | 5 |
| Scanned page (one of the five) | Tesseract `fas` (ocr_images.py), then transcription from the image | 1 |
| Table PDF (own synthetic fixture) | pdfplumber + right-to-left repair (sources.py) | 1 |
| Markdown note (own synthetic fixture) | read as is (sources.py) | 1 |

## Flow
fetch -> clean HTML -> (OCR if image only) -> chunk -> validate against docs/CHUNK_METADATA_SCHEMA.json -> embed -> Qdrant collections kb_fixed, kb_structure -> data/processed/chunks.jsonl and chunks.sample.jsonl.
Run: `PYTHONPATH=. python -m src.ingestion.build_kb`. Raw pages and images stay in data/raw (not in git), so another machine must fetch them again.

## Known issues
- Inline links in articles create extra line breaks (for example around one word), which can split sentences.
- OCR (mean confidence 83) dropped a bullet and the last lines. The corrected text was transcribed with Claude; Elahe's visual confirmation is pending.
- Persian from PDF is extracted reversed; the lam-alef ligature can stay swapped; the table caption is typed by us.
- Some articles are news and contain dated prices; answers must show the publication date.
