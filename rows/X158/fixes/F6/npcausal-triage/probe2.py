import sys, numpy as np, json
from unittest import mock
from tests.studies import dose_response_npcausal as S
import cleverly.dose_response as D
import cleverly.estimators.dose_response as E
TAU=float(sys.argv[1]); reps=list(map(int,sys.argv[2:]))
def cap(h, om, tau):
    a=np.abs(h); s=om*h*h
    order=np.argsort(-a, kind="stable"); ss=s[order]
    tail=np.cumsum(ss[::-1])[::-1]  # tail[k]=sum_{j>=k}
    nxt=np.append(tail[1:],0.0)
    ok=ss<=tau*nxt
    nz=int((ss>0).sum())
    k=int(np.argmax(ok)) if ok.any() else max(nz-1,0)
    if k==0: return h, 0
    c=a[order[k]]
    return np.sign(h)*np.minimum(a,c), k
log=[]
of=D.solve_fluctuation; oi=D.influence_curve
def f(y,q,h,w,om,**kw):
    hc,k=cap(h,om,TAU); log.append(("f",k)); return of(y,q,hc,w,om,**kw)
def ic(y,q,h,integral,psi,om=None):
    hc,k=cap(h,om,TAU); log.append(("i",k)); return oi(y,q,hc,integral,psi,om)
for r in reps:
    frame,truth=S.draw_scenario("linear_gaussian",4000,r)
    row={}
    for tag in ["none","cap"]:
        log.clear()
        if tag=="cap":
            with mock.patch.object(E,"solve_fluctuation",f), mock.patch.object(E,"influence_curve",ic):
                res=S.estimator().fit(frame,outcome="Y",treatment="A",covariates=list(S.COVARIATES))
        else:
            res=S.estimator().fit(frame,outcome="Y",treatment="A",covariates=list(S.COVARIATES))
        row[tag]={k[14:]:(round(v.psi-truth[k],3),round(v.std_error,4)) for k,v in res.estimates.items()}
        if tag=="cap": row["k"]=[k for t,k in log if t=="f"]
    print(r,TAU,row,flush=True)
