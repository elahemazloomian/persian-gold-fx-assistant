"""OCR for pages that are only an image. Uses the local Tesseract program (free, offline).
Low-confidence results are flagged for a human check, never silently trusted."""
import csv
import io
import json
import subprocess
import time
from pathlib import Path

import httpx

from src.ingestion.crawl_sources import DELAY_SECONDS, HEADERS
from src.ingestion.fetch_estjt import OUTPUT

OCR_DIR = Path("data/raw/ocr")  # git-ignored
MIN_CONFIDENCE = 70  # our own starting threshold, to be checked against the image


def parse_tsv(tsv):
    lines, confidences = {}, []
    for row in csv.DictReader(io.StringIO(tsv), delimiter="\t", quoting=csv.QUOTE_NONE):
        word = (row.get("text") or "").strip()
        if not word or float(row["conf"]) < 0:
            continue
        key = (row["block_num"], row["par_num"], row["line_num"])
        lines.setdefault(key, []).append(word)
        confidences.append(float(row["conf"]))
    text = "\n".join(" ".join(words) for words in lines.values())
    mean = round(sum(confidences) / len(confidences), 1) if confidences else 0.0
    return text, mean


def ocr_image(path, lang="fas"):
    done = subprocess.run(["tesseract", str(path), "stdout", "-l", lang, "tsv"],
                          capture_output=True, text=True, check=True)
    return parse_tsv(done.stdout)


def main():
    records = [json.loads(line) for line in OUTPUT.read_text(encoding="utf-8").splitlines()]
    OCR_DIR.mkdir(parents=True, exist_ok=True)
    with httpx.Client(headers=HEADERS, timeout=60, follow_redirects=True) as client:
        for number, record in enumerate(r for r in records if r.get("needs_ocr")):
            for index, url in enumerate(record["images"]):
                time.sleep(DELAY_SECONDS)
                response = client.get(url)
                response.raise_for_status()
                image = OCR_DIR / f"page{number}_{index}{Path(url).suffix}"
                image.write_bytes(response.content)
                text, confidence = ocr_image(image)
                image.with_suffix(".txt").write_text(text, encoding="utf-8")
                status = "ok" if confidence >= MIN_CONFIDENCE else "NEEDS_HUMAN_CHECK"
                print(f"{status} confidence={confidence} chars={len(text)} image={image}")


if __name__ == "__main__":
    main()
