import numpy as np, warnings
from tests.studies import correlated_contrast_interval as c
warnings.filterwarnings("ignore")
rows=[]
for i in range(400):
    d,t,p,q,l,g=c._longitudinal("two_stochastic",np.random.default_rng(171000+i),3000)
    fit=c.LTMLE(p,reference="zero",n_folds=2,repeats=3,simultaneous=False,
        random_state=0,outcome_learner=q,pseudo_learner=l,treatment_learner=g).fit(
        d,outcome="Y",treatment=("A1","A2"),baseline=("W",),time_varying=((),("L2",)))
    k=next(k for k in fit.estimates if k.startswith("ate"))
    m=fit[k]
    a=[r.estimates[k] for r in fit.repeats]
    if not m.supplies_inference:
        print("withheld",i,[e.inference for e in a])
        continue
    f=[e.std_error/np.sqrt(e.variance) for e in a]
    hit=lambda e:e.ci[0]<=t<=e.ci[1]
    if f[0]<=1.3000000013: object.__setattr__(a[0],"_added",0.)
    flag=np.median(f)>1.3000000013
    before=hit(m)
    object.__setattr__(m,"_added",m.variance*(np.median(f)**2-1)*flag)
    rows.append([flag,max(f)>1.3000000013,hit(a[0]),before,hit(m)])
    if i%50==49: print(i+1,len(rows),np.sum(rows,0))
print(len(rows),np.sum(rows,0))
