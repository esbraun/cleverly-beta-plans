"""Smooth effect modification: which clipped share of a read plan separates the intervals that miss?
python smooth.py SRC DESIGN BOUND A0 SLOPE N REPS   (DESIGN: lin | soft)
Treatment log-odds A0 + SLOPE*V + .4*W + .4*L; V is N(0,1)."""
import os,sys,warnings
for v in ("OMP","OPENBLAS"): os.environ[v+"_NUM_THREADS"]="1"
src,des,bound,a0,sl,n,reps=sys.argv[1:]; a0,sl,n,reps=float(a0),float(sl),int(n),int(reps)
sys.path.insert(0,src)
from concurrent.futures import ProcessPoolExecutor
import numpy as np,pandas as pd
from scipy.special import expit
from cleverly.longitudinal import LTMLE
from cleverly.longitudinal.estimator import _clipped_prefix as CP
from cleverly.learners import GLM
from cleverly.msm import MSM
P={"never":(0,0),"always":(1,1)}
def law(n,g,plan=None):
    V=g.normal(size=n); W=g.normal(size=n); a=a0+sl*V+.4*W
    A1=(g.random(n)<expit(a)).astype(int) if plan is None else np.full(n,plan[0])
    L=(g.random(n)<expit(-.2+.6*W+.8*A1)).astype(int)
    A2=(g.random(n)<expit(a+.4*L)).astype(int) if plan is None else np.full(n,plan[1])
    p=expit(-.5+.5*W+.4*A1+.5*A2+.6*L+.3*V)
    return pd.DataFrame(dict(V=V,W=W,A1=A1,L2=L,A2=A2,Y=(g.random(n)<p).astype(int))),p
def basis(V):
    if des=="lin": return np.column_stack([np.ones(len(V)),V])
    s=expit(4*(V+.3)); return np.column_stack([1-s,s])
T=("b0","b1","always:b0","always:b1")
def X(l,h,w):
    B=basis(np.asarray(w.V,float)); t=float(str(l)=="always"); return np.column_stack([B,t*B])
def one(s):
    warnings.simplefilter("ignore"); d,_=law(n,np.random.default_rng([78,s]))
    f=LTMLE(P,reference=None,msm=MSM(design=X,terms=T,design_kind="known"),g_bounds=(float(bound),1.),n_folds=1,outcome_learner=GLM(),pseudo_learner=GLM(),treatment_learner=GLM(),simultaneous=False,random_state=1).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["V","W"],time_varying=[[],["L2"]])
    m=f.repeats[0].msm_fits[0]; L=np.abs(np.einsum("jk,ick->icj",np.linalg.inv(m.projection.jacobian),np.asarray(m.model.weighted_design))); mx=L.max((0,1)); r=[]
    for j,(k,e) in enumerate(f.estimates.items()):
        o=dict(sup=0.,l1=0.,l2=0.)
        for c,x in enumerate(m.fits):
            if L[:,c,j].max()<=1e-9*mx[j]: continue
            for nd in x.scored_nodes:
                q=np.asarray(nd.trained_on); cl=np.asarray(CP(x.cumulative_unbounded,x.cumulative,nd.time,nd.trained_on),float); w=L[q,c,j]
                o["sup"]=max(o["sup"],cl[w>1e-9*mx[j]].mean()); o["l1"]=max(o["l1"],(w*cl).sum()/w.sum()); o["l2"]=max(o["l2"],(w*w*cl).sum()/(w*w).sum())
        r.append(dict(k=k,psi=e.psi,lo=e.plugin_interval[0],hi=e.plugin_interval[1],se=e.plugin_std_error,**o))
    f=LTMLE(P,reference="never",g_bounds=(float(bound),1.),n_folds=1,outcome_learner=GLM(),pseudo_learner=GLM(),treatment_learner=GLM(),simultaneous=False,random_state=1).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["V","W"],time_varying=[[],["L2"]])
    e=next(v for k,v in f.estimates.items() if k.startswith("ate")); r.append(dict(k="msm_regimen[MEANS]"[:12]+"MEANS]",psi=e.psi,lo=e.plugin_interval[0],hi=e.plugin_interval[1],se=e.plugin_std_error,sup=float(e.inference=="truncated_cumulative_plugin"),l1=0.,l2=0.))
    return r
if __name__=="__main__":
    (d0,p0),(d1,p1)=[law(3_000_000,np.random.default_rng([9,1]),v) for v in P.values()]
    b0=np.linalg.lstsq(basis(d0.V.to_numpy()),p0,rcond=None)[0]; b1=np.linalg.lstsq(basis(d1.V.to_numpy()),p1,rcond=None)[0]
    TR={"MEANS":p1.mean()-p0.mean(),"always:b0":b1[0]-b0[0],"always:b1":b1[1]-b0[1]}
    with ProcessPoolExecutor(2) as ex: D=pd.DataFrame([a for z in ex.map(one,range(reps),chunksize=5) for a in z])
    D["mx"]=D[["sup","l2"]].max(axis=1); print(sys.argv[2:])
    for k,g in D.groupby("k"):
        t=TR.get(k[12:-1])
        if t is None: continue
        c=lambda q: f"{((q.lo<=t)&(q.hi>=t)).mean():.3f}({len(q)})" if len(q) else "-"
        print(f"{k[12:-1]} cov {c(g)} SE/SD {np.sqrt((g.se**2).mean())/g.psi.std():.3f} bias/SD {(g.psi.mean()-t)/g.psi.std():+.2f}| "+" | ".join(f"{s} share {g[s].mean():.3f} kept {c(g[g[s]<=.05])}" for s in ("sup","l1","l2","mx")))
