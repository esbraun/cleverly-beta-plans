"""X165-F10 probe: coverage of blip[A2:1:A1] against the learner-free minority count.

k = number of rows with A1 = 1 (the feature's rows) whose A2 takes its minority level.
Usage: python q01_count_vs_coverage.py C R N  (cleverly-tmle checkout of #1090, PYTHONPATH=src)
"""
import warnings, sys, numpy as np, pandas as pd
from cleverly.longitudinal import StructuralNestedMean
from cleverly.learners import GLM
warnings.simplefilter("ignore")
ex = lambda x: 1 / (1 + np.exp(-x))
c = float(sys.argv[1]); R = int(sys.argv[2]); n = int(sys.argv[3])
def law(seed):
    rng = np.random.default_rng(seed)
    W = rng.normal(size=n); A1 = rng.binomial(1, ex(W))
    L2 = W + A1 + rng.normal(size=n)
    A2 = rng.binomial(1, ex(0.5 * L2 + c * A1))
    Y = W + L2 + A1 + (0.5 + 0.7 * A1) * A2 + rng.normal(size=n)
    return pd.DataFrame(dict(W=W, A1=A1, L2=L2, A2=A2, Y=Y))
kw = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]], family="gaussian")
key, truth = "blip[A2:1:A1]", 0.7
out = []
for s in range(R):
    d = law(500 + s); on = d.A1 == 1
    k = int(min((d.A2[on] == 0).sum(), (d.A2[on] == 1).sum()))
    try:
        r = StructuralNestedMean({"a": 1, "n": 0}, reference="n", blip_features={1: [], 2: ["A1"]},
            outcome_learner=GLM(), treatment_learner=GLM(family="binomial"), n_folds=5, random_state=s).fit(d, **kw)
    except Exception:
        out.append((s, k, np.nan, np.nan, np.nan)); continue
    fr = r.to_frame().set_index("estimand").loc[key]
    out.append((s, k, fr.psi - truth, fr.std_err, float(fr.ci_lower <= truth <= fr.ci_upper)))
df = pd.DataFrame(out, columns=["seed", "k", "err", "se", "cov"])
df.to_csv(f"q01_c{c}_n{n}.csv", index=False)
df["band"] = pd.cut(df.k, [-1, 0, 2, 5, 10, 20, 40, 10**6])
g = df.groupby("band", observed=True).agg(reps=("k", "size"), fit=("cov", "count"), cov=("cov", "mean"),
    sd=("err", "std"), mse=("se", "mean"))
print("c", c, "n", n); print(g.round(3).to_string())
