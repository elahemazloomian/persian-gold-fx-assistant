from datetime import datetime, timedelta, timezone
from pathlib import Path
from src.tools.rate_tool import get_rate, format_answer

FIXTURES = Path("data/fixtures")

def read(name):
    return (FIXTURES / name).read_text(encoding="utf-8")

def test_fresh_answer_has_no_warning():
    result = get_rate(read("dollar_page_ok.html"), "dollar", "fixture://ok")
    answer = format_answer(result, "دلار")
    assert "2,865,000" in answer
    assert "هشدار" not in answer

def test_old_answer_gets_warning():
    later = datetime.now(timezone.utc) + timedelta(minutes=20)
    result = get_rate(read("dollar_page_ok.html"), "dollar", "fixture://ok", now=later)
    assert "هشدار" in format_answer(result, "دلار")

def test_missing_unit_gives_no_number():
    result = get_rate(read("dollar_page_no_unit.html"), "dollar", "fixture://no-unit")
    answer = format_answer(result, "دلار")
    assert "2,865,000" not in answer
    assert "واحد" in answer
