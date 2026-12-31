"""Try mixed draws and a cap by mutation. No change to library files."""
from routes import *

from cleverly.inference.influence import median_estimates
from cleverly.learners.crossfit import random_partition
b=simple(30,estimands=('ate','att'),repeats=2)
w=b.data.weights
a=b.data.treatment
plans={}
for i in range(1000):
    plan=random_partition(len(w),10,seed=i)
    m=min(int(a[j].sum()) for _,j in plan)
    if 1<=m<=7 or m>=8:plans[m>=8]=plan
    if len(plans)==2:break
s=design(b.estimator.refit(b.data,frozen_folds=[plans[True],plans[False]]))
ds=[dict(x.estimates) for x in s.repeats]
ds[1]['att']=replace(ds[1]['att'],inference='out_of_range_plugin')
for reports in (ds,ds[::-1]):
    v=median_estimates(reports)
    print('mixed',v['att'].psi,v['att'].supplies_inference,v['ate'].supplies_inference)
print('minimum treated',block(w*(a==1),[j for _,j in plans[False]]))
orig=TMLE._fold_estimates
seen=[]
def mutate(self,*args,**kwargs):
    items=list(args)
    f=items[4]
    items[4]=replace(f,converged=False)
    seen.append(items[4].converged)
    return orig(self,*items,**kwargs)
try:
    TMLE._fold_estimates=mutate
    design(simple(7,estimands=('ate',)))
    print('mutation',len(seen),any(seen))
finally:TMLE._fold_estimates=orig
for m in (7,8):
    z=sample(m,391).assign(y=0)
    try:
        b=design(TMLE(n_folds=10,estimands=('ey_obs',),random_state=0,cv_evaluation=True,g_bounds=(.05,.95)).fit(z,outcome='y',treatment='a',covariates=['x']).single())
    except Exception as e:print(type(e).__name__,str(e)[:70])
