import warnings,numpy as np
warnings.filterwarnings("ignore")
from tests.studies import correlated_contrast_interval as c
rows=[]
for i in range(400):
    e,t=c._fit_longitudinal(*c._longitudinal("two_stochastic",np.random.default_rng(172000+i),3000))
    T=e._added
    flag=T>e.variance*((1.3*(1+1e-9))**2-1)
    a=[flag]
    for m in (0,.5,1,2,100):
        object.__setattr__(e,"_added",m*T*flag)
        a.append(e.ci[0]<=t<=e.ci[1])
    rows.append(a)
print(np.sum(rows,0))
