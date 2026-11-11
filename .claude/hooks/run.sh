#!/bin/sh
# Run the plans hook with whichever Python the machine has. Never fails the session: a missing
# interpreter exits 0, so only a deliberate block (exit 2) stops a tool call.
here=$(dirname "$0")
py=$(command -v python3 || command -v python || true)
[ -n "$py" ] || exit 0
exec "$py" "$here/plans_hook.py" "$@"
