set -eu
cd tmle
python -m pytest -q --tb=short tests/unit/test_caution*.py tests/unit/test_level_bound.py tests/unit/test_constant_level.py tests/unit/test_hidden_flag.py tests/unit/test_hidden_variance_refits.py tests/unit/test_policy_ratio_interval.py tests/unit/test_adaptive_iptw_repeats.py tests/unit/test_bootstrap_floor_note.py tests/unit/test_inference_status_registry.py -k 'not whole_family and not level_pair_reader'
