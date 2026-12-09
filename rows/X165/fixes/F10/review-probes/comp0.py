import warnings, numpy as np, pandas as pd
from cleverly.longitudinal import StructuralNestedMean
from cleverly.learners import GLM
from sklearn.linear_model import LogisticRegression, LinearRegression
warnings.simplefilter("ignore")
import cleverly
ex = lambda x: 1 / (1 + np.exp(-x)); n=2000; c=8.0
def law(seed):
    rng = np.random.default_rng(seed)
    W = rng.normal(size=n); A1 = rng.binomial(1, ex(W))
    L2 = W + A1 + rng.normal(size=n)
    A2 = rng.binomial(1, ex(0.5 * L2 + c * (1 - A1)))
    Y = W + L2 + A1 + (0.5 + 0.7 * A1) * A2 + rng.normal(size=n)
    return pd.DataFrame(dict(W=W, A1=A1, L2=L2, A2=A2, Y=Y))
kw = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]], family="gaussian")
res=[]
for s in range(60):
    d=law(3000+s); k0=int(((d.A1==0)&(d.A2==0)).sum())
    if k0: continue
    try:
        r=StructuralNestedMean({"a": 1, "n": 0}, reference="n", blip_features={1: [], 2: ["A1"]},
          outcome_learner=GLM(), treatment_learner=LogisticRegression(), n_folds=5, random_state=s).fit(d,**kw)
        fr=r.to_frame().set_index("estimand").loc["blip[A2:1:intercept]"]
        res.append((s, "fit", round(fr.psi,2), round(fr.std_err,2), r.structural_diagnostics.smallest_eigenvalue, fr.get("support", None)))
    except Exception as e:
        res.append((s, type(e).__name__, str(e)[:90]))
    if len(res)>=8: break
for x in res: print(x)
import warnings as w2
d=law(3005)
with w2.catch_warnings(record=True) as rec:
    w2.simplefilter("always")
    r=StructuralNestedMean({"a": 1, "n": 0}, reference="n", blip_features={1: [], 2: ["A1"]},
          outcome_learner=GLM(), treatment_learner=LogisticRegression(), n_folds=5, random_state=5).fit(d,**kw)
print([ (type(x.message).__name__, str(x.message)[:200]) for x in rec if 'Positivity' in type(x.message).__name__])
print(r.structural_diagnostics.identification_ratio)
