"""Include independent-plan-review and probes on PYTHONPATH. Screen keys only."""
from mar import *
from copy import copy
from repro import sample

def bound(f,k,ids):
    a,b=(f["ey0"],f["ey_obs"]) if k=="nat" else (f["ey1"],f["ey0"])
    x,y=a.psi,b.psi
    A,B=a._record,b._record
    p=A.population
    node=p.nodes[0]
    w=p.weights/p.weights.sum()
    q=f.fluctuations["mean"].targeted.arms
    X=q[int(k!="nat")]
    Y=f.fluctuations["natural_course"].targeted.observed if k=="nat" else q[0]
    np.testing.assert_allclose([w@X,w@Y],[x,y],rtol=0,atol=1e-12)
    z=H.reference_quantile(.05)
    s,t=G[k](x,y)
    C=np.array([np.bincount(ids,e.influence_curve)/len(w) for e in (a,b)])
    u,v,h=(C@C.T).flat[[0,1,3]]
    def var(i,j): return np.maximum(0,i*i*u+2*i*j*v+j*j*h)
    base=var(s,t)
    total=0.
    for j,P in enumerate(A.chances[0].T):
        J=B.chances[0][:,j]
        mass=w*abs(s*P+t*J)
        use=np.flatnonzero(mass>0)
        if not len(use): continue
        L=w*s*P/node.bounded[:,j]
        V=w*t*(1/B.response[:,j] if k=="nat" else J/node.bounded[:,j])
        own=node.taken==j
        seen=own&np.isfinite(p.outcome)&(w>0)
        credit=np.bincount(ids,np.where(seen,L*A.residuals[0]+V*B.residuals[0],0.))
        U=A.predictions[0][:,j]
        best=0.
        for order,val in [(abs(L+V),None),(mass/node.raw[:,j],None),(-U,0),(U,1)]:
            ix,end,risk,_=fix.cuts(order[use],np.where(seen,p.outcome,np.nan)[use],.05,val)
            if not len(end): continue
            I=use[ix]
            first=np.zeros(len(I))
            pos=np.flatnonzero(seen[I])
            first[pos[np.unique(ids[I[pos]],return_index=True)[1]]]=1
            m=first.cumsum()[end]
            tail=np.where(m,1-.025**(1/np.maximum(1,m)),1.)
            take=lambda a:np.cumsum(a[I])[end]
            l=w*P
            r=w*(own if k=="nat" else J)
            for e in (0,1):
                T=np.where(np.isnan(risk),e,np.where(risk==0,tail,1-tail))
                a1,b1=take(l*X),take(r*Y)
                a2,b2=T*take(l),T*take(r)
                xx,yy=x-a1+a2,y-b1+b2
                if k in ("rr","or","nat"):
                    keep=(xx>8*np.spacing(np.maximum(x,np.maximum(a1,a2))))&(yy>8*np.spacing(np.maximum(y,np.maximum(b1,b2))))
                    if k=="or": keep &= np.maximum(xx,yy)<1-8*np.spacing(1.)
                    xx,yy=xx[keep],yy[keep]
                    d=abs(F[k](xx,yy)-F[k](x,y))
                    noise=var(*G[k](xx,yy))
                    reach=np.where(m[keep]==0,(d+z*np.sqrt(noise))**2-z*z*base,
                                   d*d+z*z*np.maximum(0,noise-base))
                else:
                    d=abs(F[k](xx,yy)-F[k](x,y))
                    if k in ("ey0","ey1") and f[k]._range_scale() is not None:
                        v0=F[k](xx,yy)
                        p0=f[k].psi
                        ok=(v0>8*np.spacing(1.))&(v0<1-8*np.spacing(1.))
                        d[ok]=np.maximum(d[ok],abs(logit(v0[ok])-logit(p0))*p0*(1-p0))
                    reach=np.maximum(d,tail*take(mass))**2
                best=max(best,reach.max(initial=0))
        total+=max(0,best/z**2-credit@credit)
    return total

def run(name,i):
    law=name.split("-")[0]
    if law=="ordinary":
        pole.LAWS[law].update(n=400,pw=[.95,.05])
        d,_=sample(law,i)
        cov=["W"]
        tr=(.0585,.05,.0534)
    else:
        d,cov,tr,_=draw(law,i)
    if "-copy" in name: d=d.iloc[np.repeat(np.arange(500),4)].reset_index(drop=True)
    cl="-group" in name or "-copy" in name
    ids=np.arange(len(d))//(4 if cl else 1)
    d["Z"]=ids
    mk=c.ix if cov==["W"] else c.lr
    f=c.TMLE(outcome_learner=mk(),treatment_learner=c.lr(),missingness_learner=c.lr() if "-main" in name else mk(),
             cross_fit="-cf" in name,n_folds=5,simultaneous=False,random_state=i,
             estimands=("ey0","ey1","ey_obs","ate","rr","or")).fit(
             d,outcome="Y",treatment="A",delta="R",covariates=cov,**({"id":"Z"} if cl else {})).single()
    for k in KINDS:
        e=f.ratio("ey0","ey_obs",kind="rr") if k=="nat" else f[k]
        mark=int(any(x.code=="poor_overlap" for x in getattr(e,"cautions",())))
        b=bound(f,k,ids)
        if law=="ordinary" and k=="rr":
            a,y=f["ey1"],f["ey0"]
            tag=H.hidden_variance(a._record,y._record,e.alpha,(1/a.psi,-1/y.psi))>1e-12
            if tag: print("selected",i,file=sys.stderr)
        if i<4 and k not in ("ey0","ey1") and not cl and law in pole.LAWS:
            np.testing.assert_allclose(b,added(f,k)[0][4],atol=1e-10,rtol=1e-10)
        old=e._added
        new=max(old,b-(e.node.node_variance if e.node else 0))
        q=copy(e)
        object.__setattr__(q,"_added",new)
        lo,hi=e.ci
        L,U=q.ci
        if k=="ate" and new>old:
            radius=H.reference_quantile(.05)*q.plugin_std_error+e.residual_margin
            L,U=max(-1,e.psi-radius),min(1,e.psi+radius)
        L,U=min(lo,L),max(hi,U)
        truth=F[k](*(tr[1:] if k=="nat" else tr[:2]))
        if k in ("rr","or","nat"): lo,hi,L,U=np.log([lo,hi,L,U])
        if "-main" in name and k=="ate":
            print(e.support.label,sorted({x.code for x in e.cautions}),file=sys.stderr)
        print(name,i,k,mark,int(lo<=truth<=hi),hi-lo,int(L<=truth<=U),U-L,lo,hi,truth)

if __name__=="__main__":
    warnings.simplefilter("ignore")
    for name in sys.argv[2:]:
        for i in range(int(sys.argv[1])): run(name,i)
