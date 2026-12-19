from src.tools.tgju_parser import parse_price_page
from src.tools.freshness import is_stale

FIELD_NAMES_FA = {"value": "قیمت", "unit": "واحد", "site_time": "زمان ثبت"}

def get_rate(html, item, source_url, now=None):
    result = parse_price_page(html, item, source_url)
    if result["status"] == "ok":
        result["stale"] = is_stale(result["retrieved_at"], now=now)
    return result

def format_answer(result, label):
    # Missing data: say what we could not read, never guess
    if result["status"] != "ok":
        names = "، ".join(FIELD_NAMES_FA[f] for f in result["missing_fields"])
        return f"نتونستم این قسمت‌ها رو از منبع بخونم: {names}. پس عددی نمی‌دم."

    text = (
        f"{label}: {result['value']:,} ریال\n"
        f"منبع: {result['source_url']}\n"
        f"زمان ثبت در سایت: {result['site_time']}"
    )
    if result["stale"]:
        text += "\nهشدار: این قیمت قدیمیه و ممکنه با بازار فعلی فرق داشته باشه."
    return text
