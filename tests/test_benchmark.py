import json

from src.router.rules_router import ROUTES


def load(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


ITEMS = load("data/benchmark/benchmark_v1.jsonl")


def test_ids_are_unique_and_routes_are_known():
    assert len({i["id"] for i in ITEMS}) == len(ITEMS)
    assert all(i["expected_route"] in ROUTES for i in ITEMS)


def test_every_evidence_text_exists_in_its_gold_document():
    chunks = load("data/processed/chunks.jsonl")
    for item in ITEMS:
        for evidence in item["evidence"]:
            wanted = " ".join(evidence.split())
            assert any(c["document_id"] in item["gold_document_ids"] and wanted in " ".join(c["text"].split())
                       for c in chunks), item["id"]


def test_unanswerable_items_have_no_evidence():
    assert all(not i["evidence"] for i in ITEMS if not i["answerable"])
