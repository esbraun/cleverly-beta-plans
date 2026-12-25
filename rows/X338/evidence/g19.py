"""The registered working-model fit of G19 with a binding bound. python g19.py SRC LAWS BOUND N REPS"""
import os,sys,warnings
for v in ("OMP","OPENBLAS"): os.environ[v+"_NUM_THREADS"]="1"
sys.path[:0]=sys.argv[1:3]; b,n,reps=float(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
from tests.studies import longitudinal_msm_properties as S
S.G_BOUNDS=(b,1.0)
def one(s):
    warnings.simplefilter("ignore"); f=S.fit(S.sample(S.law.PROBS,n,1000+s)); sh=[f._max_truncated(x)[0] for x in f.repeats[0].msm_fits[0].fits]
    return [(k,e.psi,e.std_error,*e.ci,e.inference,e.support.label,e.support.row,max(sh)) for k,e in f.estimates.items()]
if __name__=="__main__":
    with ProcessPoolExecutor(4) as x: D=pd.DataFrame([q for z in x.map(one,range(reps),chunksize=5) for q in z],columns="k psi se lo hi st lab row sh".split())
    T=dict(zip(S.NAMES.values(),S.coefficients(S.law.PROBS)))
    for k,g in D.groupby("k"):
        t=T[k]; print(b,k,len(g),"clipped %.2f"%g.sh.mean(),"cover %.3f"%((g.lo<=t)&(g.hi>=t)).mean(),"SE/SD %.3f"%(np.sqrt((g.se**2).mean())/g.psi.std()),"bias/SD %.2f"%((g.psi.mean()-t)/g.psi.std()),list(g.st.unique()),g.lab.value_counts().to_dict(),list(g.row.unique()))
