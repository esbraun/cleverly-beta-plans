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
r=s.identify(target).estimate(method='tmle',**opts)
key='ate_regimen[always vs never]'
print('Expected a result for the static contrast or a specific unsupported-test refusal.')
look('plan',lambda:r.diagnostics.planned_refits(estimand=key,tests=('placebo',),n_replicates=2))
look('static placebo',lambda:r.diagnostics.refute(estimand=key,tests=('placebo',),
    n_replicates=2,random_state=19).summary())
