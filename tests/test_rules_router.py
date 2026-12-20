import pytest

from src.router.evaluate_rules import load_cases
from src.router.metrics import macro_f1
from src.router.rules_router import ROUTES, normalize, route_question


def test_normalize_fixes_digits_and_half_spaces():
    assert normalize("۱۸ عیار می‌شه؟") == "18 عیار می شه"


def test_divar_price_is_never_a_quote():
    assert route_question("قیمت آگهی‌های طلا در دیوار تهران چنده؟")["route"] == "divar"


def test_price_prediction_is_out_of_scope():
    assert route_question("قیمت دلار فردا چقدر می‌شه؟")["route"] == "out_of_scope"


def test_clear_price_question_is_a_quote():
    assert route_question("قیمت دلار امروز چنده؟")["route"] == "quote"


def test_missing_asset_asks_for_clarification():
    assert route_question("قیمت چنده؟")["route"] == "clarification"


def test_macro_f1_on_a_tiny_example():
    # class a: precision 1, recall 0.5 -> 0.667; class b: precision 0.667, recall 1 -> 0.8
    assert macro_f1(["a", "a", "b", "b"], ["a", "b", "b", "b"], ["a", "b"]) == pytest.approx(0.7333, abs=1e-3)


def test_dev_cases_are_valid_and_cover_every_route():
    cases = load_cases()
    assert len({c["id"] for c in cases}) == len(cases)
    assert {c["expected_route"] for c in cases} == set(ROUTES)
