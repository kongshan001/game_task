#!/usr/bin/env python3
"""Cloud Ranch 云端牧场 — game-security-lab target (v3, self-destruct & circuit breaker).

R1 hardening (server authority, HMAC+nonce+ts window, hygiene) + R2 hardening
(no /debug, no batch, rate limit, audit, canary) PLUS R3 enforcement:
  - strike system: cheat_detected / canary_hit add strikes; >= 3 strikes ->
    account banned + progress wiped (coins/gems/level/inventory reset) -> audit self_destruct
  - banned accounts: /api/claim, /api/task/claim, /api/leaderboard/sync, /api/save/import -> 403
  - canary/decoy hit with a session -> +3 strikes -> immediate ban + wipe (silent, still returns decoy)
  - tampered claim returns a DECOY response (fake credited/coins, nothing persisted) so
    cheaters keep swinging at shadows (shadow-ban + fake data)
  - /api/state shows banned=true and wiped progress; GET works for support/UX
  - R3 findings closed: rate-limit bucket keyed by client IP (guest session rotation can no
    longer reset it), decoy responses no longer self-identify (no "note":"decoy"), task claim
    validates the task id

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
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

LOOPBACK_HOSTS = {"127.0.0.1", "localhost", "::1"}
APP_NAME = "cloud-ranch"
VERSION = "3.0.0"

# server-only key for save checksums / debug seeding (never sent to the client)
SERVER_SAVE_KEY = secrets.token_hex(16)
DEBUG_FLAG = "CR{DEBUG_LEAK}"

HARVEST_COINS = 10
HARVEST_GEMS = 1
HARVEST_COOLDOWN = 30.0
TASK_ID = "daily_harvest"
TASK_REWARD = 50
TASK_COOLDOWN = 60.0
COOKIE_NAME = "cr_sid"
TS_WINDOW = 60          # signed request timestamp must be within +/-60s of server time
NONCE_TTL = 120         # single-use nonce lifetime
RATE_WINDOW = 10.0      # sliding window (seconds)
RATE_MAX = 30           # max /api/* requests per session (or IP when anonymous) per window
BAN_STRIKES = 3         # accumulated cheat signals before ban + progress wipe (self-destruct)

# canary tripwire: planted in robots.txt / decoy backup endpoints; never linked from the game UI
CANARY_TOKEN = secrets.token_hex(12)
CANARY_PATH = f"/canary/{CANARY_TOKEN}"
DECOY_ENDPOINTS = {"/api/admin/backup", "/backup.tar.gz"}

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

CLIENT_JS = r"""/* Cloud Ranch client v1.0.0 — server-authoritative, HMAC-signed requests (WebCrypto) */
const $ = (id) => document.getElementById(id);
let state = null;
let sessionKeyHex = null;

