import sys, time, json, cProfile, pstats, io, tracemalloc, os
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from cleverly.learners import GLM
from cleverly.estimators import TMLE
n=int(sys.argv[1]); ests=tuple(sys.argv[2].split(',')); mode=sys.argv[3] if len(sys.argv)>3 else 'time'
rng=np.random.default_rng(20261114)
w=rng.normal(size=(n,4)); a=rng.binomial(1,expit(.2*w[:,0]-.2*w[:,1]));y=rng.binomial(1,expit(-.4+.5*a+.3*w[:,0]-.2*w[:,1]))
f=pd.DataFrame(w,columns=['W1','W2','W3','W4']);f['A']=a;f['Y']=y
eng=TMLE(estimands=ests,outcome_learner=GLM(family='binomial'),treatment_learner=LogisticRegression(max_iter=1000),n_folds=3,random_state=20261114,simultaneous=os.environ.get('SIM','1')=='1')
if mode=='prof':
    p=cProfile.Profile();p.enable()
if mode=='mem': tracemalloc.start()
t=time.perf_counter();r=eng.fit(f,outcome='Y',treatment='A',covariates=['W1','W2','W3','W4']);el=time.perf_counter()-t
import resource
out={'n':n,'ests':ests,'s':el,'maxrss_mib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024}
if mode=='mem': out['tm_peak_mib']=tracemalloc.get_traced_memory()[1]/2**20
print(json.dumps(out))
if mode=='prof':
    p.disable();s=io.StringIO();st=pstats.Stats(p,stream=s).sort_stats('cumulative');st.print_stats(45);st.sort_stats('tottime').print_stats(30);print(s.getvalue())
