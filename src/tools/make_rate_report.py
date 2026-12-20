"""Crawl the registered rate pages and write reports/phase-0-rate-extraction.csv.
Each row keeps the evidence needed to audit the extraction (hash and raw file path)."""
import csv
from pathlib import Path

from src.ingestion.crawl_sources import crawl_all
from src.tools.rate_extractor import get_rate, build_warnings

ITEMS = {  # last part of the URL -> item name
    "price_dollar_rl": "dollar",
    "price_eur": "euro",
    "geram18": "gold18",
}
OUT = Path("reports/phase-0-rate-extraction.csv")
COLUMNS = ["item", "source_url", "crawl_status", "parse_status", "missing_fields", "value",
           "unit", "volume_unit", "site_time", "retrieved_at", "our_copy_stale",
           "site_time_check", "min_age_minutes", "warnings", "sha256", "raw_path"]


def make_row(html, record):
    url = record["url"]
    item = ITEMS.get(url.rstrip("/").split("/")[-1], "unknown")
    row = {c: "" for c in COLUMNS}
    row.update(item=item, source_url=url, crawl_status=record["crawl_status"],
               retrieved_at=record.get("retrieved_at", ""),
               sha256=record.get("sha256", ""), raw_path=record.get("raw_path", ""))
    if html is None:
        row["parse_status"] = "not_fetched"
        return row
    result = get_rate(html, item, url)
    row["parse_status"] = result["status"]
    if result["status"] != "ok":
        row["missing_fields"] = " ".join(result["missing_fields"])
        return row
    check = result["site_time_check"]
    row.update(value=result["value"], unit=result["unit"], volume_unit=result["volume_unit"],
               site_time=result["site_time"], retrieved_at=result["retrieved_at"],
               our_copy_stale=result["stale"], site_time_check=check["kind"],
               min_age_minutes=check.get("min_age_minutes", ""),
               warnings=" | ".join(build_warnings(result)))
    return row


if __name__ == "__main__":
    rows = [make_row(html, record) for html, record in crawl_all()]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    for row in rows:
        print(row["item"], row["crawl_status"], row["parse_status"], row["value"])
