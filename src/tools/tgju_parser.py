from datetime import datetime, timezone
from bs4 import BeautifulSoup

# We only trust units we know. Anything else is reported as missing.
KNOWN_UNITS = {"ریال": "IRR"}

def parse_price_page(html, item, source_url):
    soup = BeautifulSoup(html, "html.parser")

    price_tag = soup.find("span", attrs={"data-col": "info.last_trade.PDrCotVal"})
    line = soup.find(lambda t: t.name == "h3" and "واحد پولی" in t.get_text())
    unit_tag = line.find("span", class_="value") if line else None
    cell = soup.find("td", string=lambda t: t and "زمان ثبت آخرین نرخ" in t)
    time_tag = cell.find_next_sibling("td") if cell else None

    raw_unit = unit_tag.get_text(strip=True) if unit_tag else None
    found = {
        "value": price_tag.get_text(strip=True) if price_tag else None,
        "unit": KNOWN_UNITS.get(raw_unit),  # unknown unit -> None
        "site_time": time_tag.get_text(strip=True) if time_tag else None,
    }

    missing = [name for name, v in found.items() if v is None]
    if missing:
        return {"item": item, "status": "missing", "missing_fields": missing}

    return {
        "item": item,
        "value": int(found["value"].replace(",", "")),
        "unit": found["unit"],
        "site_time": found["site_time"],
        "source_url": source_url,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),  # OUR clock
        "status": "ok",
    }
