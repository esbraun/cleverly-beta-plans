"""Exploration only. Used draws, fixed statuses except silent shares."""
import sys,time,warnings
import numpy as np
import scipy.linalg as la
from scipy.stats import t as student
from cleverly.inference import influence as I
from cleverly import effect_curves as EC
import oracle as O
from oracle import L

E="ltmle_cross_fitted_estimated_"
K="ltmle_cross_fitted_known_"
USED=[
 (E+"identity","k3_l2_censored_survival","unequal40",12),
 (K+"identity","k3_l3_none_survival","equal40",18),
 (E+"log","k3_l3_censored_end","unequal40",10),
 ("point:tmle_stacked_known:msm_identity","unequal_share","cl",8),
 ("point:tmle_stacked_estimated:msm_logit","unequal_arms","cl",8),
 (E+"identity","k2_l2_none_survival","unequal40",11),
 (E+"identity","k2_l3_none_survival","unequal40",20),
 (K+"identity","k2_l3_censored_survival","equal40",10)]
real=L.correct
bound=1/(1-2**-.5)


def reported(y,k):
    return L._reported(y,k.get("cluster"),k.get("centring"),k.get("replicates"))


def trial(b,f,t):
    out={"main":b,"raw":f}
    for name,reference in [("sample",f),("sum",f+t),("work",t)]:
        r=reference
        try:
            v,U=la.eigh(b,r)
        except la.LinAlgError:
            continue
        a=r@U
        cap=np.minimum(v,bound)
        out[name]=(a*cap)@a.T
        if name=="sample":
            excess=1-bound/max(bound,v[-1])
            out["pooled"]=out[name]*(1-excess)+excess*bound*f
            out["floor"]=(a*np.maximum(1,cap))@a.T
        if name=="sum":
            d,U=la.eigh(b-f,r)
            a=r@U
            out["added"]=f+(a*np.clip(d,0,1))@a.T
    return out


def run(t,x,verbose=False):
    warnings.simplefilter("ignore")
    probs,fit,names=O.prepare(t,x)
    calls=[]
    def wrapped(pieces,jac,n,**k):
        first=real(pieces,jac,n,**k)
        truth=real(O.replace_last(pieces,probs[len(calls)],t[0].startswith("point:")),jac,n,**k)
        raw=L.first_order_curve(pieces,jac,n,k.get("fixed"))
        f=reported(raw,k)
        b=reported(first.curve,k)
        w=first.design.units.total()/n**2
        methods=trial(b,f,w)
        z=reported(truth.curve,k)
        methods["oracle"]=z
        methods["oracleSample"]=trial(z,f,w).get("sample",z)
        if verbose:
            print("pieces",[(L._shape(pc),pc.covariance.spread is not None) for pc in pieces])
        calls.append(methods)
        return first
    for m in (L,I,EC):
        if hasattr(m,"correct"): m.correct=wrapped
    try:
        result=fit()
    except Exception as exc:
        if not isinstance(exc,(ValueError,RuntimeError)) and type(exc).__name__ not in ("CapabilityError","LongitudinalError"):
            raise
        if verbose: print(t,x,repr(exc)[:240])
        return None
    assert len(calls)==len(probs)
    est=[result.estimates[q] for q in names]
    shown=np.array([e.supplies_inference for e in est])
    half=np.array([(e.ci[1]-e.ci[0])/2 if e.supplies_inference else np.nan for e in est])
    se={key:np.sqrt(np.maximum(0,np.concatenate([np.diag(c[key]) for c in calls]))) for key in calls[0]}
    np.testing.assert_allclose(se["main"],[e.plugin_std_error for e in est],rtol=1e-7,atol=1e-11)
    psi=np.array([e.psi for e in est])
    if verbose:
        print(t,x,shown.astype(int),psi.round(4))
        for key,val in se.items(): print(key,val.round(5))
    return shown,psi,half/se["main"],se


def sweep(i,lo,hi):
    when=time.process_time()
    t=USED[i]
    truth=O.truth(t)
    res=[]
    for x in range(lo,hi):
        a=run(t,x)
        if a is not None: res.append(a)
        if (x+1)%100==0: print(i,x+1,len(res),round(time.process_time()-when,1),flush=True)
    s,psi,h=map(np.array,zip(*(r[:3] for r in res)))
    for key in res[0][3]:
        se=np.stack([r[3][key] for r in res])
        cover=(((np.abs(psi-truth)<=h*se)&s).sum(0)/s.sum(0))
        if key=="main": base=cover
        ratio=np.where(s,se/np.median(se,0),0)
        rms=np.sqrt((se**2*s).sum(0)/s.sum(0))/np.nanstd(np.where(s,psi,np.nan),0)
        print(i,key,"cover",cover.round(4),"min",round(min(cover-base),5),
              "max",round(ratio.max(),2),"over10",int((ratio>10).sum()),"rms",rms.round(2))


if __name__=="__main__":
    if len(sys.argv)>1: sweep(*map(int,sys.argv[1:]))
    else:
        for i,x in [(0,33547),(0,33467),(5,5193),(5,598),(6,3532),(3,30000),(2,30000)]:
            run(USED[i],x,True)
