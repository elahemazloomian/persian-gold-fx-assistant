"""E3: search with the original question vs a query rewritten by the LLM."""
import json
import time

from src.llm.client import LLMClient
from src.rag.experiment import E3_QUERIES, Setup, ask, report, winner

PROMPT = ("این سؤال فارسی را به یک عبارت جست‌وجوی روشن و کامل درباره‌ی طلا و ارز بازنویسی کن. "
          "معنی را عوض نکن، پاسخ نده و اطلاعات تازه اضافه نکن. فقط عبارت را بنویس.\n\nسؤال: ")


def main():
    setup, llm = Setup(), LLMClient()
    results, rewritten = [], {}
    for item in setup.items:
        start = time.perf_counter()
        hits = setup.search(item["question"], 10)
        base = time.perf_counter() - start
        results.append(setup.score("original", item, hits, base))
        reply = ask(llm, PROMPT + item["question"], max_tokens=800)
        query = (reply["text"] or "").strip() or item["question"]
        rewritten[item["id"]] = query
        results.append(setup.score("rewritten", item, setup.search(query, 10), base + (reply["latency_s"] or 0)))
        print(item["id"], "->", query, flush=True)
        if not reply["from_cache"]:
            time.sleep(5)
    best = winner(report("e3-rewrite", setup.sha, results, ["original", "rewritten"]), "original")
    queries = {i["id"]: rewritten[i["id"]] if best == "rewritten" else i["question"] for i in setup.items}
    E3_QUERIES.write_text(json.dumps({"winner": best, "queries": queries}, ensure_ascii=False, indent=1),
                          encoding="utf-8")
    print("E3 winner:", best)


if __name__ == "__main__":
    main()
