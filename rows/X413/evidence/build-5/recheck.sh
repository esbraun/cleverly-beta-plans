cd tmle
python -m pytest -q -s --tb=short tests/unit/test_caution_sites.py tests/unit/test_cautions.py tests/unit/test_documentation_links.py tests/unit/test_level_bound.py -k 'hidden_variance_compatibility_and_median or reason_destinations or every_named_test_exists or score_limit_readings or one_restored_level_reading or interval_export or overlap_divisor'
