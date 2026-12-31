from build_compare import *; warnings.simplefilter("ignore")
import tempfile
from cleverly.data import CausalData as CD
def T(n,fn):
    try: r=fn(); print(n,"OK",r if isinstance(r,(str,float,tuple,bool)) else type(r).__name__,flush=True)
    except Exception as x: print(n,type(x).__name__,str(x)[:260].replace("\n"," "),flush=True)
dat=lambda dec=True,fr=f,**k:CD.from_frame(fr,outcome="Y",treatment="A",covariates=["V","W"],treatment_probabilities=P if dec else None,**k)
d=dat(); de=dat(False)
psi=lambda t:(float(t[0]["ate"].psi),t[0]["ate"].support.label)
s=DRTMLE(**E("t40")); r=s.fit(d).single(); print("fallback",r.estimates["ate"].psi)
se=DRTMLE(**E("t40")); re_=se.fit(de).single()
sm=DRTMLE(**E("lin")); rs=sm.fit(d).single()
ob=DRTMLE(**E("t40",estimands=("ey_obs",))); ro=ob.fit(d).single()
fo=DRTMLE(**E("t40",cross_fit=True,n_folds=5)); rf=fo.fit(d).single()
em=DRTMLE(**E("t40",guard=())); rem=em.fit(d).single()
t=TMLE(**E(None))
for n,rr in dict(fallback=r,estimated=re_,simple=rs,observed=ro,foldwise=rf,empty=rem).items():
    T("TMLE.retarget "+n,lambda:psi(t.retarget(rr.data,rr.nuisance,estimands=("ate",))))
    T("own retarget "+n,lambda:psi(rr.estimator.retarget(rr.data,rr.nuisance,estimands=("ate",))))
T("list guard",lambda:DRTMLE(**E("t40",guard=["Q","g"])).fit(d).single().estimates["ate"].psi)
T("list empty",lambda:DRTMLE(**E("t40",guard=[])).fit(d).single().estimates["ate"].psi)
def ch(rr,attr,v):
    e=rr.estimator; old=getattr(e,attr); setattr(e,attr,v)
    try: return psi(e.retarget(rr.data,rr.nuisance,estimands=("ate",)))
    finally: setattr(e,attr,old)
from cleverly.sensitivity import truncation_curve
def sw(rr,attr,v):
    e=rr.estimator; old=getattr(e,attr); setattr(e,attr,v)
    try: return len(truncation_curve(rr,bounds=[(.02,.98)]).to_frame()) and "ran"
    finally: setattr(e,attr,old)
for n,rr in dict(fallback=r,estimated=re_,simple=rs).items():
    for a,v in (("guard",()),("guard",("Q",)),("guard",["Q","g"]),("reduction","bivariate"),("reduced_crossfit","pooled"),("cross_fit",True),("reduced_outcome_learner",Means(3)),("reduced_outcome_learner",Means(12))):
        T(f"{n} {a}={v} retarget",lambda:ch(rr,a,v)); T(f"{n} {a}={v} sweep",lambda:sw(rr,a,v))
f2=f.copy(); f2["p1"]=np.clip(f2.p1*.9,.05,.95); f2["p0"]=1-f2.p1
T("other declared",lambda:psi(s.retarget(dat(True,f2),r.nuisance,estimands=("ate",))))
b=DRTMLE(**E("t40",n_bootstrap=20)).fit(d).single(); b0=DRTMLE(**E(None,guard=(),n_bootstrap=20)).fit(d).single()
print("boot same",b.estimates["ate"].ci,b0.estimates["ate"].ci)
print("list warnings"); 
# estimated numbers identical to base: print curve hashes
for k in ("m4flex-in-est","tree-in-est","m4flex-pool-est"):
    e=C[k]().estimates["ate"]; print("NUM",k,e.psi.hex(),e.plugin_std_error.hex(),hashlib.sha256(np.asarray(e.influence_curve).tobytes()).hexdigest()[:10],e.support.label)
