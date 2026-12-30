"""Paired exploratory comparisons on old cells only."""
import sys,time,warnings
import numpy as np
import guard as G
from guard import L
from pilot import USED
import oracle as O
from cleverly.exceptions import CleverlyError


def run(t,x,verbose=False):
    warnings.simplefilter("ignore")
    probs,fit,names=O.prepare(t,x)
    calls=[]
    def wrapped(pieces,jac,n,**k):
        first=G.REAL(pieces,jac,n,**k)
        raw=L.first_order_curve(pieces,jac,n,k.get("fixed"))
        b,f,w,a=G.stats(first,raw,k)
        z=G.REAL(O.replace_last(pieces,probs[len(calls)],t[0].startswith("point:")),jac,n,**k)
        E=np.eye(b.shape[0])
        vals=[]
        for c in [first,z,*[G.apply(first,raw,k,a,r) for r in
                            [np.sqrt(G.K),np.sqrt(1.5),1.]]]:
            se=np.sqrt(np.maximum(np.diag(G.cov(c.curve,k)),0))
            vals.append((se,c.design.silent_shares(E)))
        calls.append((vals,a))
        return first
    G.install(wrapped)
    try:
        result=fit()
    except CleverlyError as exc:
        if verbose: print(type(exc).__name__)
        return None
    if not calls:
        print(x,[(e.name,e.inference,e.supplies_inference) for e in result.estimates.values()])
        return None
    assert len(calls)==len(probs)
    est=[result.estimates[q] for q in names]
    shown=np.array([e.supplies_inference for e in est])
    half=np.array([(e.ci[1]-e.ci[0])/2 if e.supplies_inference else np.nan for e in est])
    se,silent=np.concatenate([np.array(c) for c,a in calls],axis=2).transpose(1,0,2)
    np.testing.assert_allclose(se[0],[e.plugin_std_error for e in est],rtol=1e-7,atol=1e-11)
    psi=np.array([e.psi for e in est])
    a=min(z for c,z in calls)
    if verbose: print(t[1],x,shown.astype(int),a,se.round(5),flush=True)
    return shown,psi,half/se[0],se,silent,a


def sweep(i,lo,hi):
    when=time.process_time()
    t=USED[i]
    truth=O.truth(t)
    res=[]
    for x in range(lo,hi):
        a=run(t,x)
        if a is not None: res.append(a)
        if (x+1)%100==0: print(i,x+1,len(res),round(time.process_time()-when,1),flush=True)
    s,psi,h,ses,ss,alpha=map(np.array,zip(*res))
    print(i,"active",np.mean(alpha<1),"weights",np.quantile(alpha,[.1,.25,.5,.75,.9]))
    for j,key in enumerate(["main","oracle","guard","equal3","raw"]):
        se=ses[:,j]
        z=s&(ss[:,j]<=.10)
        cover=(((np.abs(psi-truth)<=h*se)&z).sum(0)/z.sum(0))
        if j==0: base=cover
        ratio=np.where(z,se/np.median(se,0),0)
        rms=np.sqrt((se**2*z).sum(0)/z.sum(0))/np.nanstd(np.where(z,psi,np.nan),0)
        print(i,key,"cover",cover.round(4),"min",round(min(cover-base),5),
              "max",round(ratio.max(),2),"over10",int((ratio>10).sum()),"lost",s.sum()-z.sum(),"rms",rms.round(2))


if __name__=="__main__":
    if len(sys.argv)>1: sweep(*map(int,sys.argv[1:]))
    else:
        for i,x in [(0,33547),(0,33467),(5,5193),(5,598),(6,3532),(3,30000),(2,30000)]:
            run(USED[i],x,True)
