"""Run in each worktree. Compare the two standard outputs byte for byte."""
import hashlib
import warnings
import numpy as np
import cleverly
from sklearn.linear_model import LinearRegression
from tests.unit.test_constant_level import _transform_fit
from tests.unit.test_continuous_survival import _window_fit
from check import fit, data, hand
from cleverly.estimators.serialize import loads, dumps

def digest(x):
    return hashlib.sha256(repr(x).encode()).hexdigest()

def read(route,e):
    print(route, digest((e.psi,e.variance,(e.std_error,e.ci) if e.supplies_inference else None,e.inference,e.support,
          e.interval_scale,e._inherited_flag,e._added,e._split_added,e.bounds,
          np.asarray(e.influence_curve).tobytes())))

assert cleverly.__file__.endswith('src/cleverly/__init__.py')
with warnings.catch_warnings(record=True) as ws:
    warnings.simplefilter('always')
    for j in (2,3):
        d=data(j,0)[0]
        for m,c,w in [(0,0,0),(0,1,1),(1,0,1),(2,1,0),(3,0,0),(4,1,1)]:
            keys=('ey0','ey1','ate')+(() if m>=3 else ('rr','or','par','paf','ey_obs'))
            f=fit(d,m,c,w,targets=keys)
            for key,e in f.estimates.items():
                read((j,m,c,w,key),e)
            for g in ([1.],[-2.],[0.,0.],[1.,-1.],[-2.,2.]):
                if m<3 or len(g)==1 or not any(g):
                    read(('line',g),hand(f,g))
            if m<3:
                read('PAR',f.contrast(lambda x:x[0]-x[1],['ey_obs','ey0']))
            if not m:
                for k,e in loads(dumps(f)).estimates.items():
                    read(('load',k),e)
    bounded=fit(d.assign(Y=d.Y+.25*d.W),targets=['ey1','ey0'],learner=LinearRegression(),q_bounds=(-1.,2.),family='gaussian')
    read('bounded Gaussian',hand(bounded,[.5,.5]))
    for route in ('long','rule','coin','survival'):
        f=_transform_fit(route) if route!='survival' else _window_fit(d.assign(L=d.W,time=np.arange(len(d))%20+1.,event=d.Y.fillna(0)),15.)
        names=[k for k,e in f.estimates.items() if e.scale=='level'][:2]
        for g in ([1,-1],[.5,.5]):
            read((route,g),f.contrast(lambda x:x@g,names))
    print('warnings',len(ws),digest([(w.category.__name__,str(w.message)) for w in ws]))
