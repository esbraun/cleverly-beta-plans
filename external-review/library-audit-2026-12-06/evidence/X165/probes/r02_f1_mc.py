import warnings, sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from cleverly.longitudinal import StructuralNestedMean
def law(seed, n=4000):
    rng = np.random.default_rng(seed)
    W = rng.normal(size=n); A1 = rng.binomial(1, 1 / (1 + np.exp(-W)))
    L2 = W + A1 + rng.normal(size=n)
    A2 = np.where(A1 == 1, 1, rng.binomial(1, 1 / (1 + np.exp(-0.5 * L2))))
    Y = W + L2 + 1.0 * A1 + (0.5 + 0.7 * A1) * A2 + rng.normal(size=n)
    return pd.DataFrame(dict(W=W, A1=A1, L2=L2, A2=A2, Y=Y))
kw = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]], family="gaussian")
truth = {"blip[A1:1:intercept]": 2.0, "blip[A2:1:A1]": 0.7, "ate_regimen[a vs n]": 3.2}
which = sys.argv[1]; R = int(sys.argv[2])
rows = []
warnings.simplefilter("ignore")
for s in range(R):
    if which == "sk": ol, tl = LinearRegression(), LogisticRegression()
    else: ol, tl = HistGradientBoostingRegressor(max_iter=100, random_state=0), HistGradientBoostingClassifier(max_iter=100, random_state=0)
    r = StructuralNestedMean({"a": 1, "n": 0}, reference="n", blip_features={1: [], 2: ["A1"]},
        outcome_learner=ol, treatment_learner=tl, n_folds=5, random_state=s).fit(law(100 + s), **kw)
    fr = r.to_frame().set_index("estimand")
    for k, t in truth.items():
        rows.append((k, fr.loc[k, "psi"], fr.loc[k, "std_err"], fr.loc[k, "ci_lower"] <= t <= fr.loc[k, "ci_upper"]))
d = pd.DataFrame(rows, columns=["k", "psi", "se", "cov"])
print(d.groupby("k").agg(med_psi=("psi", "median"), sd=("psi", "std"), med_se=("se", "median"), cov=("cov", "mean"), n=("cov", "size")))
