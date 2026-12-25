from src.ingestion.evaluate_chunking import first_relevant_rank, metrics
from src.ingestion.sources import fix_rtl, table_to_text


def test_persian_is_reversed_back_but_numbers_are_not():
    assert fix_rtl("رازه رد صولخ") == "خلوص در هزار"
    assert fix_rtl("۷۵۰") == "۷۵۰"
    assert fix_rtl("۱۸ رایع") == "عیار ۱۸"


def test_every_table_line_repeats_the_headers():
    headers, text = table_to_text([["صولخ", "رایع"], ["۷۵۰", "۱۸"], ["۵۸۵", "۱۴"]])
    assert headers == ["عیار", "خلوص"]
    assert text.split("\n") == ["عیار: ۱۸، خلوص: ۷۵۰", "عیار: ۱۴، خلوص: ۵۸۵"]


def test_rank_and_metrics_count_a_missing_answer_as_a_miss():
    item = {"gold_document_ids": ["d"], "evidence": ["ب ج"]}
    ranked = [{"document_id": "x", "text": "ب ج"}, {"document_id": "d", "text": "الف ب\nج"}]
    assert first_relevant_rank(ranked, item) == 2
    assert metrics([2, None]) == {"recall_at_3": 0.5, "recall_at_5": 0.5, "mrr_at_10": 0.25}
