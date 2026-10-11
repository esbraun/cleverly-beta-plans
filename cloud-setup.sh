#!/usr/bin/env bash
# Setup script for Claude Code cloud sessions working on the cleverly beta roadmap.
# Paste it into the cloud environment's setup script (claude.ai/code > environment settings).
# It assumes the session's repository is esbraun/cleverly-tmle, cloned in the working directory,
# and that GitHub auth (GH_TOKEN or the GitHub app) can read the private plans repository.
set -euo pipefail

# 1. Python toolchain
if ! command -v uv >/dev/null 2>&1; then
  python3 -m pip install --quiet --user uv || curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"
fi
uv venv -q --python 3.13 .venv
uv pip install -q --python .venv/bin/python -e ".[dev,docs]"

# 2. Shared orchestration state (plans, reviews, progress, TRACKER, AGENT-BRIEF, HANDOFF)
PLANS_DIR="../cleverly-beta-plans"
if [ ! -d "$PLANS_DIR/.git" ]; then
  if command -v gh >/dev/null 2>&1; then
    gh repo clone esbraun/cleverly-beta-plans "$PLANS_DIR"
  else
    git clone https://github.com/esbraun/cleverly-beta-plans.git "$PLANS_DIR"
  fi
fi
git -C "$PLANS_DIR" pull --rebase --quiet || true

# 3. Report what the session can and cannot do, for the study-fallback check in HANDOFF.md
echo "python: $(.venv/bin/python --version)"
command -v docker >/dev/null 2>&1 && echo "docker: available" || echo "docker: NOT available (studies with R references go to the local thread)"
command -v Rscript >/dev/null 2>&1 && echo "R: available" || echo "R: not installed"
command -v gh >/dev/null 2>&1 && echo "gh: available" || echo "gh: NOT available (PR creation and merges need it)"
