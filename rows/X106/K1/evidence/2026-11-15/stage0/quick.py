import sys, time, json, hashlib, pickle, tracemalloc, numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
import cleverly
from cleverly.learners import GLM
from cleverly.estimators import TMLE
n=int(sys.argv[1]); p=int(sys.argv[2]); ests=tuple(sys.argv[3].split(',')); sim=sys.argv[4]=='1'; mem=len(sys.argv)>5
rng=np.random.default_rng(20261114)
w=rng.normal(size=(n,p)); a=rng.binomial(1,expit(.2*w[:,0]-.2*w[:,1]));y=rng.binomial(1,expit(-.4+.5*a+.3*w[:,0]-.2*w[:,1]))
cols=[f'W{i}' for i in range(p)]; f=pd.DataFrame(w,columns=cols);f['A']=a;f['Y']=y; del w
eng=TMLE(estimands=ests,outcome_learner=GLM(family='binomial'),treatment_learner=LogisticRegression(max_iter=1000),n_folds=3,random_state=20261114,simultaneous=sim)
if mem: tracemalloc.start()
t=time.perf_counter(); r=eng.fit(f,outcome='Y',treatment='A',covariates=cols); el=time.perf_counter()-t
pk=tracemalloc.get_traced_memory()[1]/2**20 if mem else None
s=r.single() if hasattr(r,'single') else r
h=hashlib.sha256()
for k,e in s.estimates.items():
    h.update(repr((k,e.psi,e.variance,e.log_psi)).encode()); h.update(np.asarray(e.influence_curve).tobytes())
b=s.simultaneous
h.update(repr(b).encode())
print(json.dumps({'file':cleverly.__file__.split('/src/')[0],'s':round(el,3),'tm_peak':pk,'digest':h.hexdigest()[:16]}))
