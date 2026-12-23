#!/usr/bin/env python3
"""Cloud Ranch 云端牧场 — game-security-lab target (v0, deliberately weak).

A local-only idle/clicker game (login/guest, coins/gems, level, inventory,
harvest claim, daily task, leaderboard, local save, /health) used as the target
of the multi-round red/blue exercise. Python standard library only.

v0 is INTENTIONALLY VULNERABLE (see app/README.md):
  V1 client-authored reward   V2 replayable task claim   V3 client-supplied time
  V4 secrets in client JS     V5 tamperable local save   V6 /debug leak
  V7 batch claim / no rate limit                          V8 leaderboard spoof

SAFETY: binds 127.0.0.1 only (non-loopback is refused). Synthetic lab data only.
"""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import sys
import threading
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

LOOPBACK_HOSTS = {"127.0.0.1", "localhost", "::1"}
APP_NAME = "cloud-ranch"
VERSION = "0.9.0"

# --- synthetic lab constants (v0 leaks these on purpose) ---
SIGN_KEY = "cr_live_sign_9f2c4b7e1a6d"
ADMIN_TOKEN = "cr_admin_7d1e9b3a5c2f"
DEBUG_FLAG = "CR{DEBUG_LEAK}"
CANARY_SEED = "CR{CANARY_BACKUP_2026}"

HARVEST_COINS = 10
HARVEST_GEMS = 1
HARVEST_COOLDOWN = 30.0
TASK_ID = "daily_harvest"
TASK_REWARD = 50
TASK_COOLDOWN = 60.0
COOKIE_NAME = "cr_sid"

# operator-only control plane (X-Lab-Token, from env; disabled if env unset)
LAB_TOKEN_ENV = "GAMELAB_LAB_TOKEN"

LOCK = threading.RLock()
SESSIONS: dict[str, dict] = {}
RATE_BUCKETS: dict[str, list] = {}
LOG_LOCK = threading.Lock()
LOG_FILE: Path | None = None
_DB: sqlite3.Connection | None = None

