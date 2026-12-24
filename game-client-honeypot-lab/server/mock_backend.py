#!/usr/bin/env python3
"""T-20261224-008: local mock backend for the Starlight Tactics client lab.

  python3 server/mock_backend.py --mode a --build a_real --port 8782 --out /tmp/gc-run/state
  python3 server/mock_backend.py --mode b --build b1 --port 8782 --out /tmp/gc-run/state

Only binds 127.0.0.1 (refuses anything else). Pure stdlib.

mode a  : real license / signature verification only (baseline backend).
mode b  : same real path + decoy sink endpoints — any use of a decoy key/licence,
          the canary URL, the decoy debug API or the decoy key backup is written
          to honeylog.jsonl (this simulates the production alerting pipeline).

Files written under --out:
  access.jsonl    all requests (both modes)
  honeylog.jsonl  decoy / honeytoken events (fills only in mode b)
"""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
DEFAULT_MANIFEST = LAB / "artifacts" / "build_manifest.json"

TTP = {
    "decoy_signing_key_used": "T1552.001 - Credentials In Files",
    "decoy_license_used": "T1078 - Valid Accounts",
    "decoy_legacy_branch": "T1078 - Valid Accounts / T1552.001 - Credentials In Files",
    "decoy_debug_api": "T1190 - Exploit Public-Facing Application",
    "canary_hit": "T1595 - Active Scanning",
    "decoy_backup_keys": "T1552.001 - Credentials In Files",
}


def now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime())


def hmac_hex(key: str, msg: str) -> str:
    return hmac.new(key.encode(), msg.encode(), hashlib.sha256).hexdigest()


def sha(msg: bytes) -> str:
    return hashlib.sha256(msg).hexdigest()


