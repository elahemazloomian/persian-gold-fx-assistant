from datetime import datetime, timezone
from zoneinfo import ZoneInfo

TEHRAN = ZoneInfo("Asia/Tehran")
# Table that turns Persian digits into English digits
PERSIAN_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")

def check_site_time(site_time, now=None):
    now = now or datetime.now(timezone.utc)
    now_tehran = now.astimezone(TEHRAN)

    parts = site_time.translate(PERSIAN_DIGITS).split(":")
    if len(parts) != 3 or not all(p.isdigit() for p in parts):
        return {"kind": "unknown"}  # e.g. a date like "۲۶ آذر"

    hour, minute, second = (int(p) for p in parts)
    seconds_site = hour * 3600 + minute * 60 + second
    seconds_now = now_tehran.hour * 3600 + now_tehran.minute * 60 + now_tehran.second

    if seconds_site > seconds_now:
        return {"kind": "previous_day"}
    # It may be today, or older: the gap is the MINIMUM age
    return {"kind": "same_day_or_older", "min_age_minutes": (seconds_now - seconds_site) // 60}