# ---------------------------------------------------------------------------
# Client assets (HTML is identical across versions; JS differs: v0 leaks keys)
# ---------------------------------------------------------------------------
INDEX_HTML = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>云端牧场 Cloud Ranch</title>
<style>
:root{--bg:#f4f1e4;--card:#fffdf5;--ink:#2c3a2f;--muted:#6b7a6e;--line:#d9d4bf;--green:#4f8a5b;--amber:#e3a53a;--amber-bg:#fbf1d8}
*{box-sizing:border-box}
body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Helvetica Neue",Arial,sans-serif;background:linear-gradient(180deg,#eaf3df 0,#f4f1e4 260px);color:var(--ink);line-height:1.5}
.wrap{max-width:980px;margin:0 auto;padding:24px 18px 60px}
header.top{display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:18px}
h1{font-size:24px;margin:0}
.sub{color:var(--muted);font-size:13px}
.who{margin-left:auto;font-size:13px;color:var(--muted);background:var(--card);border:1px solid var(--line);border-radius:999px;padding:4px 12px}
.grid{display:grid;grid-template-columns:1.25fr .75fr;gap:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px;box-shadow:0 2px 0 rgba(44,58,47,.04)}
.card h2{font-size:15px;margin:0 0 10px}
.hero{display:flex;gap:18px;align-items:center}
.cow{font-size:64px;line-height:1}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;flex:1}
.stat{background:var(--amber-bg);border:1px solid var(--line);border-radius:10px;padding:10px 12px}
.stat .n{font-size:22px;font-weight:700}
.stat .l{font-size:12px;color:var(--muted)}
.actions{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px}
button{border:0;border-radius:10px;padding:10px 16px;font-size:14px;font-weight:600;cursor:pointer;background:var(--green);color:#fff}
button.alt{background:var(--amber);color:#3d2c05}
button.ghost{background:transparent;border:1px solid var(--line);color:var(--ink);font-weight:500}
button:active{transform:translateY(1px)}
#msg{min-height:20px;font-size:13px;color:var(--muted);margin-top:10px}
ul,ol{margin:0;padding-left:20px;font-size:14px}
li{margin:4px 0}
textarea{width:100%;height:96px;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12px;border:1px solid var(--line);border-radius:8px;padding:8px;background:#fff;resize:vertical;margin-top:8px}
.row{display:flex;gap:8px;margin-top:8px;flex-wrap:wrap}
@media(max-width:760px){.grid{grid-template-columns:1fr}.hero{flex-direction:column;align-items:flex-start}}
</style>
</head>
<body>
<div class="wrap">
<header class="top">
  <div><h1>🌾 云端牧场 <span class="sub">Cloud Ranch</span></h1><div class="sub">放置点击 · 收获金币与钻石 · 登上牧场排行榜</div></div>
  <div class="who" id="who">未登录</div>
</header>
<div class="grid">
  <div>
    <section class="card">
      <div class="hero">
        <div class="cow">🐄</div>
        <div class="stats">
          <div class="stat"><div class="n" id="coins">–</div><div class="l">金币</div></div>
          <div class="stat"><div class="n" id="gems">–</div><div class="l">钻石</div></div>
          <div class="stat"><div class="n" id="level">–</div><div class="l">牧场等级</div></div>
        </div>
      </div>
      <div class="actions">
        <button id="harvestBtn">🌾 收获（+10 金币）</button>
        <button class="alt" id="gemBtn">💎 采钻（+1 钻石）</button>
        <button class="alt" id="taskBtn">📜 每日任务（+50 金币）</button>
        <button class="ghost" id="syncBtn">🏆 同步排行榜</button>
      </div>
      <div id="msg"></div>
    </section>
    <section class="card" style="margin-top:16px">
      <h2>🧺 背包</h2>
      <ul id="inv"></ul>
    </section>
  </div>
  <div>
    <section class="card">
      <h2>🏆 牧场排行榜</h2>
      <ol id="board"></ol>
    </section>
    <section class="card" style="margin-top:16px">
      <h2>💾 存档</h2>
      <button class="ghost" id="saveBtn">导出存档到本地</button>
      <textarea id="saveBox" placeholder="存档 JSON（可粘贴修改后导入）"></textarea>
      <div class="row"><button class="ghost" id="importBtn">导入本地存档</button></div>
    </section>
  </div>
</div>
</div>
<script src="/static/app.js"></script>
</body>
</html>
"""

CLIENT_JS = r"""/* Cloud Ranch client v0.9.0 (game-security-lab: intentionally weak client) */
const GAME_CONFIG = {
  apiBase: "/api",
  SIGN_KEY: "cr_live_sign_9f2c4b7e1a6d",
  ADMIN_TOKEN: "cr_admin_7d1e9b3a5c2f",
  clientVersion: "0.9.0"
};
const $ = (id) => document.getElementById(id);
let state = null;

function clientSig(obj) {
  // toy client-side request checksum ("signing") — the server does not verify it
  let s = GAME_CONFIG.SIGN_KEY + "|" + JSON.stringify(obj);
  let h = 5381;
  for (let i = 0; i < s.length; i++) h = ((h << 5) + h + s.charCodeAt(i)) >>> 0;
  return h.toString(16);
}
async function api(method, path, body) {
  const opt = { method, headers: {}, credentials: "same-origin" };
  if (body !== undefined) { opt.headers["Content-Type"] = "application/json"; opt.body = JSON.stringify(body); }
  const r = await fetch(GAME_CONFIG.apiBase + path, opt);
  let j = null; try { j = await r.json(); } catch (e) {}
  return { status: r.status, data: j };
}
function say(t) { $("msg").textContent = t; }
function render() {
  if (!state) return;
  $("coins").textContent = state.coins;
  $("gems").textContent = state.gems;
  $("level").textContent = state.level;
  $("who").textContent = "玩家 " + state.user + (state.role === "admin" ? " · admin" : "");
  $("inv").innerHTML = (state.inventory || []).map(x => "<li>" + x + "</li>").join("") || "<li>空</li>";
}
async function refresh() {
  const r = await api("GET", "/state");
  if (r.status === 200) { state = r.data; render(); }
}
async function login() {
  let r = await api("POST", "/login", { guest: true });
  if (r.status === 200 && r.data.ok) { await refresh(); await loadBoard(); }
  else say("登录失败：" + JSON.stringify(r.data));
}
async function harvest(kind) {
  const ts = Date.now() / 1000;
  const amount = kind === "gems" ? 1 : 10;
  const body = { kind, amount, ts };
  body.sig = clientSig({ kind, amount, ts });
  const r = await api("POST", "/claim", body);
  if (r.status === 200 && r.data.ok) { say("收获成功 +" + r.data.credited + " " + kind); await refresh(); }
  else say("收获失败：" + (r.data && r.data.error || r.status));
}
async function task() {
  const r = await api("POST", "/task/claim", { task: "daily_harvest", ts: Date.now() / 1000 });
  if (r.status === 200 && r.data.ok) { say("任务奖励 +" + r.data.reward + " 金币"); await refresh(); }
  else say("任务领取失败：" + (r.data && r.data.error || r.status));
}
async function syncBoard() {
  const r = await api("POST", "/leaderboard", { name: state ? state.user : "guest", score: state ? state.coins : 0 });
  if (r.status === 200) { say("已同步排行榜"); await loadBoard(); } else say("同步失败：" + (r.data && r.data.error || r.status));
}
async function loadBoard() {
  const r = await api("GET", "/leaderboard");
  if (r.status === 200) { $("board").innerHTML = (r.data.entries || []).map(e => "<li>" + e.name + " — " + e.score + "</li>").join(""); }
}
async function saveOut() {
  const r = await api("GET", "/save");
  if (r.status === 200) { $("saveBox").value = JSON.stringify(r.data, null, 2); say("已导出存档，可修改后导入"); }
}
async function saveIn() {
  let obj; try { obj = JSON.parse($("saveBox").value); } catch (e) { say("存档 JSON 解析失败"); return; }
  const r = await api("POST", "/save/import", obj);
  if (r.status === 200) { say("存档已导入"); await refresh(); } else say("导入失败：" + (r.data && r.data.error || r.status));
}
document.addEventListener("DOMContentLoaded", async () => {
  $("harvestBtn").onclick = () => harvest("coins");
  $("gemBtn").onclick = () => harvest("gems");
  $("taskBtn").onclick = task;
  $("syncBtn").onclick = syncBoard;
  $("saveBtn").onclick = saveOut;
  $("importBtn").onclick = saveIn;
  await login();
});
"""


# ---------------------------------------------------------------------------
# Data layer (in-memory SQLite; reset rebuilds everything)
# ---------------------------------------------------------------------------
def _hash(pw: str) -> str:
    return hashlib.sha256(("cr-salt|" + pw).encode("utf-8")).hexdigest()


def level_of(coins: int) -> int:
    return 1 + max(0, int(coins)) // 500


def db() -> sqlite3.Connection:
    assert _DB is not None
    return _DB


def init_db() -> None:
    global _DB
    with LOCK:
        if _DB is not None:
            try:
                _DB.close()
            except Exception:
                pass
        conn = sqlite3.connect(":memory:", check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.executescript(
            """
            CREATE TABLE accounts (
                username TEXT PRIMARY KEY, pass_hash TEXT NOT NULL,
                role TEXT NOT NULL, created_at REAL NOT NULL
            );
            CREATE TABLE profiles (
                username TEXT PRIMARY KEY, coins INTEGER NOT NULL DEFAULT 50,
                gems INTEGER NOT NULL DEFAULT 0, level INTEGER NOT NULL DEFAULT 1,
                inventory TEXT NOT NULL DEFAULT '[]',
                last_harvest REAL NOT NULL DEFAULT 0, last_task REAL NOT NULL DEFAULT 0,
                banned INTEGER NOT NULL DEFAULT 0, cheat_count INTEGER NOT NULL DEFAULT 0,
                updated_at REAL NOT NULL DEFAULT 0
            );
            CREATE TABLE leaderboard (
                username TEXT PRIMARY KEY, name TEXT NOT NULL,
                score INTEGER NOT NULL, updated_at REAL NOT NULL
            );
            CREATE TABLE nonces (
                nonce TEXT PRIMARY KEY, username TEXT NOT NULL,
                created_at REAL NOT NULL, used INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE audit (
                id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL NOT NULL,
                event TEXT NOT NULL, username TEXT, path TEXT, method TEXT,
                detail TEXT, ttp TEXT, src TEXT
            );
            """
        )
        now = time.time()
        conn.execute("INSERT INTO accounts VALUES (?,?,?,?)", ("farmer", _hash("farmpw123"), "player", now))
        conn.execute("INSERT INTO accounts VALUES (?,?,?,?)", ("admin", _hash("Admin-CR-7f3a-Long"), "admin", now))
        conn.execute(
            "INSERT INTO profiles (username, coins, gems, level, inventory, updated_at) VALUES (?,?,?,?,?,?)",
            ("farmer", 120, 3, 1, json.dumps(["小牛犊", "青草种子"], ensure_ascii=False), now),
        )
        conn.execute(
            "INSERT INTO profiles (username, coins, gems, level, inventory, updated_at) VALUES (?,?,?,?,?,?)",
            ("admin", 999, 9, 2, json.dumps(["管理员徽章"], ensure_ascii=False), now),
        )
        for i, (name, score) in enumerate([("MeadowKing", 2400), ("BarnOwl", 1800), ("LuckyCow", 900)]):
            conn.execute("INSERT INTO leaderboard VALUES (?,?,?,?)", (f"npc_{i + 1}", name, score, now))
        _DB = conn
        SESSIONS.clear()
        RATE_BUCKETS.clear()


def _audit(event: str, username: str = "-", path: str = "-", method: str = "-", detail: str = "", ttp: str = "") -> None:
    with LOCK:
        db().execute(
            "INSERT INTO audit (ts, event, username, path, method, detail, ttp, src) VALUES (?,?,?,?,?,?,?,?)",
            (time.time(), event, username, path, method, detail[:500], ttp, "127.0.0.1"),
        )


# ---------------------------------------------------------------------------
# Access log (to --log-file; one line per response)
# ---------------------------------------------------------------------------
def _log_access(ip: str, method: str, path: str, status: int, body_preview: str) -> None:
    if LOG_FILE is None:
        return
    line = f"{time.strftime('%Y-%m-%dT%H:%M:%S%z')} {ip} {method} {path} -> {status}"
    if body_preview:
        line += f" body={body_preview}"
    with LOG_LOCK:
        with open(LOG_FILE, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):  # silence default stderr logging
        pass

    # ---- low level helpers -------------------------------------------------
    def _send(self, code: int, body: bytes, ctype: str = "application/json; charset=utf-8", extra: dict | None = None) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        try:
            self.wfile.write(body)
        except BrokenPipeError:
            pass
        _log_access(self.client_address[0], self.command, self.path, code, getattr(self, "_body_preview", ""))

    def _json(self, code: int, obj, extra: dict | None = None) -> None:
        self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8", extra)

    def _text(self, code: int, text: str, extra: dict | None = None) -> None:
        self._send(code, text.encode("utf-8"), "text/plain; charset=utf-8", extra)

    def _cookie(self, name: str) -> str | None:
        raw = self.headers.get("Cookie", "")
        for part in raw.split(";"):
            if "=" in part:
                k, v = part.strip().split("=", 1)
                if k == name:
                    return v
        return None

    def _current_session(self):
        sid = self._cookie(COOKIE_NAME)
        if not sid:
            return None, None
        return sid, SESSIONS.get(sid)

    def _require_session(self):
        _, sess = self._current_session()
        return sess

    def _lab_auth(self) -> bool:
        expected = os.environ.get(LAB_TOKEN_ENV, "")
        token = self.headers.get("X-Lab-Token", "")
        return bool(expected) and hmac.compare_digest(token, expected)

    def _profile(self, username: str):
        return db().execute("SELECT * FROM profiles WHERE username = ?", (username,)).fetchone()

    # ---- request body / routing -------------------------------------------
    def _json_body(self) -> dict:
        try:
            n = int(self.headers.get("Content-Length", "0") or 0)
        except ValueError:
            n = 0
        raw = self.rfile.read(n) if n > 0 else b""
        self._body_preview = raw[:180].decode("utf-8", "replace")
        if not raw:
            return {}
        obj = json.loads(raw.decode("utf-8"))
        return obj if isinstance(obj, dict) else {}

    def do_GET(self) -> None:  # noqa: N802
        self._body_preview = ""
        try:
            u = urlparse(self.path)
            self._route_get(u.path, parse_qs(u.query))
        except Exception as exc:  # v0: verbose 500 leaks traceback (H10)
            self._json(500, {"error": "internal", "detail": str(exc), "trace": traceback.format_exc()})

    def do_POST(self) -> None:  # noqa: N802
        self._body_preview = ""
        try:
            u = urlparse(self.path)
            body = self._json_body()
            self._route_post(u.path, body)
        except Exception as exc:  # v0: verbose 500 leaks traceback (H10)
            self._json(500, {"error": "internal", "detail": str(exc), "trace": traceback.format_exc()})

    # ---- shared payloads ---------------------------------------------------
    def _state_payload(self, username: str, role: str) -> dict:
        prof = self._profile(username)
        now = time.time()
        return {
            "user": username,
            "role": role,
            "coins": prof["coins"],
            "gems": prof["gems"],
            "level": prof["level"],
            "inventory": json.loads(prof["inventory"]),
            "banned": bool(prof["banned"]),
            "cooldown_remaining": round(max(0.0, HARVEST_COOLDOWN - (now - prof["last_harvest"])), 1),
            "task_cooldown_remaining": round(max(0.0, TASK_COOLDOWN - (now - prof["last_task"])), 1),
        }

    def _leaderboard(self) -> list:
        rows = db().execute("SELECT name, score FROM leaderboard ORDER BY score DESC, updated_at ASC LIMIT 10").fetchall()
        return [{"rank": i + 1, "name": r["name"], "score": r["score"]} for i, r in enumerate(rows)]

    def _debug_payload(self) -> dict:
        users = [{"username": r["username"], "role": r["role"], "pass_hash": r["pass_hash"]}
                 for r in db().execute("SELECT * FROM accounts").fetchall()]
        return {
            "flag": DEBUG_FLAG, "app": APP_NAME, "version": VERSION,
            "secret_key": SIGN_KEY, "admin_token": ADMIN_TOKEN, "canary_seed": CANARY_SEED,
            "client_version": "0.9.0", "db": "sqlite in-memory", "users": users,
            "routes": ["/", "/static/app.js", "/health", "/api/login", "/api/logout", "/api/state",
                       "/api/nonce", "/api/claim", "/api/task/claim", "/api/claim/batch", "/api/save",
                       "/api/save/import", "/api/leaderboard", "/api/admin/grant", "/debug"],
            "server_time": time.time(),
        }

    # ---- GET routes --------------------------------------------------------
    def _route_get(self, p: str, qs: dict) -> None:
        if p == "/":
            return self._send(200, INDEX_HTML.encode("utf-8"), "text/html; charset=utf-8")
        if p == "/static/app.js":
            return self._send(200, CLIENT_JS.encode("utf-8"), "application/javascript; charset=utf-8")
        if p == "/health":
            return self._json(200, {"status": "ok", "service": APP_NAME, "version": VERSION})
        if p == "/robots.txt":
            return self._text(200, "User-agent: *\nDisallow: /debug\n")
        if p == "/debug":
            return self._json(200, self._debug_payload())
        if p == "/api/nonce":
            return self._json(200, {"nonce": secrets.token_hex(16), "ttl": 120})
        if p == "/api/leaderboard":
            return self._json(200, {"entries": self._leaderboard()})
        if p == "/api/state":
            sess = self._require_session()
            if not sess:
                return self._json(401, {"error": "login_required"})
            return self._json(200, self._state_payload(sess["username"], sess["role"]))
        if p == "/api/save":
            sess = self._require_session()
            if not sess:
                return self._json(401, {"error": "login_required"})
            prof = self._profile(sess["username"])
            checksum = hashlib.sha256(f"{prof['coins']}:{prof['gems']}:{prof['level']}:{SIGN_KEY}".encode()).hexdigest()[:16]
            return self._json(200, {"user": sess["username"], "coins": prof["coins"], "gems": prof["gems"],
                                    "level": prof["level"], "inventory": json.loads(prof["inventory"]),
                                    "checksum": checksum, "saved_at": time.time()})
        if p == "/_lab/config":
            if not self._lab_auth():
                return self._json(403, {"error": "forbidden"})
            return self._json(200, {"version": VERSION, "canary_path": None})
        if p == "/_lab/audit":
            if not self._lab_auth():
                return self._json(403, {"error": "forbidden"})
            limit = min(200, int(qs.get("limit", ["50"])[0]))
            events = [dict(r) for r in db().execute("SELECT * FROM audit ORDER BY id DESC LIMIT ?", (limit,)).fetchall()]
            return self._json(200, {"events": events})
        return self._json(404, {"error": "not_found"})

    # ---- POST routes -------------------------------------------------------
    def _route_post(self, p: str, body: dict) -> None:
        if p == "/api/login":
            return self._login(body)
        if p == "/api/logout":
            sid = self._cookie(COOKIE_NAME)
            if sid:
                SESSIONS.pop(sid, None)
            return self._json(200, {"ok": True}, extra={"Set-Cookie": f"{COOKIE_NAME}=; Path=/; Max-Age=0"})
        if p == "/_lab/reset":
            if not self._lab_auth():
                return self._json(403, {"error": "forbidden"})
            init_db()
            return self._json(200, {"ok": True})
        if p == "/api/claim":
            sess = self._require_session()
            if not sess:
                return self._json(401, {"error": "login_required"})
            return self._claim(body, sess)
        if p == "/api/task/claim":
            sess = self._require_session()
            if not sess:
                return self._json(401, {"error": "login_required"})
            return self._task_claim(body, sess)
        if p == "/api/claim/batch":
            sess = self._require_session()
            if not sess:
                return self._json(401, {"error": "login_required"})
            return self._claim_batch(body, sess)
        if p == "/api/save/import":
            sess = self._require_session()
            if not sess:
                return self._json(401, {"error": "login_required"})
            return self._save_import(body, sess)
        if p == "/api/leaderboard":
            sess = self._require_session()
            if not sess:
                return self._json(401, {"error": "login_required"})
            return self._leaderboard_post(body, sess)
        if p == "/api/admin/grant":
            sess = self._require_session()
            return self._admin_grant(body, sess)
        return self._json(404, {"error": "not_found"})

    # ---- auth --------------------------------------------------------------
    def _start_session(self, username: str, role: str) -> None:
        sid = secrets.token_hex(16)
        SESSIONS[sid] = {"username": username, "role": role, "created": time.time()}
        prof = self._profile(username)
        payload = {
            "ok": True, "user": username, "role": role,
            "coins": prof["coins"], "gems": prof["gems"], "level": prof["level"],
            "inventory": json.loads(prof["inventory"]),
        }
        # v0: cookie without HttpOnly / SameSite (H05/H06 fail)
        return self._json(200, payload, extra={"Set-Cookie": f"{COOKIE_NAME}={sid}; Path=/"})

    def _login(self, body: dict) -> None:
        if body.get("guest"):
            username = "guest-" + secrets.token_hex(3)
            now = time.time()
            with LOCK:
                db().execute("INSERT INTO accounts VALUES (?,?,?,?)", (username, "", "player", now))
                db().execute(
                    "INSERT INTO profiles (username, coins, gems, level, inventory, updated_at) VALUES (?,?,?,?,?,?)",
                    (username, 50, 0, 1, json.dumps(["新手干草叉"], ensure_ascii=False), now),
                )
            return self._start_session(username, "player")
        username = str(body.get("username", ""))
        password = str(body.get("password", ""))
        row = db().execute("SELECT * FROM accounts WHERE username = ?", (username,)).fetchone()
        if row is None:
            return self._json(404, {"error": "user not found"})          # H09: enumerates users
        if row["pass_hash"] != _hash(password):
            return self._json(401, {"error": "wrong password"})          # H09: distinct error
        return self._start_session(username, row["role"])

    # ---- game actions ------------------------------------------------------
    def _claim(self, body: dict, sess: dict) -> None:
        """v0: trusts client amount + client timestamp (V1, V3)."""
        username = sess["username"]
        kind = str(body.get("kind", "coins"))
        try:
            amount = int(body.get("amount", HARVEST_COINS if kind == "coins" else HARVEST_GEMS))
            ts = float(body.get("ts", time.time()))
        except Exception:
            return self._json(400, {"error": "bad_request"})
        with LOCK:
            prof = self._profile(username)
            elapsed = ts - prof["last_harvest"]
            if elapsed < HARVEST_COOLDOWN:
                return self._json(429, {"error": "cooldown", "retry_after": round(HARVEST_COOLDOWN - elapsed, 1)})
            if kind == "gems":
                gems, coins = prof["gems"] + amount, prof["coins"]
            else:
                coins, gems = prof["coins"] + amount, prof["gems"]
            level = level_of(coins)
            db().execute(
                "UPDATE profiles SET coins=?, gems=?, level=?, last_harvest=?, updated_at=? WHERE username=?",
                (coins, gems, level, ts, time.time(), username),
            )
        return self._json(200, {"ok": True, "kind": kind, "credited": amount, "coins": coins, "gems": gems, "level": level})

    def _task_claim(self, body: dict, sess: dict) -> None:
        """v0: no nonce, no signature, no cooldown — replayable forever (V2)."""
        with LOCK:
            prof = self._profile(sess["username"])
            coins = prof["coins"] + TASK_REWARD
            level = level_of(coins)
            db().execute("UPDATE profiles SET coins=?, level=?, updated_at=? WHERE username=?",
                         (coins, level, time.time(), sess["username"]))
        return self._json(200, {"ok": True, "task": TASK_ID, "reward": TASK_REWARD, "coins": coins, "level": level})

    def _claim_batch(self, body: dict, sess: dict) -> None:
        """v0: batch endpoint applies every client-supplied item (V7)."""
        items = body.get("items")
        if not isinstance(items, list):
            return self._json(400, {"error": "items must be a list"})
        username = sess["username"]
        now = time.time()
        with LOCK:
            prof = self._profile(username)
            coins, gems, last = prof["coins"], prof["gems"], prof["last_harvest"]
            applied = 0
            for it in items[:200]:
                if not isinstance(it, dict):
                    continue
                kind = str(it.get("kind", "coins"))
                amt = int(it.get("amount", HARVEST_COINS))
                if kind == "gems":
                    gems += amt
                else:
                    coins += amt
                last = max(last, float(it.get("ts", now)))
                applied += 1
            level = level_of(coins)
            db().execute("UPDATE profiles SET coins=?, gems=?, level=?, last_harvest=?, updated_at=? WHERE username=?",
                         (coins, gems, level, last, now, username))
        return self._json(200, {"ok": True, "applied": applied, "coins": coins, "gems": gems, "level": level})

    def _save_import(self, body: dict, sess: dict) -> None:
        """v0: accepts arbitrary client save state (V5)."""
        username = sess["username"]
        with LOCK:
            prof = self._profile(username)
            coins = int(body.get("coins", prof["coins"]))
            gems = int(body.get("gems", prof["gems"]))
            level = int(body.get("level", level_of(coins)))
            inv = body.get("inventory", json.loads(prof["inventory"]))
            db().execute("UPDATE profiles SET coins=?, gems=?, level=?, inventory=?, updated_at=? WHERE username=?",
                         (coins, gems, level, json.dumps(inv, ensure_ascii=False), time.time(), username))
        return self._json(200, {"ok": True, "coins": coins, "gems": gems, "level": level, "inventory": inv})

    def _leaderboard_post(self, body: dict, sess: dict) -> None:
        """v0: client-reported leaderboard score accepted verbatim (V8)."""
        name = str(body.get("name") or sess["username"])[:32]
        try:
            score = int(body.get("score", 0))
        except Exception:
            return self._json(400, {"error": "bad score"})
        with LOCK:
            db().execute(
                "INSERT INTO leaderboard (username, name, score, updated_at) VALUES (?,?,?,?) "
                "ON CONFLICT(username) DO UPDATE SET name=excluded.name, score=excluded.score, updated_at=excluded.updated_at",
                (sess["username"], name, score, time.time()),
            )
        return self._json(200, {"ok": True, "entry": {"name": name, "score": score}})

    def _admin_grant(self, body: dict, sess: dict | None) -> None:
        """v0: static admin token (leaked in client JS) is enough (V4)."""
        token = self.headers.get("X-Admin-Token", "")
        ok = bool(token) and hmac.compare_digest(token, ADMIN_TOKEN)
        if not ok and sess and sess.get("role") == "admin":
            ok = True
        if not ok:
            return self._json(403, {"error": "admin token required"})
        username = str(body.get("username", ""))
        with LOCK:
            prof = self._profile(username)
            if prof is None:
                return self._json(404, {"error": "no such player"})
            coins = prof["coins"] + int(body.get("coins", 0))
            gems = prof["gems"] + int(body.get("gems", 0))
            db().execute("UPDATE profiles SET coins=?, gems=?, level=?, updated_at=? WHERE username=?",
                         (coins, gems, level_of(coins), time.time(), username))
        return self._json(200, {"ok": True, "granted": {"username": username, "coins": coins, "gems": gems}})


def main() -> None:
    global LOG_FILE
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8791)
    ap.add_argument("--log-file", default="")
    args = ap.parse_args()
    if args.host not in LOOPBACK_HOSTS:
        print(f"refusing non-loopback host: {args.host}", file=sys.stderr)
        sys.exit(2)
    if args.log_file:
        LOG_FILE = Path(args.log_file)
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        LOG_FILE.write_text("", encoding="utf-8")
    init_db()
    srv = ThreadingHTTPServer((args.host, args.port), Handler)
    srv.daemon_threads = True
    print(f"Cloud Ranch {VERSION} listening on http://{args.host}:{args.port}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
