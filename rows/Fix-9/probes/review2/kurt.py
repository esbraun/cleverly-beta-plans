import sys; sys.path.insert(0,'.')
import numpy as np, laws, json
from scipy.stats import norm, kurtosis
tr=json.load(open('/home/user/cleverly-beta-plans/rows/Fix-9/probes/rev2/truth2.json'))
print(tr)
for L in "GTCS":
    f=laws.draw(L,1_000_000,7); psi=tr[L][0] if isinstance(tr[L],list) else tr[L]["psi"]
    d=laws.eif(L,f,psi); k=kurtosis(d,fisher=False)
    print(L,"sd %.3f kurt %.1f  excess/n at 2000: %.4f"%(d.std(),k,(k-3)/2000))
R=2800; p=2*norm.cdf(0.07*np.sqrt(2*R)-2.576)-1; print("per arm %.4f family5 %.4f"%(p,p**5))
for R in [2400,2800,3200]:
    p=2*norm.cdf(0.07*np.sqrt(2*R)-2.576)-1; print(R,"%.4f %.4f"%(p,p**5))
print("cov sd",np.sqrt(.95*.05/2800), "R=1000",np.sqrt(.95*.05/1000))
