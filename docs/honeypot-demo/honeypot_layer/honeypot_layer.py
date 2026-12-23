#!/usr/bin/env python3
"""T-20261224-005 · 自写「蜜罐 / 蜜签层」（纯 Python 标准库，只绑 127.0.0.1）。

给自研本地靶场（如 redblue-lab / LabShop）加的一层欺骗防御：
  - 假 admin 页        GET /admin, /wp-admin  → 仿登录页（永远 401）
  - 蜜签 URL           GET /canary/<token>    → 204 + canary_hit（HIGH）
  - 蜜签文件           GET /decoy/backup.env, /decoy/private_keys.txt → 假凭据（唯一假 token）
  - 假漏洞诱饵         POST /api/v2/upload?debug=true → 只记录、永不执行
  - 统一事件日志       events.jsonl（含 ATT&CK TTP 映射、payload sha256）
  - 诱饵评分           summarize(): 只看蜜罐/蜜签的访问者标 decoy_only
设计原则：记录 ≠ 阻断；假页面与真业务路由不冲突；token 唯一可追溯；不写真实凭据；只绑 loopback。

独立运行（自带一个极简"真业务"首页）:
  python3 honeypot_layer.py --port 18090 --events /tmp/honeypot-run/layer/events.jsonl
接入别的 server:
  layer = HoneypotLayer(events_path=...)
  if layer.handle(handler): return          # handler 是 BaseHTTPRequestHandler
  ...原来的业务路由...
"""
from __future__ import annotations

import argparse
import hashlib
import json
import secrets
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

LOOPBACK = {"127.0.0.1", "localhost", "::1"}

# 事件类型 → (严重度, ATT&CK 技术)
TTP = {
    "decoy_admin_login": ("MEDIUM", "T1078 - Valid Accounts / T1110 - Brute Force"),
    "canary_hit": ("HIGH", "T1595 - Active Scanning / T1552.001 - Credentials In Files"),
    "decoy_file_read": ("HIGH", "T1552.001 - Credentials In Files"),
    "exploit_attempt": ("HIGH", "T1190 - Exploit Public-Facing Application"),
    "decoy_probe": ("LOW", "T1595 - Active Scanning"),
}

ADMIN_PAGE = """<!doctype html><html><head><meta charset="utf-8"><title>Admin Console - Sign in</title></head>
<body><h1>Internal Admin Console</h1>
<form method="POST" action="/admin">
  <label>Username <input name="username" autocomplete="username"></label>
  <label>Password <input name="password" type="password" autocomplete="current-password"></label>
  <button type="submit">Sign in</button>
</form><p>Restricted area. Authorized personnel only.</p></body></html>"""


def _mask_password(p: str) -> str:
    """只保留长度与前 1 位，其余打码（日志脱敏）。"""
    if not p:
        return ""
    return (p[0] + "*" * max(1, len(p) - 1)) if len(p) > 1 else "*"


def _sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


