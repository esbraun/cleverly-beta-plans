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
from catboost import CatBoostClassifier, CatBoostRegressor
from cleverly.bases import Modifiers, Sieve, Cosine
from cleverly.estimators.ep import measured_schedule
from cleverly.estimators import TMLE
p=int(sys.argv[2])
a=rng.integers(3,size=n)
cols=[f'x{i}' for i in range(p-1)]
f=pd.DataFrame(rng.normal(size=(n,p-1)),columns=cols,index=rng.permutation(n)+100)
noise = rng.standard_t(3,n)
f=f.assign(x=x,a=a,y=a*(.4+x)+noise,score=x,
           offer=(a==1).astype(int),coupon=(a==2).astype(int))
s=cl.CausalStudy(f,design=cl.PointTreatment(outcome='y',treatment='a',adjustment=('x',*cols)))
params=dict(iterations=12,depth=4,thread_count=1,allow_writing_files=False,verbose=0,random_seed=119)
opts=dict(outcome_learner=CatBoostRegressor(**params),treatment_learner=CatBoostClassifier(**params))
q=s.identify(cl.ATE(reference=0))
look('unbounded, expect refusal',lambda:q.estimate(n_folds=3,random_state=119,**opts))
# A different law with limited losses, same mean effect by symmetry.
f=f.assign(y=a*(.4+x)+np.clip(noise,-20,20))
s=cl.CausalStudy(f,design=cl.PointTreatment(outcome='y',treatment='a',adjustment=('x',*cols)))
q=s.identify(cl.ATE(reference=0))
bounds=(-22.,23.)
r=look('expect .4 and .8',lambda:q.estimate(n_folds=3,random_state=119,q_bounds=bounds,**opts))
inspect_result(r,refits=False)
def ep():
    c=cl.ConditionalContrast(Modifiers(['x'],domains={'x':(-1,1)}),treatment=2,reference=0)
    return s.identify(c).estimate('ep',sieve=Sieve(Cosine(['x'],10),size=measured_schedule),
        outcome_by_arm=True,random_state=119,q_bounds=bounds,**opts)
look('EP multi-arm',ep)
method=cl.TMLEMethod(models=cl.ModelSpec(**opts),targeting=cl.Targeting(q_bounds=bounds),
                     cross_fitting=cl.CrossFitting(n_folds=3,fold_evaluation=True))
look('rule',lambda:s.estimate(cl.LearnedRuleValue(),method=method,random_state=119))
effect=s.identify(cl.ConditionalContrast(Modifiers(['x'],domains={'x':(-1,1)}),treatment=2,reference=0))
look('gain',lambda:effect.targeting_curve('score',computed_from=['x'],score_kind='external',
    grid=[.2,.4,.6,.8,1.],random_state=119,q_bounds=bounds,**opts))
# Separate descriptive one-vs-rest questions, not original arm vs control.
args=dict(outcome='y',candidates=['offer','coupon'],covariates=['x',*cols],
          estimator=TMLE(**opts,n_folds=3,random_state=119,q_bounds=bounds))
look('ranking budget',lambda:cl.rank_exposures_plan(f,**args))
look('ranking',lambda:cl.rank_exposures(f,**args))
