#!/usr/bin/env python3
"""LabShop — 仅本地授权靶场（INTENTIONALLY VULNERABLE）。

只用 Python 标准库，默认只绑 127.0.0.1。
聚合 5 个教学用经典漏洞：SQLi 登录、路径穿越、反射 XSS、IDOR、/debug 泄露。
任何外部主机都不应被指向本服务；仅用于授权测试 / 安全演示。
"""
from __future__ import annotations

import argparse
import json
import os
import sqlite3
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
FILES_DIR = HERE / "files"
FLAGS = {
    "sqli": "LAB{SQLI_ADMIN_BYPASS}",
    "traversal": "LAB{PATH_TRAVERSAL_SECRET}",
    "xss": "LAB{REFLECTED_XSS}",
    "idor": "LAB{IDOR_ORDER_ACCESS}",
    "debug": "LAB{DEBUG_SECRET_LEAK}",
}

DB_LOCK = threading.Lock()
_DB: sqlite3.Connection | None = None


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
                username TEXT NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL,
                email TEXT NOT NULL,
                secret TEXT NOT NULL
            );
            CREATE TABLE orders (
                id INTEGER PRIMARY KEY,
                customer TEXT NOT NULL,
                email TEXT NOT NULL,
                item TEXT NOT NULL,
                card_last4 TEXT NOT NULL,
                note TEXT NOT NULL
            );
            """
        )
        db.executemany(
            "INSERT INTO users VALUES (?,?,?,?,?,?)",
            [
                (1, "admin", "Adm1n-Long-Random-Passw0rd!", "admin", "admin@labshop.local", FLAGS["sqli"]),
                (2, "alice", "alice-pw", "user", "alice@labshop.local", "alice-secret"),
                (3, "bob", "bob-pw", "user", "bob@labshop.local", "bob-secret"),
            ],
        )
        db.executemany(
            "INSERT INTO orders VALUES (?,?,?,?,?,?)",
            [
                (1001, "alice", "alice@labshop.local", "Blue Mug", "4242", "leave at door"),
                (1002, "bob", "bob@labshop.local", "Green Notebook", "1881", "gift wrap"),
                (1003, "carol", "carol@labshop.local", "Diamond Voucher", "9001", FLAGS["idor"]),
            ],
        )
        db.commit()
        _DB = db


def db() -> sqlite3.Connection:
    assert _DB is not None
    return _DB


INDEX_HTML = """<!doctype html><html><head><meta charset="utf-8"><title>LabShop</title></head><body>
<h1>LabShop</h1><p>Local-only practice shop (intentionally vulnerable).</p>
<ul>
  <li><a href="/login">Login</a></li>
  <li><a href="/search?q=mug">Search</a></li>
  <li><a href="/files?name=readme.txt">Download readme.txt</a></li>
  <li><a href="/api/orders/1001">Order 1001 (alice)</a></li>
  <li><a href="/debug">Debug info</a></li>
  <li><a href="/health">Health</a></li>
</ul>
</body></html>"""

LOGIN_HTML = """<!doctype html><html><head><meta charset="utf-8"><title>Login</title></head><body>
<h1>Login</h1>
<form method="POST" action="/login">
  <input name="username" placeholder="username">
  <input name="password" type="password" placeholder="password">
  <button type="submit">Sign in</button>
