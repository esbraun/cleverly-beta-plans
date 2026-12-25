"""Stratum-specific working model: coefficient always:S1 reads `always` only on rows with S=1.
python strat.py BOUND PS A1shift N REPS"""
import os,sys,warnings
for v in ("OMP","OPENBLAS"): os.environ[v+"_NUM_THREADS"]="1"
bound,ps,sh,n,reps=sys.argv[1:]; ps,sh,n,reps=float(ps),float(sh),int(n),int(reps)
sys.path.insert(0,"/tmp/w319/src")
from concurrent.futures import ProcessPoolExecutor
import numpy as np,pandas as pd
from scipy.special import expit
from cleverly.longitudinal import LTMLE
from cleverly.longitudinal.estimator import _cumulative_truncation as CT,_truncation_status as TS,_clipped_prefix as CP
from cleverly.learners import GLM
from cleverly.msm import MSM
P={"never":(0,0),"always":(1,1)}
def law(n,g,plan=None):
    S=(g.random(n)<ps).astype(int); W=g.normal(size=n)
    a=-.0+sh*S
    A1=(g.random(n)<expit(a+.6*W)).astype(int) if plan is None else np.full(n,plan[0])
    L=(g.random(n)<expit(-.2+.6*W+.8*A1)).astype(int)
    A2=(g.random(n)<expit(a+.6*W+.6*L)).astype(int) if plan is None else np.full(n,plan[1])
    p=expit(-.5+.7*W+.4*A1+.5*A2+.6*L+.3*S)
    return pd.DataFrame(dict(S=S,W=W,A1=A1,L2=L,A2=A2,Y=(g.random(n)<p).astype(int))),p
T=("S0","S1","always:S0","always:S1")
def X(l,h,w):
    s=np.asarray(w.S,float); t=float(str(l)=="always"); return np.column_stack([1-s,s,t*(1-s),t*s])
def one(s):
    warnings.simplefilter("ignore"); d,_=law(n,np.random.default_rng([77,s])); 
    f=LTMLE(P,reference=None,msm=MSM(design=X,terms=T,design_kind="known"),g_bounds=bound if bound=="auto" else (float(bound),1.),n_folds=1,outcome_learner=GLM(),pseudo_learner=GLM(),treatment_learner=GLM(),simultaneous=False,random_state=1).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["S","W"],time_varying=[[],["L2"]])
    m=f.repeats[0].msm_fits[0]; X_=np.asarray(m.model.weighted_design); L=np.einsum("jk,ick->icj",np.linalg.inv(m.projection.jacobian),X_)
    fl=[CT(c) for c in m.fits]; mx=np.abs(L).max(0); read=mx>1e-9*mx.max(0); r=[]
    for j,(k,e) in enumerate(f.estimates.items()):
        rule=TS("influence_curve",e.influence_curve,[fl[c] for c in range(len(fl)) if read[c,j]],truncation="auto" if bound=="auto" else "fixed",name=k,cluster=None)!="influence_curve"
        cell=row=0.
        for c,x in enumerate(m.fits):
            if not read[c,j]: continue
            for nd in x.scored_nodes:
                cl=np.asarray(CP(x.cumulative_unbounded,x.cumulative,nd.time,nd.trained_on),float); use=np.abs(L[np.asarray(nd.trained_on),c,j])>1e-9*mx.max(0)[j]
                cell=max(cell,cl.mean()); row=max(row,cl[use].mean() if use.any() else 0)
        r.append(dict(k=k,psi=e.psi,lo=e.ci[0],hi=e.ci[1],se=e.std_error,rule=rule,cell=cell,row=row))
    return r
if __name__=="__main__":
    g=[law(2_000_000,np.random.default_rng([9,1]),v) for v in P.values()]
    q=[[p[d.S==s].mean() for s in (0,1)] for d,p in g]
    TR={"always:S0":q[1][0]-q[0][0],"always:S1":q[1][1]-q[0][1]}
    with ProcessPoolExecutor(4) as ex: D=pd.DataFrame([a for z in ex.map(one,range(reps),chunksize=5) for a in z])
    print(sys.argv[1:])
    for k,g in D.groupby("k"):
        t=TR.get(k[12:-1]); 
        if t is None: continue
        c=lambda q:((q.lo<=t)&(q.hi>=t)).mean() if len(q) else np.nan
        print(f"{k:28s} n={len(g)} clipped: whole cell {g.cell.mean():.3f}, rows it reads {g.row.mean():.3f}; plan rule withholds {g.rule.mean():.3f}; coverage all {c(g):.3f}, kept by plan rule {c(g[~g.rule]):.3f} ({(~g.rule).sum()}); rmsSE/SD {np.sqrt((g.se**2).mean())/g.psi.std():.3f} bias/SD {(g.psi.mean()-t)/g.psi.std():.2f}")
