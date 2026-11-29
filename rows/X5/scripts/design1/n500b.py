import time, warnings, sys; warnings.simplefilter("ignore")
import numpy as np
from tests.studies import _mediation_static_law as law
from tests.studies import mediation_static as study
m=law.LAWS["S"]; tr=study.truths("S")
eff=np.array([1.355062,0.834967,1.043033])
for n,R in ((500,60),(2000,12)):
    est=[]
    for r in range(R):
        f=m.draw(n, 5000+r); res=law.fit(m,f,"truth",seed=r)
        est.append([res[e].psi for e in ("ide","iie","ite")]+[res[e].std_error for e in ("ide","iie","ite")])
    a=np.array(est); e=eff/np.sqrt(n)
    print(n, "meanSE/eff", np.round(a[:,3:].mean(0)/e,3), "medianSE/eff", np.round(np.median(a[:,3:],0)/e,3), "empSD/eff", np.round(a[:,:3].std(0,ddof=1)/e,3), "maxSE/eff", np.round(a[:,3:].max(0)/e,2))
    sys.stdout.flush()
