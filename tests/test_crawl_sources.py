import httpx

from src.ingestion.crawl_sources import (
    build_record, crawl_one, crawlable_rows, robots_allows,
)

HTML = "<html><head><title>Test page</title><link rel='canonical' href='https://example.org/a'></head></html>".encode()


def make_record(content, final_url="https://example.org/a?x=1"):
    return build_record(content, "https://example.org/a", final_url, 200, "rate page",
                        "2026-12-20T00:00:00+00:00", "data/raw/a.html", "pending")


def test_only_rows_marked_crawl_are_selected():
    rows = [{"access_route": "crawl (one page per request)"}, {"access_route": "not crawled yet"}]
    assert crawlable_rows(rows) == [rows[0]]


def test_robots_disallow_is_respected():
    robots = "User-agent: *\nDisallow: /private"
    assert not robots_allows(robots, "https://example.org/private/x")
    assert robots_allows(robots, "https://example.org/public")


def test_hash_changes_when_content_changes():
    assert make_record(HTML)["sha256"] == make_record(HTML)["sha256"]
    assert make_record(HTML)["sha256"] != make_record(HTML + b" ")["sha256"]


def test_title_and_canonical_are_read_with_fallback():
    record = make_record(HTML)
    assert record["title"] == "Test page" and record["canonical_url"] == "https://example.org/a"
    plain = make_record(b"<html></html>")
    assert plain["title"] is None and plain["canonical_url"] == "https://example.org/a?x=1"


class BrokenClient:
    def get(self, url):
        raise httpx.ConnectError("no network")


def test_unreachable_robots_means_no_crawl():
    row = {"url": "https://example.org/a", "content_type": "x", "permission_evidence": "y"}
    html, record = crawl_one(BrokenClient(), row, {})
    assert html is None and record["crawl_status"] == "skipped_robots_unreachable"
