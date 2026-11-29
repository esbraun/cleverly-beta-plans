import time, warnings, sys; warnings.simplefilter("ignore")
import numpy as np
from tests.studies import _mediation_static_law as law
from tests.studies import mediation_static as study
from cleverly.estimators.mediation import MediationTMLE
m=law.LAWS["S"]; tr=study.truths("S")
eff=np.array([1.355062,0.834967,1.043033]); names=("ide","iie","ite")
def eng(arm, seed):
    kw=law.learners(m,"truth")
    if arm=="oracle_hr":
        kw["mediated_treatment_learner"]=law.Oracle("S","h"); kw["mediated_intermediate_learner"]=law.Oracle("S","r")
    return MediationTMLE(functional="interventional",cross_fit=True,n_folds=law.N_FOLDS,g_bounds=law.BOUND,random_state=seed,**kw)
n=2000; R=int(sys.argv[1]); t=time.time()
out={a:[] for a in ("study","oracle_hr")}
for r in range(R):
    f=m.draw(n, 7000+r); d=law.mediation_data(m,f)
    for a in out:
        res=eng(a,r).fit(d)
        out[a].append([res[e].psi for e in names]+[res[e].std_error for e in names])
e=eff/np.sqrt(n)
for a,v in out.items():
    v=np.array(v)
    print(a, "R",R,"meanSE/eff",np.round(v[:,3:].mean(0)/e,3),"empSD/eff",np.round(v[:,:3].std(0,ddof=1)/e,3),"SEratio",np.round(v[:,3:].mean(0)/v[:,:3].std(0,ddof=1),3),
          "cover", np.round(np.mean(np.abs(v[:,:3]-np.array([tr[x] for x in names]))<=1.96*v[:,3:],0),3))
print("sec",time.time()-t)
