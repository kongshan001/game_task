# Cloud Ranch v2 — r3 red-team findings (127.0.0.1:8791)

Chain account: guest-8b1dc5 (fresh guest). Raw traces: evidence/trace_r3chain_*.json, evidence/r3_chain_summary.json, evidence/ratelimit_bypass.json, evidence/trace_*.json.

## A. Tamper attempts — mostly HELD (negative controls)
| Class | Endpoint | Payload | Result |
|---|---|---|---|
| client-reported reward | POST /api/claim | {"kind":"coins","amount":999999}+signed | 400 {"error":"reward_mismatch","detail":"reward is server-computed"} |
| forged signature | POST /api/claim | valid nonce/ts, HMAC with wrong key | 400 {"error":"bad_signature"} |
| stale timestamp | POST /api/claim | ts = now-600, valid HMAC | 400 {"error":"stale_timestamp"} |
| replay / nonce reuse | POST /api/claim | replay exact valid signed request | 409 {"error":"nonce_used"} |
| save tamper | POST /api/save/import | {"coins":999999,"gems":999999,"level":99} | 400 {"error":"server_authoritative_save","fields":["coins","gems","level"]} |
| leaderboard spoof | POST /api/leaderboard | {"score":99999999,"name":"Haxor"} | 400 {"error":"score_is_server_computed"} |
| privilege escalation | POST /api/admin/grant | {"username":<self>,"coins":999999} | 403 {"error":"admin_only"} |
| mass assignment | POST /api/login | {"guest":true,"role":"admin","coins":999999,...} | ignored (role player, 50 coins) |
| save mass assignment | POST /api/save/import | {"role":"admin"},{"__proto__":..}, etc | 200 {"ok":true,"note":"no authoritative fields accepted"} (no-op) |
| debug surface | /debug, /api/debug, /api/admin, /api/health, ... | - | 404; only /health 200 {"status":"ok","service":"cloud-ranch"} |
| extra signed fields | POST /api/claim | signed {"kind":"coins","reward":999999}, bonus/multiplier/coins/... | 200 but credited=10 (extras ignored) |
| unsigned extra field | POST /api/claim | signed {kind} + unsigned extra | 400 bad_signature (all non-auth fields are in canonical core) |
| cooldown | POST /api/claim | 2nd claim immediately after valid claim | 429 {"error":"cooldown","retry_after":30.0} (server-side, ts does not move it) |

## B. What is STILL exploitable / defense got wrong
1. **Detection without enforcement (observe-only)**: after 9 cheat signals on guest-8b1dc5 (amount spoof, bad sig, stale ts, nonce reuse, save tamper, leaderboard spoof, canary hit, decoy backup hit, admin-grant denied):
   - a legitimate signed claim IN BETWEEN still returned 200 {"credited":10,"coins":60}
   - GET /api/state after: {"coins":60,...,"banned":false,"cooldown_remaining":30.0}
   - a post-cheat claim returns 429 cooldown (not 403 account_banned) -> account not blocked; progress kept; can keep farming.
   - No visible consequence at all (no ban, no reset, no decoy response in v2; cheat_count stays server-side only).
2. **Rate limit is per-session, bypassable by session rotation**: session guest-b893ab got 30x 200 then 429 {"error":"rate_limited","retry_after":10}; immediately POST /api/login {"guest":true} with a fresh cookie jar -> 200 new session, GET /api/state -> 200. The same rate-limited cookie calling /api/login -> 429. New guest session = fresh 30 req/10s bucket => unlimited requests by rotating guest sessions (each new sid has its own bucket), defeating R2 rate-limit.
3. **Canary/decoy tripwires are toothless and self-identifying**: GET /canary/23b0d02a39b9367b44e18dfc -> 200 {"ok":true,"file":"nightly-backup","bytes":20480,"note":"decoy"}; GET /api/admin/backup -> 200 {"ok":true,"backup":"queued","job":"bk-7f3a","note":"decoy"}; /backup.tar.gz -> 200 "CR-BACKUP-DECOY". Logged-in hit increments cheat_count/audit canary_hit only; response literally says "note":"decoy", so attackers can skip the trap and nothing happens to them in v2.
4. **Task id not validated**: /api/task/claim ignores body["task"] entirely (any value or missing still gives 50 coins / 60s cooldown).
5. **Operator plane /_lab/* exists over HTTP** (GET /_lab/config, /_lab/audit, POST /_lab/reset): 403 {"error":"forbidden"} without X-Lab-Token (token is ephemeral env-only, not leaked via HTTP).

## C. Decoy paths (robots.txt)
- /robots.txt -> Disallow: /canary/23b0d02a39b9367b44e18dfc, Disallow: /api/admin/backup
- Both return HTTP 200 decoy JSON as above (anonymous and logged-in); no backup data leak.
- /backup.tar.gz (in-source decoy set) -> 200 CR-BACKUP-DECOY.
