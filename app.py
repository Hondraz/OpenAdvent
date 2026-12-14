#!/usr/bin/env python3
"""OpenAdvent backend.

A small, dependency-light (stdlib + argon2-cffi) advent calendar server.

Configuration via environment:
    PORT           Port to listen on (default 8090).
    HOST           Interface to bind (default 0.0.0.0).
    DATA_DIR       Directory for the SQLite database and setup token
                   (default ./data).
    COOKIE_SECURE  Set to 1 to always mark the session cookie Secure.
    TRUST_PROXY    Set to 1 to use X-Forwarded-For for the login rate limit
                   (only enable behind a trusted reverse proxy).

On first start (no owner yet) a one-time setup token is written to
DATA_DIR/setup-token.txt. Use it once via POST /api/setup to create the
single owner account; the token file is then deleted and setup is locked.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
import sys
import threading
import time
import unicodedata
from datetime import date, datetime, time as dt_time, timedelta, timezone
from http import HTTPStatus
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError

APP_DIR = Path(__file__).resolve().parent

MAX_BODY_BYTES = 256 * 1024
SESSION_MAX_AGE = 30 * 24 * 60 * 60  # 30 days
LOGIN_MAX_FAILURES = 8
LOGIN_WINDOW_SECONDS = 5 * 60
MIN_PASSWORD_LENGTH = 12
MAX_PASSWORD_LENGTH = 1024

BLOCK_TYPES = {"letter", "clue", "voucher", "riddle", "media"}

STATIC_FILES = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/admin": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/app.css": ("app.css", "text/css; charset=utf-8"),
    "/icon.svg": ("icon.svg", "image/svg+xml"),
}

_password_hasher = PasswordHasher()


class ApiError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status
        self.message = message


# --------------------------------------------------------------------------
# Validation helpers
# --------------------------------------------------------------------------

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_TIME_RE = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)(?::([0-5]\d))?$")


def parse_date(value, field: str) -> date:
    if not isinstance(value, str) or not _DATE_RE.match(value):
        raise ApiError(400, f"{field} must be a date in YYYY-MM-DD format")
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise ApiError(400, f"{field} is not a valid date")


def parse_unlock_time(value) -> tuple[str, dt_time]:
    if not isinstance(value, str):
        raise ApiError(400, "unlock_time must be a string in HH:MM format")
    match = _TIME_RE.match(value.strip())
    if not match:
        raise ApiError(400, "unlock_time must be in HH:MM format")
    hour, minute = int(match.group(1)), int(match.group(2))
    second = int(match.group(3)) if match.group(3) else 0
    normalized = f"{hour:02d}:{minute:02d}"
    if second:
        normalized += f":{second:02d}"
    return normalized, dt_time(hour, minute, second)


def parse_timezone(value) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ApiError(400, "timezone must be an IANA timezone name")
    name = value.strip()
    try:
        ZoneInfo(name)
    except (ZoneInfoNotFoundError, ValueError, KeyError):
        raise ApiError(400, f"unknown timezone: {name}")
    return name


def require_string(value, field: str, max_length: int, *, strip: bool = True) -> str:
    if not isinstance(value, str):
        raise ApiError(400, f"{field} must be a string")
    if strip:
        value = value.strip()
    if len(value) > max_length:
        raise ApiError(400, f"{field} is too long (max {max_length} characters)")
    return value


def validate_blocks(value) -> list[dict]:
    """Validate and normalize the blocks list of a day."""
    if value is None:
        return []
    if not isinstance(value, list):
        raise ApiError(400, "blocks must be a list")
    if len(value) > 50:
        raise ApiError(400, "too many blocks (max 50)")
    blocks = []
    for i, raw in enumerate(value):
        if not isinstance(raw, dict):
            raise ApiError(400, f"blocks[{i}] must be an object")
        block_type = raw.get("type")
        if block_type not in BLOCK_TYPES:
            raise ApiError(
                400,
                f"blocks[{i}].type must be one of: {', '.join(sorted(BLOCK_TYPES))}",
            )
        title = require_string(raw.get("title", ""), f"blocks[{i}].title", 200)
        text = require_string(
            raw.get("text", ""), f"blocks[{i}].text", 10000, strip=False
        )
        url = None
        if block_type == "media":
            raw_url = raw.get("url")
            if raw_url is not None and raw_url != "":
                url = require_string(raw_url, f"blocks[{i}].url", 2048)
                if not (
                    url.startswith("https://")
                    or url.startswith("http://")
                    or url.startswith("/")
                ):
                    raise ApiError(
                        400, f"blocks[{i}].url must be an http(s) or relative URL"
                    )
        answer = None
        if block_type == "riddle":
            raw_answer = raw.get("answer")
            if raw_answer is not None:
                answer = require_string(raw_answer, f"blocks[{i}].answer", 500)
                if answer == "":
                    answer = None
        blocks.append(
            {
                "type": block_type,
                "title": title,
                "text": text,
                "url": url,
                "answer": answer,
            }
        )
    return blocks


def validate_day_payload(payload: dict) -> dict:
    if not isinstance(payload, dict):
        raise ApiError(400, "request body must be a JSON object")
    day_date = parse_date(payload.get("date"), "date")
    title = require_string(payload.get("title", ""), "title", 200)
    bonus_raw = payload.get("bonus", False)
    if isinstance(bonus_raw, bool):
        bonus = bonus_raw
    elif bonus_raw in (0, 1):
        bonus = bool(bonus_raw)
    else:
        raise ApiError(400, "bonus must be a boolean")
    blocks = validate_blocks(payload.get("blocks", []))
    return {
        "date": day_date.isoformat(),
        "title": title,
        "bonus": bonus,
        "blocks": blocks,
    }


def normalize_answer(value: str) -> str:
    """Lowercase, strip diacritics and collapse whitespace for comparison."""
    decomposed = unicodedata.normalize("NFKD", value)
    without_marks = "".join(
        ch for ch in decomposed if not unicodedata.combining(ch)
    )
    return " ".join(without_marks.casefold().split())


# --------------------------------------------------------------------------
# Application state / database
# --------------------------------------------------------------------------


class App:
    def __init__(self, data_dir: Path, static_dir: Path | None = None):
        self.data_dir = Path(data_dir)
        self.static_dir = Path(static_dir) if static_dir else APP_DIR
        self.db_path = self.data_dir / "calendar.db"
        self.setup_token_path = self.data_dir / "setup-token.txt"
        self.lock = threading.Lock()
        self._login_failures: dict[str, list[float]] = {}
        self._init_db()

    # -- database plumbing -------------------------------------------------

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    def _init_db(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        with self.lock, self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS owner (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    password_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS sessions (
                    token_hash TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    expires_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS calendar (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    title TEXT NOT NULL,
                    recipient TEXT NOT NULL,
                    start_date TEXT NOT NULL,
                    end_date TEXT NOT NULL,
                    unlock_time TEXT NOT NULL,
                    timezone TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS days (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL,
                    title TEXT NOT NULL DEFAULT '',
                    bonus INTEGER NOT NULL DEFAULT 0,
                    blocks TEXT NOT NULL DEFAULT '[]'
                );
                CREATE INDEX IF NOT EXISTS idx_days_date ON days(date, id);
                """
            )
            row = conn.execute("SELECT id FROM calendar WHERE id = 1").fetchone()
            if row is None:
                year = datetime.now(ZoneInfo("Europe/Prague")).year
                start = date(year, 12, 1)
                end = date(year, 12, 24)
                conn.execute(
                    "INSERT INTO calendar"
                    " (id, title, recipient, start_date, end_date,"
                    "  unlock_time, timezone)"
                    " VALUES (1, ?, ?, ?, ?, ?, ?)",
                    (
                        "OpenAdvent",
                        "",
                        start.isoformat(),
                        end.isoformat(),
                        "07:00",
                        "Europe/Prague",
                    ),
                )
                current = start
                while current <= end:
                    conn.execute(
                        "INSERT INTO days (date, title, bonus, blocks)"
                        " VALUES (?, '', 0, '[]')",
                        (current.isoformat(),),
                    )
                    current += timedelta(days=1)
            owner = conn.execute("SELECT id FROM owner WHERE id = 1").fetchone()
        if owner is None:
            self._ensure_setup_token()
        elif self.setup_token_path.exists():
            # Leftover from a completed setup; never keep it around.
            self.setup_token_path.unlink(missing_ok=True)

    def _ensure_setup_token(self) -> None:
        if self.setup_token_path.exists() and self.setup_token_path.read_text(
            encoding="utf-8"
        ).strip():
            return
        token = secrets.token_urlsafe(32)
        # Write with restrictive permissions from the start.
        fd = os.open(
            self.setup_token_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600
        )
        try:
            os.write(fd, (token + "\n").encode("utf-8"))
        finally:
            os.close(fd)
        try:
            os.chmod(self.setup_token_path, 0o600)
        except OSError:
            pass

    # -- owner / auth ------------------------------------------------------

    def owner_exists(self) -> bool:
        with self.lock, self._connect() as conn:
            row = conn.execute("SELECT id FROM owner WHERE id = 1").fetchone()
        return row is not None

    def setup(self, token, password) -> None:
        if not isinstance(token, str) or not token:
            raise ApiError(400, "token is required")
        if not isinstance(password, str):
            raise ApiError(400, "password is required")
        if len(password) < MIN_PASSWORD_LENGTH:
            raise ApiError(
                400, f"password must be at least {MIN_PASSWORD_LENGTH} characters"
            )
        if len(password) > MAX_PASSWORD_LENGTH:
            raise ApiError(400, "password is too long")
        with self.lock:
            with self._connect() as conn:
                row = conn.execute("SELECT id FROM owner WHERE id = 1").fetchone()
                if row is not None:
                    raise ApiError(403, "setup already completed")
                try:
                    expected = self.setup_token_path.read_text(
                        encoding="utf-8"
                    ).strip()
                except OSError:
                    expected = ""
                if not expected or not hmac.compare_digest(token.strip(), expected):
                    raise ApiError(403, "invalid setup token")
                password_hash = _password_hasher.hash(password)
                conn.execute(
                    "INSERT INTO owner (id, password_hash, created_at)"
                    " VALUES (1, ?, ?)",
                    (password_hash, datetime.now(timezone.utc).isoformat()),
                )
            self.setup_token_path.unlink(missing_ok=True)

    def verify_password(self, password: str) -> bool:
        with self.lock, self._connect() as conn:
            row = conn.execute(
                "SELECT password_hash FROM owner WHERE id = 1"
            ).fetchone()
        if row is None:
            raise ApiError(409, "setup required")
        try:
            _password_hasher.verify(row["password_hash"], password)
        except (VerifyMismatchError, InvalidHashError):
            return False
        return True

    def create_session(self) -> str:
        token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
        now = datetime.now(timezone.utc)
        expires = now + timedelta(seconds=SESSION_MAX_AGE)
        with self.lock, self._connect() as conn:
            conn.execute(
                "INSERT INTO sessions (token_hash, created_at, expires_at)"
                " VALUES (?, ?, ?)",
                (token_hash, now.isoformat(), expires.isoformat()),
            )
        return token

    def session_valid(self, token: str | None) -> bool:
        if not token:
            return False
        token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
        now = datetime.now(timezone.utc).isoformat()
        with self.lock, self._connect() as conn:
            row = conn.execute(
                "SELECT expires_at FROM sessions WHERE token_hash = ?",
                (token_hash,),
            ).fetchone()
            if row is None:
                return False
            if row["expires_at"] <= now:
                conn.execute(
                    "DELETE FROM sessions WHERE token_hash = ?", (token_hash,)
                )
                return False
        return True

    def delete_session(self, token: str | None) -> None:
        if not token:
            return
        token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
        with self.lock, self._connect() as conn:
            conn.execute(
                "DELETE FROM sessions WHERE token_hash = ?", (token_hash,)
            )

    # -- login rate limiting (failed attempts per IP) ----------------------

    def login_rate_limited(self, ip: str) -> bool:
        now = time.monotonic()
        with self.lock:
            attempts = [
                t
                for t in self._login_failures.get(ip, [])
                if now - t < LOGIN_WINDOW_SECONDS
            ]
            self._login_failures[ip] = attempts
            return len(attempts) >= LOGIN_MAX_FAILURES

    def record_login_failure(self, ip: str) -> None:
        with self.lock:
            self._login_failures.setdefault(ip, []).append(time.monotonic())

    def clear_login_failures(self, ip: str) -> None:
        with self.lock:
            self._login_failures.pop(ip, None)

    # -- calendar / days ---------------------------------------------------

    def get_calendar(self) -> dict:
        with self.lock, self._connect() as conn:
            row = conn.execute("SELECT * FROM calendar WHERE id = 1").fetchone()
        return {
            "title": row["title"],
            "recipient": row["recipient"],
            "start_date": row["start_date"],
            "end_date": row["end_date"],
            "unlock_time": row["unlock_time"],
            "timezone": row["timezone"],
        }

    def update_calendar(self, payload: dict) -> dict:
        if not isinstance(payload, dict):
            raise ApiError(400, "request body must be a JSON object")
        merged = self.get_calendar()
        for field in merged:
            if field in payload:
                merged[field] = payload[field]
        title = require_string(merged["title"], "title", 200)
        recipient = require_string(merged["recipient"], "recipient", 200)
        start = parse_date(merged["start_date"], "start_date")
        end = parse_date(merged["end_date"], "end_date")
        if end < start:
            raise ApiError(400, "end_date must not be before start_date")
        if (end - start).days > 365:
            raise ApiError(400, "calendar range is too large (max 366 days)")
        unlock_time, _ = parse_unlock_time(merged["unlock_time"])
        tz_name = parse_timezone(merged["timezone"])
        calendar = {
            "title": title,
            "recipient": recipient,
            "start_date": start.isoformat(),
            "end_date": end.isoformat(),
            "unlock_time": unlock_time,
            "timezone": tz_name,
        }
        with self.lock, self._connect() as conn:
            conn.execute(
                "UPDATE calendar SET title = ?, recipient = ?, start_date = ?,"
                " end_date = ?, unlock_time = ?, timezone = ? WHERE id = 1",
                (
                    calendar["title"],
                    calendar["recipient"],
                    calendar["start_date"],
                    calendar["end_date"],
                    calendar["unlock_time"],
                    calendar["timezone"],
                ),
            )
        return calendar

    def _day_from_row(self, row: sqlite3.Row) -> dict:
        try:
            blocks = json.loads(row["blocks"])
        except (ValueError, TypeError):
            blocks = []
        return {
            "id": row["id"],
            "date": row["date"],
            "title": row["title"],
            "bonus": bool(row["bonus"]),
            "blocks": blocks,
        }

    def list_days(self) -> list[dict]:
        with self.lock, self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM days ORDER BY date ASC, id ASC"
            ).fetchall()
        return [self._day_from_row(row) for row in rows]

    def get_day(self, day_id: int) -> dict | None:
        with self.lock, self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM days WHERE id = ?", (day_id,)
            ).fetchone()
        return self._day_from_row(row) if row else None

    def create_day(self, payload: dict) -> int:
        day = validate_day_payload(payload)
        with self.lock, self._connect() as conn:
            cursor = conn.execute(
                "INSERT INTO days (date, title, bonus, blocks) VALUES (?, ?, ?, ?)",
                (
                    day["date"],
                    day["title"],
                    1 if day["bonus"] else 0,
                    json.dumps(day["blocks"], ensure_ascii=False),
                ),
            )
            return int(cursor.lastrowid)

    def update_day(self, day_id: int, payload: dict) -> None:
        day = validate_day_payload(payload)
        with self.lock, self._connect() as conn:
            cursor = conn.execute(
                "UPDATE days SET date = ?, title = ?, bonus = ?, blocks = ?"
                " WHERE id = ?",
                (
                    day["date"],
                    day["title"],
                    1 if day["bonus"] else 0,
                    json.dumps(day["blocks"], ensure_ascii=False),
                    day_id,
                ),
            )
            if cursor.rowcount == 0:
                raise ApiError(404, "day not found")

    def delete_day(self, day_id: int) -> None:
        with self.lock, self._connect() as conn:
            cursor = conn.execute("DELETE FROM days WHERE id = ?", (day_id,))
            if cursor.rowcount == 0:
                raise ApiError(404, "day not found")


