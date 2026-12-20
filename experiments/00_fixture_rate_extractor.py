import json
from datetime import datetime, timedelta, timezone

REQUIRED = ["item", "value", "unit", "source_url", "retrieved_at"]

def extract_rate(path, max_age_minutes=15):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    # Never guess a missing field
    missing = [k for k in REQUIRED if data.get(k) is None]
    if missing:
        return {"status": "missing", "missing_fields": missing}

    age = datetime.now(timezone.utc) - datetime.fromisoformat(data["retrieved_at"])
    status = "stale" if age > timedelta(minutes=max_age_minutes) else "ok"
    return {**data, "status": status}

if __name__ == "__main__":
    print(extract_rate("data/fixtures/rates.sample.json"))
