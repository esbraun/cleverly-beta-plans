"""Check binary odds shifts and survival sources without drawing a study law."""
import check
from more import *
from cleverly.interventions import Incremental
from tests.unit import _capability_sweep_support as examples
from unittest.mock import patch
for flag in (False, True):
    for mode in ('complete','missing'):
        data=d.copy()
        extra={}
        if mode=='missing':
            data['C']=np.arange(len(data))%7!=0
            data.loc[~data.C,'Y']=np.nan
            extra['delta']='C'
        cfg={k:v for k,v in opt.items() if k!='g_bounds'}
        held=[]
        original=R.read_record
        def grab(record,*args,**kwargs):
            held.append(record)
            return original(record,*args,**kwargs)
        with patch.object(R,'read_record',grab):
            f=TMLE(cross_fit=False,incremental=[Incremental(2.)],calibrate_propensity=flag,missingness_learner=S.logistic(),**cfg).fit(data,**kw,**extra).single()
        print('incremental',flag,mode,len(held),list(f.estimates))
        for record in held:
            g=f.nuisance.propensity.values
            if mode=='missing': g=g*f.nuisance.missingness
            print('raw gap',np.max(abs(record.population.nodes[0].raw-g)))
        for name,item in f.estimates.items():
            print(name, 'calibrated',item.propensity_calibration is not None,'unchecked',[s for s in item.assumptions if 'poor_overlap' in s])
for fn in [examples.fit_hazard,examples.fit_continuous_survival]:
    result=fn()
    print(fn.__name__,len(result.estimates),'calibrated',sum(getattr(e,'propensity_calibration',None) is not None for e in result.estimates.values()))
