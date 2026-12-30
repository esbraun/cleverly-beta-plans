import sys,warnings
if 'patch' in sys.argv: import patched
import numpy as np,pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.longitudinal import LTMLE
warnings.filterwarnings('ignore')
orig=LTMLE.refit
def trace(self,*a,**k):
 r=orig(self,*a,**k)
 if not r.converged:
    s=next(iter(r.repeats[0].fits.values())).steps[0].fluctuation
    bad.append(float(max(abs(s.score/s.score_scale))))
 return r
LTMLE.refit=trace
def run(it):
 bad.clear()
 with warnings.catch_warnings(record=True) as ws:
    warnings.simplefilter('always')
    r=LTMLE({'always':1},outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),n_folds=2,random_state=0,simultaneous=False,cluster_variance='jackknife',**({} if not it else dict(max_iter=it))).fit(d,outcome='Y',baseline=['W'],treatment=['A'],id='id')
 e=next(iter(r.estimates.values()))
 return (r.converged,len(bad),max(bad,default=0),len(e.jackknife.failed_refits) if e.jackknife else -1,e.std_error if e.supplies_inference else e.inference, [str(x.message) for x in ws if 'jackknife_refit_plugin' in str(x.message)])
bad=[]
sys.stdout=open("scratch/rare-"+sys.argv[-1]+".txt","w",newline="\n")
for J,p in [(10,.05),(16,.05),(10,.15)]:
 for seed in range(369,369+int(sys.argv[1])):
    rng=np.random.default_rng(seed);n=8*J
    d=pd.DataFrame(dict(id=np.repeat(np.arange(J),8),W=rng.normal(size=n),A=rng.integers(2,size=n),Y=rng.binomial(1,p,n)))
    try: a=run(0)
    except Exception as err: print(J,p,seed,'error',str(err)[:60]);continue
    print(J,p,seed,*a,run(60) if a[0] and a[1]==1 else '',flush=True)
