"""Extra sources for Phase 2: our own Markdown note and a table PDF (both synthetic project fixtures)."""
import re
from pathlib import Path

PDF = Path("data/fixtures/karat_table.pdf")
NOTES = Path("data/fixtures/project_notes.md")
CAPTION = "جدول عیار طلا (نمونه‌ی ساختگی پروژه)"  # typed by us, not extracted
FIXTURE = {"source_id": "project_fixture", "publisher": "project (synthetic fixture)",
           "permission_status": "own fixture", "retrieved_at": "2026-12-25T00:00:00+00:00"}


def fix_rtl(cell):
    """pdfplumber returns Persian in visual (left to right) order: reverse it, keep numbers as they are.
    Known limit: the lam-alef ligature can come out swapped."""
    if not re.search("[\u0621-\u064a\u067e-\u06cc]", cell):
        return cell
    return re.sub("[0-9۰-۹]+", lambda m: m.group()[::-1], cell[::-1])


def table_to_text(rows):
    """rows as extracted (leftmost column first). Every line repeats the headers."""
    headers = [fix_rtl(c) for c in reversed(rows[0])]
    lines = ["، ".join(f"{h}: {fix_rtl(c)}" for h, c in zip(headers, reversed(row))) for row in rows[1:]]
    return headers, "\n".join(lines)


def pdf_documents(path=PDF):
    import pdfplumber

    documents = []
    with pdfplumber.open(path) as pdf:
        for page_number, page in enumerate(pdf.pages, 1):
            for table_number, rows in enumerate(page.extract_tables(), 1):
                headers, body = table_to_text(rows)
                documents.append({**FIXTURE, "url": path.as_posix(), "title": CAPTION, "source_type": "pdf",
                                  "text": f"{CAPTION}\n{body}", "content_kind": "table", "page": page_number,
                                  "table_id": f"p{page_number}-t{table_number}", "table_caption": CAPTION,
                                  "table_headers": headers})
    return documents


def markdown_documents(path=NOTES):
    """One document per file; heading lines stay in the text."""
    text = path.read_text(encoding="utf-8")
    title = text.splitlines()[0].lstrip("# ")
    return [{**FIXTURE, "url": path.as_posix(), "title": title, "source_type": "markdown", "text": text}]
