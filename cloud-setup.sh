#!/usr/bin/env bash
# Setup script for Claude Code cloud sessions working on the cleverly beta roadmap.
# Paste it into the cloud environment's setup script (claude.ai/code > environment settings).
#
# This script must never fail: a non-zero exit stops the cloud session from starting. So it has
# no `set -e`, every step is optional and guarded with `|| true`, and it always ends with exit 0.
#
# It only warms the toolchain. It does NOT clone the plans repo: add esbraun/cleverly-beta-plans
# to the Claude Code project as a second repository instead (HANDOFF.md, "Cloud sessions").
# The setup script runs once and its filesystem is cached for up to about 7 days, so every
# session still pulls the plans repo and builds its own venv as its first steps.
#
# Assumption to verify on the first session: the working directory is the root of the
# cleverly-tmle clone. If pyproject.toml is not in the working directory, step 2 is skipped.

# 1. uv and Python 3.13 (uv downloads Python from GitHub release assets)
if ! command -v uv >/dev/null 2>&1; then
  python3 -m pip install --quiet --user uv >/dev/null 2>&1 \
    || (curl -LsSf https://astral.sh/uv/install.sh | sh) >/dev/null 2>&1 \
    || true
fi
export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"
if command -v uv >/dev/null 2>&1; then
  uv python install 3.13 >/dev/null 2>&1 || true
fi

# 2. Warm the package cache. A session builds its own venv again; this only makes that fast.
if command -v uv >/dev/null 2>&1 && [ -f pyproject.toml ]; then
  { uv venv -q --python 3.13 .venv && uv pip install -q --python .venv/bin/python -e ".[dev,docs]"; } \
    >/dev/null 2>&1 || echo "setup: venv warm-up failed (the session builds its own venv)"
fi

# 3. rtk v1.0.1 and its Claude Code hook (HANDOFF.md section 7). A session cannot install the
#    hook itself: the permission check refuses edits to ~/.claude/settings.json.
RTK_TAG=v1.0.1
if ! rtk --version 2>/dev/null | grep -q "^rtk ${RTK_TAG#v}"; then
  # Release binary first (checksum-verified by install.sh); source build when github.com
  # release assets are blocked (they return 403 in the built-in environment).
  (curl -fsSL https://raw.githubusercontent.com/rtk-ai/rtk/refs/tags/${RTK_TAG}/install.sh \
     | RTK_VERSION=${RTK_TAG} sh) >/dev/null 2>&1 \
    || cargo install --locked --git https://github.com/rtk-ai/rtk --tag ${RTK_TAG} rtk >/dev/null 2>&1 \
    || echo "setup: rtk install failed (use HANDOFF.md section 7 interim mode)"
fi
for d in "$HOME/.local/bin" "$HOME/.cargo/bin"; do
  [ -x "$d/rtk" ] && ln -sf "$d/rtk" /usr/local/bin/rtk 2>/dev/null && break
done
if command -v rtk >/dev/null 2>&1; then
  rtk init -g --auto-patch --no-trust-filters </dev/null >/dev/null 2>&1 \
    || echo "setup: rtk init failed"
  rtk init --show 2>/dev/null | grep -q "\[ok\] Hook" && echo "rtk: hook installed" \
    || echo "rtk: hook NOT installed"
fi

# 4. Report what the session can and cannot do, for the study-fallback check in HANDOFF.md
echo "cwd: $(pwd)"
[ -f pyproject.toml ] && echo "pyproject.toml: found" || echo "pyproject.toml: NOT in cwd (venv warm-up skipped)"
command -v uv >/dev/null 2>&1 && echo "uv: available" || echo "uv: NOT available"
command -v docker >/dev/null 2>&1 && echo "docker: available" || echo "docker: NOT available (studies with R references go to the local thread)"
command -v Rscript >/dev/null 2>&1 && echo "R: available" || echo "R: not installed"
command -v gh >/dev/null 2>&1 && echo "gh: available (REST through gh api only)" || echo "gh: NOT available"
exit 0
