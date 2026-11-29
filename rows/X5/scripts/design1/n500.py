import time, warnings; warnings.simplefilter("ignore")
import numpy as np
from tests.studies import _mediation_static_law as law
m=law.LAWS["S"]; ok=0; bad=[]; t=time.process_time(); ests=[]
for r in range(16):
    f=m.draw(500, 1000+r)
    try:
        res=law.fit(m,f,"truth",seed=r); ok+=1
        ests.append([res[e].psi for e in ("ide","iie","ite")]+[res[e].std_error for e in ("ide","iie","ite")])
    except Exception as e: bad.append(type(e).__name__+": "+str(e)[:120])
print("ok",ok,"refused",len(bad),bad[:3],"cpu/fit",(time.process_time()-t)/16)
a=np.array(ests); print("mean SE / eff SD at n=500:", np.round(a[:,3:].mean(0)/ (np.array([1.355062,0.834967,1.043033])/np.sqrt(500)),3))
