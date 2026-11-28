#!/bin/bash
# Resident memory of the default-library cells (review M1 of the allowance): the eight fitted gap
# cells and seven held-out cells, one fresh process per cell (rss_gap.py), split over parallel
# shards.  Resumes: finished cells are skipped.
set -u
E=$(dirname "$(readlink -f "$0")")
: "${MAIN:?set MAIN}"; PY=${PY:-python}; SHARDS=${SHARDS:-4}
export PYTHONPATH="$MAIN/src"
git -C "$MAIN" rev-parse HEAD > "$E/rss-head.txt"
$PY - "$E" "$SHARDS" <<'PY'
import json, sys
from pathlib import Path
E, k = Path(sys.argv[1]), int(sys.argv[2])
cells = json.loads((E / "cases-rss.json").read_text())
for i in range(k):
    (E / f"rss-shard-{i}.json").write_text(json.dumps(cells[i::k]))
PY
for ((i = 0; i < SHARDS; i++)); do
  $PY "$E/rss_gap.py" "$E/rss-$i.jsonl" "$E/rss-shard-$i.json" > "$E/rss-$i.log" 2>&1 &
done
wait
echo done
