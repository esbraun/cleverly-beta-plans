import pytest
selection = ('tables_refuse or codes_hold or truth_with_other or equal_estimates or every_coefficient_of_a_code or a_row_reads or a_pilot_without or a_block_counts or a_block_whose or a_shard_reads or memory_of_a_worker')
rc=pytest.main(['-q','-p','no:cacheprovider','--basetemp=tmp/x338repair01','-k',selection,'tmle/tests/unit/test_msm_cumulative_bound_design.py'])
assert rc==0,rc
