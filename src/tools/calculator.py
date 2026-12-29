"""Deterministic calculator. The language model never does the arithmetic: this code does.
All money is in Toman. Decimal is used so that money is not damaged by float rounding."""
from decimal import Decimal, ROUND_HALF_UP

# name -> (required fields, Persian formula)
OPERATIONS = {
    "invoice": (("weight_g", "price_per_gram_toman", "wage_toman", "profit_toman", "vat_percent"),
                "وزن × قیمت گرم + اجرت + سود + مالیات(روی اجرت و سود)"),
    "vat": (("wage_toman", "profit_toman", "vat_percent"), "(اجرت + سود) × درصد مالیات"),
    "convert": (("amount", "rate_toman"), "مقدار × نرخ"),
    "metal_value": (("weight_g", "karat", "price_18k_gram_toman"), "وزن × قیمت گرم ۱۸ × (عیار ÷ ۱۸)"),
}
LIMIT = Decimal(10) ** 13


class CalcError(ValueError):
    pass


def _number(name, value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise CalcError(f"{name} must be a number")
    number = Decimal(str(value))
    if not number.is_finite() or number < 0 or number > LIMIT:
        raise CalcError(f"{name} is out of range")
    if name in ("weight_g", "amount", "karat", "price_per_gram_toman", "rate_toman",
                "price_18k_gram_toman") and number == 0:
        raise CalcError(f"{name} must be greater than zero")
    if name == "vat_percent" and number > 100:
        raise CalcError("vat_percent must be at most 100")
    if name == "karat" and number > 24:
        raise CalcError("karat must be at most 24")
    return number


def _toman(value):
    return int(value.quantize(Decimal(1), rounding=ROUND_HALF_UP))


def calculate(operation, **args):
    if operation not in OPERATIONS:
        raise CalcError(f"unknown operation: {operation}")
    fields, formula = OPERATIONS[operation]
    if set(args) != set(fields):
        raise CalcError(f"{operation} needs exactly: {', '.join(fields)}")
    n = {name: _number(name, args[name]) for name in fields}
    parts = {}
    if operation in ("invoice", "vat"):
        tax = (n["wage_toman"] + n["profit_toman"]) * n["vat_percent"] / 100
        parts["vat_toman"] = _toman(tax)
        result = tax
        if operation == "invoice":
            gold = n["weight_g"] * n["price_per_gram_toman"]
            parts["gold_toman"] = _toman(gold)
            result = gold + n["wage_toman"] + n["profit_toman"] + tax
    elif operation == "convert":
        result = n["amount"] * n["rate_toman"]
    else:
        result = n["weight_g"] * n["price_18k_gram_toman"] * n["karat"] / 18
    return {"status": "ok", "operation": operation, "inputs": args, "result_toman": _toman(result),
            "parts": parts, "formula": formula}
