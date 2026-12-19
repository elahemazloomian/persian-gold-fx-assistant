import httpx
from urllib.robotparser import RobotFileParser

BOT_NAME = "elahe-edu-bot"  # name we introduce ourselves with

def can_visit(site, page_url):
    # 1) Download the "sign on the door" of the site
    response = httpx.get(site + "/robots.txt", timeout=20, follow_redirects=True)
    print(site, "-> robots.txt status:", response.status_code)

    # 2) Let Python's parser read the rules
    rules = RobotFileParser()
    rules.parse(response.text.splitlines())

    # 3) Ask: is our bot allowed to open this page?
    return rules.can_fetch(BOT_NAME, page_url)

print(can_visit("https://www.tgju.org", "https://www.tgju.org/currency"))
print(can_visit("https://www.tgju.org", "https://www.tgju.org/gold-chart"))
print(can_visit("https://www.tgju.org", "https://www.tgju.org/profile/price_dollar_rl"))
print(can_visit("https://www.estjt.ir", "https://www.estjt.ir/price/"))
