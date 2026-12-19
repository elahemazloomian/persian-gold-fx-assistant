from datetime import datetime, timezone
from src.tools.site_time import check_site_time

# 06:30 UTC is 10:00 in Tehran (UTC+3:30)
NOW = datetime(2026, 12, 19, 6, 30, tzinfo=timezone.utc)

def test_later_than_now_is_previous_day():
    assert check_site_time("۱۹:۵۹:۵۸", now=NOW)["kind"] == "previous_day"

def test_earlier_than_now_gives_minimum_age():
    result = check_site_time("۰۹:۵۵:۰۰", now=NOW)
    assert result == {"kind": "same_day_or_older", "min_age_minutes": 5}

def test_english_digits_work_too():
    assert check_site_time("09:30:00", now=NOW)["min_age_minutes"] == 30

def test_date_text_is_unknown():
    assert check_site_time("۲۶ آذر", now=NOW)["kind"] == "unknown"
