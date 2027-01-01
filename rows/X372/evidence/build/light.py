from tests.unit import test_projection_basis_longitudinal as p
import numpy as np
d=p.frame(300,seed=[8,1])
k=np.arange(20)
d.W=2010.+(d.index<20)
d["wt"]=np.where(d.index<20,1e-4,1.)
d.loc[:19,"A"]=k%2
d.loc[:19,"Y1"]=(k%5==0)*1
d.loc[:19,"Y2"]=((k%5==0)|(k%3==0))*1
for depth in (1,2):
    r=p.fit(d,**p.HAZARD,outcome_learner=p.DecisionTreeClassifier(max_depth=depth,random_state=0))
    f=r.msm_fits[0].hazard
    e=list(r.estimates.values())[-1]
    print(depth,round(e.psi,5),f.n_iter,f.converged,f.relative_score,f.coding_bound)
    assert abs(e.psi+.16985)<1e-5
