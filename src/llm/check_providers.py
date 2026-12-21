"""Check which free providers work from this network and which models they list.
Usage:
  python -m src.llm.check_providers                    -> list models for every provider that has a key file
  python -m src.llm.check_providers ping PROVIDER MODEL -> send one tiny test message"""
import sys
from pathlib import Path

from src.llm.client import LLMClient, MissingKey, PROVIDERS


def list_all():
    client = LLMClient()
    for provider in PROVIDERS:
        try:
            models = client.list_models(provider)
        except MissingKey:
            print(f"{provider}: no key file yet")
            continue
        except Exception as error:  # network blocked, bad key, timeout ...
            print(f"{provider}: FAILED ({type(error).__name__}: {error})")
            continue
        out = Path("data/cache/llm") / f"models-{provider}.txt"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("\n".join(models), encoding="utf-8")
        free = [m for m in models if m.endswith(":free")]
        print(f"{provider}: OK, {len(models)} models ({len(free)} with :free). Full list saved to {out}")


def ping(provider, model):
    answer = LLMClient().chat(provider, model, [{"role": "user", "content": "Reply with the single word: OK"}], max_tokens=20)
    print(answer["text"], "| from_cache:", answer["from_cache"], "| seconds:", answer["latency_s"] if "latency_s" in answer else "-")


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "ping":
        ping(sys.argv[2], sys.argv[3])
    else:
        list_all()
