"""Create a Gmail DRAFT through the Gmail MCP server. Only draft_email can ever be called."""
import asyncio
import os
import re
from pathlib import Path

from mcp import Client, StdioServerParameters

from src.host import validate

SERVER_JS = Path(os.environ.get(
    "GMAIL_MCP_JS", "~/gmail-mcp/node_modules/@gongrzhe/server-gmail-autoauth-mcp/dist/index.js")).expanduser()
ALLOWED_TOOL = "draft_email"  # the server also offers send, read and delete: we never call them
CONFIRM_WORD = "تأیید"


async def call_gmail(arguments):
    params = StdioServerParameters(command="node", args=[str(SERVER_JS)], env=dict(os.environ))
    async with Client(params) as client:
        result = await client.call_tool(ALLOWED_TOOL, arguments)
    return result.is_error, result.content[0].text


def create_draft(to, subject, body, ask=input, call=None, show=print):
    # Only these three fields exist: no cc, bcc or attachments (a file path could leak private files).
    request = {"to": to, "subject": subject, "body": body}
    if validate.errors_of("gmail-draft-request", request):
        return {"status": "refused", "message": "invalid recipient, subject or body"}
    show(f"--- پیش‌نویس ---\nبه: {to[0]}\nموضوع: {subject}\n\n{body}\n----------------")
    if ask(f"برای ساختن پیش‌نویس بنویس «{CONFIRM_WORD}»: ").strip().replace("أ", "ا") != "تایید":
        return {"status": "cancelled", "message": "no draft was created"}
    try:
        is_error, text = call(request) if call else asyncio.run(call_gmail(request))
    except Exception as error:  # server not installed, network, expired token
        return {"status": "upstream_error", "message": type(error).__name__}
    found = re.search(r"draft created successfully with ID: (\S+)", text)
    if is_error or not found:
        return {"status": "upstream_error", "message": text[:200]}
    return {"status": "draft_created_not_sent", "draft_id": found.group(1), "message": "پیش‌نویس ساخته شد، ارسال نشد."}
