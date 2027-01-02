cd base || exit 1
git log --format='%h %p' 6773ab0c..HEAD -- src/cleverly/{inference/{_hidden,influence,results},sensitivity/_tilt_targeting}.py
grep -nE '^def (_risk_moves|_cluster_credit|_qualifying_cuts|_moved_means|observed_variance|fold_record|_mar_|targeted_tilt_estimates)|class (_PolicyInterval|PolicyRecord|ArmMean)|def (_apply_bound|_annotate_interval|_mover_interval)|observed_variance\(|_Mar\.' src/cleverly/{inference/{_hidden,influence,results},estimators/tmle,sensitivity/_tilt_targeting}.py
