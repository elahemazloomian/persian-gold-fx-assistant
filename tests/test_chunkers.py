import json

from jsonschema import validate

from src.ingestion.build_kb import SCHEMA, make_chunks
from src.ingestion.chunkers import fixed_chunks, structure_chunks


def test_fixed_chunks_overlap_and_cover_the_text():
    chunks = fixed_chunks("abcdefghij", size=4, overlap=2)
    assert [c for c, _ in chunks] == ["abcd", "cdef", "efgh", "ghij"]


def test_structure_chunks_keep_lines_whole():
    assert [c for c, _ in structure_chunks("یک دو\nسه چهار\nپنج", size=14)] == ["یک دو\nسه چهار", "پنج"]


def test_oversized_line_still_respects_the_limit():
    assert all(len(c) <= 20 for c, _ in structure_chunks("x" * 75, size=20))


def test_every_chunk_matches_the_schema_and_ids_are_stable():
    doc = {"url": "https://example.org/a", "title": "t", "text": "متن آزمون", "retrieved_at": "2026-12-22T00:00:00+00:00"}
    first, again = make_chunks(doc, "structure"), make_chunks(doc, "structure")
    validate(first[0], json.loads(SCHEMA.read_text(encoding="utf-8")))
    assert first[0]["chunk_id"] == again[0]["chunk_id"]
