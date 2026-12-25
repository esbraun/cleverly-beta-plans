"""One row per draw and estimate: the interval at a bound, at 1e-6 on the same draw, and the raw-weight reading.
python probe.py OUT LAW ENGINE FOLDS BOUND N REPS SEED0 key=value...
Laws: G (normal V, W; GLM outcome models nearly right), M (as G, the outcome model omits a square of V)."""
import os,sys,warnings
for v in ("OMP","OPENBLAS","MKL"): os.environ[v+"_NUM_THREADS"]="1"
out,lawn,eng,folds,bound,n,reps,seed0=sys.argv[1:9]; folds,n,reps,seed0=int(folds),int(n),int(reps),int(seed0)
kw=dict(a.split("=") for a in sys.argv[9:]); a0=float(kw.get("a0",.4)); sl=float(kw.get("sl",1.)); q=float(kw.get("q",0)); J=int(kw.get("jobs",4)); sig=float(kw.get("sig",1.)); fam=kw.get("fam","bin")
from concurrent.futures import ProcessPoolExecutor
import numpy as np,pandas as pd
from scipy.special import expit
from cleverly.longitudinal import LTMLE,SDR
from sklearn.ensemble import HistGradientBoostingClassifier as HC,HistGradientBoostingRegressor as HR
P={"never":(0,0),"always":(1,1)}
def law(n,g,plan=None):
    V=g.normal(size=n); W=g.normal(size=n); a=a0+sl*V+.4*W
    A1=(g.random(n)<expit(a)).astype(int) if plan is None else np.full(n,plan[0])
    L=(g.random(n)<expit(-.2+.6*W+.8*A1)).astype(int)
    A2=(g.random(n)<expit(a+.4*L)).astype(int) if plan is None else np.full(n,plan[1])
    m=-.5+.5*W+.4*A1+.5*A2+.6*L+.3*V+q*V*V
    if fam=="bin": p=expit(m); y=(g.random(n)<p).astype(int)
    else: p=m; y=m+sig*np.exp(.0*V)*g.normal(size=n)
    return pd.DataFrame(dict(V=V,W=W,A1=A1,L2=L,A2=A2,Y=y)),p
R=dict(outcome="Y",treatment=["A1","A2"],baseline=["V","W"],time_varying=[[],["L2"]])
def fit(d,b,s):
    E=LTMLE if eng=="tmle" else SDR
    gb="auto" if b=="auto" else (float(b),1.)
    return E(P,reference="never",g_bounds=gb,n_folds=folds,outcome_learner=HC(max_depth=3,max_iter=60,learning_rate=.08,min_samples_leaf=40),pseudo_learner=HR(max_depth=3,max_iter=60,learning_rate=.08,min_samples_leaf=40),treatment_learner=HC(max_depth=3,max_iter=60,learning_rate=.08,min_samples_leaf=40),simultaneous=False,random_state=s).fit(d,**R)
def raw(f):
    """Curve with every clipped cumulative weight replaced by its raw one, and the largest clipped share."""
    w=f.obs_weights; add=np.zeros(len(w)); sh=0.
    for st in f.steps:
        i=st.time-1; u,b=f.cumulative_unbounded[:,i],f.cumulative[:,i]; t=st.trained_on; c=t&(u!=b)
        sh=max(sh,c.sum()/max(t.sum(),1)); add[c]+=(w*st.clever*(b/np.where(u>0,u,1)-1)*(st.pseudo_outcome-st.targeted))[c]
    return add,sh
def one(s):
    warnings.simplefilter("ignore"); d,_=law(n,np.random.default_rng([340,seed0,s])); o=[]
    f,r=fit(d,bound,s),fit(d,"1e-6",s); rng=1. if fam=="bin" else None
    fs=f.repeats[0].fits; k={x.regimen.label:x for x in fs.values()}
    adds={l:raw(x) for l,x in k.items()}; cur={l:x.influence_curve_scaled for l,x in k.items()}
    scale=f.estimates["ey_regimen[never]"].plugin_std_error/(cur["never"].std(ddof=1)/n**.5)
    for name,e in f.estimates.items():
        z=r.estimates[name]
        if name.startswith("ate"): c=cur["always"]-cur["never"]; a=adds["always"][0]-adds["never"][0]; sh=max(x[1] for x in adds.values())
        else: l=name[11:-1]; c=cur[l]; a,sh=adds[l]
        se=c.std(ddof=1); o.append(dict(s=s,k=name[:3] if name.startswith("ate") else name[11:-1],psi=e.psi,se=e.plugin_std_error,lo=e.plugin_interval[0],hi=e.plugin_interval[1],st=e.inference,share=sh,
          ser=(c+a).std(ddof=1)*scale/n**.5,B=a.mean()*scale,top=(a**2).max()/max((a**2).sum(),1e-300),psi0=z.psi,se0=z.plugin_std_error,lo0=z.plugin_interval[0],hi0=z.plugin_interval[1],st0=z.inference))
    return o
if __name__=="__main__":
    T={k:law(4_000_000,np.random.default_rng([9,1]),v)[1].mean() for k,v in P.items()}; T["ate"]=T["always"]-T["never"]
    with ProcessPoolExecutor(J) as ex: D=pd.DataFrame([a for z in ex.map(one,range(reps),chunksize=2) for a in z])
    D["t"]=D.k.map(T); D["cfg"]="HGB "+" ".join(sys.argv[2:7]+[f"{a}={b}" for a,b in kw.items() if a!="jobs"]); D.to_parquet(out)
