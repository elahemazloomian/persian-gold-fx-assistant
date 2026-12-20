from datetime import datetime, timedelta, timezone
from pathlib import Path
from src.tools.rate_extractor import get_rate, format_answer

FIXTURES = Path("data/fixtures")
NOW = datetime(2026, 12, 19, 6, 30, tzinfo=timezone.utc)  # 10:00 in Tehran

def read(name):
    return (FIXTURES / name).read_text(encoding="utf-8")

def test_fresh_answer_has_no_warning():
    result = get_rate(read("dollar_page_ok.html"), "dollar", "fixture://ok", now=NOW)
    answer = format_answer(result, "دلار")
    assert "2,865,000" in answer
    assert "هشدار" not in answer

def test_site_time_from_previous_day_gets_warning():
    html = read("dollar_page_ok.html").replace("۰۹:۵۵:۰۰", "۱۹:۵۹:۵۸")
    answer = format_answer(get_rate(html, "dollar", "fixture://ok", now=NOW), "دلار")
    assert "روز قبل" in answer

def test_old_copy_gets_warning():
    later = datetime.now(timezone.utc) + timedelta(minutes=20)
    result = get_rate(read("dollar_page_ok.html"), "dollar", "fixture://ok", now=later)
    assert "هشدار" in format_answer(result, "دلار")

def test_missing_unit_gives_no_number():
    result = get_rate(read("dollar_page_no_unit.html"), "dollar", "fixture://no-unit")
    answer = format_answer(result, "دلار")
    assert "2,865,000" not in answer
    assert "واحد" in answer
    
def test_answer_states_the_volume_unit():
    result = get_rate(read("dollar_page_ok.html"), "gold", "fixture://ok", now=NOW)
    assert "واحد حجمی: گرم" in format_answer(result, "طلا")
