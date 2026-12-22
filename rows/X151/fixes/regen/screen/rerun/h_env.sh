# Sourced by every script of brief-rerun-cloud.md, with DIR (the study directory) and RUN exported.
: "${DIR:?export DIR first}" "${RUN:?export RUN first}"
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
REPO=${REPO:-/home/user/cleverly-tmle} PLANS=${PLANS:-/home/user/cleverly-beta-plans}
W=${WROOT:-/tmp/claude-0/x151-rerun}/$DIR          # everything this row writes outside the repositories
R=$W/tmle P=$W/plans O=$W/out LOG=$W/run.log DONE=$W/run.rc PUSHLOG=$W/push.log
BR=claude/x151-rerun-$DIR
Q=rows/X151/fixes/regen/screen/run/$DIR
SLUG=$(awk -F'\t' -v d="$DIR" '$1==d{print $2}' "$HERE/../../slugs.tsv")
JOBS=${JOBS:-$(nproc --all)}
# CK is what a relaunch resumes from. few-cluster-confirm has no checkpoint, so CK is empty.
case $DIR in
  few-cluster-confirm) CK= ;;
  continuous_time_longitudinal) CK=$O ;;
  *) [ -n "$SLUG" ] || { echo "$DIR has no slug: stop and report"; exit 1; }
     CK=${RUNS:-$HOME/.cache/cleverly/runs}/$SLUG ;;
esac
# The shared driver form copies nothing into the study directory, so h_finish.sh does.
SHARED= FLAGS=
case $DIR in
  multi_arm_tmle3) SHARED=1 FLAGS=--skip-reference ;;      # reuses its committed R rows
  omitted_variable_bound_plugin) SHARED=1 FLAGS=--keep-cache ;;   # so a restart during x26 reuses the study
  tmle_mar_arm_indexed_cvtmle) SHARED=1 ;;
esac
X26=tests/diagnostics/x26_crossfit_bias                    # reruns with omitted_variable_bound_plugin
export UV_PROJECT_ENVIRONMENT=${VENV:-/tmp/claude-0/x151-rerun/venv}
PY=$UV_PROJECT_ENVIRONMENT/bin/python
export PYTHONPATH=$R/src:$R
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
mkdir -p "$W"
alive() { case $(ps -o stat= -p "$(cat "$1" 2> /dev/null || echo 0)" 2> /dev/null) in ""|Z*) return 1 ;; esac; }  # a zombie is dead
