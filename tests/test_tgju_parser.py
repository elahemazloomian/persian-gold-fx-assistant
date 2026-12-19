from pathlib import Path
from src.tools.tgju_parser import parse_price_page

FIXTURES = Path("data/fixtures")

def read(name):
    return (FIXTURES / name).read_text(encoding="utf-8")

def test_ok_page():
    result = parse_price_page(read("dollar_page_ok.html"), "dollar", "fixture://ok")
    assert result["status"] == "ok"
    assert result["value"] == 2865000
    assert result["unit"] == "IRR"

def test_missing_unit():
    result = parse_price_page(read("dollar_page_no_unit.html"), "dollar", "fixture://no-unit")
    assert result["status"] == "missing"
    assert result["missing_fields"] == ["unit"]

def test_unknown_unit_is_not_guessed():
    # Same page, but the unit says "toman" instead of "rial"
    html = read("dollar_page_ok.html").replace("ریال", "تومان")
    result = parse_price_page(html, "dollar", "fixture://toman")
    assert result["status"] == "missing"
    assert "unit" in result["missing_fields"]
    
    
    
def test_volume_unit_is_read():
    result = parse_price_page(read("dollar_page_ok.html"), "gold", "fixture://ok")
    assert result["volume_unit"] == "gram"

def test_unknown_volume_unit_is_not_guessed():
    html = read("dollar_page_ok.html").replace("گرم", "قطعه")
    result = parse_price_page(html, "gold", "fixture://piece")
    assert result["status"] == "missing"
    assert "volume_unit" in result["missing_fields"]
