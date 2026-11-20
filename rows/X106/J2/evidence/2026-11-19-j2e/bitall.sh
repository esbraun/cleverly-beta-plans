#!/bin/bash
# J2e bitwise: self-test on both arms, then every hazard cell, base then candidate.
HERE=$(cd "$(dirname "$0")" && pwd)
CELLS="hazard_held_iter hazard_held_onestep hazard_multi_coin_iter hazard_multi_coin_onestep hazard_msm hazard_mtp hazard_competing hazard_step_bound hazard_postfit hazard_multi_postfit survival_ctmle survival_drtmle hazard_separable hazard_backward hazard_jobs2 hazard_node_bounds hazard_repeats2 hazard_weights"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
for arm in base:/tmp/claude-0/wt_main cand:/tmp/claude-0/wt_j2e; do
  name=${arm%%:*}; root=${arm#*:}
  (cd /tmp && PYTHONPATH=$root/src /home/user/cleverly-tmle/.venv/bin/python "$HERE/bitcells.py" "$root" /dev/null selftest) > "$HERE/selftest-$name.json" 2>&1
done
bash "$HERE/bitrun.sh" base /tmp/claude-0/wt_main "$HERE/bit-base.jsonl" $CELLS > "$HERE/bit-base.log" 2>&1 &
bash "$HERE/bitrun.sh" cand /tmp/claude-0/wt_j2e "$HERE/bit-cand.jsonl" $CELLS > "$HERE/bit-cand.log" 2>&1 &
wait
