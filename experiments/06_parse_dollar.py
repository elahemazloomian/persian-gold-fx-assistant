import httpx
from bs4 import BeautifulSoup

URL = "https://www.tgju.org/profile/price_dollar_rl"
HEADERS = {"User-Agent": "elahe-edu-bot (student project)"}

# 1) One request, then keep a raw copy (a "snapshot")
response = httpx.get(URL, headers=HEADERS, timeout=20, follow_redirects=True)
with open("data/raw/price_dollar_rl.html", "w", encoding="utf-8") as f:
    f.write(response.text)

soup = BeautifulSoup(response.text, "html.parser")

# 2) The price: found by the site's own name tag
price_tag = soup.find("span", attrs={"data-col": "info.last_trade.PDrCotVal"})
price = price_tag.get_text(strip=True) if price_tag else None

# 3) The unit: the label "واحد پولی", then the value next to it
# 3) The unit: find the whole line (h3) that contains "واحد پولی",
#    then take the span that holds the value
line = soup.find(lambda tag: tag.name == "h3" and "واحد پولی" in tag.get_text())
value_tag = line.find("span", class_="value") if line else None
unit = value_tag.get_text(strip=True) if value_tag else None

# 4) Last trade time: the table cell next to its label
cell = soup.find("td", string=lambda t: t and "زمان ثبت آخرین نرخ" in t)
time_tag = cell.find_next_sibling("td") if cell else None
last_trade = time_tag.get_text(strip=True) if time_tag else None

print("price:", price)
print("unit:", unit)
print("last trade:", last_trade)
