"""X394 independent review: do wrong arm codes of _codes_read move a number? Usage: reads.py REF, with REF 1, 2 or 3."""
import warnings; warnings.simplefilter("ignore")
import itertools, numpy as np, pandas as pd
from cleverly.estimators import TMLE, AdaptiveIPTW
from cleverly.interventions import Static
from sklearn.linear_model import LinearRegression, LogisticRegression
def frame(seed,L):
    r=np.random.default_rng(seed); G=80; n=G*6
    g=np.repeat(np.arange(G),6); x=r.normal(size=n)
    # arm 0 only in 6 clusters, the others in many
    z=np.where((g<6)&(r.random(n)<.7),0,r.integers(1,4,size=n))
    y=(x+z+r.normal(size=n)+.7*r.normal(size=G)[g]>1).astype(int)
    return pd.DataFrame(dict(y=y,x=x,g=g,a=np.array(L,dtype=object)[z]))
A=("a","a vs b","b vs c","c"); B=("a","aa","bb","c")
import sys
for ref in (int(sys.argv[1]),):
  for cls in (TMLE,):
    for cl in (True,):
      moved=0; ex=""
      for seed in range(2):
        o=[]
        for L in (A,B):
            kw=dict(outcome_learner=LogisticRegression()) if cls is TMLE else {}
            o.append(cls(reference=L[ref],estimands=("ate",),treatment_learner=LogisticRegression(),n_folds=3,learner_folds=2,random_state=1,simultaneous=False,**kw).fit(frame(seed,L),outcome="y",treatment="a",covariates=["x"],**(dict(id="g") if cl else {})).single().estimates)
        for i in range(4):
            if i==ref: continue
            e=o[0][f"ate[{A[i]} vs {A[ref]}]"]; h=o[1][f"ate[{B[i]} vs {B[ref]}]"]
            if abs(e.psi-h.psi)>1e-9: ex+=" psi!"
            if not np.allclose(e.ci,h.ci,atol=1e-9) or e.support.label!=h.support.label:
                moved+=1; ex=ex or f"{A[i]} vs {A[ref]}: {np.round(e.ci,3)} df {e.reference_df:.2f} {e.support.label} | clean {np.round(h.ci,3)} df {h.reference_df:.2f} {h.support.label}"
      print(cls.__name__,"ref",A[ref],"clustered",cl,"moved",moved,"of 6",ex)
