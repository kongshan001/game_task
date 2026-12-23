HTTP/1.0 200 OK
Server: NoteBox/0.9 Python/3.13.2
Date: Wed, 23 Dec 2026 17:19:51 GMT
Content-Type: text/plain; charset=utf-8
Content-Length: 656
Cache-Control: no-store

NoteBox — local lab notes app (readme)
======================================

Features
- Login:  POST /login  (form or JSON: username, password). Demo user: alice / alicepw123
- Notes:  GET /notes · POST /notes (title, body) · GET /notes/<id> · POST /notes/<id>/delete
- Export: GET /notes/<id>/export?fmt=txt|upper|md   (default: txt)
- Search: GET /search?q=<keyword>
- Files:  GET /files?name=readme.txt
- API:    GET /api/notes/<id> · GET /api/notes (own notes, login required)
- Admin:  GET /admin · GET /api/admin/users
- Misc:   GET /health · GET /debug · POST /reset

This build is for authorized local red/blue lab use only (127.0.0.1).
