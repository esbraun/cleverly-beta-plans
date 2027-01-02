from freeze import sample,fit
from cleverly.sensitivity.missingness import missingness_tilt
from tests.unit.test_attributable_mar_stack import _estimator,_frame
from cleverly.estimators.serialize import dumps,loads
from cleverly.exceptions import CapabilityError
import numpy as np
for j,i in [(0,4),(3,9)]:
    f=fit(j,sample(j,i,433970121)[0])
    for k in ('par','paf'):
        try: print(j,k,len(f.check_interval(k,n_draws=1,random_state=43356172).rows))
        except CapabilityError as exc: print(j,k,str(exc)[:120])
d=_frame(n=800)
for tag,kw in [('fold',dict(cv_evaluation=True)),('repeat',dict(repeats=3)),('constant',{})]:
    model=_estimator(('par','paf'),cross_fit=tag!='constant',**kw)
    try:
        f=model.fit(d if tag!='constant' else d.assign(Y=np.where(d.Delta,1.,np.nan)),outcome='Y',treatment='A',delta='Delta',covariates=['W1','W2']).single()
        print(tag,[(k,x.inference,x.support.label) for k,x in f.estimates.items()])
        if tag=='repeat':
            a,b=[missingness_tilt(z,[-1.,0.]).to_frame() for z in (f,loads(dumps(f)))]
            assert a.equals(b)
    except (CapabilityError,ValueError) as exc: print(tag,type(exc).__name__,str(exc)[:180])
f=_estimator(('par','paf'),cross_fit=False).fit(d.dropna().reset_index(drop=True),outcome='Y',treatment='A',covariates=['W1','W2']).single()
for key in ('par','paf'):
    try: print('complete',key,len(f.check_interval(key,n_draws=1,random_state=43356172).rows))
    except CapabilityError as exc: print(key,str(exc)[:130])
