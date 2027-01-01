import check
from tests.unit.test_atmle_workflow import _fit,_frame
from tests.unit.test_mediation_incremental import _fit as med
from cleverly.inference import _readings as R
from unittest.mock import patch
def show(c,g,h,error,nse,rho=1.):
    print('cells',len(g),'mean g,h,c',*(round(float(v.mean()),5) for v in (g,h,c)))
    return original(c,g,h,error,nse,rho)
original=R.counts.one_follower_shift
with patch.object(R.counts,'one_follower_shift',show):
    for label in ['trial','pooled']:
        f=_fit(_frame(),population=label)
        print(label,[s for s in f['ate'].assumptions if 'checked' in s])
    m=med('with_z')
    for name,e in m.estimates.items(): print(name,[s for s in e.assumptions if 'exposure' in s])