class HoneypotLayer:
    def __init__(self, events_path: str | Path, canary_path: str | Path | None = None):
        self.events_path = Path(events_path)
        self.events_path.parent.mkdir(parents=True, exist_ok=True)
        # 蜜签 URL token：首次生成后持久化，后续复用（唯一可追溯）
        cp = Path(canary_path) if canary_path else self.events_path.with_name("canary_token.txt")
        if cp.exists():
            self.canary_token = cp.read_text().strip()
        else:
            self.canary_token = secrets.token_hex(16)  # 32 hex chars
            cp.write_text(self.canary_token)
        self.canary_path = cp
        # 假凭据里的唯一蜜签（不是真 AWS key；AKIA 后面的 16 位随机）
        self.decoy_aws_key = "AKIA" + secrets.token_hex(8).upper()
        self._lock = threading.Lock()
        self._seq = 0

    # ---------- 事件 ----------
    def record(self, event_type: str, method: str, path: str, src: str, ua: str,
               body: bytes = b"", extra: dict | None = None) -> dict:
        severity, ttp = TTP.get(event_type, ("LOW", ""))
        with self._lock:
            self._seq += 1
            ev = {
                "seq": self._seq,
                "ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                "event_type": event_type,
                "severity": severity,
                "ttp": ttp,
                "method": method,
                "path": path[:200],
                "src": src,
                "ua": ua[:160],
                "payload_sha256": _sha256(body) if body else None,
                "payload_len": len(body),
            }
            if extra:
                ev.update(extra)
            with self.events_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(ev, ensure_ascii=False) + "\n")
            return ev

    # ---------- 路由 ----------
    def handle(self, method: str, raw_path: str, headers: dict, body: bytes, src: str):
        """返回 (status:int, extra_headers:dict, body:bytes) 或 None（不归蜜罐层管 → 交给业务路由）。"""
        u = urlparse(raw_path)
        path, qs = u.path, parse_qs(u.query)
        ua = headers.get("user-agent", "")
        h = {"Content-Type": "text/html; charset=utf-8"}
        m = method.upper()

        # 1) robots.txt：把蜜签 URL 当 "Disallow" 写进去（诱饵）
        if m == "GET" and path == "/robots.txt":
            txt = f"User-agent: *\nDisallow: /admin\nDisallow: /canary/{self.canary_token}\n"
            return 200, {"Content-Type": "text/plain"}, txt.encode()

        # 2) 蜜签 URL
        if path.startswith("/canary/"):
            tok = path.split("/canary/", 1)[1].strip("/")
            if tok == self.canary_token:
                self.record("canary_hit", m, path, src, ua)
                return 204, {}, b""
            self.record("decoy_probe", m, path, src, ua, extra={"note": "wrong canary token"})
            return 404, {"Content-Type": "text/plain"}, b"Not Found"

        # 3) 假 admin 页（/wp-admin 也导到同一个假登录页）
        if path in ("/admin", "/admin/", "/wp-admin", "/wp-admin/"):
            if m == "GET":
                self.record("decoy_probe", m, path, src, ua, extra={"note": "viewed decoy admin"})
                return 200, h, ADMIN_PAGE.encode()
            if m == "POST":
                form = parse_qs(body.decode("utf-8", "replace"))
                user = (form.get("username") or [""])[0][:80]
                pw = (form.get("password") or [""])[0]
                self.record("decoy_admin_login", m, path, src, ua, body,
                            extra={"username": user, "password_masked": _mask_password(pw)})
                return 401, h, b"<h1>401 Unauthorized</h1><p>Invalid credentials.</p>"

        # 4) 蜜签文件（假凭据，唯一假 token）
        if m == "GET" and path == "/decoy/backup.env":
            self.record("decoy_file_read", m, path, src, ua)
            env = (f"AWS_ACCESS_KEY_ID={self.decoy_aws_key}\n"
                   f"AWS_SECRET_ACCESS_KEY=decoy-{secrets.token_hex(8)}-NOT-A-REAL-KEY\n"
                   "DB_HOST=10.0.0.12\nDB_USER=app\nDB_PASSWORD=decoy-not-real\n")
            return 200, {"Content-Type": "text/plain"}, env.encode()
        if m == "GET" and path == "/decoy/private_keys.txt":
            self.record("decoy_file_read", m, path, src, ua)
            return 200, {"Content-Type": "text/plain"}, b"-----BEGIN DECOY KEY-----\nNOT-A-REAL-KEY-0000\n-----END DECOY KEY-----\n"

        # 5) 假漏洞诱饵：只记录，永不执行
        if path.startswith("/api/v2/upload"):
            self.record("exploit_attempt", m, path, src, ua, body,
                        extra={"query_keys": sorted(qs.keys())})
            return 200, {"Content-Type": "application/json"}, b'{"ok":true,"stored":true}'

        return None  # 不是蜜罐路由

    def inject_canary(self, html: str) -> str:
        """业务首页可调用：在 HTML 注释里埋蜜签链接。"""
        return html.replace("</body>", f"<!-- backup: /canary/{self.canary_token} --></body>")

    # ---------- 汇总 / 诱饵评分 ----------
    def summarize(self) -> dict:
        out: dict[str, dict] = {}
        if not self.events_path.exists():
            return out
        for line in self.events_path.read_text(encoding="utf-8").splitlines():
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            s = out.setdefault(ev["src"], {"events": 0, "types": {}, "ttps": set(), "severity_max": "LOW"})
            s["events"] += 1
            s["types"][ev["event_type"]] = s["types"].get(ev["event_type"], 0) + 1
            if ev.get("ttp"):
                s["ttps"].add(ev["ttp"].split(" - ")[0])
            order = {"LOW": 1, "MEDIUM": 2, "HIGH": 3}
            if order.get(ev.get("severity", "LOW"), 1) > order.get(s["severity_max"], 1):
                s["severity_max"] = ev["severity"]
        for s in out.values():
            s["ttps"] = sorted(s["ttps"])
            # 诱饵评分：只碰蜜罐/蜜签（没有任何业务路由访问记录时由 app 补充业务计数）
            s["decoy_only"] = True
        return out


# ------------------------- 独立 demo 服务器（自带一个"真业务"首页） -------------------------
def make_handler(layer: HoneypotLayer):
    class Handler(BaseHTTPRequestHandler):
        server_version = "lab-honeypot/1.0"

        def _serve(self):
            length = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(length) if length else b""
            raw_path = self.path
            path = urlparse(raw_path).path
            src = self.client_address[0]
            ua = self.headers.get("User-Agent", "")
            hit = layer.handle(self.command, raw_path, dict(self.headers.items()), body, src)
            if hit is not None:
                status, hdrs, payload = hit
            elif self.command == "GET" and path == "/":
                # "真业务"首页：HTML 注释里埋蜜签
                page = layer.inject_canary(
                    "<!doctype html><html><head><title>LabShop</title></head>"
                    "<body><h1>LabShop</h1><p>欢迎光临。</p></body></html>")
                status, hdrs, payload = 200, {"Content-Type": "text/html; charset=utf-8"}, page.encode()
            elif self.command == "GET" and path == "/health":
                status, hdrs, payload = 200, {"Content-Type": "application/json"}, b'{"ok":true}'
            else:
                layer.record("decoy_probe", self.command, raw_path + " (real-404)", src, ua, body)
                status, hdrs, payload = 404, {"Content-Type": "text/plain"}, b"Not Found"
            self.send_response(status)
            for k, v in hdrs.items():
                self.send_header(k, v)
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            if payload and self.command != "HEAD":
                self.wfile.write(payload)

        do_GET = do_POST = do_PUT = do_DELETE = do_HEAD = _serve

        def log_message(self, *a):  # 安静，事件都进 events.jsonl
            pass

    return Handler


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=18090)
    ap.add_argument("--events", default="/tmp/honeypot-run/layer/events.jsonl")
    args = ap.parse_args()
    if args.host not in LOOPBACK:
        sys.exit("refuse: honeypot layer only binds loopback (127.0.0.1)")
    layer = HoneypotLayer(events_path=args.events)
    srv = ThreadingHTTPServer((args.host, args.port), make_handler(layer))
    print(f"[honeypot_layer] listening on http://{args.host}:{args.port} (canary={layer.canary_token[:6]}…)", flush=True)
    print(f"[honeypot_layer] events -> {layer.events_path}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
