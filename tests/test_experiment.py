from src.rag.compare_rerank import parse_order
from src.rag.experiment import winner


def test_small_gain_keeps_the_simple_baseline():
    assert winner({"none": (0.86, 0.8), "llm": (0.89, 0.9)}, "none") == "none"


def test_clear_gain_wins():
    assert winner({"none": (0.80, 0.8), "llm": (0.90, 0.9), "x": (0.87, 0.9)}, "none") == "llm"


def test_rerank_order_drops_bad_numbers_and_keeps_the_rest():
    assert parse_order("پاسخ: [3, 9, 3, 1]", 3) == [2, 0, 1]
    assert parse_order("نمی‌دانم", 3) is None
