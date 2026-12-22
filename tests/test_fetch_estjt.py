from src.ingestion.fetch_estjt import to_record

POST = {"link": "https://example.org/a", "date": "2026-01-01T00:00:00",
        "title": {"rendered": "عنوان &amp; آزمون"},
        "content": {"rendered": "<p>خط   اول</p><script>bad()</script><p></p><p>خط دوم</p>"}}


def test_text_is_cleaned_and_scripts_removed():
    assert to_record(POST, "now")["text"] == "خط اول\nخط دوم"


def test_record_keeps_source_title_and_dates():
    record = to_record(POST, "now")
    assert record["url"] == "https://example.org/a" and record["title"] == "عنوان & آزمون"
    assert record["published"].startswith("2026-01-01") and record["retrieved_at"] == "now"
    assert len(record["sha256"]) == 64


def test_image_only_page_is_marked_for_ocr():
    post = {**POST, "content": {"rendered": '<p><img src="https://example.org/scan.jpg"></p>'}}
    record = to_record(post, "now")
    assert record["needs_ocr"] and record["images"] == ["https://example.org/scan.jpg"] and record["text"] == ""
