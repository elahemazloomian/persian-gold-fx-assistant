# Benchmark v1 schema
File: data/benchmark/benchmark_v1.jsonl (one JSON object per line). No shared benchmark was provided, so this one is our own.

| Field | Meaning |
|---|---|
| id | stable id |
| split | dev = may be used while building; test = only for final measurement |
| question | Persian user question |
| expected_route | rag, quote, calculation, divar, clarification, out_of_scope |
| answerable | false = the sources do not contain the answer; the assistant must abstain |
| reference_answer | short expected answer |
| gold_document_ids | documents that contain the answer |
| evidence | exact text from the corpus; a retrieved chunk is relevant if it contains it (works for any chunker) |
| expected_tool, expected_args | for tool cases |
| reviewed | true only after a human checked the item |

## Limitations
Drafted with Claude, who also writes the system, so it may be easier than real user questions. Small (35 items): five Estjt articles and one own table fixture.
