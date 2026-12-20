import sys
import httpx
from bs4 import BeautifulSoup
from src.tools.rate_extractor import get_rate, format_answer

slug = sys.argv[1]  # the word you type after the file name
url = f"https://www.tgju.org/profile/{slug}"
headers = {"User-Agent": "elahe-edu-bot (student project)"}

html = httpx.get(url, headers=headers, timeout=20, follow_redirects=True).text

# 1) Show the "info lines" of the page, to see how this page is built
soup = BeautifulSoup(html, "html.parser")
print("--- info lines on the page ---")
for line in soup.select("h3.line"):
    print(" ".join(line.get_text().split()))  # squeeze extra spaces

# 2) What does our tool say?
print("\n--- our answer ---")
print(format_answer(get_rate(html, slug, url), slug))
