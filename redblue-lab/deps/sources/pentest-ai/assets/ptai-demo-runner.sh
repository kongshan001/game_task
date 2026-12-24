#!/usr/bin/env bash
# Live `ptai demo` recording. This is the README GIF: a real scan of the
# bundled vulnerable app, oracle-VERIFIED findings, a live capsule replay,
# then the hardened twin at 0 findings. No mocked engagement.
#
#   asciinema rec --overwrite --cols 102 --rows 24 \
#     -t "ptai demo: oracle-VERIFIED findings, then the hardened twin" \
#     -c "bash assets/ptai-demo-runner.sh" assets/ptai-demo.cast
#   agg --theme dracula --font-size 15 --speed 1.05 --idle-time-limit 0.6 \
#     --cols 102 --rows 24 --last-frame-duration 5 \
#     assets/ptai-demo.cast assets/ptai-demo.gif
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
export PATH="$ROOT/.venv/bin:${PATH:-/usr/bin}"
export PENTEST_AI_AUP_ACCEPTED=1
export FORCE_COLOR=1
export TERM=xterm-256color
export COLUMNS=102
export LINES=24

WORKDIR="$(mktemp -d)"
trap 'rm -rf "$WORKDIR"' EXIT
cd "$WORKDIR"

printf '\033[1;36m❯\033[0m ptai demo\n'
sleep 0.5
ptai demo --capsule ptai-demo-capsule.json
sleep 1.2