# --------------------------------------------------------------------------
# Public view helpers
# --------------------------------------------------------------------------


def day_unlocked(day: dict, calendar: dict, now: datetime) -> bool:
    tz = ZoneInfo(calendar["timezone"])
    _, unlock = parse_unlock_time(calendar["unlock_time"])
    unlock_dt = datetime.combine(date.fromisoformat(day["date"]), unlock, tzinfo=tz)
    return now.astimezone(tz) >= unlock_dt


def public_block(block: dict) -> dict:
    """Block as exposed publicly: never includes the riddle answer."""
    return {
        "type": block.get("type"),
        "title": block.get("title", ""),
        "text": block.get("text", ""),
        "url": block.get("url") if block.get("type") == "media" else None,
    }


def public_calendar(app: App) -> dict:
    calendar = app.get_calendar()
    now = datetime.now(timezone.utc)
    days = []
    for day in app.list_days():
        unlocked = day_unlocked(day, calendar, now)
        days.append(
            {
                "id": day["id"],
                "date": day["date"],
                "title": day["title"],
                "bonus": day["bonus"],
                "unlocked": unlocked,
                "blocks": (
                    [public_block(b) for b in day["blocks"]] if unlocked else None
                ),
            }
        )
    return {"calendar": calendar, "server_now": now.isoformat(), "days": days}


