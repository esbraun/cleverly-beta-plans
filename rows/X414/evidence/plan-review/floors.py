"""What moves when every clustered point fit takes one line: 20 effective clusters, for the status and for the bootstrap note.
python floors.py  (library root, src on the path)"""
import os,sys,warnings
os.environ["OMP_NUM_THREADS"]="1"; sys.path[:0]=["src","."]; warnings.simplefilter("ignore")
import numpy as np,pandas as pd
from sklearn.linear_model import LogisticRegression as LR
from cleverly.estimators import TMLE
import cleverly._inference_status as S, cleverly.inference.cluster as C
def fit(J,boot=0,seed=0):
    r=np.random.default_rng([5,J,seed]); g=np.repeat(np.arange(J),20); u=r.normal(size=J)[g]; x=r.normal(size=g.size); a=r.binomial(1,1/(1+np.exp(-.4*x))); y=r.binomial(1,1/(1+np.exp(-(-.5+.5*x+.5*a+.5*u))))
    D=pd.DataFrame(dict(X=x,A=a,Y=y,g=g)); return TMLE(cross_fit=False,simultaneous=False,outcome_learner=LR(),treatment_learner=LR(),estimands=("ate","ey1","rr","paf"),random_state=1,**({"n_bootstrap":boot} if boot else {})).fit(D,outcome="Y",treatment="A",covariates=["X"],id="g").single()
for J in(8,9,10,14,15,19,20,39,40):
    R=fit(J); print(J,{n:(e.inference,round(e.std_error,4),e.reference_df,[c.code for c in e.cautions if c.code=="few_clusters"]) for n,e in R.estimates.items()})
import types
from unittest.mock import patch
def sig(R): return {n:(e.psi,e.variance,e.ci,e.pvalue,e.reference_df,[(c.code,c.where,c.count) for c in e.cautions]) for n,e in R.estimates.items()}, {n:(e.inference,e.bootstrap.below_floor) for n,e in R.estimates.items()}, {n:e.bootstrap.ci for n,e in R.estimates.items()}
mods=[m for m in list(sys.modules.values()) if getattr(m,"__name__","").startswith("cleverly") and hasattr(m,"POINT_ESTIMAND_FLOORS")]
print("\nall 117 point floors set to 3 in memory, 50 cluster bootstrap refits (too few to read, enough to compare)")
low=types.MappingProxyType(dict.fromkeys(S.POINT_ESTIMAND_FLOORS,3))
for J in(8,10,14,25,39):
    a=sig(fit(J,50)); ps=[patch.object(m,"POINT_ESTIMAND_FLOORS",low) for m in mods]
    [p.start() for p in ps]; b=sig(fit(J,50)); [p.stop() for p in ps]
    print(J,"estimates, intervals, cautions equal",a[0]==b[0],"bootstrap limits equal",a[2]==b[2],"(status, bootstrap is a range) before and after",{k:(a[1][k],b[1][k]) for k in a[1] if a[1][k]!=b[1][k]})
