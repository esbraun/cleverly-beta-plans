#!/usr/bin/env bash
# Setup script for the cleverly project's cloud environment (claude.ai > project settings >
# cloud environment > setup script). It wires the plans repo's Claude Code hooks into every cloud
# thread. Threads start in /home/user, above both clones, so project hooks are read from
# /home/user/.claude/settings.json. The hooks call scripts inside the plans clone, so updates to
# them land through plans PRs and need no change here. A missing clone makes each hook exit 0.
#
# It also makes sure uv and Python 3.13 are present. It does not build a venv: that install is
# heavy enough to run past the setup time limit, and each session builds its own venv anyway
# (guide/environment.md). The script must never fail or hang: every network step has a timeout,
# every step is guarded, and it always ends with exit 0.

echo "cleverly setup: start"

# 1. uv and Python 3.13 (each step capped at 60 seconds)
export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"
if ! command -v uv >/dev/null 2>&1; then
  timeout 60 python3 -m pip install --quiet --user uv >/dev/null 2>&1 || true
fi
if command -v uv >/dev/null 2>&1; then
  timeout 60 uv python install 3.13 >/dev/null 2>&1 || echo "cleverly setup: Python 3.13 install skipped"
fi

# 2. The plans hooks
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
echo "cleverly setup: done"
exit 0
