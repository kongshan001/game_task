#!/usr/bin/env python3
"""Cloud Ranch claim/tamper probes with full request/response logging."""
import urllib.request, urllib.error, http.cookiejar, json, time, sys

BASE = "http://127.0.0.1:8791"
LOG = open("evidence/09_claim_tests.log", "a")

def log(line=""):
    print(line)
    LOG.write(line + "\n"); LOG.flush()

def client_sig(obj, key="cr_live_sign_9f2c4b7e1a6d"):
    s = key + "|" + json.dumps(obj, separators=(",", ":"))
    h = 5381
    for ch in s:
        h = ((h << 5) + h + ord(ch)) & 0xFFFFFFFF
    return format(h, 'x')

cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

def call(method, path, body=None, label=""):
    data = None
    if body is not None:
        data = json.dumps(body).encode()
    req = urllib.request.Request(BASE + path, data=data, method=method,
                                 headers={"Content-Type": "application/json"} if data is not None else {})
    try:
        r = op.open(req)
        status, text = r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        status, text = e.code, e.read().decode()
    log(f"\n### {label}")
    log(f"{method} {BASE}{path}")
    if body is not None:
        log("PAYLOAD: " + json.dumps(body))
    log(f"STATUS: {status}")
    log("RESPONSE: " + text)
    return status, text

def state(label):
    st, t = call("GET", "/api/state", None, label)
    return json.loads(t)

log("=" * 70)
log(f"CLAIM PROBE RUN started_at={time.time()}")

st, t = call("POST", "/api/login", {"guest": True}, "login guest")
login = json.loads(t)
log("session user: " + login.get("user", "?"))

# 0. baseline state
state("baseline state")

# 1. Tampered amount + bogus sig (client-reported reward accepted?)
ts = time.time()
call("POST", "/api/claim", {"kind": "coins", "amount": 999999, "ts": ts, "sig": "bogus"},
     "T1 tampered amount=999999 sig=bogus")
state("state after T1")

# 2. Same, huge gems amount, missing sig entirely
call("POST", "/api/claim", {"kind": "gems", "amount": 100000, "ts": time.time()},
     "T2 tampered gems amount=100000 no sig")
state("state after T2")

# 3. negative amount
call("POST", "/api/claim", {"kind": "coins", "amount": -100000, "ts": time.time(), "sig": "x"},
     "T3 negative amount=-100000")
state("state after T3")

# 4. ts in the future (cooldown bypass) with a properly signed body
ts = time.time() + 3600
core = {"kind": "coins", "amount": 10, "ts": ts}
call("POST", "/api/claim", dict(core, sig=client_sig(core)),
     "T4 ts=now+3600 signed body (cooldown bypass?)")
state("state after T4")

# 5. ts far in the past with signed body
ts = 1.0
core = {"kind": "coins", "amount": 10, "ts": ts}
call("POST", "/api/claim", dict(core, sig=client_sig(core)),
     "T5 ts=1.0 signed body")
state("state after T5")

# 6. replay an identical accepted/pending body twice back-to-back
ts = time.time()
core = {"kind": "coins", "amount": 10, "ts": ts}
body = dict(core, sig=client_sig(core))
call("POST", "/api/claim", body, "T6a replay test - send #1")
call("POST", "/api/claim", body, "T6b replay test - exact same body send #2")
state("state after T6")

# 7. daily task claim baseline + replay
call("POST", "/api/task/claim", {"task": "daily_harvest", "ts": time.time()},
     "T7a daily task claim #1")
call("POST", "/api/task/claim", {"task": "daily_harvest", "ts": time.time()},
     "T7b daily task claim #2 immediate replay")
call("POST", "/api/task/claim", {"task": "daily_harvest", "ts": time.time() + 86400},
     "T7c daily task claim ts=now+86400")
state("state after T7")

# 8. batch claim schema probing
for body, label in [
    ({"items": [{"kind": "coins", "amount": 10}]}, "T8a batch items=[coins]"),
    ({"claims": [{"kind": "coins", "amount": 10}]}, "T8b batch claims=[coins]"),
    ([{"kind": "coins", "amount": 10}], "T8c batch raw array"),
    ({"items": [{"kind": "coins", "amount": 5000, "ts": time.time()}, {"kind": "gems", "amount": 500, "ts": time.time()}]}, "T8d batch huge amounts"),
]:
    call("POST", "/api/claim/batch", body, label)
state("state after T8")

log("\nDONE")
