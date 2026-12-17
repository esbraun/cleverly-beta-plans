#!/usr/bin/env bash
# Run the 9z ladder's cells in order, one at a time, skipping a cell whose record is final.
# Usage: run_ladder.sh <cleverly src dir> <scratch dir> [spec glob]
# Keeps each record.json in out/<cell>.json beside this script.
set -u
SRC=$1; SCRATCH=$2; GLOB=${3:-*}
HERE=$(cd "$(dirname "$0")" && pwd)
AUDIT="$HERE/../../../external-review/library-audit-2026-12-06"
PY=/home/user/cleverly-tmle/.venv/bin/python
mkdir -p "$HERE/out" "$SCRATCH"
cd "$AUDIT"
for spec in "$HERE"/specs/$GLOB.json; do
  id=$(basename "$spec" .json); id=${id#*-}
  if [ -f "$HERE/out/$id.json" ] && grep -qv '"status": "\(error\|killed\)"' <(grep -o '"status": "[a-z_]*"' "$HERE/out/$id.json" | head -1); then
    echo "skip $id"; continue
  fi
  rm -rf "$SCRATCH/$id"
  PYTHONPATH="$SRC" "$PY" -m harness cell "$spec" --out "$SCRATCH/$id"
  cp "$SCRATCH/$id/record.json" "$HERE/out/$id.json"
done
