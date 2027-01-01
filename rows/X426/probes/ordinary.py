"""Detector only. Count unpaid slope cuts on ordinary response laws."""
from repro import *
from cleverly.inference._hidden import hidden_variance
warnings.simplefilter("ignore")
for n in (2000,400):
    pole.LAWS["ordinary"]["n"]=n
    pole.LAWS["ordinary"]["pw"]=[.75,.25] if n==2000 else [.95,.05]
    hits=[]
    for i in range(150):
        d,t=sample("ordinary",i)
        f=fit(d)
        a,b=f["ey1"],f["ey0"]
        e=f["rr"]
        v=hidden_variance(a._record,b._record,e.alpha,(1/a.psi,-1/b.psi))
        if v>1e-12 and e.supplies_inference:
            hits.append((i,e.psi,e.ci,v))
    print(n,len(hits),hits[:2],flush=True)
