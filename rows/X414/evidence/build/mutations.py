"""Each wrong historical floor must fail the corresponding committed-record test."""
from unittest.mock import patch
from tests.unit import test_few_cluster_point_estimands_record as p
from tests.unit import test_few_cluster_longitudinal_committed_record as l
for mod,key,check in (
    (p.study,("tmle_in_sample","regime_mean"),p.test_the_package_tables_are_the_largest_reading),
    (l.record,("ltmle_cross_fitted","k1_lc_none_end","msm_log"),lambda:l.test_the_page_tables_are_the_package_tables(l.msm.STUDY)),
    (l.record,("ltmle_in_sample","k1_l2_none_end","arm_mean_always_never"),lambda:l.test_the_page_tables_are_the_package_tables(l.designs.STUDY)),
):
    check()
    source=mod.historical_floors()
    with patch.object(mod,"historical_floors",return_value=dict(source)|{key:source[key]-1}):
        try:check()
        except AssertionError:print(key,"one lower detected")
        else:raise AssertionError(key)
    check()
    print("restored and passed")
