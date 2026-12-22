#!/bin/bash
# g_setup.sh: swap, the library at RUN and its locked environment, once per VM.
set -euo pipefail
. "$(dirname "$0")/g_env.sh"
if ! swapon --show | grep -q /swapfile; then
  sudo fallocate -l 12G /swapfile; sudo chmod 600 /swapfile; sudo mkswap /swapfile > /dev/null; sudo swapon /swapfile
fi
# One commit only: the full history would nearly fill the 40 GB disk.
[ -d "$HOME/tmle/.git" ] || git init -q "$HOME/tmle"
cd "$HOME/tmle"
git fetch -q --depth 1 https://github.com/esbraun/cleverly-tmle.git "$RUN"
git checkout -q --detach "$RUN"
[ "$(git rev-parse HEAD)" = "$RUN" ] && [ -z "$(git status --porcelain)" ] || { echo "not clean at RUN: stop and report"; exit 1; }
uv sync -q --frozen --extra dev --python 3.13
.venv/bin/python "$HERE/stack_check.py" "$HOME/tmle" | tee "$LOGS/stack-$V-$(hostname -s).txt"
echo "set-up ok"
