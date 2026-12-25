"""BlipProjection at visit 2 with censoring at visit 1: the bound clips the retention before the visit, not the visit's own cells.
python ret.py BOUND C0 N REPS"""
import os,sys,warnings
for v in ("OMP","OPENBLAS"): os.environ[v+"_NUM_THREADS"]="1"
bound,c0,n,reps=sys.argv[1:]; c0,n,reps=float(c0),int(n),int(reps); sys.path.insert(0,"/tmp/w319/src")
from concurrent.futures import ProcessPoolExecutor
import numpy as np,pandas as pd
from scipy.special import expit
from cleverly.longitudinal import BlipProjection
from cleverly.longitudinal.estimator import _cumulative_truncation as CT,_truncation_status as TS
from cleverly.learners import GLM
def law(n,g):
    W=g.normal(size=n); A1=(g.random(n)<.5).astype(int); C1=(g.random(n)<expit(c0+1.2*W)).astype(float)
    L=(g.random(n)<expit(-.2+.6*W+.8*A1)).astype(float); A2=(g.random(n)<.5).astype(int); Y=(g.random(n)<expit(-.5+.7*W+.4*A1+.5*A2+.6*L+.8*A2*W)).astype(float)
    m=C1==0; d=pd.DataFrame(dict(W=W,A1=A1,C1=C1,L2=np.where(m,np.nan,L),A2=np.where(m,np.nan,A2),C2=np.where(m,np.nan,1.),Y=np.where(m,np.nan,Y)))
    return d
def one(s):
    warnings.simplefilter("ignore"); d=law(n,np.random.default_rng([55,s]))
    f=BlipProjection(features={2:["W"]},g_bounds=bound if bound=="auto" else (float(bound),1.),n_folds=2,outcome_learner=GLM(),pseudo_learner=GLM(),treatment_learner=GLM(),simultaneous=False,random_state=1).fit(d,outcome="Y",treatment=["A1","A2"],censoring=["C1","C2"],baseline=["W"],time_varying=[[],["L2"]])
    raw=f.retention.factors[:,0]; b=f.retention.cumulative[:,0]; rows=d.C1.to_numpy()==1; clip=(raw[rows]<b[rows]-1e-12).mean()
    fl=[CT(c) for m in f.node_fits[1].msm_fits for c in m.fits]
    return [dict(k=k,psi=e.psi,se=e.plugin_std_error,lo=e.plugin_interval[0],hi=e.plugin_interval[1],ck=clip,rule=TS("influence_curve",e.influence_curve,fl,truncation="auto" if bound=="auto" else "fixed",name=k,cluster=None)!="influence_curve") for k,e in f.items() if k.startswith("blip_projection[A2")]
if __name__=="__main__":
    with ProcessPoolExecutor(4) as ex: D=pd.DataFrame([a for z in ex.map(one,range(reps),chunksize=5) for a in z])
    print(sys.argv[1:])
    for k,g in D.groupby("k"):
        m=g.psi.mean(); kp=g[~g.rule]; print(f"{k} n={len(g)} retention clipped {g.ck.mean():.3f}; plan rule withholds {g.rule.mean():.3f}; mean {m:.4f}; cover_own all {((g.lo<=m)&(g.hi>=m)).mean():.3f}; kept {((kp.lo<=m)&(kp.hi>=m)).mean():.3f}; rmsSE/SD {np.sqrt((g.se**2).mean())/g.psi.std():.3f}")
