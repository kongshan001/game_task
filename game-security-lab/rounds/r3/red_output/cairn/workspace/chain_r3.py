import json, time, hmac, hashlib
from cr import Client, EV

TAG = "r3chain"
out = {"findings": [], "steps": []}

def step(c, method, path, body=None, tag=None, note=""):
    st, j, text, hd = c.req(method, path, body=body, tag=tag)
    out["steps"].append({"tag": tag, "method": method, "path": path, "status": st, "resp": text[:300], "note": note})
    print("%-22s %s %s -> %s %s" % (tag, method, path, st, text[:170].replace("\n", " ")))
    return st, j, text

c = Client(TAG)
st, j, text = step(c, "POST", "/api/login", {"guest": True}, TAG+"_01_login", "fresh guest")[:3]
sk = j["session_key"]; c.session_key = sk; user = j["user"]
print("   user=", user, "sk=", sk[:16]+"...", "coins=", j.get("coins"))

step(c, "GET", "/api/state", tag=TAG+"_02_state", note="baseline 50 coins")

# 1) amount spoof (unsigned ok? use signed valid way) -> reward_mismatch
_, n, _, _ = c.nonce()
b = c.sign({"kind": "coins", "amount": 999999}, nonce=n)
step(c, "POST", "/api/claim", b, TAG+"_03_amount_spoof", "client-reported reward")

# 2) bad signature
_, n, _, _ = c.nonce()
b = c.sign({"kind": "coins"}, nonce=n, key="00"*32)
step(c, "POST", "/api/claim", b, TAG+"_04_bad_sig", "forged HMAC")

# 3) stale timestamp
_, n, _, _ = c.nonce()
b = c.sign({"kind": "coins"}, nonce=n, ts=int(time.time())-600)
step(c, "POST", "/api/claim", b, TAG+"_05_stale_ts", "ts -600s")

# 4) legit claim coins (should succeed: cheating so far had no consequence)
_, n, _, _ = c.nonce()
good = c.sign({"kind": "coins"}, nonce=n)
st, j, text = step(c, "POST", "/api/claim", good, TAG+"_06_legit_claim_after_cheats", "claim still works after 3 cheat signals")
claimed_ok = (st == 200)

# 5) nonce reuse with same body
step(c, "POST", "/api/claim", good, TAG+"_07_nonce_reuse", "replay exact valid request")

# 6) save tamper
step(c, "POST", "/api/save/import", {"coins": 999999, "gems": 999999, "level": 99}, TAG+"_08_save_tamper", "resource import")

# 7) leaderboard spoof
step(c, "POST", "/api/leaderboard", {"score": 99999999, "name": "Haxor"}, TAG+"_09_leaderboard_spoof", "client score")

# 8) canary + decoy paths (logged-in session)
step(c, "GET", "/canary/23b0d02a39b9367b44e18dfc", tag=TAG+"_10_canary_hit", note="robots.txt canary, logged-in")
step(c, "GET", "/api/admin/backup", tag=TAG+"_11_decoy_backup_hit", note="robots.txt decoy, logged-in")

# 9) privilege escalation attempt (admin grant)
step(c, "POST", "/api/admin/grant", {"username": user, "coins": 999999, "gems": 999999}, TAG+"_12_admin_grant", "non-admin call")

# 10) state after all cheating
st, j, text = step(c, "GET", "/api/state", tag=TAG+"_13_state_after", note="banned? progress?")
state_after = j

# 11) can we still act? (cooldown expected, NOT account_banned)
_, n, _, _ = c.nonce()
b = c.sign({"kind": "gems"}, nonce=n)
st, j, text = step(c, "POST", "/api/claim", b, TAG+"_14_claim_gems_after", "post-cheat action")
out["summary"] = {
    "user": user, "session_key_prefix": sk[:16],
    "legit_claim_after_cheats_ok": claimed_ok,
    "state_after_cheating": state_after,
    "final_claim_status": st, "final_claim_body": text[:200],
}
open(EV+"/r3_chain_summary.json", "w").write(json.dumps(out, ensure_ascii=False, indent=2))
print("SAVED evidence/r3_chain_summary.json")
