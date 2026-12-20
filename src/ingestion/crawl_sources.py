"""Polite crawler. It only fetches pages that docs/SOURCE_REGISTER.csv marks as
"crawl ...", one page per request, with our own bot name, after checking robots.txt.
Raw pages go to data/raw (git-ignored). Only metadata goes to data/processed."""
import csv
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import httpx
from bs4 import BeautifulSoup

BOT_NAME = "elahe-edu-bot"
HEADERS = {"User-Agent": f"{BOT_NAME} (student project)"}
DELAY_SECONDS = 3
REGISTER = Path("docs/SOURCE_REGISTER.csv")
RAW_DIR = Path("data/raw")
RECORDS = Path("data/processed/crawl_records.jsonl")


def read_register(path=REGISTER):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def crawlable_rows(rows):
    # "not crawled yet" does NOT start with "crawl", so it is skipped
    return [r for r in rows if r["access_route"].strip().lower().startswith("crawl")]


def robots_allows(robots_text, url, agent=BOT_NAME):
    parser = RobotFileParser()
    parser.parse(robots_text.splitlines())
    return parser.can_fetch(agent, url)


def fetch_robots(client, url):
    parts = urlparse(url)
    try:
        response = client.get(f"{parts.scheme}://{parts.netloc}/robots.txt")
    except httpx.HTTPError:
        return None  # unreachable: we do NOT crawl
    if response.status_code == 404:
        return ""  # no robots file means no rules
    if response.status_code != 200:
        return None
    return response.text


def canonical_url(soup, fallback):
    tag = soup.find("link", rel="canonical")
    return tag["href"] if tag and tag.get("href") else fallback


def build_record(content, url, final_url, status, content_type, retrieved_at, raw_path, permission):
    soup = BeautifulSoup(content, "html.parser")
    return {
        "url": url,
        "final_url": final_url,
        "canonical_url": canonical_url(soup, final_url),
        "title": soup.title.get_text(strip=True) if soup.title else None,
        "content_type": content_type,
        "retrieved_at": retrieved_at,  # OUR clock
        "http_status": status,
        "sha256": hashlib.sha256(content).hexdigest(),
        "raw_path": str(raw_path),
        "permission_evidence": permission,
        "crawl_status": "ok",
    }


def skipped(url, reason):
    return {"url": url, "crawl_status": reason,
            "retrieved_at": datetime.now(timezone.utc).isoformat()}


def crawl_one(client, row, robots_cache):
    url = row["url"]
    host = urlparse(url).netloc
    if host not in robots_cache:
        robots_cache[host] = fetch_robots(client, url)
    robots_text = robots_cache[host]
    if robots_text is None:
        return None, skipped(url, "skipped_robots_unreachable")
    if not robots_allows(robots_text, url):
        return None, skipped(url, "skipped_robots_disallow")
    try:
        response = client.get(url)
        response.raise_for_status()
    except httpx.HTTPError as error:
        return None, skipped(url, f"failed_{type(error).__name__}")

    name = Path(urlparse(url).path.rstrip("/")).name or urlparse(url).netloc
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    raw_path = RAW_DIR / f"{name}.html"
    raw_path.write_bytes(response.content)
    record = build_record(
        response.content, url, str(response.url), response.status_code,
        row["content_type"], datetime.now(timezone.utc).isoformat(), raw_path,
        row["permission_evidence"],
    )
    return response.text, record


def crawl_all(register_path=REGISTER, delay=DELAY_SECONDS):
    rows = crawlable_rows(read_register(register_path))
    results, robots_cache = [], {}
    with httpx.Client(headers=HEADERS, timeout=20, follow_redirects=True) as client:
        for index, row in enumerate(rows):
            if index > 0:
                time.sleep(delay)  # one page at a time, politely
            results.append(crawl_one(client, row, robots_cache))
    RECORDS.parent.mkdir(parents=True, exist_ok=True)
    with open(RECORDS, "a", encoding="utf-8") as f:
        for _, record in results:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    return results


if __name__ == "__main__":
    for _, record in crawl_all():
        print(record["crawl_status"], record["url"], record.get("sha256", "")[:12])
