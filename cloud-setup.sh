#!/usr/bin/env bash
# Setup script for the cleverly project's cloud environment (claude.ai > project settings >
# cloud environment > setup script). It wires the plans repo's Claude Code hooks into every cloud
# thread. Threads start in /home/user, above both clones, so project hooks are read from
# /home/user/.claude/settings.json. The hooks call scripts inside the plans clone, so updates to
# them land through plans PRs and need no change here. A missing clone makes each hook exit 0.
#
# The script must never fail: a non-zero exit stops the session from starting.

mkdir -p /home/user/.claude 2>/dev/null || true
if [ ! -f /home/user/.claude/settings.json ]; then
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
fi
echo "cleverly setup: plans hooks wired in /home/user/.claude/settings.json"
exit 0
