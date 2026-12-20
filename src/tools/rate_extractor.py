from src.tools.tgju_parser import parse_price_page
from src.tools.freshness import is_stale
from src.tools.site_time import check_site_time

MAX_AGE_MINUTES = 15
FIELD_NAMES_FA = {"value": "قیمت", "unit": "واحد", "site_time": "زمان ثبت"}
FIELD_NAMES_FA = {"value": "قیمت", "unit": "واحد پولی", "volume_unit": "واحد حجمی", "site_time": "زمان ثبت"}
VOLUME_UNITS_FA = {"gram": "گرم", "banknote": "اسکناس"}


def get_rate(html, item, source_url, now=None):
    result = parse_price_page(html, item, source_url)
    if result["status"] == "ok":
        result["stale"] = is_stale(result["retrieved_at"], MAX_AGE_MINUTES, now=now)
        result["site_time_check"] = check_site_time(result["site_time"], now=now)
    return result

def build_warnings(result):
    warnings = []
    if result["stale"]:
        warnings.append("نسخه‌ی ذخیره‌شده‌ی ما قدیمیه.")
    check = result["site_time_check"]
    if check["kind"] == "previous_day":
        warnings.append("آخرین معامله‌ی ثبت‌شده در سایت مال روز قبل (یا قبل‌تر) است.")
    elif check["kind"] == "same_day_or_older" and check["min_age_minutes"] > MAX_AGE_MINUTES:
        warnings.append(f"آخرین معامله‌ی ثبت‌شده در سایت حداقل {check['min_age_minutes']} دقیقه پیش بوده.")
    elif check["kind"] == "unknown":
        warnings.append("نتونستم زمان ثبت سایت رو بررسی کنم.")
    return warnings

def format_answer(result, label):
    if result["status"] != "ok":
        names = "، ".join(FIELD_NAMES_FA[f] for f in result["missing_fields"])
        return f"نتونستم این قسمت‌ها رو از منبع بخونم: {names}. پس عددی نمی‌دم."

    text = (
        f"{label}: {result['value']:,} ریال\n"
        f"واحد حجمی: {VOLUME_UNITS_FA[result['volume_unit']]}\n"
        f"منبع: {result['source_url']}\n"
        f"زمان ثبت در سایت: {result['site_time']}"
    )
    for warning in build_warnings(result):
        text += f"\nهشدار: {warning}"
    return text