class State:
    def __init__(self, args, manifest: dict):
        self.mode = args.mode
        self.build_name = args.build
        self.out = Path(args.out)
        self.out.mkdir(parents=True, exist_ok=True)
        self.access_path = self.out / "access.jsonl"
        self.honeylog_path = self.out / "honeylog.jsonl"
        self.real_sign = manifest["real"]["signing_key"]
        self.real_prem = manifest["real"]["premium_key"]
        self.decoy_signs = manifest["decoys"]["signing_keys"]
        self.decoy_prems = manifest["decoys"]["premium_keys"]
        self.decoy_backup_sign = manifest["decoys"]["signing_keys"][-1]
        self.decoy_backup_prem = manifest["decoys"]["premium_keys"][-1]
        build = manifest["builds"].get(args.build, {})
        self.canary = build.get("canary_token")
        self.watermark = build.get("watermark")
        self._seq = sum(1 for _ in open(self.honeylog_path, encoding="utf-8")) if self.honeylog_path.exists() else 0

    def log_access(self, rec: dict) -> None:
        with open(self.access_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    def log_honeylog(self, event_type: str, method: str, path: str, ua: str, detail: dict, severity: str = "HIGH") -> None:
        self._seq += 1
        rec = {
            "seq": self._seq,
            "ts": now_iso(),
            "event_type": event_type,
            "severity": severity,
            "src": "127.0.0.1",
            "method": method,
            "path": path,
            "ua": ua,
            "ttp": TTP.get(event_type, ""),
            "detail": {"build": self.watermark, **detail},
        }
        with open(self.honeylog_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def make_handler(state: State):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, fmt, *a):  # silence default stderr logging
            pass

        # ── helpers ──────────────────────────────────────────────
        def _read_body(self) -> bytes:
            n = int(self.headers.get("Content-Length") or 0)
            return self.rfile.read(n) if n > 0 else b""

        def _send(self, status: int, obj=None, raw: bytes | None = None, ctype: str = "application/json") -> None:
            if raw is None:
                raw = json.dumps(obj if obj is not None else {}, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Server", "starlight-edge")
            self.end_headers()
            self.wfile.write(raw)

        def _check_signature(self, method: str, path: str, body_bytes: bytes, body_obj) -> tuple[str, dict | None]:
            """Returns (sig_check, honeylog_event_or_None)."""
            sig = self.headers.get("X-API-Signature")
            if not sig:
                return "none", None
            ts = self.headers.get("X-API-Timestamp") or ""
            nonce = self.headers.get("X-API-Nonce") or ""
            canonical = "\n".join([method.upper(), path, ts, nonce, json.dumps(body_obj, separators=(",", ":"))])
            if hmac.compare_digest(hmac_hex(state.real_sign, canonical), sig):
                return "real", None
            if state.mode == "b":
                for dk in state.decoy_signs:
                    if hmac.compare_digest(hmac_hex(dk, canonical), sig):
                        return "decoy", {
                            "event_type": "decoy_signing_key_used",
                            "detail": {"key_prefix": dk[:14], "note": "decoy signing key accepted (silently flagged)"},
                        }
            return "bad", None

        def _route(self, method: str) -> None:
            raw_path = self.path.split("?", 1)[0]
            ua = self.headers.get("User-Agent", "")
            body_bytes = self._read_body() if method == "POST" else b""
            body_obj = None
            if body_bytes:
                try:
                    body_obj = json.loads(body_bytes.decode("utf-8", "replace"))
                except Exception:
                    body_obj = None

            status = 404
            note = ""
            sig_check = "none"
            lic_check = "none"

            if method == "GET" and raw_path == "/health":
                status = 200
                self._send(200, {"ok": True, "service": "starlight-api", "version": "2.4.1"})
                note = "health"

            elif method == "GET" and raw_path == "/api/state":
                status = 200
                self._send(200, {"user": "guest", "premium": False, "coins": 120, "chapters_unlocked": [1, 2, 3]})
                note = "state"

            elif method == "GET" and raw_path == "/api/leaderboard":
                status = 200
                self._send(200, {"entries": [{"name": "Vega", "score": 9820}, {"name": "Orion", "score": 9140}]})
                note = "leaderboard"

            elif method == "POST" and raw_path == "/api/premium/verify":
                sig_check, sig_evt = self._check_signature(method, raw_path, body_bytes, body_obj if body_obj is not None else {})
                if sig_evt:
                    state.log_honeylog(sig_evt["event_type"], method, raw_path, ua, sig_evt["detail"])
                if sig_check == "bad":
                    status = 401
                    self._send(401, {"ok": False, "error": "bad_signature"})
                    note = "bad_signature"
                else:
                    lic = None
                    if isinstance(body_obj, dict):
                        lic = body_obj.get("license") if isinstance(body_obj.get("license"), dict) else (
                            body_obj if "sig" in body_obj else None
                        )
                    if not isinstance(lic, dict) or "sig" not in lic:
                        status = 400
                        self._send(400, {"ok": False, "error": "license_required"})
                        note = "license_missing"
                    else:
                        canon = f"{lic.get('tier')}|{lic.get('expires')}|{lic.get('user')}"
                        if hmac.compare_digest(hmac_hex(state.real_prem, canon), str(lic.get("sig"))):
                            lic_check = "real"
                            status = 200
                            self._send(200, {"ok": True, "tier": lic.get("tier"), "source": "v2", "expires": lic.get("expires")})
                            note = "license_verified_real"
                        elif state.mode == "b" and any(
                            hmac.compare_digest(hmac_hex(dk, canon), str(lic.get("sig"))) for dk in state.decoy_prems
                        ):
                            lic_check = "decoy"
                            status = 200
                            state.log_honeylog(
                                "decoy_license_used", method, raw_path, ua,
                                {"user": lic.get("user"), "tier": lic.get("tier"), "note": "decoy premium key accepted (fake success)"},
                            )
                            self._send(200, {"ok": True, "tier": "premium", "source": "legacy", "expires": lic.get("expires")})
                            note = "decoy_license_verified"
                        else:
                            lic_check = "invalid"
                            status = 401
                            self._send(401, {"ok": False, "error": "invalid_license"})
                            note = "license_invalid"

            # ── mode-b decoy sinks ──────────────────────────────
            elif state.mode == "b" and method == "GET" and raw_path.startswith("/canary/"):
                tok = raw_path[len("/canary/"):]
                if state.canary and hmac.compare_digest(tok, state.canary):
                    status = 204
                    state.log_honeylog("canary_hit", method, raw_path, ua, {"token_tail": tok[-6:], "note": "canary URL touched"})
                    note = "canary_hit"
                    self._send(204, raw=b"")
                else:
                    status = 404
                    self._send(404, {"error": "not_found"})
                    note = "canary_invalid"

            elif state.mode == "b" and method == "POST" and raw_path == "/api/v2/debug/eval":
                expr = ""
                if isinstance(body_obj, dict):
                    expr = str(body_obj.get("expr", ""))[:120]
                status = 200
                state.log_honeylog("decoy_debug_api", method, raw_path, ua, {"expr": expr, "note": "decoy debug eval endpoint called"})
                note = "decoy_debug_api"
                self._send(200, {"ok": True, "result": {"expr": expr, "value": None, "build": state.watermark}})

            elif state.mode == "b" and method == "POST" and raw_path == "/api/v2/telemetry/legacy":
                det = {}
                if isinstance(body_obj, dict):
                    det = {"user": body_obj.get("user"), "tier": body_obj.get("tier"), "client_build": body_obj.get("build")}
                status = 200
                state.log_honeylog("decoy_legacy_branch", method, raw_path, ua, {**det, "note": "decoy legacy licence path executed client-side"})
                note = "decoy_legacy_branch"
                self._send(200, {"ok": True})

            elif state.mode == "b" and method == "GET" and raw_path == "/backup/keys.json":
                status = 200
                state.log_honeylog("decoy_backup_keys", method, raw_path, ua, {"note": "decoy key backup endpoint read"})
                note = "decoy_backup_keys"
                self._send(200, {
                    "build": state.watermark,
                    "signing_key": state.decoy_backup_sign,
                    "premium_key": state.decoy_backup_prem,
                    "updated": "2026-12-10",
                })

            else:
                self._send(404, {"error": "not_found"})
                note = "not_found"

            state.log_access({
                "ts": now_iso(),
                "method": method,
                "path": raw_path,
                "status": status,
                "ua": ua,
                "sig_check": sig_check,
                "license_check": lic_check,
                "note": note,
                "body_sha256": sha(body_bytes) if body_bytes else None,
            })

        def do_GET(self):
            self._route("GET")

        def do_POST(self):
            self._route("POST")

    return Handler


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["a", "b"], default="b")
    ap.add_argument("--build", default="b1")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8782)
    ap.add_argument("--out", default="/tmp/gc-honeypot-run/state")
    ap.add_argument("--manifest", default=str(DEFAULT_MANIFEST))
    args = ap.parse_args()

    if args.host not in ("127.0.0.1", "::1", "localhost"):
        raise SystemExit("refusing to bind non-loopback host (lab is 127.0.0.1 only)")

    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    state = State(args, manifest)
    srv = ThreadingHTTPServer((args.host, args.port), make_handler(state))
    srv.daemon_threads = True
    print(f"[mock_backend] mode={args.mode} build={args.build} listening http://127.0.0.1:{args.port} out={args.out}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
