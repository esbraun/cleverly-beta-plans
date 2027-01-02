git rev-parse HEAD
git log --no-merges --format='%h %s' --name-only e9dd2343..2552e5e6 -- src/cleverly/inference/{influence,results}.py tests/unit/test_level_bound.py
grep -nE 'def (_carrying_curve|_resolve_level|_apply_bound|_small_sample_df|_acceleration)|rows = carrying_rows\(curve\)' src/cleverly/inference/influence.py
grep -nE 'def level_difference|if level_pair:|_adaptive_pair=' src/cleverly/inference/results.py
grep -nE 'def (spaced|test_spacing_of_a_stored_pair|test_a_stored_pair_refused|test_stored_pairs_that_disagree)' tests/unit/test_level_bound.py
grep -nE 'def test_hazard_(pair_refusal|paid_paths|other_contrasts)' tests/unit/test_constant_level.py
