"""Two visits, no event. Compare prefix and within-visit clipping on matched draws."""
from laws import setup
from run import np, save, report, omission_error, replace
from cleverly.longitudinal._omission import residual_size
from cleverly.longitudinal.msm import cell_terms

settings={"C7":"H .35 -1 coin 12000","C8":"Q .30 .3 coin 8000",
          "C6":"H .35 1.5 -1 12000","K":"K .45 -.85 coin 4000",
          "E2":"H .125 -1 coin 12000","N2":"H auto 1.5 -.5 12000",
          "N":"N .05 .8 1.8 4000","E3":"H .13 -1 coin 6000",
          "ret":"N .25 .3 coin 4000","E4":"H .125 -1 coin 6000"}

def one(a,s):
    d=a["law"](a["n"],np.random.default_rng([3389,s]))
    f,z=[a["fit"](d,b) for b in (a["bound"],"1e-6")]
    truth=a["qtruth"]() if a["G"] else a["truth"]()
    rows=d.C1.values==1
    n=len(rows)
    raw=f.retention.factors[:,0]
    b=f.retention.cumulative[:,0]
    assert min(raw)>0 and np.all(raw<=b)
    k=1/b[rows]
    r=b[rows]/raw[rows]
    nf=f.node_fits[1]
    m=nf.msm_fits[0]
    st=f.prefix_fits[1]
    phi=np.column_stack([np.ones(n),d.W.values])[rows]
    G=st.means[[2,3,3,4]].reshape(2,2)
    be=np.linalg.solve(G,st.means[:2])
    l=np.linalg.solve(G,phi.T).T
    def project(v):
        return np.linalg.solve(G,(v[:,:2]-v[:,[2,3,3,4]].reshape(-1,2,2)@be).T).T
    e=project((st.target-st.targeted[0])[rows])
    q,res=cell_terms(nf.data,[x.steps for x in m.fits],nf.scaler)
    O=np.column_stack([a["om"](x) for x in m.fits])
    D=project(st.curve)
    D[rows]+=l*(k*(res[:,1]-res[:,0]))[:,None]
    extra=np.zeros_like(D)
    extra[rows]=e*(k*(r-1))[:,None]+l*(k*((r-1)*(res[:,1]-res[:,0])+r*(O[:,1]-O[:,0])))[:,None]
    J=m.projection.jacobian
    X=m.model.design
    W=m.model.weighted_design
    Jr=np.einsum("i,icj,ick->jk",r,W,X)/len(r)
    def loads(jac):
        return np.einsum("jk,ick->icj",np.linalg.inv(jac),W)
    L=loads(J)
    diff=r[:,None,None]*loads(Jr)-L
    Dr=np.linalg.solve(Jr,(J@(r[:,None]*(m.influence_curves+np.einsum("icj,ic->ij",L,O))).T)).T
    plans={p.label:p for p in nf.repeats[0].replay_recipe.plans}
    def err(x,w):
        return omission_error(replace(nf.data,weights=w),x,plans[x.regimen.label],nf.repeats[0].mechanism,nf.config.g_bounds)
    out={}
    for j,(nm,v) in enumerate((k,y) for k,y in f.items() if k.startswith("blip_projection[A2")):
        pre=max(np.sqrt(np.average(e[:,j]**2,weights=w)) if w.sum() else 0 for w in (k,k*(r-1),(r>1).astype(float)))
        post=inside=0
        for i,x in enumerate(m.fits):
            step=x.steps[0]
            assert len(x.steps)==1 and min(x.cumulative_unbounded[:,0])>0
            def size(w,fac):
                t=replace(step,pseudo_outcome=(step.pseudo_outcome-step.targeted)*fac,targeted=np.zeros(len(w)))
                return residual_size(t,x.cumulative_unbounded[:,0],x.cumulative[:,0],w)
            pre+=size(k,l[:,j])
            post+=err(x,k*abs(l[:,j]))*len(r)/n
            delta=abs(diff[:,i,j+2])
            inside+=err(x,abs(L[:,i,j+2]))+np.mean(delta*abs(q[:,i]-m.model.fitted(m.beta)[:,i]))+delta.mean()*size(delta,1)
        total=pre*np.mean(1-raw/b)+post
        name=["int","W"][j]
        out[name]=report(v,D[:,j],extra[:,j],total,truth[j],z[nm])
        nm2,y=list(nf.estimates.items())[2+j]
        di=m.influence_curves[:,2+j]
        out["in"+name]=report(y,di,Dr[:,2+j]-di,inside,truth[j],z.node_fits[1][nm2])
        out[name]["pre"]=pre*np.mean(1-raw/b)
        out[name]["post"]=post
        out[name]["cellR"]=a["ratio"](D[:,j],np.zeros(n) if not O.any() else np.bincount(np.flatnonzero(rows),weights=k*l[:,j]*(O[:,1]-O[:,0]),minlength=n))
    return out
if __name__=="__main__":
    conf={k:setup("blipr.py",v) for k,v in settings.items()}
    for s in range(100):
        for k,a in conf.items():
            if s<30 or k in ("C6","C7","C8","E2","K","N"):
                save(k,s,lambda s:one(a,s))
