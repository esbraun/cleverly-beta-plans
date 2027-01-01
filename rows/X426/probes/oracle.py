"""Small direct enumerator. No library changes. Reuse X424 review masks."""
from repro import *
from pole import fix
from cleverly.inference import _hidden as H
from copy import copy
from scipy.special import logit
from math import fsum,ulp

def move(x,y,kind):
    if kind==6: return x-y
    if kind in (4,5): return x if kind==5 else y
    if kind==3:
        return 1-x/y
    fun=logit if kind==2 else np.log
    return fun(x)-fun(y)


def check(f,d,law,k,e,cluster=False,verbose=False):
    a,b=(f["ey0"],f["ey_obs"]) if k in (1,3) else (f["ey1"],f["ey0"])
    x,y=a.psi,b.psi
    s,t=((1/x,-1/y) if k<2 else
         (1/(x*(1-x)),-1/(y*(1-y))) if k==2 else (-1/y,x/y**2))
    if k>=4: s,t={4:(0,-1),5:(1,0),6:(1,-1)}[k]
    ta=f.fluctuations["mean"].targeted.arms
    X0=ta[0 if k==1 else 1]
    Y0=f.fluctuations["natural_course"].targeted.observed if k==1 else ta[0]
    ar,br=a._record,b._record
    p=ar.population
    node=p.nodes[0]
    w=p.weights/p.weights.sum()
    np.testing.assert_allclose([w@X0,w@Y0],[x,y],atol=1e-12,rtol=0)
    z=H.reference_quantile(e.alpha)
    adds=np.zeros(4)
    for j,h in enumerate(ar.chances[0].T):
        g=br.chances[0][:,j]
        u=ar.predictions[0][:,j]
        mass=w*abs(s*h+t*g)
        use=mass>0
        if not use.any(): continue
        l=w*s*h/node.bounded[:,j]
        r=w*t*(g/node.bounded[:,j] if br.response is None else 1/br.response[:,j])
        seen=(node.taken==j)&np.isfinite(p.outcome)
        obs=np.where(seen,p.outcome,np.nan)
        err=np.where(seen,l*ar.residuals[0]+r*br.residuals[0],0.)
        if cluster: err=np.bincount(d.Z,err)
        credit=err@err
        risk=np.asarray(pole.LAWS[law]["q"])[j,d.W.to_numpy()]
        best=np.zeros(4)
        with np.errstate(divide="ignore"):
            raw=mass/node.raw[:,j]
        for order,val in ((abs(l+r),None),(raw,None),(-u,0),(u,1)):
            ix,ends,values,qs=fix.cuts(order[use],obs[use],e.alpha,val)
            for end,v,q in zip(ends,values,qs):
                I=np.flatnonzero(use)[ix[:end+1]]
                if cluster:
                    m=len(np.unique(d.Z.to_numpy()[I[seen[I]]]))
                    q=H.hazard_bound(m,e.alpha) if m else 1.
                slope=q*mass[I].sum()
                for to in ([q,1-q] if np.isnan(v) else [q if v==0 else 1-q]):
                    for oracle,target in enumerate((to,risk[I])):
                        def shifted(start,policy,surface):
                            wt=w[I]*policy[I]
                            c=fsum(wt*surface[I])
                            a=fsum(wt*target)
                            return fsum((start,-c,a)),8*ulp(max(start,c,a))
                        X,eps=shifted(x,h,X0)
                        Y,tol=shifted(y,(node.taken==j) if k==1 else g,Y0)
                        ok=k>=4 or (Y>tol and (k==3 or X>eps))
                        if k==2: ok &= max(X,Y)<1-8*ulp(1.)
                        delta=abs(move(max(0,min(X,1)),Y,k)-move(x,y,k)) if ok else 0.
                        if k in (4,5) and e._range_scale() is not None:
                            v0=X if k==5 else Y
                            if 0<v0<1:
                                delta=max(delta,abs(logit(v0)-logit(e.psi))*e.psi*(1-e.psi))
                        if verbose:
                            print(j,len(I),v,to,oracle,X,Y,delta,slope,credit)
                        floor=0.
                        best[oracle]=max(best[oracle],delta,floor)
                        best[oracle+2]=max(best[oracle+2],delta,slope)
        adds+=np.maximum(0,(best/z)**2-credit)
    old=e._added
    node_v=0 if e.node is None else e.node.node_variance
    extra=np.maximum(0,adds-node_v-old)
    extra[:2]=np.maximum(0,adds[:2]-node_v)-old
    def interval(v):
        probe=copy(e)
        object.__setattr__(probe,"_added",old+v)
        if k==6 and v>0:
            lo,hi=e.ci
            radius=z*probe.plugin_std_error+e.residual_margin
            return min(lo,e.psi-radius),max(hi,e.psi+radius)
        return probe.ci
    return np.asarray([interval(v) for v in extra]),extra


def screen(law,i,cluster=False,verbose=False):
    d,t=sample(law,i)
    if cluster: d["Z"]=np.arange(len(d))//4
    if verbose:
        print("responses",d.Y[(d.A==1)&(d.W==1)].dropna().tolist())
    f=fit(d,**({"id":"Z"} if cluster else {}))
    for k,e in enumerate(ratios(f)):
        if k==3 or ("natural" in sys.argv and k!=1): continue
        ci,extra=check(f,d,law,k,e,cluster,verbose)
        if verbose:
            print("case",law,i,k,t[k],e.psi,e.ci,ci,extra,flush=True)
        yy=d.Y[(d.A==int(law!="ref_p2"))&(d.W==1)].dropna()
        print("row",int(cluster),law,i,k,len(yy),int(yy.sum()),int(ci[2,0]<=t[k]<=ci[2,1]),e.support.label)
        yield k,np.r_[e.ci[0]<=t[k]<=e.ci[1],(ci[:,0]<=t[k])&(t[k]<=ci[:,1]),
                      extra[0]>1e-12,extra[2]>1e-12].astype(int)


if __name__=="__main__":
    warnings.simplefilter("ignore")
    start=time.process_time()
    for cl in ((False,) if "natural" in sys.argv else (False,True)):
        for i in (4,54):
            list(screen("extrap",i,cl,True))
        for law in ([v for v in sys.argv[3:] if v!="natural"] or ("extrap","few","ref_p2","ordinary")):
            count=np.zeros((4,7),int)
            for i in range(int(sys.argv[2]) if len(sys.argv)>2 else 0,int(sys.argv[1])):
                for k,row in screen(law,i,cl): count[k]+=row
            print("counts",cl,law,count.tolist(),time.process_time()-start,flush=True)
