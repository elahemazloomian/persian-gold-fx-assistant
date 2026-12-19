from datetime import datetime, timedelta, timezone
from src.tools.freshness import is_stale

NOW = datetime(2026, 12, 19, 10, 0, tzinfo=timezone.utc)

def iso(minutes_ago):
    return (NOW - timedelta(minutes=minutes_ago)).isoformat()

def test_fresh_copy():
    assert is_stale(iso(10), now=NOW) is False

def test_old_copy():
    assert is_stale(iso(20), now=NOW) is True

def test_exactly_on_the_limit():
    assert is_stale(iso(15), now=NOW) is False
