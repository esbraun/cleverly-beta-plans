import warnings; warnings.simplefilter("ignore")
import numpy as np, tempfile, os, cleverly
from sklearn.linear_model import *
from cleverly.estimators import TMLE
from cleverly.sensitivity import omitted_variable as ov
from tests.studies import ovb_limit_plain as s
for c in("C5","B5","B0"):
    f=s.fit(c,s.draw(c,2000 if c!="B0" else 2500,21),5)
    for e in s.ESTIMANDS:
        for cy,cd in((0,0),(0,.3),(.3,0),(0,.99)):
            b=ov.omitted_variable_bounds(f,e,cf_y=cy,cf_d=cd,level=.975)
            assert abs(b.ci_lower-f[e].ci[0])<1e-9 and abs(b.ci_upper-f[e].ci[1])<1e-9,(c,e,b.ci_lower,f[e].ci)
            assert b.limit_reading.licensed,(c,e)
        # rva solves its limit; edge of strength
        v=ov.robustness_value(f,e); r=v.get("rva"); 
        b=ov.omitted_variable_bounds(f,e)
        if r is not None and 0<r<1:
            at=ov.omitted_variable_bounds(f,e,cf_y=r,cf_d=r); near=min(abs(at.ci_lower),abs(at.ci_upper)); S=ov._rva_strength(r,1.); lim=.273861 if c!="B0" else .707107
            print(c,e,"rva",round(r,4),"limit there",f"{near:.1e}","S",round(S,4),"lic",v["limit_licensed"],"expected",S<=lim,"same reading",v["limit_licensed"]==at.limit_reading.licensed==b.rva_reading.licensed)
        else: print(c,e,"rva",r,v.get("limit_licensed"),str(v.get("limit_sentence"))[:80])
    # save/load
    p=os.path.join(tempfile.mkdtemp(),"r.pkl"); f.save(p); g=cleverly.load(p); a,b=ov.omitted_variable_bounds(f,"ate"),ov.omitted_variable_bounds(g,"ate"); print(c,"saved result equal",(a.ci_lower,a.ci_upper,a.limit_reading.licensed)==(b.ci_lower,b.ci_upper,b.limit_reading.licensed))
    print(sorted(k for k in a.to_dict() if "limit" in k))
fr=s.draw("C5",2000,21); lr=LogisticRegression(C=np.inf,max_iter=2000)
r=TMLE(outcome_learner=LinearRegression(),treatment_learner=lr,estimands=("ate",),simultaneous=False,random_state=0,cross_fit=True,n_folds=5,repeats=3,q_bounds=s.Q_BOUNDS).fit(fr,outcome="Y",treatment="A").single()
b=ov.omitted_variable_bounds(r,"ate"); print("repeats=3",b.features,b.limit_reading.licensed)
x=ov.omitted_variable_bounds(f,"ate",cf_y=.3,cf_d=.2,rho=-1); print("rho -1 licensed",x.limit_reading.licensed,x.confounding_strength)
