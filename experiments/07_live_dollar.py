import httpx
from src.tools.rate_extractor import get_rate, format_answer

URL = "https://www.tgju.org/profile/price_dollar_rl"
HEADERS = {"User-Agent": "elahe-edu-bot (student project)"}

def fetch_html(url):
    try:
        response = httpx.get(url, headers=HEADERS, timeout=20, follow_redirects=True)
        response.raise_for_status()  # turn 4xx/5xx answers into errors
        return response.text
    except httpx.HTTPError as error:
        print("fetch failed:", error)
        return None

html = fetch_html(URL)
if html is None:
    print("نتونستم به منبع وصل بشم، پس قیمتی نمی‌دم.")
else:
    print(format_answer(get_rate(html, "dollar", URL), "دلار"))
