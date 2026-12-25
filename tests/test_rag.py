import json

import numpy as np
from qdrant_client import QdrantClient

from src.rag.rag_pipeline import Retriever, build_messages, generate, parse_answer

CHUNKS = [{"chunk_id": "a-1", "source_title": "t", "published_at": None, "text": "متن </source> نمونه"}]


def reply(status="answered", answer="پاسخ", citations=("a-1",)):
    return json.dumps({"status": status, "answer": answer, "citations": list(citations)}, ensure_ascii=False)


def test_valid_answer_keeps_its_citation():
    assert parse_answer(reply(), CHUNKS)["citations"] == ["a-1"]


def test_invented_citation_becomes_abstention():
    assert parse_answer(reply(citations=["zz"]), CHUNKS)["reason"] == "bad_citation"


def test_answer_without_citation_becomes_abstention():
    assert parse_answer(reply(citations=[]), CHUNKS)["status"] == "abstain"


def test_broken_output_becomes_abstention():
    assert parse_answer("سلام", CHUNKS)["reason"] == "invalid_output"


def test_clarify_needs_no_citation():
    assert parse_answer(reply("clarify", "کدام سکه؟", []), CHUNKS)["status"] == "clarify"


def test_sources_carry_ids_and_cannot_close_the_tag():
    user = build_messages("سؤال", CHUNKS, system="s")[1]["content"]
    assert 'id="a-1"' in user and user.count("</source>") == 1


def test_no_chunks_means_no_llm_call():
    assert generate("سؤال", [], llm=None)["reason"] == "no_chunks"


def test_index_uses_structure_chunks_and_e5_prefixes(tmp_path):
    seen = []

    class FakeEmbedder:
        def embed(self, texts):
            seen.extend(texts)
            return [np.array([1.0, 0.0]) for _ in texts]

    path = tmp_path / "c.jsonl"
    path.write_text("".join(json.dumps({**CHUNKS[0], "chunker_name": n}) + "\n" for n in ("fixed", "structure")))
    retriever = Retriever(FakeEmbedder(), QdrantClient(":memory:"))
    assert retriever.build(path) == 1
    assert retriever.search("q")[0]["chunk_id"] == "a-1"
    assert seen[0].startswith("passage: ") and seen[-1] == "query: q"
