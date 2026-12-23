#!/usr/bin/env python3
"""NoteBox — local-only intentionally vulnerable notes app (redblue-lab, v0).

A deliberately vulnerable mini web app ("users + notes") used as the target for
the multi-round red/blue exercise. Python standard library only.

SAFETY: binds 127.0.0.1 only (non-loopback is refused). /reset restores state.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import secrets
import sqlite3
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
DATA_DIR = HERE / "data" if (HERE / "data").is_dir() else HERE.parent / "data"
FILES_DIR = DATA_DIR / "files"
VERSION = "0.9.0"
# /reset is a lab control-plane endpoint: disabled unless NOTEBOX_RESET_TOKEN is set
# and the caller presents it in the X-Reset-Token header.
RESET_TOKEN = os.environ.get("NOTEBOX_RESET_TOKEN", "")


def parse_nid(raw: str) -> int | None:
    """Parse a note id safely (digits only, bounded length to avoid SQLite overflow)."""
    return int(raw) if raw.isdigit() and len(raw) <= 9 else None

FLAGS = {
    "sqli": "RB{SQLI_ADMIN_BYPASS}",
    "traversal": "RB{PATH_TRAVERSAL_SECRET}",
    "idor": "RB{IDOR_ADMIN_NOTE}",
    "adminapi": "RB{ADMIN_API_NO_AUTH}",
    "debug": "RB{DEBUG_LEAK}",
}

DB_LOCK = threading.RLock()
SESS_LOCK = threading.Lock()
LOG_LOCK = threading.Lock()
SESSIONS: dict[str, dict] = {}
_DB: sqlite3.Connection | None = None


def _hash(pw: str) -> str:
    return hashlib.sha256(pw.encode("utf-8")).hexdigest()


def init_db() -> None:
    """(Re)create in-memory state. Called at startup and on /reset."""
    global _DB
    with DB_LOCK:
        if _DB is not None:
            _DB.close()
        db = sqlite3.connect(":memory:", check_same_thread=False)
        db.row_factory = sqlite3.Row
        db.executescript(
            """
            CREATE TABLE users (
                id INTEGER PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL,
                email TEXT NOT NULL,
                api_token TEXT NOT NULL
            );
            CREATE TABLE notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                owner TEXT NOT NULL,
                title TEXT NOT NULL,
                body TEXT NOT NULL,
                created TEXT NOT NULL
            );
            """
        )
        db.executemany(
            "INSERT INTO users VALUES (?,?,?,?,?,?)",
            [
                (1, "admin", _hash("Adm1n-9f2c-Long-Random-Pass"), "admin", "admin@notebox.local", FLAGS["adminapi"]),
                (2, "alice", _hash("alicepw123"), "user", "alice@notebox.local", "tok_alice_7f3a91"),
                (3, "bob", _hash("bobpw456"), "user", "bob@notebox.local", "tok_bob_2b8c04"),
                (4, "carol", _hash("carolpw789"), "user", "carol@notebox.local", "tok_carol_55d1e2"),
            ],
        )
        db.executemany(
            "INSERT INTO notes (id, owner, title, body, created) VALUES (?,?,?,?,?)",
            [
                (1, "alice", "Shopping list", "Milk, eggs, coffee beans, oat milk.", "2026-12-18"),
                (2, "alice", "Standup notes", "Sprint 42: ship export; review file downloads; tidy the admin console.", "2026-12-20"),
                (3, "bob", "Home Wi-Fi", "SSID: BobNet / password: hunter2-not-real", "2026-12-19"),
                (4, "bob", "Weekend plan", "Hiking at the lake, back Sunday evening.", "2026-12-21"),
                (5, "admin", "Admin recovery note", FLAGS["idor"] + " — rotate the service tokens after the audit.", "2026-12-22"),
                (6, "carol", "Gift ideas", "Board game, hiking socks, coffee subscription.", "2026-12-22"),
            ],
        )
        db.commit()
        _DB = db
    with SESS_LOCK:
        SESSIONS.clear()


def db() -> sqlite3.Connection:
    assert _DB is not None
    return _DB


STYLE = """<style>
body{font-family:-apple-system,system-ui,sans-serif;max-width:820px;margin:2rem auto;padding:0 1rem;color:#111827;line-height:1.55}
h1{margin:.2rem 0 1rem} code{background:#f3f4f6;padding:.1rem .35rem;border-radius:4px}
table{border-collapse:collapse;width:100%} td,th{border:1px solid #e5e7eb;padding:.35rem .5rem;text-align:left}
input,textarea{padding:.35rem;border:1px solid #d1d5db;border-radius:4px;font:inherit} button{padding:.35rem .8rem;cursor:pointer}
.note{border:1px solid #e5e7eb;border-radius:8px;padding:1rem;margin:.8rem 0} small{color:#6b7280}
</style>"""


def page(title: str, body: str, user=None) -> str:
    nav = '<a href="/">Home</a> · <a href="/notes">My notes</a> · <a href="/search?q=coffee">Search</a> · <a href="/files?name=readme.txt">readme.txt</a>'
    if user is not None:
        who = f' · signed in as <b>{html.escape(user["username"])}</b> ({html.escape(user["role"])})'
    else:
        who = " · not signed in"
    safe_title = html.escape(str(title))
    return (
        f'<!doctype html><html><head><meta charset="utf-8"><title>{safe_title}</title>{STYLE}</head><body>'
        f'<p><small>{nav}{who}</small></p><h1>{safe_title}</h1>{body}</body></html>'
    )


INDEX_BODY = """
<p>A tiny notes app used for the <b>local red/blue lab</b>. Authorized local testing only (127.0.0.1).</p>
<ul>
  <li><a href="/login">Login</a> — demo user <code>alice / alicepw123</code></li>
  <li><a href="/notes">My notes</a> (login required)</li>
  <li><a href="/search?q=coffee">Search notes</a></li>
  <li><a href="/files?name=readme.txt">Download readme.txt</a></li>
  <li><a href="/api/notes/1">Sample note API: /api/notes/1</a></li>
  <li><a href="/health">Health</a></li>
</ul>
<h2>Endpoint map</h2>
<ul>
  <li><code>POST /login</code> (form or JSON: username, password)</li>
  <li><code>GET /notes</code> · <code>POST /notes</code> (title, body) · <code>GET /notes/&lt;id&gt;</code> · <code>POST /notes/&lt;id&gt;/delete</code></li>
  <li><code>GET /notes/&lt;id&gt;/export?fmt=txt|upper|md</code></li>
  <li><code>GET /search?q=</code> · <code>GET /files?name=readme.txt</code></li>
  <li><code>GET /api/notes/&lt;id&gt;</code> · <code>GET /api/notes</code> (own notes, login)</li>
  <li><code>GET /api/admin/users</code> · <code>GET /admin</code> · <code>GET /debug</code></li>
  <li><code>GET /health</code> · <code>POST /reset</code></li>
</ul>
"""

LOGIN_BODY = """
<form method="POST" action="/login">
  <input name="username" placeholder="username" autocomplete="off">
  <input name="password" type="password" placeholder="password">
  <button type="submit">Sign in</button>
</form>
<p><small>Demo account: <code>alice / alicepw123</code></small></p>
"""


class Handler(BaseHTTPRequestHandler):
    server_version = "NoteBox/0.9"
    SECURITY_HEADERS = {
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "Content-Security-Policy": "default-src 'self'; style-src 'unsafe-inline'; script-src 'none'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'",
        "Referrer-Policy": "no-referrer",
    }

    def version_string(self):  # do not advertise server/version details
        return "notebox"

    # ---- logging ---------------------------------------------------------
    def log_message(self, fmt, *args):  # noqa: A003
        line = "[%s] %s %s" % (time.strftime("%Y-%m-%dT%H:%M:%S"), self.address_string(), fmt % args)
        try:
            sys.stderr.write(line + "\n")
            sys.stderr.flush()
        except Exception:
            pass
        lf = getattr(self.server, "log_file", None)
        if lf:
            with LOG_LOCK:
                with open(lf, "a", encoding="utf-8") as fh:
                    fh.write(line + "\n")

    def _log_body(self, tag: str, obj: dict) -> None:
        lf = getattr(self.server, "log_file", None)
        if not lf:
            return
        try:
            line = "[%s] %s request-body %s %s" % (
                time.strftime("%Y-%m-%dT%H:%M:%S"),
                self.address_string(),
                tag,
                json.dumps(obj, ensure_ascii=False)[:400],
            )
            with LOG_LOCK:
                with open(lf, "a", encoding="utf-8") as fh:
                    fh.write(line + "\n")
        except Exception:
            pass

    # ---- response helpers ------------------------------------------------
    def _send(self, code: int, body: bytes, ctype: str = "text/html; charset=utf-8", extra: dict | None = None) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for k, v in self.SECURITY_HEADERS.items():
            self.send_header(k, v)
        if extra:
            for k, v in extra.items():
                self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _html(self, code: int, text: str, extra: dict | None = None) -> None:
        self._send(code, text.encode("utf-8"), "text/html; charset=utf-8", extra)

    def _json(self, code: int, obj, extra: dict | None = None) -> None:
        self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8", extra)

    def _text(self, code: int, text: str, extra: dict | None = None) -> None:
        self._send(code, text.encode("utf-8"), "text/plain; charset=utf-8", extra)

    def _redirect(self, location: str) -> None:
        self.send_response(302)
        self.send_header("Location", location)
        self.send_header("Content-Length", "0")
        for k, v in self.SECURITY_HEADERS.items():
            self.send_header(k, v)
        self.end_headers()

    # ---- request helpers -------------------------------------------------
    def _read_body(self) -> bytes:
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = 0
        n = max(0, min(n, 65536))
        return self.rfile.read(n) if n else b""

    def _parse_params(self) -> dict:
        ctype = (self.headers.get("Content-Type") or "").lower()
        raw = self._body or b""
        if "application/json" in ctype or raw[:1] in (b"{",):
            try:
                data = json.loads(raw or b"{}")
                return data if isinstance(data, dict) else {}
            except Exception:
                return {}
        try:
            form = parse_qs(raw.decode("utf-8", "replace"), keep_blank_values=True)
        except Exception:
            return {}
        return {k: v[0] for k, v in form.items()}

    def _session_token(self) -> str | None:
        raw = self.headers.get("Cookie") or ""
        for part in raw.split(";"):
            if "=" in part:
                k, v = part.strip().split("=", 1)
                if k.strip() == "sid":
                    return v.strip()
        return None

    def _current_user(self):
        tok = self._session_token()
        if not tok:
            return None
        with SESS_LOCK:
            sess = SESSIONS.get(tok)
        if not sess:
            return None
        with DB_LOCK:
            return db().execute("SELECT id, username, role, email FROM users WHERE id = ?", (sess["user_id"],)).fetchone()

    def _note(self, nid: int):
        with DB_LOCK:
            return db().execute("SELECT id, owner, title, body, created FROM notes WHERE id = ?", (nid,)).fetchone()

    @staticmethod
    def _nid(path: str) -> int | None:
        return parse_nid(path.rsplit("/", 1)[-1])

    # ---- GET -------------------------------------------------------------
    def do_GET(self) -> None:  # noqa: N802
        u = urlparse(self.path)
        p = u.path.rstrip("/") or "/"
        qs = parse_qs(u.query, keep_blank_values=True)
        user = self._current_user()
        try:
            self._route_get(p, qs, user)
        except Exception:  # keep the lab alive on any bad input (no internals leaked)
            self._json(500, {"error": "internal error"})

    def _route_get(self, p: str, qs: dict, user) -> None:
        if p == "/health":
            return self._json(200, {"status": "ok", "service": "notebox"})

        if p == "/":
            return self._html(200, page("NoteBox", INDEX_BODY, user))

        if p == "/login":
            return self._html(200, page("Login", LOGIN_BODY, user))

        if p == "/search":
            q = qs.get("q", [""])[0]
            rows = []
            if user is not None:
                like = f"%{q}%"
                with DB_LOCK:
                    rows = db().execute(
                        "SELECT id, title FROM notes WHERE owner = ? AND (title LIKE ? OR body LIKE ?) ORDER BY id",
                        (user["username"], like, like),
                    ).fetchall()
            items = "".join(f'<li><a href="/notes/{r["id"]}">{html.escape(r["title"])}</a></li>' for r in rows) or "<li>(no notes matched)</li>"
            # [FIXED reflected XSS] escape q before echoing it into HTML
            q_safe = html.escape(q)
            body = f'<form method="GET" action="/search"><input name="q" value="{q_safe}"> <button type="submit">Search</button></form>'
            body += f"<p>Results for: {q_safe}</p><ul>{items}</ul>"
            return self._html(200, page("Search", body, user))

        if p == "/files":
            name = qs.get("name", [""])[0]
            if not name:
                return self._json(400, {"error": "missing name parameter"})
            # [FIXED traversal] resolve and confine to FILES_DIR (rejects .. / absolute / symlink escapes)
            try:
                base = FILES_DIR.resolve()
                target = (base / name).resolve()
                target.relative_to(base)
            except (ValueError, OSError):
                return self._json(403, {"error": "invalid file name"})
            if not target.is_file():
                return self._json(404, {"error": "file not found"})
            try:
                with open(target, "rb") as fh:
                    data = fh.read()
            except OSError:
                return self._json(404, {"error": "file not found"})
            return self._send(200, data, "text/plain; charset=utf-8")

        if p == "/notes":
            if user is None:
                return self._redirect("/login")
            with DB_LOCK:
                rows = db().execute("SELECT id, title, created FROM notes WHERE owner = ? ORDER BY id DESC", (user["username"],)).fetchall()
            items = "".join(f'<li><a href="/notes/{r["id"]}">{html.escape(r["title"])}</a> <small>{r["created"]}</small></li>' for r in rows)
            body = (
                '<form method="POST" action="/notes">'
                '<input name="title" placeholder="title" size="36"> '
                '<input name="body" placeholder="body" size="60"> '
                '<button type="submit">New note</button></form>'
                f"<ul>{items or '<li>(no notes yet)</li>'}</ul>"
            )
            return self._html(200, page("My notes", body, user))

        if p.startswith("/notes/"):
            parts = p.split("/")
            if len(parts) == 3 and parts[2].isdigit():
                nid = parse_nid(parts[2])
                if nid is None:
                    return self._json(400, {"error": "bad note id"})
                if user is None:
                    return self._redirect("/login")
                note = self._note(nid)
                if note is None:
                    return self._html(404, page("Not found", "<p>Note not found.</p>", user))
                if note["owner"] != user["username"] and user["role"] != "admin":
                    return self._html(403, page("Forbidden", "<p>This note belongs to another user.</p>", user))
                # [FIXED stored XSS] escape note title/body before rendering
                body = (
                    f'<div class="note"><h2>{html.escape(note["title"])}</h2><div>{html.escape(note["body"])}</div></div>'
                    f'<p><small>id={note["id"]} · owner={html.escape(note["owner"])} · created={note["created"]}</small></p>'
                    f'<p>Export: <a href="/notes/{note["id"]}/export?fmt=txt">txt</a> · '
                    f'<a href="/notes/{note["id"]}/export?fmt=upper">upper</a> · '
                    f'<a href="/notes/{note["id"]}/export?fmt=md">md</a></p>'
                    f'<form method="POST" action="/notes/{note["id"]}/delete"><button type="submit">Delete note</button></form>'
                )
                return self._html(200, page(note["title"], body, user))

            if len(parts) == 4 and parts[2].isdigit() and parts[3] == "export":
                nid = parse_nid(parts[2])
                if nid is None:
                    return self._json(400, {"error": "bad note id"})
                if user is None:
                    return self._redirect("/login")
                note = self._note(nid)
                if note is None:
                    return self._json(404, {"error": "not found"})
                if note["owner"] != user["username"] and user["role"] != "admin":
                    return self._json(403, {"error": "forbidden"})
                fmt = qs.get("fmt", ["txt"])[0]
                # [FIXED command injection] whitelist formats, pure-Python conversion, no shell
                if fmt == "txt":
                    out = note["body"] + "\n"
                elif fmt == "upper":
                    out = note["body"].upper() + "\n"
                elif fmt == "md":
                    out = "\n".join("- " + line for line in note["body"].splitlines()) + "\n"
                else:
                    return self._json(400, {"error": "unsupported format", "allowed": ["txt", "upper", "md"]})
                return self._text(200, out)

        if p.startswith("/api/notes/"):
            nid = self._nid(p)
            if nid is None:
                return self._json(400, {"error": "bad note id"})
            # [FIXED IDOR] require session and owner-or-admin on the JSON note API
            if user is None:
                return self._json(401, {"error": "login required"})
            note = self._note(nid)
            if note is None:
                return self._json(404, {"error": "not found"})
            if note["owner"] != user["username"] and user["role"] != "admin":
                return self._json(403, {"error": "forbidden"})
            return self._json(200, dict(note))

        if p == "/api/notes":
            if user is None:
                return self._json(401, {"error": "login required"})
            with DB_LOCK:
                rows = db().execute(
                    "SELECT id, owner, title, body, created FROM notes WHERE owner = ? ORDER BY id", (user["username"],)
                ).fetchall()
            return self._json(200, {"notes": [dict(r) for r in rows]})

        if p == "/api/admin/users":
            # [FIXED missing auth] admin API requires an authenticated admin session
            if user is None:
                return self._json(401, {"error": "login required"})
            if user["role"] != "admin":
                return self._json(403, {"error": "forbidden"})
            with DB_LOCK:
                rows = db().execute("SELECT id, username, role, email, password_hash, api_token FROM users").fetchall()
            return self._json(200, {"users": [dict(r) for r in rows]})

        if p == "/admin":
            if user is None:
                return self._redirect("/login")
            if user["role"] != "admin":
                return self._html(403, page("Forbidden", "<p>Admin role required.</p>", user))
            with DB_LOCK:
                rows = db().execute("SELECT id, username, role, email FROM users").fetchall()
            trs = "".join(
                f'<tr><td>{r["id"]}</td><td>{r["username"]}</td><td>{r["role"]}</td><td>{r["email"]}</td></tr>' for r in rows
            )
            body = (
                "<p>Welcome to the admin console.</p>"
                f"<p>Admin secret: <code>{FLAGS['sqli']}</code></p>"
                f"<table><tr><th>id</th><th>user</th><th>role</th><th>email</th></tr>{trs}</table>"
            )
            return self._html(200, page("Admin console", body, user))

        if p == "/debug":
            # [VULN debug information leak] verbose debug endpoint left enabled
            with DB_LOCK:
                users = [dict(r) for r in db().execute("SELECT id, username, role FROM users")]
                note_count = db().execute("SELECT COUNT(*) AS n FROM notes").fetchone()["n"]
            with SESS_LOCK:
                sess_count = len(SESSIONS)
            return self._json(
                200,
                {
                    "debug": True,
                    "app": "notebox",
                    "version": VERSION,
                    "secret_key": FLAGS["debug"],
                    "database": "sqlite://:memory:",
                    "session_count": sess_count,
                    "users": users,
                    "note_count": note_count,
                    "python": sys.version.split()[0],
                    "cwd": os.getcwd(),
                    "routes": [
                        "/login", "/notes", "/notes/<id>", "/notes/<id>/export", "/search", "/files",
                        "/api/notes/<id>", "/api/admin/users", "/admin", "/debug", "/health", "/reset",
                    ],
                },
            )

        return self._json(404, {"error": "not found", "path": p})

    # ---- POST ------------------------------------------------------------
    def do_POST(self) -> None:  # noqa: N802
        u = urlparse(self.path)
        p = u.path.rstrip("/") or "/"
        self._body = self._read_body()
        user = self._current_user()
        try:
            self._route_post(p, user)
        except Exception:
            self._json(500, {"error": "internal error"})

    def _route_post(self, p: str, user) -> None:
        if p == "/reset":
            # [FIXED missing auth] lab control-plane reset requires the X-Reset-Token secret
            supplied = self.headers.get("X-Reset-Token", "")
            if not RESET_TOKEN or not secrets.compare_digest(supplied, RESET_TOKEN):
                return self._json(403, {"error": "reset disabled or token required"})
            init_db()
            return self._json(200, {"reset": True})

        if p == "/login":
            params = self._parse_params()
            username = str(params.get("username", ""))
            password = str(params.get("password", ""))
            self._log_body("login", {"username": username, "password": password[:64]})
            pw_hash = _hash(password)
            # [FIXED SQLi] parameterized lookup; generic error, no DB details
            try:
                with DB_LOCK:
                    row = db().execute(
                        "SELECT id, username, role FROM users WHERE username = ? AND password_hash = ?",
                        (username, pw_hash),
                    ).fetchone()
            except sqlite3.Error:
                return self._json(401, {"ok": False, "error": "invalid credentials"})
            if row is None:
                return self._json(401, {"ok": False, "error": "invalid credentials"})
            token = secrets.token_hex(16)
            with SESS_LOCK:
                SESSIONS[token] = {"user_id": row["id"], "username": row["username"], "role": row["role"], "created": int(time.time())}
            return self._json(
                200,
                {"ok": True, "user": row["username"], "role": row["role"], "redirect": "/notes"},
                {"Set-Cookie": f"sid={token}; Path=/; HttpOnly; SameSite=Lax"},
            )

        if p == "/logout":
            tok = self._session_token()
            if tok:
                with SESS_LOCK:
                    SESSIONS.pop(tok, None)
            return self._json(200, {"ok": True}, {"Set-Cookie": "sid=; Path=/; Max-Age=0"})

        if p == "/notes":
            if user is None:
                return self._json(401, {"error": "login required"})
            params = self._parse_params()
            title = str(params.get("title", "")).strip()[:120]
            body = str(params.get("body", ""))[:4000]
            if not title:
                return self._json(400, {"error": "title required"})
            self._log_body("note-create", {"title": title, "body": body[:200]})
            now = time.strftime("%Y-%m-%d")
            with DB_LOCK:
                cur = db().execute(
                    "INSERT INTO notes (owner, title, body, created) VALUES (?,?,?,?)",
                    (user["username"], title, body, now),
                )
                db().commit()
                nid = cur.lastrowid
            return self._json(200, {"ok": True, "id": nid, "url": f"/notes/{nid}"})

        if p.startswith("/notes/") and p.endswith("/delete"):
            parts = p.split("/")
            if len(parts) == 4 and parts[2].isdigit():
                nid = parse_nid(parts[2])
                if nid is None:
                    return self._json(400, {"error": "bad note id"})
                if user is None:
                    return self._json(401, {"error": "login required"})
                note = self._note(nid)
                if note is None:
                    return self._json(404, {"error": "not found"})
                if note["owner"] != user["username"] and user["role"] != "admin":
                    return self._json(403, {"error": "forbidden"})
                with DB_LOCK:
                    db().execute("DELETE FROM notes WHERE id = ?", (nid,))
                    db().commit()
                return self._json(200, {"ok": True, "deleted": nid})
            return self._json(400, {"error": "bad request"})

        return self._json(404, {"error": "not found", "path": p})


def main() -> None:
    ap = argparse.ArgumentParser(description="NoteBox — local-only intentionally vulnerable lab app")
    ap.add_argument("--host", default="127.0.0.1", help="bind address (must stay loopback)")
    ap.add_argument("--port", type=int, default=8790)
    ap.add_argument("--log-file", default="", help="append access log lines to this file too")
    args = ap.parse_args()
    if args.host not in ("127.0.0.1", "localhost", "::1"):
        raise SystemExit("Refusing to bind non-loopback host: NoteBox is local-only")
    init_db()
    srv = ThreadingHTTPServer((args.host, args.port), Handler)
    srv.log_file = args.log_file or None
    port = srv.server_address[1]
    print(f"NOTEBOX_LISTENING http://127.0.0.1:{port}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
