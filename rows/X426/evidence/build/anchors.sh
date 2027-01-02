cd tmle || exit 1
git log --oneline f53face3e..12affa5ef -- src/cleverly/{inference,estimators/tmle.py,targets/base.py}
grep -nE '^def (_risk_moves|_qualifying_cuts|_moved_means|observed_variance|fold_record)|class (PolicyRecord|ArmMean)|def (_apply_bound|_annotate_interval|_mover_interval)|PolicyRecord\(|hidden_variance\(' src/cleverly/{inference/{_hidden,influence,results},estimators/tmle}.py
