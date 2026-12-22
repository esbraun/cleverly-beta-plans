#!/bin/bash
# g_merge.sh RUN KEYS: combine the 736 keys in KEYS into the record, set the record's run commit,
# then run the declared primary. On Claude Cloud. Pushes branch claude/x151-rerun-few_cluster_point_estimands.
set -euo pipefail
RUN=$1 M=$2
HERE=$(cd "$(dirname "$0")" && pwd)
T=/home/user/cleverly-tmle R=/tmp/claude-0/x151-rerun-fcpe BR=claude/x151-rerun-few_cluster_point_estimands
D=tests/canonical/few_cluster_point_estimands
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export UV_PROJECT_ENVIRONMENT=/tmp/claude-0/x151-rerun-venv PYTHONPATH=$R/src:$R
[ "$(ls "$M"/*/done | wc -l)" = 736 ] || { echo "not 736 finished keys"; exit 1; }
[ "$(tail -qn 1 "$M"/*/key.csv | cut -d, -f4 | sort -u)" = 8000 ] || { echo "a key is not at 8000 draws"; exit 1; }
git -C $T fetch -q origin
git -C $T push origin "$RUN:refs/heads/$BR"
git -C $T fetch -q origin $BR
git -C $T worktree add -q -B x151-rerun-fcpe --track $R origin/$BR
cd $R
uv sync -q --frozen --extra dev --python 3.13
PY=$UV_PROJECT_ENVIRONMENT/bin/python
$PY "$HERE/stack_check.py" $R
$PY -m tests.studies.few_cluster_point_estimands --combine --output "$M"
# The one authorised source edit: the commit the property run was fitted at.
grep -q '^PROPERTY_RUN_COMMIT.*"[0-9a-f]\{40\}"' tests/studies/few_cluster_point_estimands.py
sed -i "/^PROPERTY_RUN_COMMIT/s/\"[0-9a-f]\{40\}\"/\"$RUN\"/" tests/studies/few_cluster_point_estimands.py
grep -q "^PROPERTY_RUN_COMMIT.*$RUN" tests/studies/few_cluster_point_estimands.py
git add -A $D tests/studies/few_cluster_point_estimands.py
git commit -qm "few-cluster-point-estimands: property record at ${RUN:0:12} (X151 F5, fix)"
git push -q origin "HEAD:$BR"
rm -rf /tmp/claude-0/x151-rerun-fcpe-out
rc=0
$PY -u -m $(echo $D | tr / .).regenerate --output /tmp/claude-0/x151-rerun-fcpe-out --jobs "$(nproc --all)" || rc=$?
[ -f /tmp/claude-0/x151-rerun-fcpe-out/manifest.json ] || { echo "the primary failed, rc=$rc: commit nothing, report"; exit 1; }
git add -A $D
git commit -qm "few-cluster-point-estimands: primary at ${RUN:0:12} (X151 F5, fix)"
git push -q origin "HEAD:$BR"
echo "merged and pushed, primary rc=$rc (non-zero with a manifest is a red verdict)"