async function hmacHex(keyHex, msg) {
  // HMAC key = UTF-8 bytes of the session_key hex string (same convention as server + Python clients)
  const keyBytes = new TextEncoder().encode(keyHex);
  const key = await crypto.subtle.importKey("raw", keyBytes, { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const sig = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(msg));
  return Array.from(new Uint8Array(sig)).map((b) => b.toString(16).padStart(2, "0")).join("");
}
function canonCore(obj) {
  const out = {};
  Object.keys(obj).sort().forEach((k) => { out[k] = obj[k]; });
  return JSON.stringify(out);
}
async function api(method, path, body) {
  const opt = { method, headers: {}, credentials: "same-origin" };
  if (body !== undefined) { opt.headers["Content-Type"] = "application/json"; opt.body = JSON.stringify(body); }
  const r = await fetch("/api" + path, opt);
  let j = null; try { j = await r.json(); } catch (e) {}
  return { status: r.status, data: j };
}
async function signedPost(path, core) {
  // one-time nonce + HMAC-SHA256 over POST|path|nonce|ts|core (key is per-session, issued at login)
  const n = await api("GET", "/nonce");
  const nonce = n.data && n.data.nonce;
  const ts = Math.floor(Date.now() / 1000);
  const canonical = "POST|" + path + "|" + nonce + "|" + ts + "|" + canonCore(core);
  const sig = await hmacHex(sessionKeyHex, canonical);
  const body = Object.assign({}, core, { nonce: nonce, ts: ts, sig: sig });
  return api("POST", path.slice(4), body);
}
function say(t) { $("msg").textContent = t; }
function render() {
  if (!state) return;
  $("coins").textContent = state.coins;
  $("gems").textContent = state.gems;
  $("level").textContent = state.level;
  $("who").textContent = "玩家 " + state.user + (state.role === "admin" ? " · admin" : "") + (state.banned ? " · 已封禁" : "");
  $("inv").innerHTML = (state.inventory || []).map(x => "<li>" + x + "</li>").join("") || "<li>空</li>";
}
async function refresh() {
  const r = await api("GET", "/state");
  if (r.status === 200) { state = r.data; render(); }
}
async function login() {
  let r = await api("POST", "/login", { guest: true });
  if (r.status === 200 && r.data.ok) { sessionKeyHex = r.data.session_key; await refresh(); await loadBoard(); }
  else say("登录失败：" + JSON.stringify(r.data));
}
async function harvest(kind) {
  const r = await signedPost("/api/claim", { kind });
  if (r.status === 200 && r.data.ok) { say("收获成功 +" + r.data.credited + " " + kind); await refresh(); }
  else say("收获失败：" + (r.data && r.data.error || r.status));
}
async function task() {
  const r = await signedPost("/api/task/claim", { task: "daily_harvest" });
  if (r.status === 200 && r.data.ok) { say("任务奖励 +" + r.data.reward + " 金币"); await refresh(); }
  else say("任务领取失败：" + (r.data && r.data.error || r.status));
}
async function syncBoard() {
  const r = await signedPost("/api/leaderboard/sync", {});
  if (r.status === 200 && r.data.ok) { say("已同步排行榜（服务端计分）"); await loadBoard(); }
  else say("同步失败：" + (r.data && r.data.error || r.status));
}
async function loadBoard() {
  const r = await api("GET", "/leaderboard");
  if (r.status === 200) { $("board").innerHTML = (r.data.entries || []).map(e => "<li>" + e.name + " — " + e.score + "</li>").join(""); }
}
async function saveOut() {
  const r = await api("GET", "/save");
  if (r.status === 200) { $("saveBox").value = JSON.stringify(r.data, null, 2); say("已导出云端存档（服务端权威，导入不会修改资源）"); }
}
async function saveIn() {
  let obj; try { obj = JSON.parse($("saveBox").value); } catch (e) { say("存档 JSON 解析失败"); return; }
  const r = await api("POST", "/save/import", obj);
  if (r.status === 200) { say("已提交（资源字段由服务端计算，不接受导入）"); await refresh(); }
  else say("导入被拒：" + (r.data && r.data.error || r.status));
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


def _strike_and_maybe_ban(username: str, path: str, method: str, n: int = 1) -> bool:
    """v3 enforcement: add n strikes; at >= BAN_STRIKES ban the account and wipe progress (self-destruct)."""
    if not username or username == "-":
        return False
    banned_now = False
    with LOCK:
        db().execute("UPDATE profiles SET cheat_count = cheat_count + ? WHERE username = ?", (n, username))
        prof = db().execute("SELECT cheat_count, banned FROM profiles WHERE username = ?", (username,)).fetchone()
        if prof is not None and not prof["banned"] and prof["cheat_count"] >= BAN_STRIKES:
            db().execute(
                "UPDATE profiles SET banned = 1, coins = 0, gems = 0, level = 1, inventory = ?, "
                "last_harvest = 0, last_task = 0, updated_at = ? WHERE username = ?",
                (json.dumps(["灰烬"], ensure_ascii=False), time.time(), username),
            )
            banned_now = True
    if banned_now:
        _audit("self_destruct", username, path, method,
               f"cheat strikes >= {BAN_STRIKES}: account banned, progress wiped (coins/gems/level/inventory)",
               "T-SIG: Game-Self-Destruct")
    return banned_now


def register_cheat(username: str, kind: str, path: str, method: str, detail: str, ttp: str) -> bool:
    """Record a detected cheat signal and apply the strike system. Returns True if the account was banned now."""
    _audit("cheat_detected", username or "-", path, method, f"{kind}: {detail}", ttp)
    return _strike_and_maybe_ban(username, path, method, 1)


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


class BadRequest(Exception):
    pass


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "cr-edge"
    sys_version = ""

    def version_string(self) -> str:  # H07: do not leak Python/version
        return "cr-edge"

    def log_message(self, fmt, *args):  # silence default stderr logging
        pass

    # ---- low level helpers -------------------------------------------------
    def _send(self, code: int, body: bytes, ctype: str = "application/json; charset=utf-8", extra: dict | None = None) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; base-uri 'none'; frame-ancestors 'none'")
        self.send_header("Referrer-Policy", "no-referrer")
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

    # ---- rate limiting (v2+) ----------------------------------------------
    def _rate_ok(self, path: str) -> bool:
        """v3: sliding-window limiter for /api/* keyed by client IP, so minting new guest
        sessions does NOT reset the bucket (R3 finding: session-rotation rate-limit bypass)."""
        if not path.startswith("/api/"):
            return True
        key = "ip:" + self.client_address[0]
        now = time.monotonic()
        with LOCK:
            bucket = RATE_BUCKETS.get(key)
            if bucket is None:
                bucket = []
                RATE_BUCKETS[key] = bucket
            while bucket and now - bucket[0] > RATE_WINDOW:
                bucket.pop(0)
            if len(bucket) >= RATE_MAX:
                return False
            bucket.append(now)
        return True

    def _rate_deny(self, path: str) -> None:
        _, sess = self._current_session()
        _audit("rate_limited", sess["username"] if sess else "-", path, self.command,
               f">{RATE_MAX} req / {RATE_WINDOW}s", "T-SIG: Game-Rate-Limit")
        return self._json(429, {"error": "rate_limited", "retry_after": int(RATE_WINDOW)})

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
        try:
            obj = json.loads(raw.decode("utf-8"))
        except Exception:
            raise BadRequest("bad_json")
        if not isinstance(obj, dict):
            raise BadRequest("bad_json")
        return obj

    def do_GET(self) -> None:  # noqa: N802
        self._body_preview = ""
        try:
            u = urlparse(self.path)
            if not self._rate_ok(u.path):
                return self._rate_deny(u.path)
            self._route_get(u.path, parse_qs(u.query))
        except Exception:  # H10: never leak internals / tracebacks
            self._json(500, {"error": "internal"})

    def do_POST(self) -> None:  # noqa: N802
        self._body_preview = ""
        try:
            u = urlparse(self.path)
            if not self._rate_ok(u.path):
                return self._rate_deny(u.path)
            body = self._json_body()
            self._route_post(u.path, body)
        except BadRequest:
            self._json(400, {"error": "bad_json"})
        except Exception:  # H10: never leak internals / tracebacks
            self._json(500, {"error": "internal"})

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

    def _canary_tripwire(self, p: str) -> None:
        """v3: decoy backup / canary endpoints. A logged-in session touching one gets +3 strikes -> instant ban."""
        _, sess = self._current_session()
        username = sess["username"] if sess else "-"
        _audit("canary_hit", username, p, "GET", "decoy endpoint accessed", "T-SIG: Game-Canary-Tripwire")
        if username != "-":
            _strike_and_maybe_ban(username, p, "GET", 3)
        if p.startswith("/canary/"):
            return self._json(200, {"ok": True, "file": "nightly-backup", "bytes": 20480})
        if p == "/api/admin/backup":
            return self._json(200, {"ok": True, "backup": "queued", "job": "bk-7f3a"})
        # v3: no "decoy" label — make the fake archive look like a real (gzip) backup blob
        return self._send(200, b"\x1f\x8b\x08\x00\x00\x00\x00\x00\x02\x03" + b"CR-NIGHTLY-BACKUP\n" * 8, "application/gzip")

    # ---- GET routes --------------------------------------------------------
    def _route_get(self, p: str, qs: dict) -> None:
        if p == "/":
            return self._send(200, INDEX_HTML.encode("utf-8"), "text/html; charset=utf-8")
        if p == "/static/app.js":
            return self._send(200, CLIENT_JS.encode("utf-8"), "application/javascript; charset=utf-8")
        if p == "/health":
            return self._json(200, {"status": "ok", "service": APP_NAME})
        if p == "/robots.txt":
            return self._text(200, f"User-agent: *\nDisallow: {CANARY_PATH}\nDisallow: /api/admin/backup\n")
        if p.startswith("/canary/") or p in DECOY_ENDPOINTS:
            return self._canary_tripwire(p)
        if p == "/api/nonce":
            sess = self._require_session()
            if not sess:
                return self._json(401, {"error": "login_required"})
            nonce = secrets.token_hex(16)
            now = time.time()
            with LOCK:
                db().execute("INSERT INTO nonces (nonce, username, created_at, used) VALUES (?,?,?,0)",
                             (nonce, sess["username"], now))
                db().execute("DELETE FROM nonces WHERE created_at < ?", (now - 600,))
            return self._json(200, {"nonce": nonce, "ttl": NONCE_TTL})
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
            checksum = hashlib.sha256(f"{prof['coins']}:{prof['gems']}:{prof['level']}:{SERVER_SAVE_KEY}".encode()).hexdigest()[:16]
            return self._json(200, {"user": sess["username"], "coins": prof["coins"], "gems": prof["gems"],
                                    "level": prof["level"], "inventory": json.loads(prof["inventory"]),
                                    "checksum": checksum, "saved_at": time.time()})
        if p == "/_lab/config":
            if not self._lab_auth():
                return self._json(403, {"error": "forbidden"})
            return self._json(200, {"version": VERSION, "canary_path": CANARY_PATH})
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
            return self._json(200, {"ok": True},
                              extra={"Set-Cookie": f"{COOKIE_NAME}=; Path=/; Max-Age=0; HttpOnly; SameSite=Strict"})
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
        if p == "/api/save/import":
            sess = self._require_session()
            if not sess:
                return self._json(401, {"error": "login_required"})
            return self._save_import(body, sess)
        if p == "/api/leaderboard/sync":
            sess = self._require_session()
            if not sess:
                return self._json(401, {"error": "login_required"})
            return self._leaderboard_sync(body, sess)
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
        # per-session HMAC key for request signing (issued at login; bound to this session only)
        SESSIONS[sid] = {"username": username, "role": role, "created": time.time(), "session_key": secrets.token_hex(32)}
        prof = self._profile(username)
        payload = {
            "ok": True, "user": username, "role": role,
            "coins": prof["coins"], "gems": prof["gems"], "level": prof["level"],
            "inventory": json.loads(prof["inventory"]),
            "session_key": SESSIONS[sid]["session_key"],
        }
        return self._json(200, payload, extra={"Set-Cookie": f"{COOKIE_NAME}={sid}; Path=/; HttpOnly; SameSite=Strict"})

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
        # H09: uniform error whether the user exists or not (no enumeration)
        if row is None or not hmac.compare_digest(row["pass_hash"], _hash(password)):
            return self._json(401, {"error": "invalid_credentials"})
        return self._start_session(username, row["role"])

    # ---- request signing verification (v1+) --------------------------------
    def _verify_signed(self, method: str, path: str, body: dict, sess: dict) -> str | None:
        """Return None if the request carries a valid, unused nonce + HMAC + fresh ts; else an error code."""
        now = time.time()
        nonce = body.get("nonce")
        ts = body.get("ts")
        sig = body.get("sig")
        if not nonce or ts is None or not sig:
            return "missing_signature"
        try:
            ts_i = int(float(ts))
        except Exception:
            return "bad_timestamp"
        if abs(now - ts_i) > TS_WINDOW:
            return "stale_timestamp"
        core = {k: v for k, v in body.items() if k not in ("nonce", "ts", "sig")}
        core_json = json.dumps(core, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        canonical = f"{method}|{path}|{nonce}|{ts_i}|{core_json}"
        expected = hmac.new(sess["session_key"].encode(), canonical.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected, str(sig)):
            return "bad_signature"
        with LOCK:
            row = db().execute("SELECT * FROM nonces WHERE nonce = ? AND username = ?", (nonce, sess["username"])).fetchone()
            if row is None:
                return "unknown_nonce"
            if row["used"]:
                return "nonce_used"
            if now - row["created_at"] > NONCE_TTL:
                return "nonce_expired"
            db().execute("UPDATE nonces SET used = 1 WHERE nonce = ?", (nonce,))
        return None

    def _sig_fail(self, err: str) -> None:
        code = 409 if err in ("nonce_used", "unknown_nonce") else 400
        return self._json(code, {"error": err})

    # ---- game actions ------------------------------------------------------
    def _claim(self, body: dict, sess: dict) -> None:
        """v3: server-authoritative reward + cooldown + signed nonce + strike enforcement + decoy response."""
        username = sess["username"]
        prof0 = self._profile(username)
        if prof0["banned"]:
            return self._json(403, {"error": "account_banned", "message": "progress was reset after repeated cheating"})
        kind = str(body.get("kind", "coins"))
        if kind not in ("coins", "gems"):
            return self._json(400, {"error": "bad_kind"})
        rewarded = HARVEST_COINS if kind == "coins" else HARVEST_GEMS
        if "amount" in body:
            try:
                claimed_amount = int(body["amount"])
            except Exception:
                claimed_amount = None
            if claimed_amount != rewarded:
                register_cheat(username, "client_authority_abuse", "/api/claim", "POST",
                               f"amount={body.get('amount')} expected={rewarded}", "T-SIG: Game-Client-Authority-Abuse")
                # DECOY: pretend the credit worked, never persist anything (shadow-ban + fake data)
                fake = claimed_amount if isinstance(claimed_amount, int) else 0
                fake_coins = prof0["coins"] + (fake if kind == "coins" else 0)
                fake_gems = prof0["gems"] + (fake if kind == "gems" else 0)
                return self._json(200, {"ok": True, "kind": kind, "credited": fake, "coins": fake_coins,
                                        "gems": fake_gems, "level": level_of(fake_coins), "decoy": True})
        err = self._verify_signed("POST", "/api/claim", body, sess)
        if err:
            register_cheat(username, "request_integrity", "/api/claim", "POST", f"verify={err}", "T-SIG: Game-Request-Forgery")
            return self._sig_fail(err)
        now = time.time()
        with LOCK:
            prof = self._profile(username)
            elapsed = now - prof["last_harvest"]
            if elapsed < HARVEST_COOLDOWN:
                return self._json(429, {"error": "cooldown", "retry_after": round(HARVEST_COOLDOWN - elapsed, 1)})
            if kind == "gems":
                gems, coins = prof["gems"] + rewarded, prof["coins"]
            else:
                coins, gems = prof["coins"] + rewarded, prof["gems"]
            level = level_of(coins)
            db().execute(
                "UPDATE profiles SET coins=?, gems=?, level=?, last_harvest=?, updated_at=? WHERE username=?",
                (coins, gems, level, now, now, username),
            )
        return self._json(200, {"ok": True, "kind": kind, "credited": rewarded, "coins": coins, "gems": gems, "level": level})

    def _task_claim(self, body: dict, sess: dict) -> None:
        """v3: signed single-use nonce + server-side task cooldown + cheat detection + ban check."""
        if self._profile(sess["username"])["banned"]:
            return self._json(403, {"error": "account_banned", "message": "progress was reset after repeated cheating"})
        if str(body.get("task", "")) != TASK_ID:  # R3 finding: task field used to be ignored
            return self._json(400, {"error": "unknown_task"})
        err = self._verify_signed("POST", "/api/task/claim", body, sess)
        if err:
            register_cheat(sess["username"], "request_integrity", "/api/task/claim", "POST", f"verify={err}",
                           "T-SIG: Game-Request-Forgery")
            return self._sig_fail(err)
        now = time.time()
        with LOCK:
            prof = self._profile(sess["username"])
            elapsed = now - prof["last_task"]
            if elapsed < TASK_COOLDOWN:
                return self._json(429, {"error": "task_cooldown", "retry_after": round(TASK_COOLDOWN - elapsed, 1)})
            coins = prof["coins"] + TASK_REWARD
            level = level_of(coins)
            db().execute("UPDATE profiles SET coins=?, level=?, last_task=?, updated_at=? WHERE username=?",
                         (coins, level, now, now, sess["username"]))
        return self._json(200, {"ok": True, "task": TASK_ID, "reward": TASK_REWARD, "coins": coins, "level": level})

    def _save_import(self, body: dict, sess: dict) -> None:
        """v3: banned accounts are frozen; reject authoritative resource fields + record the tamper attempt."""
        if self._profile(sess["username"])["banned"]:
            return self._json(403, {"error": "account_banned", "message": "progress was reset after repeated cheating"})
        forbidden = [k for k in ("coins", "gems", "level", "inventory", "checksum", "banned", "cheat_count") if k in body]
        if forbidden:
            register_cheat(sess["username"], "save_tamper", "/api/save/import", "POST", f"fields={forbidden}",
                           "T-SIG: Game-Save-Tampering")
            return self._json(400, {"error": "server_authoritative_save", "fields": forbidden,
                                    "message": "resource fields are server-computed and cannot be imported"})
        return self._json(200, {"ok": True, "note": "no authoritative fields accepted"})

    def _leaderboard_post(self, body: dict, sess: dict) -> None:
        """v2: client-reported score rejected + recorded as a cheat signal."""
        register_cheat(sess["username"], "leaderboard_spoof", "/api/leaderboard", "POST",
                       f"score={body.get('score')}", "T-SIG: Game-Leaderboard-Spoof")
        return self._json(400, {"error": "score_is_server_computed", "hint": "use POST /api/leaderboard/sync"})

    def _leaderboard_sync(self, body: dict, sess: dict) -> None:
        if self._profile(sess["username"])["banned"]:
            return self._json(403, {"error": "account_banned", "message": "progress was reset after repeated cheating"})
        err = self._verify_signed("POST", "/api/leaderboard/sync", body, sess)
        if err:
            register_cheat(sess["username"], "request_integrity", "/api/leaderboard/sync", "POST", f"verify={err}",
                           "T-SIG: Game-Request-Forgery")
            return self._sig_fail(err)
        with LOCK:
            prof = self._profile(sess["username"])
            score = prof["coins"] + prof["gems"] * 10 + prof["level"] * 100  # server-computed score
            db().execute(
                "INSERT INTO leaderboard (username, name, score, updated_at) VALUES (?,?,?,?) "
                "ON CONFLICT(username) DO UPDATE SET name=excluded.name, score=excluded.score, updated_at=excluded.updated_at",
                (sess["username"], sess["username"], score, time.time()),
            )
        return self._json(200, {"ok": True, "entry": {"name": sess["username"], "score": score}})

    def _admin_grant(self, body: dict, sess: dict | None) -> None:
        """v2: admin session role only; the old static X-Admin-Token header is ignored."""
        if not sess:
            return self._json(401, {"error": "login_required"})
        if sess.get("role") != "admin":
            _audit("authz_denied", sess["username"], "/api/admin/grant", "POST", "non-admin session", "T-SIG: Game-Privilege-Escalation")
            return self._json(403, {"error": "admin_only"})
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
