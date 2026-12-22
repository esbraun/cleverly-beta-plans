import sys; sys.path.insert(0,"/home/user/cleverly-tmle")
import warnings; warnings.simplefilter("ignore")
import numpy as np
from tests.studies import replicate_weight_tmle as r
K=lambda w:w.sum()**2/(w**2).sum()
for c in ("A15","A31","A63","A31m"):
    out=[]
    for i in range(300):
        f=r.draw(r.CELLS[c],i); w=f["wt"].to_numpy(float); a=f["A"].to_numpy(float)
        out.append((K(w),min(K(w[a==1]),K(w[a==0]))))
    o=np.array(out); mix=np.mean([g.nunique()>1 for _,g in f.groupby(f["psu"])["A"]]) if "psu" in f else None
    print(c,r.CELLS[c].n,list(f.columns),"kish all min/mean",o[:,0].min().round(1),o[:,0].mean().round(1),"arm min/mean",o[:,1].min().round(1),o[:,1].mean().round(1),"mixed psu share",mix)
print(r.estimator(r.CELLS["A15"].config,0))
