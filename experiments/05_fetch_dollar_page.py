import httpx

URL = "https://www.tgju.org/profile/price_dollar_rl"
HEADERS = {"User-Agent": "elahe-edu-bot (student project)"}

response = httpx.get(URL, headers=HEADERS, timeout=20, follow_redirects=True)
print("status:", response.status_code, "| characters:", len(response.text))

html = response.text
for word in ["نرخ فعلی", "واحد پولی", "زمان ثبت آخرین نرخ"]:
    position = html.find(word)  # -1 means "not found"
    print("\n", word, "-> position:", position)
    if position != -1:
        # show 150 characters after the word
        print(html[position : position + 150])
