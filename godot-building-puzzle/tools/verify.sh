#!/usr/bin/env bash
# 《屿光拼筑》一键验收：导入 → headless 600 帧 → smoke → 真实 GPU 启动 → perf → 截图矩阵 → 媒体自检。
# 用法：bash tools/verify.sh
# 产出：docs/verify_summary.txt；末行 ALL_PASS。
set -euo pipefail
cd "$(dirname "$0")/.."
SUMMARY="docs/verify_summary.txt"
: > "$SUMMARY"
log() { echo "$@" | tee -a "$SUMMARY"; }

log "== verify $(date '+%Y-%m-%d %H:%M:%S') =="
log "loadavg: $(sysctl -n vm.loadavg 2>/dev/null || echo n/a)"

log "== 1. import (headless --editor --quit) =="
godot --headless --path . --editor --quit > /tmp/bp_import.log 2>&1
if grep -nE "SCRIPT ERROR|Parse Error|SHADER ERROR|ERROR:" /tmp/bp_import.log >&2; then
  log "IMPORT_FAIL"; exit 1
fi
log "import clean"

log "== 2. headless 600 frames =="
godot --headless --path . --quit-after 600 > /tmp/bp_headless.log 2>&1
if grep -nE "SCRIPT ERROR|SHADER ERROR|ERROR:" /tmp/bp_headless.log >&2; then
  log "HEADLESS_FAIL"; exit 1
fi
log "headless 600 frames: 0 ERROR"

log "== 3. smoke (pure PuzzleSim) =="
godot --headless --path . -s tools/smoke_building_puzzle.gd > /tmp/bp_smoke.log 2>&1 || true
grep -E "checks=|SMOKE_" /tmp/bp_smoke.log | tail -2 | tee -a "$SUMMARY"
if grep -qE "SCRIPT ERROR|^ERROR:" /tmp/bp_smoke.log; then
  grep -nE "SCRIPT ERROR|^ERROR:" /tmp/bp_smoke.log >&2; log "SMOKE_FAIL"; exit 1
fi
grep -q "BUILDING_PUZZLE_SMOKE_OK" /tmp/bp_smoke.log

log "== 4. real GPU boot (600 frames, no autoplay) =="
godot --path . --resolution 1280x720 --quit-after 600 > /tmp/bp_gpu_boot.log 2>&1 || true
if grep -nE "SCRIPT ERROR|SHADER ERROR|ERROR:" /tmp/bp_gpu_boot.log >&2; then
  log "GPU_BOOT_FAIL"; exit 1
fi
log "GPU: $(grep -m1 'OpenGL API' /tmp/bp_gpu_boot.log || true)"

log "== 5. real GPU autoplay (full level 1 → level 2, 0 ERROR) =="
godot --path . --resolution 1280x720 --fixed-fps 30 --quit-after 480 -- --autoplay > /tmp/bp_autoplay.log 2>&1 || true
grep -E "^\[auto\]" /tmp/bp_autoplay.log | tail -6 | tee -a "$SUMMARY"
if grep -nE "SCRIPT ERROR|SHADER ERROR|ERROR:" /tmp/bp_autoplay.log >&2; then
  log "AUTOPLAY_FAIL"; exit 1
fi
grep -q "\[auto\] finished" /tmp/bp_autoplay.log
grep -q "complete level=0 score=1100" /tmp/bp_autoplay.log

log "== 6. real GPU perf probe =="
godot --path . --resolution 1280x720 -s tools/perf_building_puzzle.gd > /tmp/bp_perf.log 2>&1 || true
grep -E "^GPU=|^method=|fps=|PERF_" /tmp/bp_perf.log | tee -a "$SUMMARY"
grep -q "PERF_BUILDING_PUZZLE_OK" /tmp/bp_perf.log

log "== 7. real GPU screenshots (14 x 1280x720) =="
godot --path . --resolution 1280x720 --fixed-fps 60 -s tools/screenshot_building_puzzle.gd > /tmp/bp_shots.log 2>&1 || true
tail -2 /tmp/bp_shots.log | tee -a "$SUMMARY"
grep -q "BUILDING_PUZZLE_SHOTS_OK" /tmp/bp_shots.log
rm -f docs/shots/*.import

log "== 8. media self-check =="
test -f media/building-puzzle-demo.mp4
test -f media/building-puzzle-demo.gif
gif_bytes=$(stat -f%z media/building-puzzle-demo.gif)
mp4_dur=$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 media/building-puzzle-demo.mp4)
log "mp4: $(stat -f%z media/building-puzzle-demo.mp4) bytes, ${mp4_dur}s; gif: ${gif_bytes} bytes"
test "$gif_bytes" -le 8388608

# README「效果展示」相对链接存在（2–3 图 + GIF + MP4）
for f in $(grep -oE '\]\((docs/shots/[^)]+|media/[^)]+)\)' README.md | sed -E 's/^\]\(//; s/\)$//'); do
  if [ ! -f "$f" ]; then log "README_LINK_MISSING $f"; exit 1; fi
done
log "README media links ok"

log "VERIFY_SUMMARY_OK"
log "ALL_PASS"
