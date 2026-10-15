#!/usr/bin/env bash
# End-to-end smoke of the X46 checkpoint push and restore (RUNBOOK.md "Restore smoke").
# A local bare repository stands in for the plans remote, so nothing is pushed anywhere.
# Usage: smoke_restore.sh <declared sha> [scratch dir]
set -euo pipefail
DECLARED=$1
D=${2:-/home/claude/cleverly-beta-plans/_x46/dr_fix/smoke}
RUN="python3 $(dirname "$0")/x46run.py --venv $D/venv --localappdata $D/lad --store $D/store --remote file://$D/remote.git --declared $DECLARED"
rm -rf "$D" && mkdir -p "$D" && git init -q --bare "$D/remote.git"
echo "== 1. build the run environment from uv.lock"
$RUN env | tee "$D/key1.txt"
echo "== 2. first chunk: rate_2000, 2 replicates, pushing every 20 s"
$RUN chunk --part rate_2000 --first 2 --jobs 2 --every 20
$RUN status
echo "== 3. reclaim: lose the scratch, the venv and the store clone"
mv "$D/lad" "$D/lad.lost"; rm -rf "$D/venv" "$D/store"
echo "== 4. rebuild the environment with no uv cache"
UV_NO_CACHE=1 $RUN env | tee "$D/key2.txt"
k1=$(grep -o 'key [0-9a-f]\{12\}' "$D/key1.txt"); k2=$(grep -o 'key [0-9a-f]\{12\}' "$D/key2.txt")
[ "$k1" = "$k2" ] && echo "resume key unchanged after the rebuild: $k1" || { echo "KEY CHANGED: $k1 vs $k2"; exit 1; }
echo "== 5. plant a foreign lock and a stale marker, then restore"
SCRATCH=$(sed -n 's/.*scratch \(.*\)$/\1/p' "$D/key2.txt" | head -1)
mkdir -p "$SCRATCH/checkpoints/x"
printf 'pid=12345\nhost=old-container\nstart=2026-10-15T00:00:00\n' > "$SCRATCH/_lock"
echo 999 > "$SCRATCH/checkpoints/x/stale.started"
$RUN restore
[ ! -e "$SCRATCH/_lock" ] && [ ! -e "$SCRATCH/checkpoints/x/stale.started" ] && echo "lock and marker cleared"
echo "== 6. resume: 3 replicates, 2 restored"
$RUN chunk --part rate_2000 --first 3 --jobs 2 --every 0
grep -h "reusing" "$D"/lad/x46-logs/rate_2000-3-*.log
echo "== 7. rows: restored checkpoints against a fresh fit, and the restored bytes"
cd "${X46_REPO:-/home/claude/cleverly-tmle}"
"$D/venv/bin/python" - "$SCRATCH" "$D/lad.lost" <<'PY'
import hashlib, sys
from pathlib import Path
import pandas as pd
from tests.studies import longitudinal_repeated_crossfit_properties as properties
from tests.studies.evidence import replication
scratch, lost = Path(sys.argv[1]), Path(sys.argv[2])
with replication.checkpoints(scratch / "checkpoints"):
    restored = pd.DataFrame(properties.fit_part("rate_2000", n_jobs=2, first=3))
fresh = pd.DataFrame(properties.fit_part("rate_2000", n_jobs=2, first=3))
pd.testing.assert_frame_equal(restored, fresh)
print(f"rows identical: {len(restored)} rows from checkpoints equal a fresh fit")
old = {p.relative_to(lost.rglob('checkpoints').__next__()): hashlib.sha256(p.read_bytes()).hexdigest()
       for p in lost.rglob("*.pkl.gz")}
new = {p.relative_to(scratch / "checkpoints"): hashlib.sha256(p.read_bytes()).hexdigest()
       for p in (scratch / "checkpoints").rglob("*.pkl.gz")}
assert old and all(new[k] == v for k, v in old.items()), "restored bytes differ"
print(f"restored checkpoints byte-identical: {len(old)} of {len(new)}")
PY
echo "SMOKE PASSED"
