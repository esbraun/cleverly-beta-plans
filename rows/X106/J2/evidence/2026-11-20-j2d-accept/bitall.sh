#!/bin/bash
# J2d bitwise: every configuration of the J2 bitwise harness, base (main 8e339be) then candidate (J2d tip).
HERE=$(cd "$(dirname "$0")" && pwd)
CELLS="ltmle_eos_f1 ltmle_eos_f3 ltmle_surv_f1 ltmle_surv_f3 ltmle_competing ltmle_repeated reg_rule reg_stochastic reg_mtp_bins reg_incremental_ipsi reg_incremental_ltmle reg_learned weights clusters markov1 msm repeats2 sdr ipsi hazard_held_iter hazard_held_onestep hazard_multi_coin_iter hazard_multi_coin_onestep survival_ctmle survival_drtmle base_gcomp base_ipw base_gformula base_snmm ltmle_surv_jobs2 postfit hazard_msm hazard_mtp hazard_competing hazard_step_bound hazard_postfit hazard_multi_postfit hazard_separable hazard_backward hazard_jobs2 hazard_node_bounds hazard_repeats2 hazard_weights hazard_paths_t4 hazard_paths_t8 hazard_paths_t12 hazard_policy_paths_t8 hazard_policy_paths_t8_k3 "
arm=$1; root=$2
bash "$HERE/bitrun.sh" $arm $root "$HERE/bit-$arm.jsonl" $CELLS > "$HERE/bit-$arm.log" 2>&1
