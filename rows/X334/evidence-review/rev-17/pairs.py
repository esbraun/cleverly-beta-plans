import warnings,numpy as np
warnings.filterwarnings('ignore')
from tests.studies import canonical_hazard_time_varying_multinode as h
rows=[]
for i in range(80):
    d,t=h.draw_from_seed("multinode",2000,73100+i)
    r=h.LTMLE(h.regimens(),reference=h.REFERENCE,n_folds=2,repeats=2,
        simultaneous=False,survival_model="hazard",targeting=h.ALGORITHM,
        tol=h.TOL,random_state=0,**h.learners("both_correct")).fit(d,**h.law.LAW.columns())
    for label in ["rule","policy"]:
        k=h.contrast_name(label,3)
        a,b=[x.estimates[k] for x in r.repeats]
        f=[x.std_error/x.variance**.5 for x in (a,b)]
        u=1.3*(1+1e-9)
        if f[0]<=u: object.__setattr__(a,"_added",0.)
        hit=lambda e:e.ci[0]<=t[k]<=e.ci[1]
        rows.append([np.median(f)>u,max(f)>u,hit(a),hit(r[k]),r[k].support.label=="supported",min(f)<=u<max(f)])
print(len(rows),np.sum(rows,0))
