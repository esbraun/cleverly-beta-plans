#!/bin/bash
# g_setup.sh: swap, the library at RUN and its locked environment, once per VM.
set -euo pipefail
. "$(dirname "$0")/g_env.sh"
[ -f /swapfile ] || { sudo fallocate -l 12G /swapfile; sudo chmod 600 /swapfile; sudo mkswap -q /swapfile; sudo swapon /swapfile; }
[ -d "$HOME/tmle" ] || git clone -q https://github.com/esbraun/cleverly-tmle.git "$HOME/tmle"
cd "$HOME/tmle"
git fetch -q origin
git checkout -q --detach "$RUN"
[ "$(git rev-parse HEAD)" = "$RUN" ] && [ -z "$(git status --porcelain)" ] || { echo "not clean at RUN: stop and report"; exit 1; }
uv sync -q --frozen --extra dev --python 3.13
.venv/bin/python "$HERE/stack_check.py" "$HOME/tmle" | tee "$LOGS/stack-$V.txt"
echo "set-up ok"
