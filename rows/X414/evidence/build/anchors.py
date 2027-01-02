from cleverly import _inference_status as s
from tests.studies.cautions_replay import KINDS
print("kinds",len(KINDS))
for shown in (True,False):
    keys=[k for k in s.STATUS_RECORDS if s.supplies_inference(k)==shown]
    print(shown,len(keys),keys)
    assert all(s.display_status(k)==("influence_curve" if shown else k) for k in keys)
print("point",len(s.POINT_ESTIMAND_FLOORS))
