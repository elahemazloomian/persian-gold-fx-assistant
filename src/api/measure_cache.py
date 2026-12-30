"""Call each cached endpoint twice on the RUNNING service and record the time of miss and hit."""
import csv
import time

import httpx

BASE = "http://127.0.0.1:8000/api/v1"
CALLS = [("knowledge", "/chat", {"question": "قیراط طلا یعنی چه؟"}),
         ("quote", "/quote", {"asset": "price_eur"}),
         ("divar", "/divar/search", {"query": "دستبند طلا", "city": "تهران"})]


def main():
    rows = []
    with httpx.Client(trust_env=False, timeout=600) as client:  # local call, no proxy
        for name, path, body in CALLS:
            for attempt in (1, 2):
                start = time.perf_counter()
                response = client.post(BASE + path, json=body)
                data = response.json()
                rows.append({"cache_type": name, "call": attempt, "http": response.status_code,
                             "status": data.get("status"), "mode": data.get("mode", ""),
                             "cache": data.get("cache", ""),
                             "latency_ms": round((time.perf_counter() - start) * 1000, 1)})
                print(rows[-1])
    with open("reports/phase-6-metrics.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
