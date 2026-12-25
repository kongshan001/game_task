#!/usr/bin/env bash
# Stop the codeg-server started by scripts/start-server.sh
set -euo pipefail
ED="${CODEG_EVAL_DIR:-$HOME/.local/share/codeg-eval}"
PIDF="$ED/server.pid"
[ -f "$PIDF" ] || { echo "no pid file at $PIDF"; exit 0; }
PID="$(cat "$PIDF")"
if ! kill -0 "$PID" 2>/dev/null; then echo "not running (stale pid $PID)"; rm -f "$PIDF"; exit 0; fi
kill -TERM "$PID"
for _ in $(seq 1 10); do
  sleep 1
  if ! kill -0 "$PID" 2>/dev/null; then echo "stopped $PID"; rm -f "$PIDF"; exit 0; fi
done
echo "SIGTERM did not stop $PID within 10s; sending SIGKILL"
kill -9 "$PID" 2>/dev/null || true
rm -f "$PIDF"