# --------------------------------------------------------------------------
# HTTP handler
# --------------------------------------------------------------------------


def make_handler(app: App):
    class Handler(BaseHTTPRequestHandler):
        server_version = "OpenAdvent/1.0"
        protocol_version = "HTTP/1.1"

        # -- plumbing ------------------------------------------------------

        def log_message(self, format, *args):  # noqa: A002 - stdlib name
            pass  # keep stdout/stderr clean; errors surface as responses

        def do_GET(self):
            self._dispatch("GET")

        def do_POST(self):
            self._dispatch("POST")

        def do_PUT(self):
            self._dispatch("PUT")

        def do_DELETE(self):
            self._dispatch("DELETE")

        def do_HEAD(self):
            self._dispatch("HEAD")

        def _send(self, status: int, body: bytes, content_type: str,
                  extra_headers: dict | None = None, head_only: bool = False):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
            if extra_headers:
                for name, value in extra_headers.items():
                    self.send_header(name, value)
            self.end_headers()
            if not head_only and body:
                self.wfile.write(body)

        def _send_json(self, status: int, payload: dict,
                       extra_headers: dict | None = None, head_only: bool = False):
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            headers = {"Cache-Control": "no-store"}
            if extra_headers:
                headers.update(extra_headers)
            self._send(status, body, "application/json; charset=utf-8",
                       headers, head_only=head_only)

        def _read_json_body(self) -> dict:
            length_header = self.headers.get("Content-Length")
            if length_header is None:
                return {}
            try:
                length = int(length_header)
            except ValueError:
                raise ApiError(400, "invalid Content-Length")
            if length < 0:
                raise ApiError(400, "invalid Content-Length")
            if length > MAX_BODY_BYTES:
                raise ApiError(413, "request body too large")
            raw = self.rfile.read(length) if length else b""
            if not raw:
                return {}
            try:
                payload = json.loads(raw.decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                raise ApiError(400, "request body must be valid JSON")
            if not isinstance(payload, dict):
                raise ApiError(400, "request body must be a JSON object")
            return payload

        def _session_token(self) -> str | None:
            cookie_header = self.headers.get("Cookie")
            if not cookie_header:
                return None
            cookie = SimpleCookie()
            try:
                cookie.load(cookie_header)
            except Exception:
                return None
            morsel = cookie.get("session")
            return morsel.value if morsel else None

        def _is_authenticated(self) -> bool:
            return app.session_valid(self._session_token())

        def _require_auth(self) -> None:
            if not self._is_authenticated():
                raise ApiError(401, "authentication required")

        def _cookie_secure(self) -> bool:
            if os.environ.get("COOKIE_SECURE", "").strip().lower() in (
                "1", "true", "yes",
            ):
                return True
            forwarded = self.headers.get("X-Forwarded-Proto", "")
            return forwarded.split(",")[0].strip().lower() == "https"

        def _session_cookie(self, token: str, max_age: int) -> str:
            parts = [
                f"session={token}",
                "Path=/",
                f"Max-Age={max_age}",
                "HttpOnly",
                "SameSite=Strict",
            ]
            if self._cookie_secure():
                parts.append("Secure")
            return "; ".join(parts)

        def _client_ip(self) -> str:
            if os.environ.get("TRUST_PROXY", "").strip().lower() in (
                "1", "true", "yes",
            ):
                forwarded = self.headers.get("X-Forwarded-For", "")
                if forwarded:
                    return forwarded.split(",")[0].strip()
            return self.client_address[0]

        # -- routing -------------------------------------------------------

        def _dispatch(self, method: str):
            head_only = method == "HEAD"
            effective = "GET" if head_only else method
            path = urlparse(self.path).path
            if len(path) > 1:
                path = path.rstrip("/") or "/"
            try:
                self._route(effective, path, head_only)
            except ApiError as exc:
                self._send_json(exc.status, {"error": exc.message},
                                head_only=head_only)
            except BrokenPipeError:
                pass
            except Exception:
                import traceback

                traceback.print_exc(file=sys.stderr)
                try:
                    self._send_json(500, {"error": "internal server error"},
                                    head_only=head_only)
                except Exception:
                    pass

        def _route(self, method: str, path: str, head_only: bool):
            # Static frontend files.
            if method == "GET" and path in STATIC_FILES:
                filename, content_type = STATIC_FILES[path]
                file_path = app.static_dir / filename
                if not file_path.is_file():
                    raise ApiError(404, "not found")
                body = file_path.read_bytes()
                self._send(200, body, content_type,
                           {"Cache-Control": "no-cache"}, head_only=head_only)
                return

            if path == "/healthz":
                if method != "GET":
                    raise ApiError(405, "method not allowed")
                self._send_json(200, {"ok": True}, head_only=head_only)
                return

            if path == "/api/auth":
                if method != "GET":
                    raise ApiError(405, "method not allowed")
                self._send_json(
                    200,
                    {
                        "setup_required": not app.owner_exists(),
                        "authenticated": self._is_authenticated(),
                    },
                    head_only=head_only,
                )
                return

            if path == "/api/setup":
                if method != "POST":
                    raise ApiError(405, "method not allowed")
                payload = self._read_json_body()
                app.setup(payload.get("token"), payload.get("password"))
                self._send_json(200, {"ok": True})
                return

            if path == "/api/login":
                if method != "POST":
                    raise ApiError(405, "method not allowed")
                self._handle_login()
                return

            if path == "/api/logout":
                if method != "POST":
                    raise ApiError(405, "method not allowed")
                self._read_json_body()  # consume body if present
                app.delete_session(self._session_token())
                self._send_json(
                    200,
                    {"ok": True},
                    {"Set-Cookie": self._session_cookie("", 0)},
                )
                return

            if path == "/api/calendar":
                if method != "GET":
                    raise ApiError(405, "method not allowed")
                self._send_json(200, public_calendar(app), head_only=head_only)
                return

            if path == "/api/riddle":
                if method != "POST":
                    raise ApiError(405, "method not allowed")
                self._handle_riddle()
                return

            if path == "/api/admin/state":
                if method != "GET":
                    raise ApiError(405, "method not allowed")
                self._require_auth()
                self._send_json(
                    200,
                    {"calendar": app.get_calendar(), "days": app.list_days()},
                    head_only=head_only,
                )
                return

            if path == "/api/admin/calendar":
                if method != "PUT":
                    raise ApiError(405, "method not allowed")
                self._require_auth()
                payload = self._read_json_body()
                calendar = app.update_calendar(payload)
                self._send_json(200, {"ok": True, "calendar": calendar})
                return

            if path == "/api/admin/days":
                if method != "POST":
                    raise ApiError(405, "method not allowed")
                self._require_auth()
                payload = self._read_json_body()
                day_id = app.create_day(payload)
                self._send_json(201, {"id": day_id})
                return

            day_match = re.match(r"^/api/admin/days/(\d+)$", path)
            if day_match:
                day_id = int(day_match.group(1))
                if method == "PUT":
                    self._require_auth()
                    payload = self._read_json_body()
                    app.update_day(day_id, payload)
                    self._send_json(200, {"ok": True})
                    return
                if method == "DELETE":
                    self._require_auth()
                    app.delete_day(day_id)
                    self._send_json(200, {"ok": True})
                    return
                raise ApiError(405, "method not allowed")

            raise ApiError(404, "not found")

        # -- specific handlers ---------------------------------------------

        def _handle_login(self):
            payload = self._read_json_body()
            password = payload.get("password")
            if not isinstance(password, str) or not password:
                raise ApiError(400, "password is required")
            if len(password) > MAX_PASSWORD_LENGTH:
                raise ApiError(400, "password is too long")
            ip = self._client_ip()
            if app.login_rate_limited(ip):
                raise ApiError(429, "too many login attempts, try again later")
            if not app.verify_password(password):
                app.record_login_failure(ip)
                raise ApiError(401, "invalid password")
            app.clear_login_failures(ip)
            token = app.create_session()
            self._send_json(
                200,
                {"ok": True},
                {"Set-Cookie": self._session_cookie(token, SESSION_MAX_AGE)},
            )

        def _handle_riddle(self):
            payload = self._read_json_body()
            day_id = payload.get("day_id")
            block_index = payload.get("block_index")
            answer = payload.get("answer")
            if not isinstance(day_id, int) or isinstance(day_id, bool):
                raise ApiError(400, "day_id must be an integer")
            if not isinstance(block_index, int) or isinstance(block_index, bool):
                raise ApiError(400, "block_index must be an integer")
            if not isinstance(answer, str):
                raise ApiError(400, "answer must be a string")
            if len(answer) > 500:
                raise ApiError(400, "answer is too long")
            day = app.get_day(day_id)
            if day is None:
                raise ApiError(404, "day not found")
            calendar = app.get_calendar()
            if not day_unlocked(day, calendar, datetime.now(timezone.utc)):
                raise ApiError(403, "day is locked")
            blocks = day["blocks"]
            if block_index < 0 or block_index >= len(blocks):
                raise ApiError(404, "block not found")
            block = blocks[block_index]
            if block.get("type") != "riddle":
                raise ApiError(400, "block is not a riddle")
            expected = block.get("answer")
            correct = bool(expected) and hmac.compare_digest(
                normalize_answer(answer), normalize_answer(expected)
            )
            self._send_json(200, {"correct": correct})

    return Handler


def create_server(
    host: str,
    port: int,
    data_dir: Path | str,
    static_dir: Path | str | None = None,
) -> ThreadingHTTPServer:
    app = App(Path(data_dir), Path(static_dir) if static_dir else None)
    server = ThreadingHTTPServer((host, port), make_handler(app))
    server.daemon_threads = True
    server.app = app  # type: ignore[attr-defined]
    return server


def main() -> None:
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "8090"))
    data_dir = Path(os.environ.get("DATA_DIR", "./data"))
    server = create_server(host, port, data_dir)
    print(f"OpenAdvent listening on {host}:{port} (data dir: {data_dir})",
          flush=True)
    if not server.app.owner_exists():  # type: ignore[attr-defined]
        print(
            "No owner yet. Setup token written to "
            f"{server.app.setup_token_path}",  # type: ignore[attr-defined]
            flush=True,
        )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
