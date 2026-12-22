import pytest

from src.router.evaluate_jev import run_cases
from src.router.jev_router import build_body, parse_answer, route_jev
from src.router.rules_router import ROUTES


def test_request_offers_exactly_the_six_routes():
    assert set(build_body("x")["questions"]["route"]["criteria"]) == set(ROUTES)


def test_unknown_choice_is_invalid_not_guessed():
    assert parse_answer({"answers": {"route": {"choice": "price"}}})[0] == "invalid"
    assert parse_answer({})[0] == "invalid"


def test_second_call_uses_the_cache(tmp_path):
    calls = []

    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {"model": "m", "answers": {"route": {"choice": "rag", "confidence": 0.9}}, "usage": {"cost": 0.001}}

    def fake_post(*args, **kwargs):
        calls.append(1)
        return FakeResponse()

    route_jev("q", fake_post, "k", tmp_path)
    second = route_jev("q", fake_post, "k", tmp_path)
    assert second["from_cache"] and second["route"] == "rag" and len(calls) == 1


def test_cost_cap_stops_the_run():
    def expensive(question):
        return {"from_cache": False, "cost": 1.0}

    with pytest.raises(RuntimeError):
        run_cases([{"question": "a"}, {"question": "b"}], expensive, max_cost=0.5)
