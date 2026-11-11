#!/usr/bin/env bash
# Setup script for the cleverly project's cloud environment (claude.ai > project settings >
# cloud environment > setup script). It wires the plans repo's Claude Code hooks into every cloud
# thread. Threads start in /home/user, above both clones, so project hooks are read from
# /home/user/.claude/settings.json. The hooks call scripts inside the plans clone, so updates to
# them land through plans PRs and need no change here. A missing clone makes each hook exit 0.
#
# It also installs uv and Python 3.13 and warms the cleverly-tmle package cache, so the first
# `uv venv` of a session is fast. The script must never fail: a non-zero exit stops the session
# from starting. Every step is guarded, and it always ends with exit 0.

# 1. uv and Python 3.13
if ! command -v uv >/dev/null 2>&1; then
  python3 -m pip install --quiet --user uv >/dev/null 2>&1 \
    || (curl -LsSf https://astral.sh/uv/install.sh | sh) >/dev/null 2>&1 \
    || true
fi
export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"
if command -v uv >/dev/null 2>&1; then
  uv python install 3.13 >/dev/null 2>&1 || true
fi

# 2. Warm the package cache. Each session still builds its own venv (guide/environment.md).
if command -v uv >/dev/null 2>&1 && [ -f /home/user/cleverly-tmle/pyproject.toml ]; then
  ( cd /home/user/cleverly-tmle && uv venv -q --python 3.13 .venv \
      && uv pip install -q --python .venv/bin/python -e ".[dev,docs]" ) >/dev/null 2>&1 \
    || echo "cleverly setup: venv warm-up failed (the session builds its own venv)"
fi

# 3. The plans hooks
mkdir -p /home/user/.claude 2>/dev/null || true
if [ -f /home/user/.claude/settings.json ]; then
  echo "cleverly setup: /home/user/.claude/settings.json exists; left unchanged (hooks not added)"
else
  cat > /home/user/.claude/settings.json <<'JSON' || true
{
  "hooks": {
    "SessionStart": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "sh -c 'f=\"/home/user/cleverly-beta-plans/.claude/hooks/run.sh\"; [ -f \"$f\" ] && exec sh \"$f\" session-start; exit 0'",
            "timeout": 40
          }
        ]
      }
    ],
    "PreToolUse": [
      {
        "matcher": "Write|Edit|MultiEdit|NotebookEdit",
        "hooks": [
          {
            "type": "command",
            "command": "sh -c 'f=\"/home/user/cleverly-beta-plans/.claude/hooks/run.sh\"; [ -f \"$f\" ] && exec sh \"$f\" pre-write; exit 0'",
            "timeout": 15
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "sh -c 'f=\"/home/user/cleverly-beta-plans/.claude/hooks/run.sh\"; [ -f \"$f\" ] && exec sh \"$f\" stop; exit 0'",
            "timeout": 40
          }
        ]
      }
    ]
  }
}
JSON
  echo "cleverly setup: plans hooks wired in /home/user/.claude/settings.json"
fi
command -v uv >/dev/null 2>&1 && echo "cleverly setup: uv available" || echo "cleverly setup: uv NOT available"
exit 0
