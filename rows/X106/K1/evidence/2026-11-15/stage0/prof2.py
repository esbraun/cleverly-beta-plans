import sys, time, json, tracemalloc, resource, os
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from cleverly.learners import GLM
from cleverly.estimators import TMLE
n=int(sys.argv[1]); p=int(sys.argv[2]); ests=tuple(sys.argv[3].split(',')); mem=len(sys.argv)>4
rng=np.random.default_rng(20261114)
w=rng.normal(size=(n,p)); a=rng.binomial(1,expit(.2*w[:,0]-.2*w[:,1]));y=rng.binomial(1,expit(-.4+.5*a+.3*w[:,0]-.2*w[:,1]))
cols=[f'W{i}' for i in range(p)]
f=pd.DataFrame(w,columns=cols);f['A']=a;f['Y']=y; del w
eng=TMLE(estimands=ests,outcome_learner=GLM(family='binomial'),treatment_learner=LogisticRegression(max_iter=1000),n_folds=3,random_state=20261114,simultaneous=False)
r0=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
if mem: tracemalloc.start()
t=time.perf_counter();r=eng.fit(f,outcome='Y',treatment='A',covariates=cols);el=time.perf_counter()-t
out={'n':n,'p':p,'s':round(el,3),'rss_before':r0,'maxrss_mib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024}
if mem: out['tm_peak_mib']=tracemalloc.get_traced_memory()[1]/2**20
print(json.dumps(out))
