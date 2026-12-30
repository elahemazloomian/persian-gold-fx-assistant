from fastapi.testclient import TestClient

from src.api import main
from src.api.cache import TTLCache

client = TestClient(main.app)


def test_cache_expires():
    now = [0]
    cache = TTLCache(clock=lambda: now[0])
    cache.put("k", 1, 10)
    assert cache.get("k") == 1
    now[0] = 11
    assert cache.get("k") is None


def test_live_result_is_cached_and_fixture_is_not(monkeypatch):
    calls = []
    for mode, expected in (("live", 1), ("fixture", 2)):
        main.cache.clear()
        calls.clear()
        monkeypatch.setattr(main.host, "execute", lambda t, a: calls.append(t) or {"status": "ok", "mode": mode})
        client.post("/api/v1/quote", json={"asset": "geram18"})
        client.post("/api/v1/quote", json={"asset": "geram18"})
        assert len(calls) == expected


def test_upstream_error_has_clear_http_status(monkeypatch):
    main.cache.clear()
    monkeypatch.setattr(main.host, "execute", lambda t, a: {"status": "upstream_error"})
    assert client.post("/api/v1/quote", json={"asset": "geram18"}).status_code == 502


def test_calculate_through_mcp():
    body = {"operation": "convert", "inputs": {"amount": 2, "rate_toman": 3}}
    assert client.post("/api/v1/calculate", json=body).json()["result_toman"] == 6


def test_unknown_field_is_rejected():
    assert client.post("/api/v1/chat", json={"question": "سلام", "x": 1}).status_code == 422


def test_draft_without_confirmation_creates_nothing(monkeypatch):
    monkeypatch.setattr(main, "create_draft", lambda *a, **k: pytest_fail())
    body = {"to": ["a@example.com"], "subject": "s", "body": "b"}
    assert client.post("/api/v1/email-draft", json=body).status_code == 409


def pytest_fail():
    raise AssertionError("draft must not be created")


def test_health_shows_no_secrets(monkeypatch):
    monkeypatch.setattr(main, "check_qdrant", lambda: "ready")
    text = client.get("/health").text
    assert "qdrant" in text and "/home/" not in text
