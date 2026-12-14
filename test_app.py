#!/usr/bin/env python3
"""Plain-assert integration tests for the OpenAdvent backend.

Run with:  python3 test_app.py
Uses a temporary DATA_DIR and an ephemeral port; no network access needed.
"""

import json
import tempfile
import threading
import urllib.error
import urllib.request
from pathlib import Path

import app as app_module

PASSWORD = "correct horse battery staple"
LOCKED_SECRET = "locked-letter-secret-text"
LOCKED_ANSWER = "Zamčená odpověď"
OPEN_ANSWER = "Žluťoučký kůň"


class Client:
    def __init__(self, base_url):
        self.base_url = base_url
        self.cookie = None

    def request(self, method, path, body=None, headers=None, use_cookie=True):
        data = None
        req_headers = {}
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            req_headers["Content-Type"] = "application/json"
        if use_cookie and self.cookie:
            req_headers["Cookie"] = self.cookie
        if headers:
            req_headers.update(headers)
        request = urllib.request.Request(
            self.base_url + path, data=data, method=method, headers=req_headers
        )
        try:
            with urllib.request.urlopen(request, timeout=10) as response:
                status = response.status
                resp_headers = dict(response.headers.items())
                raw = response.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            status = exc.code
            resp_headers = dict(exc.headers.items())
            raw = exc.read().decode("utf-8")
        try:
            parsed = json.loads(raw)
        except ValueError:
            parsed = None
        return status, resp_headers, parsed, raw

    def login(self, password=PASSWORD, headers=None):
        status, resp_headers, parsed, raw = self.request(
            "POST", "/api/login", {"password": password},
            headers=headers, use_cookie=False,
        )
        set_cookie = resp_headers.get("Set-Cookie", "")
        if status == 200 and set_cookie:
            self.cookie = set_cookie.split(";")[0]
        return status, resp_headers, parsed, raw


def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        data_dir = tmp_path / "data"
        static_dir = tmp_path / "static"
        static_dir.mkdir()
        (static_dir / "index.html").write_text("<h1>OpenAdvent</h1>", encoding="utf-8")
        (static_dir / "app.js").write_text("console.log(1)", encoding="utf-8")
        (static_dir / "app.css").write_text("body{}", encoding="utf-8")
        (static_dir / "icon.svg").write_text("<svg></svg>", encoding="utf-8")

        server = app_module.create_server("127.0.0.1", 0, data_dir, static_dir)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        client = Client(f"http://127.0.0.1:{port}")
        try:
            run_tests(client, data_dir)
        finally:
            server.shutdown()
            server.server_close()
    print("All tests passed.")


