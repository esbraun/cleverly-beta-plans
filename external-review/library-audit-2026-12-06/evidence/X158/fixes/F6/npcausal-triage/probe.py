import sys, numpy as np, json, time
from unittest import mock
from tests.studies import dose_response_npcausal as S
import cleverly.dose_response as D
import cleverly.estimators.dose_response as E
orig=D.solve_fluctuation
def trimmed(q):
    def f(y,qo,h,w,om,**kw):
        nz=h[h>0]; cap=np.quantile(nz,q) if nz.size else np.inf
        return orig(y,qo,np.minimum(h,cap),w,om,**kw)
    return f
out={}
for r in map(int,sys.argv[1:]):
    frame,truth=S.draw_scenario("linear_gaussian",4000,r)
    row={"truth":truth}
    for tag,q in [("none",None),("t999",0.999),("t99",0.99)]:
        t=time.time()
        ctx=mock.patch.object(E,"solve_fluctuation",trimmed(q)) if q else mock.patch.object(E,"solve_fluctuation",orig)
        with ctx:
            res=S.estimator().fit(frame,outcome="Y",treatment="A",covariates=list(S.COVARIATES))
        row[tag]={k:float(v.psi) for k,v in res.estimates.items()}
    out[r]=row
    print(r, {tag:{k[14:]:round(row[tag][k]-truth[k],3) for k in truth} for tag in ["none","t999","t99"]}, flush=True)
json.dump(out,open(f"/tmp/f6np/probe_{sys.argv[1]}.json","w"))
