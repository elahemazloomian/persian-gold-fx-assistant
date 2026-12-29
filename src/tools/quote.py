"""Rate lookup from the permission-approved TGJU pages, with a clearly labelled fixture as fallback."""
import json
from datetime import datetime, timezone
from pathlib import Path

import httpx

from src.ingestion.crawl_sources import HEADERS, fetch_robots, robots_allows
from src.tools.rate_extractor import build_warnings, get_rate

FIXTURE = Path("data/fixtures/quote_fixture.json")
ASSETS = {"price_dollar_rl": "دلار", "price_eur": "یورو", "geram18": "طلای ۱۸ عیار"}
FIXTURE_WARNING = "این عدد داده‌ی آزمایشی و ساختگی است، قیمت واقعی بازار نیست."


def url_of(asset):
    return f"https://www.tgju.org/profile/{asset}"


def fetch_live(asset):
    """Return the page HTML, or None if robots.txt or the network does not allow it."""
    url = url_of(asset)
    try:
        with httpx.Client(headers=HEADERS, timeout=20, follow_redirects=True) as client:
            robots = fetch_robots(client, url)
            if robots is None or not robots_allows(robots, url):
                return None
            response = client.get(url)
            response.raise_for_status()
            return response.text
    except httpx.HTTPError:
        return None


def _response(asset, rial, volume_unit, source, retrieved_at, site_time, mode, warnings):
    return {"status": "ok", "asset": asset, "label": ASSETS[asset], "value_rial": rial,
            "value_toman": rial // 10, "volume_unit": volume_unit, "market": "TGJU free market page",
            "source_url": source, "retrieved_at": retrieved_at, "site_time": site_time,
            "mode": mode, "warnings": warnings}


def from_fixture(asset, path=FIXTURE):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    item = data["items"][asset]
    return _response(asset, item["value_rial"], item["volume_unit"], "fixture://quote_fixture",
                     data["retrieved_at"], None, "fixture", [FIXTURE_WARNING])


def get_quote(asset, mode="auto", fetch=fetch_live, now=None):
    if asset not in ASSETS or mode not in ("auto", "live", "fixture"):
        return {"status": "invalid_request", "message": "unknown asset or mode"}
    if mode == "fixture":
        return from_fixture(asset)
    html = fetch(asset)
    if html is None:
        if mode == "auto":
            return from_fixture(asset)
        return {"status": "upstream_error", "message": "source not reachable"}
    result = get_rate(html, asset, url_of(asset), now=now or datetime.now(timezone.utc))
    if result["status"] != "ok":
        # The page answered but a field is unreadable: never guess, never swap in a sample number.
        return {"status": "missing", "message": "missing fields: " + ", ".join(result["missing_fields"])}
    return _response(asset, result["value"], result["volume_unit"], result["source_url"],
                     result["retrieved_at"], result["site_time"], "live", build_warnings(result))
