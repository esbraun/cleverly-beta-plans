import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'C'))
from follow import cl, look, inspect_result
import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression, LinearRegression
rng = np.random.default_rng(119)
n = int(sys.argv[1])
x = rng.uniform(-1,1,n)
logit = LogisticRegression(max_iter=500)
from cleverly.longitudinal import DynamicRegimen
from cleverly.msm import MSM
f = pd.DataFrame(dict(x=x), index=rng.permutation(n)+30)
seen = np.ones(n,bool)
total = np.zeros(n)
hist = []
for i in range(6):
    l = x+rng.normal(size=n)
    hist.append(('l'+str(i),))
    a = rng.binomial(1,1/(1+np.exp(-.4*l)))
    keep = rng.binomial(1,.97,n)
    f['l'+str(i)]=np.where(seen,l,np.nan)
    f['a'+str(i)]=np.where(seen,a,np.nan)
    f['c'+str(i)]=np.where(seen,keep,np.nan)
    total += a
    seen &= keep.astype(bool)
# Death before final outcome assessment is counted as a failure.
alive = rng.binomial(1,.92,n)
f['y']=np.where(seen,alive*rng.binomial(1,.35+.03*total+.01*f.l0.clip(-2,2)),np.nan)
design = cl.LongitudinalTreatment(outcome='y', baseline=('x',),time_varying=tuple(hist),
    treatment=tuple(f'a{i}' for i in range(6)),censoring=tuple(f'c{i}' for i in range(6)))
s = cl.CausalStudy(f,design=design)
def by_visit(i):
    return lambda h:(h[f'l{i}']>0).astype(int)
rule = DynamicRegimen('dynamic',tuple(by_visit(i) for i in range(6)),rule_kind='known')
plans={'never':0,'always':1,'dynamic':rule}
target = cl.RegimeContrast(plans, reference='never')
opts = dict(outcome_learner=logit,pseudo_learner=LinearRegression(),treatment_learner=logit,
            censoring_learner=logit,n_folds=2,random_state=119)
look('tiny budget should refuse',lambda:s.estimate(target,max_memory_bytes=1024,**opts))
for method in ['tmle','sdr']:
    r=look(method+' expect .1656 and .0828',lambda:s.identify(target).estimate(method=method,**opts))
    inspect_result(r,refits=method=='tmle')
def duration(plan,horizon,covariates):
    return np.column_stack([np.ones(len(covariates)),np.full(len(covariates),
        {'never':0,'early':3,'always':6}[plan])])
line=MSM(design=duration,terms=('intercept','treated'),design_kind='known')
look('MSM .0276 per node',lambda:s.estimate(cl.MSMProjection(line,regimens={
    'never':0,'early':(1,1,1,0,0,0),'always':1}),**opts).coefficients())
