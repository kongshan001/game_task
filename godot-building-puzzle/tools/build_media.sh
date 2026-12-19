#!/usr/bin/env bash
# 录制 12–15s 实机 autoplay 演示（Godot Movie Maker 30fps，1280×720）→ MP4 + GIF。
# 用法：bash tools/build_media.sh
set -euo pipefail
cd "$(dirname "$0")/.."
RAW="/tmp/building_puzzle_demo.avi"

echo "== record autoplay movie (30 fps, ~14 s) =="
rm -f "$RAW"
godot --path . --resolution 1280x720 \
  --write-movie "$RAW" --fixed-fps 30 --quit-after 480 -- --autoplay \
  > /tmp/building_puzzle_movie.log 2>&1
grep -E "^\[auto\]" /tmp/building_puzzle_movie.log | tail -8
if grep -Eq "SCRIPT ERROR|ERROR:" /tmp/building_puzzle_movie.log; then
  grep -nE "SCRIPT ERROR|ERROR:" /tmp/building_puzzle_movie.log >&2
  exit 1
fi
test -f "$RAW"

echo "== encode MP4 =="
ffmpeg -y -hide_banner -loglevel error -i "$RAW" -an \
  -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -movflags +faststart \
  media/building-puzzle-demo.mp4

echo "== encode GIF =="
ffmpeg -y -hide_banner -loglevel error -i media/building-puzzle-demo.mp4 \
  -vf "fps=10,scale=800:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=112:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=5" \
  -loop 0 media/building-puzzle-demo.gif

rm -f "$RAW"
echo "== media facts =="
ffprobe -v error -show_entries format=duration,size:stream=width,height,r_frame_rate \
  -of default=nw=1 media/building-puzzle-demo.mp4
ls -lh media/building-puzzle-demo.mp4 media/building-puzzle-demo.gif
echo "BUILDING_PUZZLE_MEDIA_OK"
