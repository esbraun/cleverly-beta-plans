"""Fold k of a fit under policies (p1..pV) must equal fold k of the fit in which every fold gets pk."""
import sys, warnings, itertools; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly.longitudinal as L
from cleverly.interventions import *
from cleverly.interventions import FittedPolicy, ModifiedPolicy, JointPolicy, Randomizer, Shift, RiskRatioTilt, Piece
import cleverly; print(cleverly.__file__)
V=4; n=1600
def data(seed=0):
    r=np.random.default_rng(seed); d=pd.DataFrame(dict(W=r.normal(size=n), cl=np.arange(n)//2, wt=r.uniform(.5,2,n)))
    d["A1"]=r.integers(0,3,n); d["D1"]=r.normal(size=n)+.3*d.W
    d["L2"]=.4*d.A1+.3*d.W+r.normal(size=n)
    d["A2"]=np.clip(np.floor(r.uniform(size=n)*3+.3*(d.L2>0)),0,2).astype(int)
    d["D2"]=r.normal(size=n)+.3*d.L2+.2*d.A2
    d["L3"]=.4*d.A2+.2*d.L2+r.normal(size=n)
    d["A3"]=(r.uniform(size=n)<1/(1+np.exp(-.3*d.L3))).astype(int)
    d["C1"]=(r.uniform(size=n)<.95).astype(int); d["C2"]=np.where(d.C1==1,(r.uniform(size=n)<.95).astype(int),0)
    lin=.5*d.A1+.7*d.A2+.3*d.D2+.4*d.A3+.3*d.L3+.2*d.W
    d["Y"]=lin+r.normal(size=n)
    p=1/(1+np.exp(2.2-.5*d.A1)); q=1/(1+np.exp(2.5-.7*d.A2-.3*d.D2)); s=1/(1+np.exp(2.5-.4*d.A3-.5*d.A2))
    y1=r.uniform(size=n)<p; y2=y1|(r.uniform(size=n)<q); y3=y2|(r.uniform(size=n)<s)
    d["Y1"],d["Y2"],d["Y3"]=y1.astype(int),y2.astype(int),y3.astype(int)
    ev=d[["Y1","Y2","Y3"]].to_numpy().copy(); s_=d.copy()
    s_["cause2"]=0
    for t in (2,3):
        gone=ev[:,t-2]==1
        for c in ([f"A{t}",f"L{t}"]+(["D2"] if t==2 else [])): s_[c]=s_[c].astype(float).mask(gone)
    z=d.copy()  # censored end-of-study
    c1=d.C1==0; c2=(d.C2==0)
    for c in ("A2","L2","D2"): z[c]=z[c].astype(float).mask(c1)
    for c in ("A3","L3"): z[c]=z[c].astype(float).mask(c2)
    z["Y"]=z.Y.mask(c2); z["C3"]=np.where(c2,0,1)
    return d,s_,z
D,DS,DC=data()
M=lambda name,f,**k: ModifiedPolicy(name,apply=f,policy_kind="known",**k)
keep=M("keep",lambda a,h:np.asarray(a)); zero=M("zero",lambda a,h:np.zeros(len(a)))
up=M("up",lambda a,h:np.minimum(np.asarray(a)+1,2))
def mix(p): return M("mix%g"%p,lambda a,h,e:np.where(np.asarray(e)==1,np.zeros(len(a)),np.asarray(a)),randomizer=Randomizer((0,1),(1-p,p)))
mix3=M("mix3",lambda a,h,e:np.where(np.asarray(e)==0,np.asarray(a),np.asarray(e)-1),randomizer=Randomizer((0,1,2),(.5,.2,.3)))
CAT=(keep,mix(.3),zero,mix3); CAT2=(up,keep,mix(.6),zero)
def dmix(p): 
    return ModifiedPolicy("dm%g"%p,pieces={0:(Piece(-np.inf,np.inf),),1:(Piece(-np.inf,np.inf,lambda a,h:a+.4,lambda b,h:b-.4,lambda b,h:np.ones_like(b)),)},randomizer=Randomizer((0,1),(1-p,p)),policy_kind="known")
DOSE=(Shift(.5,cap=None),dmix(.3),dmix(.8),Shift(-.4,cap=None))
J=lambda name,c,**k: JointPolicy(name,c,policy_kind="known",**k)
MIX=(J("a",{"A2":keep}),J("b",{"A2":zero,"D2":Shift(.3,cap=None)}),J("c",{"x":{"A2":zero},"y":{"D2":Shift(.4,cap=None)}},randomizer=Randomizer(("x","y"),(.3,.7))),J("d",{"x":{"A2":up},"y":{"D2":Shift(-.4,cap=None)},"z":{"A2":zero}},randomizer=Randomizer(("x","y","z"),(.2,.5,.3))))
def fp(pols):
    it=iter(pols); return FittedPolicy("f",fit=lambda fr:next(it),target="fold_average")
SCEN={
 "cat@2":dict(tr=["A1","A2","A3"],sets={1:CAT}),
 "cat@1,2":dict(tr=["A1","A2","A3"],sets={0:CAT2,1:CAT}),
 "dose@2":dict(tr=["A1","D2","A3"],ct=["D2"],sets={1:DOSE}),
 "cat@1+dose@2":dict(tr=["A1","D2","A3"],ct=["D2"],sets={0:CAT,1:DOSE}),
 "mixed@2":dict(tr=["A1",["A2","D2"],"A3"],ct=["D2"],sets={1:MIX}),
}
def run(E,sc,sets,mode,ratio,extra):
    s=SCEN[sc]; nodes=[keep,keep if "D2" not in s["tr"] else M("k",lambda a,h:np.asarray(a)),keep]
    if s["tr"][1]=="D2": nodes[1]=ModifiedPolicy("kd",pieces=(Piece(-np.inf,np.inf),),policy_kind="known")
    if isinstance(s["tr"][1],list): nodes[1]=J("kj",{"A2":keep})
    for t,p in sets.items(): nodes[t]=fp(p)
    kw=dict(outcome_learner=LogisticRegression(max_iter=1000) if mode!="end" else LinearRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(max_iter=1000),n_folds=V,random_state=0,simultaneous=False)
    fk=dict(treatment=s["tr"],baseline=["W"],time_varying=[[],["L2"],["L3"]])
    if ratio: kw["ratio"]=ratio
    if s.get("ct"): fk["continuous_treatment"]=s["ct"]
    if mode=="end": kw["q_bounds"]=(-8.,12.); fk["outcome"]="Y"
    elif mode=="surv": fk["outcome"]=("Y1","Y2","Y3")
    elif mode=="cens": kw["q_bounds"]=(-8.,12.); fk["outcome"]="Y"; fk["censoring"]=["C1","C2","C3"]; kw["censoring_learner"]=LogisticRegression(max_iter=1000)
    if mode!="surv": kw["outcome_learner"]=LinearRegression()
    if extra.get("weights"): fk["weights"]="wt"
    if extra.get("id"): fk["id"]="cl"
    kw.update(extra.get("kw",{}))
    for x in extra.get("drop",()): kw.pop(x,None)
    return E([L.DynamicRegimen("q",tuple(nodes))],**kw).fit({"end":D,"surv":DS,"cens":DC}[mode],**fk)
def arrays(f):
    out={"ic":f.influence_curve_scaled,"cum":f.cumulative,"num":f.cumulative_numerator,"ratio":f.node_ratio}
    for i,p in enumerate(f.policy or ()): 
        if p is not None: out[f"pol{i}"]=p
    for s in f.steps:
        for a in ("initial","targeted","value","clever","pseudo_outcome"): out[f"s{s.time}.{a}"]=getattr(s,a,None)
    return {k:v for k,v in out.items() if v is not None}
def compare(E,sc,mode,ratio=None,extra={}):
    S=SCEN[sc]["sets"]
    try: r=run(E,sc,S,mode,ratio,extra)
    except Exception as e: print(E.__name__,sc,mode,ratio,extra,"RAISES",type(e).__name__,str(e)[:150]); return
    own=np.asarray(r.folds.assignment); worst=("",0.)
    ref=[run(E,sc,{t:(p[k],)*V for t,p in S.items()},mode,ratio,extra) for k in range(V)]
    for key,f in r.fits.items():
        a=arrays(f)
        for k in range(V):
            g=ref[k].fits[key]; b=arrays(g); m=own==k
            assert np.array_equal(np.asarray(ref[k].folds.assignment),own)
            e=abs(f.fold_estimates[k]-g.fold_estimates[k]); worst=max(worst,(f"psi{k}",e),key=lambda z:z[1])
            for nme,x in a.items():
                y=b[nme][m]; x=x[m]; 
                if x.shape!=y.shape:
                    w=min(x.shape[1],y.shape[1]); bad=np.any(x[:,w:]!=0) or np.any(y[:,w:]!=0); worst=max(worst,("extra",9.*bad),key=lambda z:z[1]); x,y=x[:,:w],y[:,:w]
                worst=max(worst,(f"{nme}/{k}",float(np.nanmax(np.abs(x-y)))),key=lambda z:z[1])
        worst=max(worst,("mean",abs(f.psi_scaled-np.mean(f.fold_estimates))*(1-(abs(f.psi_scaled-np.mean(f.fold_estimates))<1e-14))),key=lambda z:z[1])
    print(E.__name__,sc,mode,ratio,extra,"fits",len(r.fits),"worst",worst,"psi",[round(e.psi,4) for e in r.estimates.values()][:3],[round(x,4) for x in f.fold_estimates],flush=True)

if __name__=="__main__":
    which,part=sys.argv[1:3]; E=getattr(L,which)
    if part=="surv":
        for sc in SCEN:
            for ratio in ([None] if sc in("cat@2","cat@1,2") else ["density","classifier"]): compare(E,sc,"surv",ratio)
    if part=="cens":
        for sc in SCEN: compare(E,sc,"cens",None)
        compare(E,"cat@1,2","end",None,{"id":1}); compare(E,"cat@1,2","end",None,{"weights":1,"kw":{"g_bounds":(.2,1.)}})
    if part=="opts":
        for kw in ({"variance":"policy_weighted"},{"cluster_variance":"jackknife"},{"replicate_variance":"refit"},{"n_bootstrap":20},{"repeats":2},{"ratio_trim":5.},{"stopping":"sample_size"},{"n_jobs":2},{"keep_learners":True},{"n_folds":1},{"survival_model":"hazard"},{"survival_model":"hazard","targeting":"one_step"},{"survival_model":"hazard","targeting":"one_step"}):
            for sc in ("cat@1,2","cat@1+dose@2") : compare(E,sc,"surv" if "survival_model" in kw else "end",None,{"id":1,"kw":kw} if "cluster_variance" in kw else {"kw":kw,"drop":["pseudo_learner"] if "survival_model" in kw else []})
    if part=="other":
        compare(E,"cat@1,2","end",None,{"drop":sys.argv[3].split(",")}); compare(E,"cat@1,2","surv",None,{"drop":sys.argv[3].split(",")})
