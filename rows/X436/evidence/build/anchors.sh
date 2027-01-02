for row in 421 422 423 429 432 437; do
git -C tmle log -6 --no-merges --grep="X$row" --format='%h %s' -- src/cleverly tests/unit/test_estimator_invariances.py
done
cd tmle/src/cleverly
rg -n 'def (influence_variance|influence_covariance|make_estimate|estimate_covariance|check_sample)|class ParameterEstimate|rows = masks.following|target_min=float|check_sample\(' inference longitudinal/sequential.py validation
