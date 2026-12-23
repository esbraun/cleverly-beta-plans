"""T59 in-sample layouts: does the gate fire, and the within-arm ratios."""
import sys; sys.path.insert(0,"/home/user/cleverly-tmle")
import numpy as np
from tests.studies import replicate_weight_tmle as r
from cleverly.inference.cluster import _arms_vary_by_cluster as gate
K=lambda w:w.sum()**2/(w**2).sum()
for c in ("A15","A31","A63","A31m"):
    out=[]
    for i in range(200):
        f=r.draw(r.CELLS[c],r.draw_seed(c,i)); ids=np.unique(f.st.astype(str)+"/"+f.psu.astype(str),return_inverse=True)[1]; w=f.wt.to_numpy(float); A=f.A.to_numpy()
        J=ids.max()+1; am=[A==0,A==1]
        out.append((gate(am,ids,np.bincount(ids).astype(float)),4/min(K(w[a]) for a in am),4/min(K(np.bincount(ids,w*a)) for a in am)))
    o=np.array(out,float); print(c,"PSUs",J,"gate fires %.3f"%o[:,0].mean(),"4/arm rows mean %.4f max %.4f"%(o[:,1].mean(),o[:,1].max()),"4/arm PSUs mean %.3f"%o[:,2].mean())
