#!/usr/bin/env bash
# Codeg v0.59.0 server — loopback only, Computer Use on (T-20261224-024)
#   CODEG_EVAL_DIR  (~/.local/share/codeg-eval)  token/pid/log 目录
#   CODEG_BIN       (~/.local/bin/codeg-server)  安装的 server
#   CODEG_STATIC_DIR(~/.local/share/codeg/web)   web 资源
#   CODEG_PORT      (3088; 默认 3080 被本机 dsh web 占用)
#   CODEG_PROXY     (可选: 仅当需要下载 cua-driver / npx 适配器时，例如 http://127.0.0.1:7897)
set -euo pipefail

ED="${CODEG_EVAL_DIR:-$HOME/.local/share/codeg-eval}"
BIN="${CODEG_BIN:-$HOME/.local/bin/codeg-server}"
WEB="${CODEG_STATIC_DIR:-$HOME/.local/share/codeg/web}"
TOKEN_FILE="$ED/token"
PORT="${CODEG_PORT:-3088}"

[ -x "$BIN" ] || { echo "codeg-server not found at $BIN"; exit 1; }
mkdir -p "$ED/logs"
if [ ! -f "$TOKEN_FILE" ]; then
  umask 077
  python3 -c "import secrets; print(secrets.token_urlsafe(24))" > "$TOKEN_FILE"
  chmod 600 "$TOKEN_FILE"
  echo "generated token -> $TOKEN_FILE"
fi

if [ -f "$ED/server.pid" ] && kill -0 "$(cat "$ED/server.pid")" 2>/dev/null; then
  echo "already running pid $(cat "$ED/server.pid")"
  exit 0
fi

export CODEG_HOST=127.0.0.1 CODEG_PORT="$PORT" CODEG_BRIDGE_PORTS=off \
       CODEG_STATIC_DIR="$WEB" CODEG_COMPUTER_USE=1 \
       CODEG_TOKEN="$(cat "$TOKEN_FILE")"
if [ -n "${CODEG_PROXY:-}" ]; then
  export HTTPS_PROXY="$CODEG_PROXY" HTTP_PROXY="$CODEG_PROXY" NO_PROXY=127.0.0.1,localhost
fi

# Detach into a new session so the server outlives this shell.
python3 - "$BIN" "$ED/logs/server.log" "$ED/server.pid" <<'PY'
import os, subprocess, sys
binp, logp, pidf = sys.argv[1:4]
log = open(logp, "ab")
p = subprocess.Popen([binp], stdin=subprocess.DEVNULL, stdout=log, stderr=log, start_new_session=True)
open(pidf, "w").write(str(p.pid))
print("started pid", p.pid, "-> http://127.0.0.1:" + os.environ.get("CODEG_PORT", "3088"))
PY
chmod 700 "$ED/logs"; chmod 600 "$ED/logs/server.log" 2>/dev/null || true
