import warnings, numpy as np, pandas as pd
from cleverly.longitudinal import StructuralNestedMean
from cleverly.learners import GLM
warnings.simplefilter("ignore")
ex = lambda x: 1 / (1 + np.exp(-x)); n=2000; c=6.4
q=pd.read_csv('/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06/evidence/X165/fixes/F10/q01_c6.4_n2000.csv')
def law(seed):
    rng = np.random.default_rng(seed)
    W = rng.normal(size=n); A1 = rng.binomial(1, ex(W))
    L2 = W + A1 + rng.normal(size=n)
    A2 = rng.binomial(1, ex(0.5 * L2 + c * A1))
    Y = W + L2 + A1 + (0.5 + 0.7 * A1) * A2 + rng.normal(size=n)
    return pd.DataFrame(dict(W=W, A1=A1, L2=L2, A2=A2, Y=Y))
kw = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]], family="gaussian")
same={True:[0,0],False:[0,0]}
for s in q.seed[q.k==2]:
    d=law(500+s); rows=np.where((d.A1==1)&(d.A2==0))[0]
    est=StructuralNestedMean({"a": 1, "n": 0}, reference="n", blip_features={1: [], 2: ["A1"]},
            outcome_learner=GLM(), treatment_learner=GLM(family="binomial"), n_folds=5, random_state=int(s))
    try:
        r=est.fit(d,**kw); a=np.asarray(r.folds.assignment); ok=True
    except Exception as e:
        ok=False; a=None
    if a is not None:
        sm=len(set(a[rows]))==1; same[sm][0]+=1
    else:
        same[None]=same.get(None,0)+1
print(same)
