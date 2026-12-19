from datetime import datetime, timedelta, timezone

def is_stale(retrieved_at_iso, max_age_minutes=15, now=None):
    # "now" can be passed in, so tests do not depend on the real clock
    now = now or datetime.now(timezone.utc)
    age = now - datetime.fromisoformat(retrieved_at_iso)
    return age > timedelta(minutes=max_age_minutes)
