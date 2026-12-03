import sys, warnings, numpy as np
sys.path.insert(0, "/home/user/cleverly-tmle")
warnings.simplefilter("ignore")
from tests.unit._continuous_longitudinal_support import simulate_ct, CT_COLUMNS
import tests.unit.test_continuous_longitudinal as T
from cleverly.survival import _longitudinal_targeting as TG, ContinuousLongitudinalTMLE
rec=[]
o=TG.walk_node
def w(*a, **k):
    r=o(*a, **k); rec.append((a[0].size, r.steps, r.halvings, r.converged)); return r
TG.walk_node=w
import cleverly.survival.longitudinal as L
fr=simulate_ct(int(sys.argv[1]),1)
ContinuousLongitudinalTMLE([10.0,20.0], regimes=T.REGIMES, reference="never", cross_fit=False, random_state=0, **T.COX).fit(fr, **CT_COLUMNS)
print([r for r in rec if r[1]>0 or r[2]>0])
print("walk=False calls", sum(1 for r in rec if r[1]==0 and r[2]==0))
