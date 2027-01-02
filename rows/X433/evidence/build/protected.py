import hashlib,warnings
import numpy as np
from tests.studies.x428 import fit
from tests.unit.test_policy_ratio_interval import _sparse_fraction
from tests.unit.test_adaptive_iptw_truncation import _natural_course,make_missing_outcome_binary
from freeze import sample
from cleverly.sensitivity.missingness import missingness_tilt
from dataclasses import replace
def digest(s):
    return hashlib.sha256(s).hexdigest()
def read(route):
    if route in ('few','reference','shrink'):
        return _sparse_fraction(route)
    if route=='adaptive':
        return _natural_course(make_missing_outcome_binary(400,seed=4)[0],('ey_obs','ey0','par','paf'))
    d=sample(0,4,433970121)[0]
    d['Z']=np.arange(len(d))//{'jk':50,'ids':4,'stamp':1}[route]
    return fit(d,('par','paf'),route,**({} if route=='jk' else {'id':'Z'}))
for route in ['jk','ids','stamp','adaptive','few','reference','shrink']:
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter('always')
        f=read(route)
        for name,x in f.estimates.items():
            if route=='stamp': x=replace(x,reference_df=17.)
            print(route,name,x.support.label,x.inference,float(x.psi).hex(),digest(x.influence_curve.tobytes()),*[float(v).hex() for v in (x.plugin_interval if route=="adaptive" else x.ci)])
        if route in ('ids','jk'):
            try: print(digest(missingness_tilt(f,[-1.,0.]).to_frame().to_csv(index=False).encode()))
            except ValueError as exc: print(type(exc).__name__,str(exc))
        if route!='stamp': print(digest(f.to_frame().to_csv(index=False).encode()))
        print(digest(str([(w.category.__name__,str(w.message)) for w in ws]).encode()))
