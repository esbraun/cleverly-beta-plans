import warnings, sys, numpy as np, pandas as pd
from cleverly.longitudinal import StructuralNestedMean
from cleverly.learners import GLM
from cleverly.exceptions import PositivityWarning
warned = 0
ex = lambda x: 1/(1+np.exp(-x))
c = float(sys.argv[1]); R = int(sys.argv[2]); n = int(sys.argv[3])
def law(seed):
    rng = np.random.default_rng(seed)
    W = rng.normal(size=n); A1 = rng.binomial(1, ex(W))
    L2 = W + A1 + rng.normal(size=n)
    A2 = rng.binomial(1, ex(0.5 * L2 + c * A1))
    Y = W + L2 + A1 + (0.5 + 0.7 * A1) * A2 + rng.normal(size=n)
    return pd.DataFrame(dict(W=W, A1=A1, L2=L2, A2=A2, Y=Y))
kw = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]], family="gaussian")
truth = {"blip[A1:1:intercept]": 2.0, "blip[A2:1:A1]": 0.7, "blip[A2:1:intercept]": 0.5, "ate_regimen[a vs n]": 3.2}
rows = []; labs = set(); fails = 0
for s in range(R):
    try:
        with warnings.catch_warnings(record=True) as caught:
          warnings.simplefilter("always")
          r = StructuralNestedMean({"a": 1, "n": 0}, reference="n", blip_features={1: [], 2: ["A1"]},
            outcome_learner=GLM(), treatment_learner=GLM(family="binomial"), n_folds=5, random_state=s).fit(law(500 + s), **kw)
    except Exception as e:
        fails += 1; err = str(e)[:150]; continue
    warned += any(issubclass(x.category, PositivityWarning) for x in caught)
    fr = r.to_frame().set_index("estimand"); labs |= set(fr.support)
    for k, t in truth.items():
        rows.append((k, fr.loc[k, "psi"] - t, fr.loc[k, "std_err"], fr.loc[k, "ci_lower"] <= t <= fr.loc[k, "ci_upper"]))
d = pd.DataFrame(rows, columns=["k", "err", "se", "cov"])
g = d.groupby("k").agg(bias=("err", "mean"), sd=("err", "std"), mse=("se", "mean"), cov=("cov", "mean"), n=("cov", "size"))
g["mcse"] = g.sd / np.sqrt(g.n); g["bias/mcse"] = g.bias / g.mcse
print("c", c, "P(A2=1|A1=1,L2=1)~", round(ex(0.5 + c), 4), "labels", labs, "fails", fails); print(g.round(4).to_string())
print("warned", warned)
if fails: print(err)
