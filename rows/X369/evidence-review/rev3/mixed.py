import sys,warnings
if 'patch' in sys.argv: import patched
import numpy as np,pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.interventions import FittedPolicy,ModifiedPolicy
from cleverly.longitudinal import LTMLE,DynamicRegimen
warnings.filterwarnings('ignore')
sys.stdout=open('scratch/mixed-'+sys.argv[1]+'.txt','w',newline='\n')
orig=LTMLE.refit
def trace(self,*a,**kw):
 r=orig(self,*a,**kw)
 if not r.converged:
    bad.append(len(values))
    for fit in r.repeats[0].fits.values():
        z=fit.steps[0].fluctuation
        for s in z.folds or [z]:
            if not s.converged:scores.append(float(max(abs(s.score/s.score_scale))))
 values.append(r['ey_regimen[fixed]'].psi)
 return r
LTMLE.refit=trace
p=FittedPolicy('p',fit=lambda f:ModifiedPolicy('one',apply=lambda a,h:np.ones(len(a)),policy_kind='known'),target='fold_average')
for seed in range(375,375+int(sys.argv[2])):
 rng=np.random.default_rng(seed);J=10;n=80
 d=pd.DataFrame(dict(id=np.repeat(np.arange(J),8),W=rng.normal(size=n),A=rng.integers(2,size=n),Y=rng.binomial(1,.08,n)))
 def run(pair):
    bad.clear();scores.clear();values.clear()
    reg=[DynamicRegimen('fixed',(0,))]
    if pair:reg.append(DynamicRegimen('q',(p,)))
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter('always')
        r=LTMLE(reg,outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),n_folds=2,random_state=0,simultaneous=False,cluster_variance='jackknife').fit(d,outcome='Y',baseline=['W'],treatment=['A'],id='id')
    e=r['ey_regimen[fixed]']
    return r.converged,len(bad),max(scores,default=0),e.std_error if e.supplies_inference else e.inference,e.jackknife.failures if e.jackknife else None,[str(w.message) for w in ws if 'jackknife_refit_plugin' in str(w.message)]
 bad=[];scores=[];values=[]
 try:
    x=run(True);a=values.copy()
    if x[1] and x[0]:
        y=run(False);print(seed,*x[:4],y[3],a==values,x[4],x[5] if seed==378 else '',flush=True)
    else:print(seed,*x[:4],flush=True)
 except Exception as err:print(seed,'error',str(err)[:90],flush=True)
