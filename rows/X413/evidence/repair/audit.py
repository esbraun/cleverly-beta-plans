"""Compare fitted point inputs under both variance settings at a common targeting bound."""
from unittest.mock import patch
import numpy as np
import check
from tests.unit import _capability_sweep_support as examples
from cleverly.inference import _readings as readings
from cleverly.estimators import TMLE
original = readings.read_record
def run(route,calibration):
    seen={}
    def capture(record,where,*args,**kwargs):
        node=record.population.nodes[0]
        seen[where]=(node.raw,node.bounded,record.chances[0])
        return original(record,where,*args,**kwargs)
    def manual(**args):
        return TMLE(**{**args,"calibrate_propensity":calibration,"g_bounds":"auto" if route.startswith("incremental") else (.05,.95),"nuisance_bound":.01})
    with patch.object(readings,'read_record',capture),patch.object(examples,'TMLE',manual):
        result=getattr(examples,'fit_'+route)()
    n=result.nuisance
    raw=n.propensity.values
    bounded=raw if route.startswith("incremental") else n.propensity.bounded((.05,.95))
    if n.missingness is not None:
        raw=raw*n.missingness
        bounded=bounded*n.bounded_missingness(.01)
    print(route,calibration,'places',len(seen),'calibrated',any(e.propensity_calibration is not None for e in result.estimates.values()))
    for name,(g,b,h) in seen.items():
        print(name,'raw discrepancy',np.max(abs(g-raw)),'limited discrepancy',np.max(abs(b-bounded)))
    return seen
for route in ['binary','att','atc','regime','incremental','multi_arm','missing','incremental_missing','regime_missing']:
    a,b=(run(route,calibration) for calibration in (False,True))
    assert a.keys()==b.keys()
    for key in a:
        for x,y in zip(a[key],b[key],strict=True): np.testing.assert_array_equal(x,y)
    print('identical under calibration',route)
