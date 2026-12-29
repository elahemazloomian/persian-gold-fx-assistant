import asyncio

import httpx
import pytest

from src.host import validate
from src.host.gmail_draft import create_draft
from src.host.grounding import numbers_in, ungrounded
from src.host.host import call_own_server, handle
from src.tools import divar
from src.tools.calculator import CalcError, calculate
from src.tools.quote import get_quote


def test_invoice_matches_benchmark_answer():
    out = calculate("invoice", weight_g=5, price_per_gram_toman=10_000_000,
                    wage_toman=5_000_000, profit_toman=3_500_000, vat_percent=10)
    assert out["result_toman"] == 59_350_000


def test_vat_convert_and_karat():
    assert calculate("vat", wage_toman=3_000_000, profit_toman=1_000_000, vat_percent=10)["result_toman"] == 400_000
    assert calculate("convert", amount=1200, rate_toman=100_000)["result_toman"] == 120_000_000
    assert calculate("metal_value", weight_g=2, karat=24, price_18k_gram_toman=9)["result_toman"] == 24


@pytest.mark.parametrize("bad", [-1, 0, True, "5", float("nan")])
def test_bad_numbers_are_refused(bad):
    with pytest.raises(CalcError):
        calculate("convert", amount=bad, rate_toman=1)


def test_persian_amounts_are_read():
    assert 3_500_000 in numbers_in("سود ۳ میلیون و ۵۰۰ هزار تومان")
    assert ungrounded({"amount": 1200, "rate_toman": 90_000}, "۱۲۰۰ دلار با نرخ ۱۰۰ هزار") == ["rate_toman"]


def test_fixture_quote_is_labelled_and_valid():
    out = get_quote("geram18", fetch=lambda asset: None)
    assert out["mode"] == "fixture" and out["warnings"]
    assert not validate.errors_of("quote-response", out)


def test_live_only_mode_gives_no_sample_number():
    assert get_quote("price_eur", mode="live", fetch=lambda a: None)["status"] == "upstream_error"


def test_unreadable_page_gives_no_number():
    assert get_quote("price_eur", fetch=lambda a: "<html></html>")["status"] == "missing"


def test_divar_card_is_safe():
    item = {"title": "دستبند ۰۹۱۲۳۴۵۶۷۸۹", "price_toman": 5, "url": "https://divar.ir/v/x", "thumbnail": "t"}
    out = divar.search("دستبند", "tehran", upstream=lambda a: {"items": [item]})
    card = out["listings"][0]
    assert "۰۹۱۲" not in card["title"] and "thumbnail" not in card
    assert not validate.errors_of("divar-search-response", out)


def test_divar_outage_uses_labelled_fixture():
    def broken(arguments):
        raise httpx.ConnectError("down")
    assert divar.search("دستبند", "tehran", upstream=broken)["mode"] == "fixture"
    assert divar.search("دستبند", "tehran", mode="live", upstream=broken)["status"] == "upstream_error"


def test_divar_empty_and_bad_range():
    assert divar.search("x y", "tehran", upstream=lambda a: {"items": []})["status"] == "no_results"
    assert divar.search("x y", "tehran", min_price_toman=2, max_price_toman=1)["status"] == "invalid_request"


def run_host(route, proposal):
    ran = []
    out = handle("توی دیوار دستبند پیدا کن", llm=object(), route=lambda q, l: route,
                 propose=lambda q, t, l: proposal, run=lambda t, a: ran.append(t))
    return out, ran


def test_wrong_tool_is_not_executed():
    out, ran = run_host("divar", {"tool": "send_email", "arguments": {}})
    assert out["status"] == "refused" and not ran


def test_missing_city_asks():
    out, ran = run_host("divar", {"tool": "search_ads", "arguments": {"query": "دستبند"}})
    assert out["status"] == "clarify" and "شهر" in out["answer"] and not ran


def test_draft_needs_confirmation():
    calls = []
    out = create_draft(["a@example.com"], "s", "b", ask=lambda p: "نه", call=calls.append)
    assert out["status"] == "cancelled" and not calls


def test_draft_is_reported_as_not_sent():
    out = create_draft(["a@example.com"], "s", "b", ask=lambda p: "تایید",
                       call=lambda r: (False, "Email draft created successfully with ID: r1"))
    assert out == {"status": "draft_created_not_sent", "draft_id": "r1", "message": out["message"]}


def test_two_recipients_are_refused():
    assert create_draft(["a@x.com", "b@x.com"], "s", "b")["status"] == "refused"


def test_real_mcp_round_trip():
    out = asyncio.run(call_own_server("calculate", {"operation": "convert",
                                                    "inputs": {"amount": 2, "rate_toman": 3}}))
    assert out["result_toman"] == 6
    assert asyncio.run(call_own_server("get_quote", {"asset": "geram18", "mode": "fixture"}))["mode"] == "fixture"
