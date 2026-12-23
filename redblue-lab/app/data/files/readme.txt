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