def run_tests(client, data_dir):
    # Health + security headers.
    status, headers, body, _ = client.request("GET", "/healthz")
    assert status == 200 and body == {"ok": True}, (status, body)
    assert headers.get("X-Content-Type-Options") == "nosniff"
    assert headers.get("X-Frame-Options") == "DENY"
    assert headers.get("Referrer-Policy") == "no-referrer"

    # Static files with correct content types.
    for path, content_type in [
        ("/", "text/html"),
        ("/admin", "text/html"),
        ("/app.js", "text/javascript"),
        ("/app.css", "text/css"),
        ("/icon.svg", "image/svg+xml"),
    ]:
        status, headers, _, _ = client.request("GET", path)
        assert status == 200, (path, status)
        assert headers.get("Content-Type", "").startswith(content_type), (
            path, headers.get("Content-Type"))

    # Fresh install: setup required, not authenticated, token file exists.
    status, _, body, _ = client.request("GET", "/api/auth")
    assert status == 200, (status, body)
    assert body == {"setup_required": True, "authenticated": False}, body
    token_file = data_dir / "setup-token.txt"
    assert token_file.is_file(), "setup token file missing"
    token = token_file.read_text(encoding="utf-8").strip()
    assert len(token) >= 20

    # Admin endpoints reject unauthenticated requests.
    for method, path, payload in [
        ("GET", "/api/admin/state", None),
        ("PUT", "/api/admin/calendar", {"title": "X"}),
        ("POST", "/api/admin/days", {"date": "2026-12-01"}),
        ("PUT", "/api/admin/days/1", {"date": "2026-12-01"}),
        ("DELETE", "/api/admin/days/1", None),
    ]:
        status, _, _, _ = client.request(method, path, payload, use_cookie=False)
        assert status == 401, (method, path, status)

    # Login before setup is refused.
    status, _, _, _ = client.login()
    assert status == 409, status

    # Setup: wrong token and short password are rejected.
    status, _, _, _ = client.request(
        "POST", "/api/setup", {"token": "wrong", "password": PASSWORD})
    assert status == 403, status
    status, _, _, _ = client.request(
        "POST", "/api/setup", {"token": token, "password": "short"})
    assert status == 400, status
    assert token_file.is_file(), "token file must survive failed setup"

    # Setup succeeds, deletes the token file and locks setup.
    status, _, body, _ = client.request(
        "POST", "/api/setup", {"token": token, "password": PASSWORD})
    assert status == 200 and body == {"ok": True}, (status, body)
    assert not token_file.exists(), "token file must be deleted after setup"
    status, _, body, _ = client.request("GET", "/api/auth")
    assert body == {"setup_required": False, "authenticated": False}, body
    status, _, _, _ = client.request(
        "POST", "/api/setup", {"token": token, "password": PASSWORD})
    assert status == 403, status

    # Default calendar + seeded empty days.
    status, _, body, _ = client.request("GET", "/api/calendar")
    assert status == 200, (status, body)
    calendar = body["calendar"]
    assert calendar["title"] == "OpenAdvent", calendar
    assert calendar["recipient"] == ""
    assert calendar["unlock_time"] == "07:00"
    assert calendar["timezone"] == "Europe/Prague"
    assert calendar["start_date"].endswith("-12-01")
    assert calendar["end_date"].endswith("-12-24")
    assert calendar["start_date"][:4] == calendar["end_date"][:4]
    assert "server_now" in body and "T" in body["server_now"]
    assert len(body["days"]) == 24, len(body["days"])

    # Wrong password rejected; correct password logs in with safe cookie.
    status, _, _, _ = client.login("wrong password here")
    assert status == 401, status
    status, headers, body, _ = client.login()
    assert status == 200 and body == {"ok": True}, (status, body)
    set_cookie = headers.get("Set-Cookie", "")
    assert "HttpOnly" in set_cookie, set_cookie
    assert "SameSite=Strict" in set_cookie, set_cookie
    assert "Secure" not in set_cookie, set_cookie  # plain http, no proxy header
    status, _, body, _ = client.request("GET", "/api/auth")
    assert body == {"setup_required": False, "authenticated": True}, body

    # Secure cookie behind an https reverse proxy.
    status, headers, _, _ = client.login(headers={"X-Forwarded-Proto": "https"})
    assert status == 200, status
    assert "Secure" in headers.get("Set-Cookie", ""), headers.get("Set-Cookie")

    # Create a locked (future) day with a letter and a riddle.
    status, _, body, _ = client.request("POST", "/api/admin/days", {
        "date": "2999-12-24",
        "title": "Future day",
        "bonus": True,
        "blocks": [
            {"type": "letter", "title": "Hi", "text": LOCKED_SECRET},
            {"type": "riddle", "title": "?", "text": "Guess",
             "answer": LOCKED_ANSWER},
        ],
    })
    assert status == 201 and isinstance(body.get("id"), int), (status, body)
    locked_id = body["id"]

    # Create an unlocked (past) day with a riddle and a media block.
    status, _, body, _ = client.request("POST", "/api/admin/days", {
        "date": "2000-12-01",
        "title": "Past day",
        "bonus": False,
        "blocks": [
            {"type": "riddle", "title": "?", "text": "What animal?",
             "answer": OPEN_ANSWER},
            {"type": "media", "title": "Pic", "text": "",
             "url": "https://example.com/pic.png"},
        ],
    })
    assert status == 201, (status, body)
    open_id = body["id"]

    # Validation: bad block type / bad date rejected.
    status, _, _, _ = client.request("POST", "/api/admin/days", {
        "date": "2000-12-02", "title": "x", "bonus": False,
        "blocks": [{"type": "nope", "title": "", "text": ""}]})
    assert status == 400, status
    status, _, _, _ = client.request("POST", "/api/admin/days", {
        "date": "not-a-date", "title": "x", "bonus": False, "blocks": []})
    assert status == 400, status

    # Public calendar: locked day hides blocks entirely (no secret text,
    # no riddle answer anywhere in the raw payload).
    status, _, body, raw = client.request("GET", "/api/calendar", use_cookie=False)
    assert status == 200
    assert LOCKED_SECRET not in raw, "locked block text leaked"
    assert LOCKED_ANSWER not in raw, "locked riddle answer leaked"
    assert OPEN_ANSWER not in raw, "unlocked riddle answer leaked"
    days_by_id = {d["id"]: d for d in body["days"]}
    locked = days_by_id[locked_id]
    assert locked["unlocked"] is False and locked["blocks"] is None, locked
    assert locked["bonus"] is True
    opened = days_by_id[open_id]
    assert opened["unlocked"] is True, opened
    assert len(opened["blocks"]) == 2, opened
    for block in opened["blocks"]:
        assert "answer" not in block, block
    assert opened["blocks"][1]["url"] == "https://example.com/pic.png"
    assert opened["blocks"][0]["url"] is None

    # Riddle checks: locked day refused, unlocked compares case/diacritics
    # insensitively.
    status, _, _, _ = client.request("POST", "/api/riddle", {
        "day_id": locked_id, "block_index": 1, "answer": LOCKED_ANSWER},
        use_cookie=False)
    assert status == 403, status
    status, _, body, _ = client.request("POST", "/api/riddle", {
        "day_id": open_id, "block_index": 0, "answer": "zlutoucky kun"},
        use_cookie=False)
    assert status == 200 and body == {"correct": True}, (status, body)
    status, _, body, _ = client.request("POST", "/api/riddle", {
        "day_id": open_id, "block_index": 0, "answer": "  ŽLUŤOUČKÝ   KŮŇ "},
        use_cookie=False)
    assert status == 200 and body == {"correct": True}, (status, body)
    status, _, body, _ = client.request("POST", "/api/riddle", {
        "day_id": open_id, "block_index": 0, "answer": "something else"},
        use_cookie=False)
    assert status == 200 and body == {"correct": False}, (status, body)
    status, _, _, _ = client.request("POST", "/api/riddle", {
        "day_id": 999999, "block_index": 0, "answer": "x"}, use_cookie=False)
    assert status == 404, status

    # Admin state contains full blocks including answers.
    status, _, body, _ = client.request("GET", "/api/admin/state")
    assert status == 200, (status, body)
    admin_days = {d["id"]: d for d in body["days"]}
    assert admin_days[locked_id]["blocks"][1]["answer"] == LOCKED_ANSWER
    assert admin_days[open_id]["blocks"][0]["answer"] == OPEN_ANSWER
    assert body["calendar"]["title"] == "OpenAdvent"

    # Update calendar settings.
    status, _, body, _ = client.request("PUT", "/api/admin/calendar", {
        "title": "My Calendar", "recipient": "Someone",
        "start_date": "2026-12-01", "end_date": "2026-12-24",
        "unlock_time": "06:30", "timezone": "Europe/Prague"})
    assert status == 200 and body["calendar"]["title"] == "My Calendar", (status, body)
    status, _, _, _ = client.request("PUT", "/api/admin/calendar", {
        "title": "X", "recipient": "", "start_date": "2026-12-24",
        "end_date": "2026-12-01", "unlock_time": "07:00",
        "timezone": "Europe/Prague"})
    assert status == 400, status
    status, _, _, _ = client.request("PUT", "/api/admin/calendar", {
        "title": "X", "recipient": "", "start_date": "2026-12-01",
        "end_date": "2026-12-24", "unlock_time": "07:00",
        "timezone": "Not/AZone"})
    assert status == 400, status

    # Update and delete a day.
    status, _, body, _ = client.request("PUT", f"/api/admin/days/{open_id}", {
        "date": "2000-12-01", "title": "Renamed", "bonus": True, "blocks": []})
    assert status == 200, (status, body)
    status, _, body, _ = client.request("GET", "/api/admin/state")
    renamed = {d["id"]: d for d in body["days"]}[open_id]
    assert renamed["title"] == "Renamed" and renamed["bonus"] is True
    status, _, _, _ = client.request("DELETE", f"/api/admin/days/{open_id}")
    assert status == 200, status
    status, _, _, _ = client.request("DELETE", f"/api/admin/days/{open_id}")
    assert status == 404, status
    status, _, body, _ = client.request("GET", "/api/calendar", use_cookie=False)
    assert open_id not in {d["id"] for d in body["days"]}

    # Logout invalidates the session.
    status, _, body, _ = client.request("POST", "/api/logout", {})
    assert status == 200 and body == {"ok": True}, (status, body)
    status, _, _, _ = client.request("GET", "/api/admin/state")
    assert status == 401, status
    status, _, body, _ = client.request("GET", "/api/auth")
    assert body["authenticated"] is False, body

    # Login rate limit: repeated failures eventually yield 429.
    statuses = []
    for _ in range(12):
        status, _, _, _ = client.login("definitely wrong password")
        statuses.append(status)
        if status == 429:
            break
    assert 429 in statuses, statuses
    assert statuses[0] == 401, statuses


if __name__ == "__main__":
    main()
