"""One-time Google sign-in that asks ONLY for the gmail.compose permission.
The server's own 'auth' command asks for much wider access, so we do not use it.
Note: Google has no draft-only permission; compose could also send, so the Host allows draft_email only."""
import json
import secrets
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlparse

import httpx

FOLDER = Path("~/.gmail-mcp").expanduser()
SCOPE = "https://www.googleapis.com/auth/gmail.compose"
REDIRECT = "http://localhost:3000/oauth2callback"


def main():
    keys_file = FOLDER / "gcp-oauth.keys.json"
    if not keys_file.exists():
        raise SystemExit(f"Put your OAuth client file here first: {keys_file}")
    data = json.loads(keys_file.read_text())
    keys = data.get("installed") or data.get("web")
    state = secrets.token_urlsafe(16)
    print("Open this address in the browser (sign in with the TEST account):\n")
    print("https://accounts.google.com/o/oauth2/v2/auth?" + urlencode({
        "client_id": keys["client_id"], "redirect_uri": REDIRECT, "response_type": "code",
        "scope": SCOPE, "access_type": "offline", "prompt": "consent", "state": state}))
    got = {}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            query = parse_qs(urlparse(self.path).query)
            if query.get("state") == [state] and "code" in query:
                got["code"] = query["code"][0]
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Done. Go back to the terminal.")

        def log_message(self, *args):
            pass

    server = HTTPServer(("localhost", 3000), Handler)
    while "code" not in got:
        server.handle_request()
    reply = httpx.post("https://oauth2.googleapis.com/token", timeout=30, data={
        "code": got["code"], "client_id": keys["client_id"], "client_secret": keys["client_secret"],
        "redirect_uri": REDIRECT, "grant_type": "authorization_code"})
    reply.raise_for_status()
    token = reply.json()
    token["expiry_date"] = int((time.time() + token.pop("expires_in")) * 1000)
    target = FOLDER / "credentials.json"
    target.touch(mode=0o600)
    target.chmod(0o600)
    target.write_text(json.dumps(token))
    print("Saved:", target, "| permission:", token.get("scope"))


if __name__ == "__main__":
    main()
