"""boundary-node-ltmle interior_n200, never: units and the change of the standard error under the prototype."""
import sys; sys.path[:0]=['/tmp/x353','/home/user/cleverly-tmle']
import numpy as np,proto3 as proto; import cleverly.longitudinal.estimator as E
from tests.studies import boundary_node_ltmle as b
from joblib import Parallel,delayed
import inspect
C=[c for c in b.CELLS if "interior_n200" in str(c)] if hasattr(b,"CELLS") else None
def one(i):
    f,t=b.draw_scenario(sc,200,i); out=[]
    for k in ("ship","new"):
        proto.use(k); r=b.fit(f,cell); out.append([(r.estimates[n].psi,r.estimates[n].std_error,r.estimates[n].node is not None,abs(r.estimates[n].psi-t[n])<=1.96*r.estimates[n].std_error) for n in N])
    return out
cell=list(C.values())[0] if isinstance(C,dict) else C[0]; cell=b.CELLS[cell] if isinstance(cell,str) else cell
sc=b.SCENARIO
N=list(b.draw_scenario(sc,200,0)[1])
R=np.array(Parallel(2)(delayed(one)(i+50000) for i in range(300)),float)
for j,n in enumerate(N): print(n,"flag",R[:,0,j,2].mean().round(3),"SE/SD today,plan",(R[:,:,j,1].mean(0)/R[:,0,j,0].std()).round(4),"cov",R[:,:,j,3].mean(0).round(3))
