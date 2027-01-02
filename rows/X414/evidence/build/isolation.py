"""Changing runtime maps must not move the historical ledger."""
from unittest.mock import patch
from tests.studies.evidence.red_cells import package_floor
from cleverly import _inference_status as live
for key,attr in [(('tmle_in_sample','arm_mean'),'POINT_ESTIMAND_FLOORS'),
                 (('tmle_in_sample','ate'),'CLUSTER_INTERVAL_FLOORS'),
                 (('ltmle_cross_fitted','msm_log','k1_lc_none_end'),'LONGITUDINAL_ESTIMAND_FLOORS')]:
    old=package_floor(*key)
    with patch.object(live,attr,dict.fromkeys(getattr(live,attr),-1)):
        print(key,old,package_floor(*key))
