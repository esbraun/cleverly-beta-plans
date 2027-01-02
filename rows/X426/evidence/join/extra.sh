cd tmle
python -m pytest -q --tb=short --disable-warnings tests/unit/test_study_provenance.py -k 'not whole_family and not level_pair_reader and not shared_follower_difference'
