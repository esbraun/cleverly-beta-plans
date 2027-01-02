# From each tree root with the locked environment active. E names this evidence folder.
export PYTHONPATH=src:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTEST_ADDOPTS="-k 'not whole_family and not level_pair_reader and not shared_follower_difference'"
# For each of tmle, main and base, supply its short tag.
python "$E/compare.py" >"$E/$tag.jsonl"
# After the three runs, in the join:
python "$E/check.py" "$E/tmle.jsonl" "$E/main.jsonl" "$E/base.jsonl"
python "$E/counts.py"
python "$E/audit.py"
python -c 'from tests.unit.test_structural_repeats import _fit; s=_fit().summary(); print(s.header); print(s)'
pytest -q --tb=short tests/unit/test_{few_folds,tilted_attributable,policy_ratio_interval,gformula_policy_tilt,point_arm_weight}.py
pytest -q --tb=short tests/unit/test_cautions.py::test_{fold_counts,retarget_persistence_and_refit,observed_arm_counts_across_designs,dose_windows_on_each_setting,cluster_order_and_weighted_chances,weighted_contrast_final_marks,point_bootstrap_line} tests/unit/test_restricted_mean_estimand.py::test_spacing_stored_computed_and_replayed
pytest -q --tb=short tests/unit/test_structural_repeats.py::test_the_spread_is_a_diagnostic_and_the_label_names_the_splits tests/unit/test_tilted_attributable.py::test_two_successes
CLEVERLY_TEST_TIER=static pytest -q --tb=short tests/unit
python "$E/select_tests.py" "$E/selected.txt" $(cat "$E/near.txt")
ruff check .
ruff format --check .
mypy src
python "$E/impact.py" --base 283c6af01b0fb3f4743d9e4a44bac4f3d74c4980 --worktree --body-file "$E/body.md"
