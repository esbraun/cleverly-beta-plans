for d in base side; do
 (cd "$d"
 git rev-parse HEAD
 git log --no-merges --oneline f53face3e..HEAD -- src/cleverly/inference/{_hidden,influence,results,replicate}.py src/cleverly/estimators/tmle.py
 rg -n 'def (_ratio_inputs|_qualifying_cuts|_cluster_credit|_risk_moves|_ratio_reach|_moved_means|observed_variance|attributable|_apply_bound|_mar_nonratio_reach|_mar_bound|_with_arm_components|restamp_cluster_reference|_plugin_std_error|median_estimates)|class _PolicyInterval|_PolicyInterval.pooled' src/cleverly)
done
git -C tmle merge-base 325a6ae3 origin/codex/x426
