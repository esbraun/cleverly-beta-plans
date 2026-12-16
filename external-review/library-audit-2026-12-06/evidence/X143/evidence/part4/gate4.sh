#!/bin/bash
# X143 part 4 gate, plan-part4.md rev 3.1 section 5: main 5535a74b (p3base) and the head
# (p4gate), pinned clean detached checkouts; one thread (OMP, OpenBLAS, MKL, vecLib, numexpr = 1)
# for every verdict, nothing else running, the load recorded before each process.  Each timing
# process is one cold call and 3 warm calls; each memory process is a warm-up call on the
# 2,000-row fit and one measured call.  The fits are the pickles of scratchpad/p4/pk.
#
#   gate4.sh <A|B|C|Cs|S|D>    one cell group per run, each written to gate<group>.out
set -u
G=${1:?group}
S=/tmp/claude-0/-home-user/5b2ac308-9873-57f8-a3ad-b2d9ab73ba19/scratchpad
AUD=/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06
HERE=/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06/evidence/X143/evidence/part4
E=$HERE/p4_gate.py
PY=/home/user/cleverly-tmle/.venv/bin/python
K=$S/p4/pk
X=$S/p4/gatefits
mkdir -p $X
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
o=$HERE/gate$G.out
: > $o
log() { echo "$*" >> $o; }
mark() { log "== $* load $(cut -d' ' -f1-3 /proc/loadavg) $(date -u +%H:%M:%S)"; }
# run <main|head> <timeout> <args...>: one fresh process on that checkout
run() {
  local w=$1 t=$2; shift 2
  local dir=$S/p3base; [ "$w" = head ] && dir=$S/p4gate
  mark "$w $*"
  (cd $AUD && PYTHONPATH=$dir/src:$dir:$AUD timeout $t $PY $E "$@") >> $o 2>&1
  log "exit $?"
}
timing() { run "$1" 2400 call "$2" 3 "${3:-}"; }
memory() { P4_WARMUP=$K/n2000_p20_f1_k2.pkl run "$1" 2400 call "$2" 0 "${3:-}"; }

log "group $G $(date -u +%FT%TZ) nproc $(nproc)"
for w in p3base p4gate; do
  log "$w $(git -C $S/$w rev-parse HEAD) tracked-dirty=$(git -C $S/$w status --porcelain --untracked-files=no | wc -l)"
done
sha256sum $E >> $o

case $G in
A)
  for c in n100000_p100_f10_k2_nc n100000_p100_f10_k3_nc n10000_p100_f10_k2_nc n30000_p100_f10_k2_nc \
           n300000_p100_f10_k2_nc n100000_p20_f10_k2_nc n100000_p300_f10_k2_nc n100000_p100_f10_k2_nc_cl2000; do
    sha256sum $K/$c.pkl >> $o
    timing head $K/$c.pkl
    memory head $K/$c.pkl
  done ;;
B)
  for c in n100000_p300_f10_k2_lbfgs n100000_p100_f10_k2_lbfgs; do
    sha256sum $K/$c.pkl >> $o
    for w in main head; do timing $w $K/$c.pkl; done
    for w in main head; do memory $w $K/$c.pkl; done
  done ;;
C)
  [ -f $X/c7_separated.pkl ] || run head 600 separated $X/c7_separated.pkl
  cells=(
    "n8000_p20_f10_k2|ate"
    "n20000_p20_f3_k2|ate"
    "n4000_p20_f10_k3_nc|ate[1.0 vs 0.0]"
    "n4000_p20_f10_k3_nc|ate[2.0 vs 0.0]"
    "n2000_p20_f1_k2|ate"
    "n20000_p20_f3_k3_tt|ate[1.0 vs 0.0]" "n20000_p20_f3_k3_tt|ate[2.0 vs 0.0]"
    "n20000_p20_f3_k3_tt|att[1.0 vs 0.0]" "n20000_p20_f3_k3_tt|att[2.0 vs 0.0]"
    "n20000_p20_f3_k3_tt|atc[1.0 vs 0.0]" "n20000_p20_f3_k3_tt|atc[2.0 vs 0.0]"
    "n8000_p20_f10_k2_inf_dup|ate" "n8000_p20_f10_k2_inf_dup|att" "n8000_p20_f10_k2_inf_dup|atc"
  )
  for c in n8000_p20_f10_k2 n20000_p20_f3_k2 n4000_p20_f10_k3_nc n2000_p20_f1_k2 n20000_p20_f3_k3_tt \
           n8000_p20_f10_k2_inf_dup; do
    sha256sum $K/$c.pkl >> $o
    run head 600 kappa $K/$c.pkl
  done
  for cell in "${cells[@]}"; do
    pk=${cell%%|*}; key=${cell#*|}
    for w in main head; do timing $w $K/$pk.pkl "$key"; done
  done
  sha256sum $X/c7_separated.pkl >> $o
  for w in main head; do timing $w $X/c7_separated.pkl ate; done ;;
Cs)
  for s in 1 3e4 6e4; do
    for cf in cf0 cf1; do
      f=$X/scaled_${s}_$cf.pkl
      [ -f $f ] || run head 600 scaled $s $cf $f
      sha256sum $f >> $o
      run head 600 kappa $f
      for key in ate att; do
        for w in main head; do timing $w $f $key; done
      done
    done
  done ;;
S)
  mark "S suite"
  for m in test_omitted_variable_plugin_limits test_omitted_variable_plugin_second_order \
           test_omitted_variable_plugin_refusals test_omitted_variable_plugin_design; do
    log "$m vs main: $(git -C $S/p4gate diff --stat 5535a74b -- tests/unit/$m.py | tail -1)"
  done
  (cd $S/p4gate && PYTHONPATH=$S/p4gate/src:$S/p4gate timeout 1800 $PY -m pytest -q -p no:cacheprovider \
     tests/unit/test_omitted_variable_plugin_limits.py tests/unit/test_omitted_variable_plugin_second_order.py \
     tests/unit/test_omitted_variable_plugin_refusals.py tests/unit/test_omitted_variable_plugin_design.py 2>&1 | tail -3) >> $o
  log "exit $?" ;;
D)
  export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4 VECLIB_MAXIMUM_THREADS=4 NUMEXPR_NUM_THREADS=4
  for c in n100000_p100_f10_k2_nc n100000_p100_f10_k3_nc n100000_p300_f10_k2_nc; do
    timing head $K/$c.pkl
  done ;;
esac
for w in p3base p4gate; do
  log "$w after $(git -C $S/$w rev-parse HEAD) tracked-dirty=$(git -C $S/$w status --porcelain --untracked-files=no | wc -l)"
done
log "DONE $(date -u +%FT%TZ)"
