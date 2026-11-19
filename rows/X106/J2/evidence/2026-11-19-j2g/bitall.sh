#!/bin/bash
# J2g bitwise: every hazard cell plus the path cells, base (main 2e52eb6) then candidate (J2g).
HERE=$(cd "$(dirname "$0")" && pwd)
CELLS="hazard_paths_t4 hazard_paths_t8 hazard_paths_t12 hazard_policy_paths_t8 hazard_held_iter hazard_held_onestep hazard_multi_coin_iter hazard_multi_coin_onestep hazard_msm hazard_mtp hazard_competing hazard_step_bound hazard_postfit hazard_multi_postfit survival_ctmle survival_drtmle hazard_separable hazard_backward hazard_jobs2 hazard_node_bounds hazard_repeats2 hazard_weights"
bash "$HERE/bitrun.sh" base /tmp/claude-0/wt_post "$HERE/bit-base.jsonl" $CELLS > "$HERE/bit-base.log" 2>&1 &
bash "$HERE/bitrun.sh" cand /tmp/claude-0/wt_j2g "$HERE/bit-cand.jsonl" $CELLS > "$HERE/bit-cand.log" 2>&1 &
wait
# Added after the first pass (hazard_policy_paths_t8 met the path cap on both arms):
# bash "$HERE/bitrun.sh" base /tmp/claude-0/wt_post "$HERE/bit-base.jsonl" hazard_policy_paths_t8_k3
# bash "$HERE/bitrun.sh" cand /tmp/claude-0/wt_j2g "$HERE/bit-cand.jsonl" hazard_policy_paths_t8_k3
