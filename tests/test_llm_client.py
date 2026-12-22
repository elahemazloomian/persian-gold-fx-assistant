import pytest

from src.llm.client import BadKey, LLMClient, MissingKey, QuotaExceeded

MESSAGES = [{"role": "user", "content": "سلام"}]


class FakeResponse:
    def raise_for_status(self):
        pass

    def json(self):
        return {"choices": [{"message": {"content": "OK"}}], "usage": {"total_tokens": 3}}


def make_client(tmp_path, limit=5, calls=None):
    key_file = tmp_path / "key"
    key_file.write_text("secret")

    def fake_post(url, headers, json, timeout):
        if calls is not None:
            calls.append(url)
        return FakeResponse()

    providers = {"p": {"base_url": "https://example.org/v1", "key_file": str(key_file), "daily_limit": limit}}
    return LLMClient(providers, tmp_path / "cache", http_post=fake_post)


def test_cache_key_depends_on_every_input(tmp_path):
    client = make_client(tmp_path)
    base = client.cache_file("p", "m1", MESSAGES, 0.0, 100)
    assert base == client.cache_file("p", "m1", MESSAGES, 0.0, 100)
    assert base != client.cache_file("p", "m2", MESSAGES, 0.0, 100)


def test_second_identical_call_uses_the_cache_and_costs_no_quota(tmp_path):
    calls = []
    client = make_client(tmp_path, calls=calls)
    client.chat("p", "m", MESSAGES)
    second = client.chat("p", "m", MESSAGES)
    assert second["from_cache"] is True and len(calls) == 1 and client.used_today("p") == 1


def test_daily_cap_stops_new_requests(tmp_path):
    client = make_client(tmp_path, limit=1)
    client.chat("p", "m", MESSAGES)
    with pytest.raises(QuotaExceeded):
        client.chat("p", "m", [{"role": "user", "content": "یک سؤال دیگه"}])


def test_missing_key_file_gives_a_clear_error(tmp_path):
    providers = {"p": {"base_url": "x", "key_file": str(tmp_path / "nope"), "daily_limit": 5}}
    with pytest.raises(MissingKey):
        LLMClient(providers, tmp_path / "cache").chat("p", "m", MESSAGES)


def test_bad_key_file_is_rejected_without_showing_the_key(tmp_path):
    client = make_client(tmp_path)
    (tmp_path / "key").write_text("SECRETVALUE\nhttps://example.org/v1")
    with pytest.raises(BadKey) as error:
        client.chat("p", "m", MESSAGES)
    assert "SECRETVALUE" not in str(error.value)
    assert client.used_today("p") == 0
