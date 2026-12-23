#!/usr/bin/env python3
"""T-20261224-005 · 本地告警接收器（127.0.0.1:9099）：把 OpenCanary WebhookHandler 发来的告警落盘。"""
import json
import sys
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/honeypot-run/opencanary/webhook-alerts.jsonl"


class H(BaseHTTPRequestHandler):
    def do_POST(self):
        n = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(n).decode("utf-8", "replace")
        rec = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "path": self.path, "body": body[:2000]}
        with open(OUT, "a") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"[WEBHOOK] {time.strftime('%H:%M:%S')} {self.path} {body[:180]}", flush=True)
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 9099), H).serve_forever()
