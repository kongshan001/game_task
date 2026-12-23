#!/usr/bin/env python3
"""Cloud Ranch red-team helper: cookie jar, HMAC signing, evidence capture."""
import json, time, hmac, hashlib, http.cookiejar, urllib.request, urllib.error, os, sys

BASE = "http://127.0.0.1:8791"
EV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "evidence")
os.makedirs(EV, exist_ok=True)

class Client:
    def __init__(self, label="acct"):
        self.label = label
        self.cj = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cj))
        self.session_key = None
        self.user = None
        self.seq = 0

    def _save(self, name, data):
        path = os.path.join(EV, name)
        with open(path, "w") as f:
            f.write(data)
        return path

    def req(self, method, path, body=None, headers=None, tag=None, raw=False):
        url = BASE + path
        data = None
        h = {"User-Agent": "cr-redteam/1.0"}
        if headers:
            h.update(headers)
        if body is not None:
            if isinstance(body, (dict, list)):
                data = json.dumps(body, separators=(",", ":")).encode()
            elif isinstance(body, str):
                data = body.encode()
            else:
                data = body
            h.setdefault("Content-Type", "application/json")
        r = urllib.request.Request(url, data=data, headers=h, method=method)
        try:
            resp = self.opener.open(r, timeout=15)
            status = resp.status
            raw_body = resp.read()
            resp_headers = dict(resp.headers)
        except urllib.error.HTTPError as e:
            status = e.code
            raw_body = e.read()
            resp_headers = dict(e.headers)
        text = raw_body.decode("utf-8", "replace")
        try:
            j = json.loads(text)
        except Exception:
            j = None
        self.seq += 1
        if tag:
            rec = {
                "seq": self.seq, "tag": tag, "method": method, "path": path,
                "req_body": body if isinstance(body, (dict, list, str)) else repr(body),
                "req_headers": h, "status": status, "resp_headers": resp_headers,
                "resp_body": text,
            }
            self._save("trace_%s_%s.json" % (self.label, tag), json.dumps(rec, ensure_ascii=False, indent=2))
        return status, j, text, resp_headers

    def login(self, payload=None, tag="login"):
        if payload is None:
            payload = {"guest": True}
        st, j, text, hd = self.req("POST", "/api/login", payload, tag=tag)
        if isinstance(j, dict):
            self.session_key = j.get("session_key") or self.session_key
            self.user = j.get("user") or j.get("uid") or self.user
        return st, j, text, hd

    def nonce(self, tag=None):
        st, j, text, hd = self.req("GET", "/api/nonce", tag=tag)
        return st, (j or {}).get("nonce") if isinstance(j, dict) else None, j, text

    def sign(self, core, path="/api/claim", nonce=None, ts=None, key=None, raw_core=None):
        k = key if key is not None else self.session_key
        if nonce is None:
            _, nonce, _, _ = self.nonce()
        if ts is None:
            ts = int(time.time())
        canon = raw_core if raw_core is not None else json.dumps({kk: core[kk] for kk in sorted(core)}, separators=(",", ":"), ensure_ascii=False)
        msg = "POST|%s|%s|%s|%s" % (path, nonce, ts, canon)
        sig = hmac.new(k.encode(), msg.encode(), hashlib.sha256).hexdigest()
        body = dict(core)
        body.update({"nonce": nonce, "ts": ts, "sig": sig})
        return body

    def signed_post(self, path, core, tag=None, nonce=None, ts=None, key=None, extra=None, raw_core=None):
        body = self.sign(core, path=path, nonce=nonce, ts=ts, key=key, raw_core=raw_core)
        if extra:
            body.update(extra)
        return self.req("POST", path, body, tag=tag)
