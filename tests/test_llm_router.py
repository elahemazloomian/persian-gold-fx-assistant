from src.router.evaluate_llm import evaluate, make_batches
from src.router.llm_router import parse_labels


def test_reads_json_even_inside_a_code_fence():
    assert parse_labels('```json\n{"1": "rag", "2": "quote"}\n```', 2) == ["rag", "quote"]


def test_unknown_or_missing_label_is_invalid_not_guessed():
    assert parse_labels('{"1": "price"}', 2) == ["invalid", "invalid"]
    assert parse_labels("I think it is rag", 1) == ["invalid"]


def test_36_cases_make_3_requests():
    assert [len(b) for b in make_batches(list(range(36)))] == [12, 12, 12]


def test_predictions_stay_in_case_order():
    class FakeClient:
        def chat(self, provider, model, messages, temperature, max_tokens):
            first = messages[1]["content"].split("\n")[0]
            label = "rag" if first.endswith("q0") else "divar"
            text = "{" + ",".join(f'"{i}": "{label}"' for i in range(1, 13)) + "}"
            return {"text": text, "latency_s": 1.0, "usage": {"total_tokens": 10}}

    cases = [{"question": f"q{i}"} for i in range(24)]
    predictions, seconds, tokens = evaluate(FakeClient(), "p", "m", cases)
    assert predictions == ["rag"] * 12 + ["divar"] * 12 and seconds == 2.0 and tokens == 20
