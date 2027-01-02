from pathlib import Path
import re
root=Path("tmle/tests")
patterns=r'\b(?:_legacy_interval|_resolve_contrast|_pay_ratio|_apply_bound|observed_variance|_PolicyInterval|_cluster_noise|_cluster_credit|_empty_squared|_ratio_reach|_mar_nonratio_reach|missingness_tilt|attributable|TMLE|CTMLE|DRTMLE|PolicyRecord|ArmMean|ParameterEstimate|ratio_contrast|smooth_contrast|with_components|_mar_bound|_qualifying_cuts|_risk_moves|_moved_means|_point_records|_with_arm_components|_average_over_folds|_mover_interval|_grid_limits|_difference_of_means|targeted_tilt_estimates|transform_estimate|_estimates_for|_mar|_hidden|_added|hidden_variance|_record|_reviewed|REVIEWED)\b|inference/(?:influence|_hidden|results).py|estimators/tmle.py|_tilt_targeting.py'
for directory in ('unit','e2e','integration'):
 for p in sorted((root/directory).rglob("test_*.py")):
    text=p.read_text()
    hits=sorted(set(re.findall(patterns,text)))
    if hits: print(p.relative_to("tmle"),' '.join(hits))
