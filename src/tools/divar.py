"""Read-only Divar search through the hosted Divar MCP server (Streamable HTTP, JSON-RPC).
We keep only a few safe fields: no thumbnails, no phone numbers, no contact actions."""
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

import httpx

ENDPOINT = os.environ.get("DIVAR_MCP_URL", "https://divar-mcp.mmdju2.workers.dev/mcp")
FIXTURE = Path("data/fixtures/divar_fixture.json")
DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
SEP = r"[\s\-_.]*"
PHONE = re.compile(rf"(?:\+?{SEP}9{SEP}8|0{SEP}0{SEP}9{SEP}8|0){SEP}9(?:{SEP}\d){{9}}")
PRICE_NOTE = "قیمت درخواستی فروشنده است (تومان)، نه نرخ رسمی و نه کارشناسی."


class DivarError(Exception):
    pass


def redact_phones(text):
    """Remove mobile numbers written with Persian or English digits."""
    plain = text.translate(DIGITS)  # same length, so positions stay valid
    for match in reversed(list(PHONE.finditer(plain))):
        text = text[:match.start()] + "[شماره حذف شد]" + text[match.end():]
    return text


def parse_rpc(body):
    """The server may answer with plain JSON or with 'data:' event lines."""
    lines = [line[5:].strip() for line in body.splitlines() if line.startswith("data:")]
    return json.loads(lines[-1] if lines else body)


def call_upstream(arguments, post=httpx.post):
    headers = {"content-type": "application/json", "accept": "application/json, text/event-stream",
               "user-agent": "elahe-edu-bot (student project)"}

    def send(payload):
        response = post(ENDPOINT, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        return response

    init = send({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": "2024-11-05", "capabilities": {},
        "clientInfo": {"name": "gold-fx-assistant", "version": "0.5"}}})
    if getattr(init, "headers", {}).get("mcp-session-id"):
        headers["mcp-session-id"] = init.headers["mcp-session-id"]
    send({"jsonrpc": "2.0", "method": "notifications/initialized"})
    reply = parse_rpc(send({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                            "params": {"name": "search_ads", "arguments": arguments}}).text)
    if "error" in reply or reply.get("result", {}).get("isError"):
        raise DivarError("tool_error")
    data = json.loads(reply["result"]["content"][0]["text"])
    if not isinstance(data.get("items"), list):
        raise DivarError("malformed")
    return data


def _card(item):
    url = str(item.get("url") or "")
    if not url.startswith("https://divar.ir/"):
        return None
    price = item.get("price_toman")
    placeholder = bool(item.get("price_is_placeholder"))
    return {"title": redact_phones(str(item.get("title") or "")), "url": url,
            "asking_price_toman": None if placeholder or not isinstance(price, (int, float)) else int(price),
            "district": item.get("district"), "city": item.get("city"), "posted": item.get("time_ago")}


def _fixture_items():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def search(query, city, category=None, min_price_toman=None, max_price_toman=None, limit=5,
           mode="auto", upstream=call_upstream):
    if min_price_toman is not None and max_price_toman is not None and min_price_toman > max_price_toman:
        return {"status": "invalid_request", "message": "min price is above max price"}
    arguments = {"query": query, "city": city, "limit": limit}
    for key, value in (("category", category), ("min_price_toman", min_price_toman),
                       ("max_price_toman", max_price_toman)):
        if value is not None:
            arguments[key] = value
    used_mode, warnings = "live", [PRICE_NOTE]
    try:
        if mode == "fixture":
            raise DivarError("fixture_requested")
        data = upstream(arguments)
    except (httpx.HTTPError, DivarError, ValueError, KeyError, IndexError, TypeError) as error:
        response = getattr(error, "response", None)
        if response is not None and response.status_code == 429:
            return {"status": "rate_limited", "message": "Divar rate limit, try later"}
        if mode == "live":
            return {"status": "upstream_error", "message": type(error).__name__}
        data, used_mode = _fixture_items(), "fixture"
        warnings.append("دسترسی زنده برقرار نشد؛ این آگهی‌ها نمونه‌ی ساختگی‌اند.")
    cards = [c for c in map(_card, data["items"][:limit]) if c]
    if data.get("filters_not_applied"):
        warnings.append("این فیلترها اعمال نشدند: " + "، ".join(data["filters_not_applied"]))
    return {"status": "ok" if cards else "no_results", "query": query, "city": city, "mode": used_mode,
            "listings": cards, "warnings": warnings,
            "retrieved_at": datetime.now(timezone.utc).isoformat()}