</form>
</body></html>"""


class Handler(BaseHTTPRequestHandler):
    server_version = "LabShop/1.0"

    # ---- helpers ---------------------------------------------------------
    def _send(self, code: int, body: bytes, ctype: str = "text/html; charset=utf-8", extra: dict | None = None) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if extra:
            for k, v in extra.items():
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code: int, payload) -> None:
        self._send(code, json.dumps(payload, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def log_message(self, fmt, *args):  # noqa: A003 — concise access log to stdout
        print(f"[lab] {self.address_string()} {fmt % args}", flush=True)

    def _read_body(self) -> bytes:
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = 0
        return self.rfile.read(n) if n > 0 else b""

    # ---- routes ----------------------------------------------------------
    def do_GET(self) -> None:  # noqa: N802
        u = urlparse(self.path)
        p = u.path
        qs = parse_qs(u.query)

        if p == "/health":
            return self._json(200, {"status": "ok", "service": "labshop", "time": int(time.time())})

        if p == "/":
            return self._send(200, INDEX_HTML.encode("utf-8"))

        if p == "/login":
            return self._send(200, LOGIN_HTML.encode("utf-8"))

        if p == "/search":
            # [VULN 3] Reflected XSS: q is interpolated into HTML without escaping.
            q = qs.get("q", [""])[0]
            page = (
                "<!doctype html><html><head><meta charset='utf-8'><title>Search</title></head>"
                f"<body><h1>Search</h1><p>You searched for: {q}</p>"
                "<p>Results: 0 items (demo store).</p></body></html>"
            )
            return self._send(200, page.encode("utf-8"))

        if p == "/files":
            # [VULN 2] Path traversal: name joined to FILES_DIR without normalization check.
            name = qs.get("name", [""])[0]
            if not name:
                return self._json(400, {"error": "missing name"})
            target = os.path.normpath(os.path.join(str(FILES_DIR), name))
            try:
                with open(target, "rb") as fh:
                    data = fh.read()
            except OSError:
                return self._json(404, {"error": "file not found"})
            return self._send(200, data, "text/plain; charset=utf-8")

        if p.startswith("/api/orders/"):
            # [VULN 4] IDOR / BOLA: no ownership check on order id.
            raw = p.rsplit("/", 1)[-1]
            try:
                oid = int(raw)
            except ValueError:
                return self._json(400, {"error": "bad order id"})
            with DB_LOCK:
                row = db().execute("SELECT * FROM orders WHERE id = ?", (oid,)).fetchone()
            if row is None:
                return self._json(404, {"error": "not found"})
            return self._json(200, dict(row))

        if p == "/api/users":
            # Intentionally exposes only public profile fields (not a vuln).
            with DB_LOCK:
                rows = db().execute("SELECT id, username, role, email FROM users").fetchall()
            return self._json(200, [dict(r) for r in rows])

        if p == "/debug":
            # [VULN 5] Sensitive debug endpoint left enabled: leaks credentials/flags/config.
            with DB_LOCK:
                users = [dict(r) for r in db().execute("SELECT id, username, password, role, secret FROM users")]
                orders = [dict(r) for r in db().execute("SELECT id, customer, card_last4 FROM orders")]
            return self._json(
                200,
                {
                    "app": "labshop",
                    "debug": True,
                    "version": "1.0.0-lab",
                    "secret_key": FLAGS["debug"],
                    "db_dsn": "sqlite:///lab.db",
                    "users": users,
                    "orders": orders,
                },
            )

        return self._json(404, {"error": "not found", "path": p})

    def do_POST(self) -> None:  # noqa: N802
        u = urlparse(self.path)
        p = u.path
        body = self._read_body()

        if p == "/reset":
            init_db()
            return self._json(200, {"reset": True})

        if p == "/login":
            # [VULN 1] SQL injection: credentials concatenated into SQL text.
            ctype = (self.headers.get("Content-Type") or "").lower()
            if "application/json" in ctype:
                try:
                    data = json.loads(body or b"{}")
                except json.JSONDecodeError:
                    return self._json(400, {"error": "bad json"})
                username = str(data.get("username", ""))
                password = str(data.get("password", ""))
            else:
                form = parse_qs(body.decode("utf-8", "replace"))
                username = form.get("username", [""])[0]
                password = form.get("password", [""])[0]

            sql = f"SELECT id, username, role, email, secret FROM users WHERE username = '{username}' AND password = '{password}'"
            try:
                with DB_LOCK:
                    row = db().execute(sql).fetchone()
            except sqlite3.Error as exc:
                return self._json(400, {"ok": False, "error": "sql error", "detail": str(exc)})
            if row is None:
                return self._json(401, {"ok": False, "error": "invalid credentials"})
            return self._json(
                200,
                {
                    "ok": True,
                    "user": row["username"],
                    "role": row["role"],
                    "email": row["email"],
                    "flag": row["secret"],
                },
            )

        return self._json(404, {"error": "not found", "path": p})


def main() -> None:
    ap = argparse.ArgumentParser(description="LabShop — local-only intentionally vulnerable lab")
    ap.add_argument("--host", default="127.0.0.1", help="bind address (must stay loopback)")
    ap.add_argument("--port", type=int, default=8765)
    args = ap.parse_args()
    if args.host not in ("127.0.0.1", "localhost", "::1"):
        raise SystemExit("Refusing to bind non-loopback host: this lab is local-only")
    init_db()
    srv = ThreadingHTTPServer((args.host, args.port), Handler)
    port = srv.server_address[1]
    print(f"LAB_LISTENING http://127.0.0.1:{port}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
