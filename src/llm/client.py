"""Tiny OpenAI-compatible chat client for free LLM providers.
- Every answer is cached on disk, so a repeated call costs no quota and results are reproducible.
- A daily request counter stops us before we pass the free quota.
- API keys are read from files in the home folder, never from the repo."""
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx

CACHE_DIR = Path("data/cache/llm")  # git-ignored

# daily_limit is OUR conservative cap, not a promise from the provider.
PROVIDERS = {
    "openrouter": {"base_url": "https://openrouter.ai/api/v1", "key_file": "~/openrouter_key", "daily_limit": 45},
    "requesty": {"base_url": "https://router.requesty.ai/v1", "key_file": "~/requesty_key", "daily_limit": 180},
    "groq": {"base_url": "https://api.groq.com/openai/v1", "key_file": "~/groq_key", "daily_limit": 400},
}


class QuotaExceeded(Exception):
    pass


class MissingKey(Exception):
    pass


class BadKey(Exception):
    pass


class LLMClient:
    def __init__(self, providers=PROVIDERS, cache_dir=CACHE_DIR, http_post=None, http_get=None):
        self.providers = providers
        self.cache_dir = Path(cache_dir)
        self.http_post = http_post or httpx.post
        self.http_get = http_get or httpx.get

    def read_key(self, provider):
        path = Path(self.providers[provider]["key_file"]).expanduser()
        if not path.exists():
            raise MissingKey(f"No key file for {provider}: create {path}")
        key = path.read_text(encoding="utf-8").strip()
        # Never put the key itself in this message: errors get pasted into chats and logs.
        if not key or not key.isascii() or "://" in key or any(c.isspace() for c in key):
            raise BadKey(f"Bad key file for {provider}: {path} must hold only the key, on one line")
        return key

    def cache_file(self, provider, model, messages, temperature, max_tokens):
        blob = json.dumps([provider, model, messages, temperature, max_tokens], ensure_ascii=False, sort_keys=True)
        digest = hashlib.sha256(blob.encode("utf-8")).hexdigest()[:32]
        return self.cache_dir / f"{provider}-{digest}.json"

    def used_today(self, provider):
        path = self.cache_dir / "usage.json"
        if not path.exists():
            return 0
        today = datetime.now(timezone.utc).date().isoformat()
        return json.loads(path.read_text()).get(today, {}).get(provider, 0)

    def add_usage(self, provider):
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        path = self.cache_dir / "usage.json"
        data = json.loads(path.read_text()) if path.exists() else {}
        today = datetime.now(timezone.utc).date().isoformat()
        data.setdefault(today, {})[provider] = data.get(today, {}).get(provider, 0) + 1
        path.write_text(json.dumps(data))

    def chat(self, provider, model, messages, temperature=0.0, max_tokens=400):
        cached = self.cache_file(provider, model, messages, temperature, max_tokens)
        if cached.exists():
            return {**json.loads(cached.read_text(encoding="utf-8")), "from_cache": True}

        limit = self.providers[provider]["daily_limit"]
        if self.used_today(provider) >= limit:
            raise QuotaExceeded(f"{provider}: our daily cap of {limit} requests is used up (UTC day)")

        key = self.read_key(provider)
        self.add_usage(provider)  # count before sending, so failed attempts count too (conservative)
        start = time.perf_counter()
        response = self.http_post(
            f"{self.providers[provider]['base_url']}/chat/completions",
            headers={"Authorization": f"Bearer {key}"},
            json={"model": model, "messages": messages, "temperature": temperature, "max_tokens": max_tokens},
            timeout=60,
        )
        response.raise_for_status()
        data = response.json()
        result = {
            "text": data["choices"][0]["message"]["content"],
            "provider": provider,
            "model": model,
            "latency_s": round(time.perf_counter() - start, 2),
            "usage": data.get("usage"),
        }
        cached.parent.mkdir(parents=True, exist_ok=True)
        cached.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
        return {**result, "from_cache": False}

    def list_models(self, provider):
        response = self.http_get(
            f"{self.providers[provider]['base_url']}/models",
            headers={"Authorization": f"Bearer {self.read_key(provider)}"},
            timeout=30,
        )
        response.raise_for_status()
        return sorted(item["id"] for item in response.json()["data"])
