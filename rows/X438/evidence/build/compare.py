import hashlib, warnings,json
import numpy as np
from tests.unit.test_constant_level import _event_paths,_transform_fit,_positive_pair
from tests.unit.test_level_bound import spaced,_gain
def digest(data):
    return hashlib.sha256(data).hexdigest()
def record(k,e):
    boot=e.bootstrap
    print(k,e.inference,e.support.label,digest(repr(e.support).encode()),digest(e.influence_curve.tobytes()),repr((e.psi,e.variance,e._added,e._hidden)),repr((e.ci,e.std_error,e.pvalue)) if e.supplies_inference else '-',digest(boot.draws.tobytes()) if boot else '-')
with warnings.catch_warnings(record=True) as seen:
    warnings.simplefilter('always')
    for tag in ['rule','coin','long','strata','nohit','spaced','hazard','ordinary']:
        if tag=='spaced':
            r,_=spaced.__wrapped__()
            names=['risk_regimen[mix @ t=1]','risk_regimen[fixed @ t=1]']
        elif tag in ('hazard','ordinary'):
            r=_event_paths(off=tag=='ordinary')
            names=['risk_regimen[two @ t=3]','risk_regimen[one @ t=3]']
        else:
            r=_transform_fit('rule' if tag in ('strata','nohit') else tag,hit=tag!='nohit',stratified=tag=='strata')
            names=[k for k in _positive_pair(r) if '[S=' not in k][:2]
        for k,e in r.estimates.items():
            record(tag+' '+k,e)
        for order in (names,names[::-1]):
            for d in (0.5,1.,2.,7.):
                record(tag+' forward '+order[0]+str(d),_gain(r.estimates,order,d))
            for a,b,c in [(2.,-1.,0.),(2.,-2.,1.),(1.,-1.,0.),(0.,0.,1.)]:
                record(tag+str((a,b,c))+order[0],r.contrast(lambda x:a*x[0]+b*x[1]+c,order,gradient=lambda x:np.array([a,b])))
        if tag=='hazard':
            for d in (.5,1.,2.,7.,-.5,-1.,-2.,-7.):
                v=r.contrast(lambda x:d*(x[0]-x[1]),names,gradient=lambda x:np.array([d,-d]))
                print('scaled',d,v.ci,v.inference,v.support.label,v._added)
    for w in seen:
        print('warning',w.category.__name__,digest(str(w.message).encode()))
