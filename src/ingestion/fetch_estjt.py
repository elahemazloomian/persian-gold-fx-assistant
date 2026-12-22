"""Fetch a few chosen Estjt articles through the site's WordPress API.
Text goes to data/raw (git-ignored): we never publish the articles in our repo."""
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote

import httpx
from bs4 import BeautifulSoup

from src.ingestion.crawl_sources import DELAY_SECONDS, HEADERS, fetch_robots, robots_allows

API = "https://www.estjt.ir/wp-json/wp/v2"
OUTPUT = Path("data/raw/estjt_articles.jsonl")
TITLES = ["چرا سکه‌ها با وجود وزن و عیار یکسان", "نرخ مالیات برارزش افزوده طلافروشان",
          "اطلاعات ضروری در فاکتور", "حباب طلا چگونه منفی شد", "هشدار نسبت به خرید طلای تقلبی"]


def to_record(post, retrieved_at):
    soup = BeautifulSoup(post["content"]["rendered"], "html.parser")
    images = [img["src"] for img in soup.find_all("img") if img.get("src")]
    for tag in soup(["script", "style", "iframe"]):
        tag.decompose()
    lines = (" ".join(line.split()) for line in soup.get_text("\n").split("\n"))
    text = "\n".join(line for line in lines if line)
    return {"url": post["link"], "title": BeautifulSoup(post["title"]["rendered"], "html.parser").get_text(),
            "published": post["date"], "images": images, "needs_ocr": not text and bool(images), "retrieved_at": retrieved_at, "text": text,
            "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest()}


def main():
    with httpx.Client(headers=HEADERS, timeout=30, follow_redirects=True) as client:
        robots = fetch_robots(client, API)
        if robots is None or not robots_allows(robots, f"{API}/posts"):
            print("STOP: robots.txt unreachable or disallows")
            return
        records = []
        for wanted in TITLES:
            time.sleep(DELAY_SECONDS)
            found = client.get(f"{API}/search", params={"search": wanted, "per_page": 1, "subtype": "post"})
            found.raise_for_status()
            if not found.json():
                print("NOT FOUND:", wanted)
                continue
            time.sleep(DELAY_SECONDS)
            post = client.get(f"{API}/posts/{found.json()[0]['id']}")
            post.raise_for_status()
            record = to_record(post.json(), datetime.now(timezone.utc).isoformat())
            records.append(record)
            status = "OK" if record["text"] else "NEEDS_OCR" if record["needs_ocr"] else "EMPTY"
            print(f"{status} {len(record['text'])} chars | {record['published'][:10]} | {record['title'][:60]}")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT, "w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    print("saved", len(records), "articles to", OUTPUT)


if __name__ == "__main__":
    main()
