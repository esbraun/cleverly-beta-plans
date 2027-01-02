from trial import *
from tests.unit.test_level_bound import _gain
warnings.simplefilter("ignore")
r=spaced.__wrapped__()[0]
keys=["risk_regimen["+k+" @ t=1]" for k in ("mix","fixed")]
for d in [1e-150,1e-155,1e-159,1e-160]:
    p=_gain(r.estimates,keys,d)
    print(d,p.inference,p.variance,p._added,np.array(p.ci)/d if p.supplies_inference else "-")
    assert p.supplies_inference == (d==1e-150)
