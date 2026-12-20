#!/bin/bash
# Sourced only by short.sh on a freshly prepared worker. Replace the shell so its
# TERM, INT and HUP reach the process supervising both child sessions directly.
set -euo pipefail
export R_DEST="$dest"
exec "$py" -B -u briefs/R_worker.py "$root" "$SECONDS" "$@"
