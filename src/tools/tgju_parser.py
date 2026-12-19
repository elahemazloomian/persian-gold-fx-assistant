from datetime import datetime, timezone
from bs4 import BeautifulSoup

# We only trust units we have seen and understood. Anything else is "missing".
KNOWN_UNITS = {"ریال": "IRR"}
KNOWN_VOLUME_UNITS = {"گرم": "gram", "اسکناس": "banknote"}

def read_line_value(soup, label_text):
    # Find the info line (h3) containing the label, then read its value span
    for line in soup.find_all("h3", class_="line"):
        if label_text in line.get_text():
            value_tag = line.find("span", class_="value")
            if value_tag:
                return value_tag.get_text(strip=True)
    return None

def parse_price_page(html, item, source_url):
    soup = BeautifulSoup(html, "html.parser")

    price_tag = soup.find("span", attrs={"data-col": "info.last_trade.PDrCotVal"})
    cell = soup.find("td", string=lambda t: t and "زمان ثبت آخرین نرخ" in t)
    time_tag = cell.find_next_sibling("td") if cell else None

    raw_unit = read_line_value(soup, "واحد پولی")
    raw_volume = read_line_value(soup, "واحد حجمی")

    found = {
        "value": price_tag.get_text(strip=True) if price_tag else None,
        "unit": KNOWN_UNITS.get(raw_unit),
        "volume_unit": KNOWN_VOLUME_UNITS.get(raw_volume),
        "site_time": time_tag.get_text(strip=True) if time_tag else None,
    }

    missing = [name for name, v in found.items() if v is None]
    if missing:
        return {"item": item, "status": "missing", "missing_fields": missing}

    return {
        "item": item,
        "value": int(found["value"].replace(",", "")),
        "unit": found["unit"],
        "volume_unit": found["volume_unit"],
        "site_time": found["site_time"],
        "source_url": source_url,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),  # OUR clock
        "status": "ok",
    }
