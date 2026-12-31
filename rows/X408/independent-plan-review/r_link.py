"""Rev 2, link other than identity: the total rebuilt from an intercept and slope model. Seed 408991, as r_msm.py. Then the same screen with leaves from the link's own derivative."""
import amend
from routes import *
from cleverly.longitudinal import estimator as E
def X(p,h,x): return np.column_stack([np.ones(len(x)),np.full(len(x),float(p!="ctl"))])
ex=lambda z:1/(1+np.exp(-z)); T=.9975
import proto
rev2=proto.attach; rev1=amend.original
def prior(data,out,ms=()): return (rev2 if not ms or ms[0].model.link=='identity' else rev1)(data,out,ms)
def CL(m,cl,new):
    # every cell in model order: masks by plan from any closure
    masks={c[0][1]:c[1] for e in new.estimates.values() for c in e.closure}
    j=cl[0][2] if cl else None
    return [((0,f.regimen.label,f.horizon),masks[f.regimen.label],j,f.horizon,1.) for f in m.fits]
def with_link(data,out,ms=()):
    new=prior(data,out,ms)
    if not ms or not LINK or ms[0].model.link=='identity' or new is out: return new
    est=dict(new.estimates)
    for m in ms:
        D=m.model.design; w=data.weights[:,None]*m.model.weights; eta=D@m.beta; mu=ex(eta) if m.model.link=="logit" else np.exp(eta); s=mu*(1-mu) if m.model.link=="logit" else mu
        G=np.einsum("ic,icp,icq->pq",w*s,D,D); L=np.einsum("ic,icp->cp",w,D)@np.linalg.inv(G)
        for k,t in enumerate(m.model.terms):
            n=f"msm_regimen[{t}, {m.cause}]"; est[n]=replace(est[n],closure=tuple((c[0][1] if isinstance(c[0],tuple) else c[0],c[1],c[2],c[3],L[j,k]) for j,c in enumerate(CL(m,est[n].closure,new))))
    return replace(new,estimates=est)
from dataclasses import replace
proto.attach=with_link
for link in ("identity","logit","log"):
  for LINK in ((False,True) if link!="identity" else (False,)):
    n=k=cv=d_k=0; msg=""
    for s in range(40):
        d=law([408991,s],p=(.5,.995))
        if not (d.E2[d.W==d.A]==1).all(): continue
        try: m=seeded(d,msm=MSM(design=X,terms=("base","risk"),design_kind="known",link=link),horizons=[2],reference=None)
        except Exception as e: msg=str(e)[:150]; break
        A=[f"msm_regimen[{t}, {c}]" for c in "PQ" for t in ("base","risk")]; g={"identity":lambda z:z,"logit":ex,"log":np.exp}[link]
        f=lambda b:float(g(b[0]+b[1])+g(b[2]+b[3])); dd=lambda b:f(b)-float(g(b[0])+g(b[2]))
        e=m.contrast(f,A,scale="level"); n+=1; k+=e.supplies_inference; cv+=abs(e.psi-T)<=1.96*e.plugin_std_error; d_k+=m.contrast(dd,A).supplies_inference
    print(link,"leaves by link" if LINK else "rev 2","full",n,"total shown",k,"covers",cv,"difference shown",d_k,"e.g. %.5f se %.1e"%(e.psi,e.plugin_std_error) if n else msg,flush=True)
