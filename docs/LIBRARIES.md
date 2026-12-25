# Libraries log

- numpy: arrays and math; used to compare sentence vectors (comes with fastembed)
- fastembed: turns sentences into vectors (embeddings) on the laptop
- qdrant-client: stores the vectors and finds the nearest ones
- httpx[socks] and pysocks: send web requests, and understand the SOCKS proxy
- beautifulsoup4: reads the structure of an HTML page to extract values
- pytest: runs automatic tests; each test is a small question with a known answer

- tesseract-ocr and tesseract-ocr-fas (system packages): why: one source page is a scanned image. General use: free offline OCR.
- jsonschema: why: validate every chunk against our metadata schema. General use: checking JSON data.
- pdfplumber: why: read the table in our PDF fixture. General use: text and table extraction from PDF files.
