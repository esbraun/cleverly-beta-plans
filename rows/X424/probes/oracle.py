import screen as s
import numpy as np
from unittest.mock import patch

cuts=s.fix.cuts
def truth(order,y,alpha,value):
    idx,k,v,q=cuts(order,y,alpha,value)
    # Only replace a pure sparse W=1 prefix. Verify its size and direction.
    if np.any(v==1):
        assert np.all(k[v==1]+1==n) and np.all(np.isfinite(y).sum()>0)
        print('down',k[v==1]+1,q[v==1])
    return idx,k,v,np.where(v==1,.78,q)

for name,i in [('few',5),('ref_p2',8)]:
    d,t=s.sample(name,i)
    n=d.W.sum()
    print(name,n,d.loc[(d.A==(name=='few')) & (d.W==1),'Y'].dropna().tolist())
    for rule in (cuts,truth):
        s.pairs=[]
        with patch.object(s.res,'attributable',s.bind),patch.object(s.fix,'cuts',rule):
            f,_,_=s.fit(name,i)
        a=f['paf']
        print(t,s.fit(name,i)[0]["paf"].ci,a.ci)
