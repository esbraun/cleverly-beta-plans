import warnings, numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.longitudinal import LTMLE, LearnedRegimen
ex = lambda x: 1/(1+np.exp(-x))
def law(n, seed, det=True, a1=None, a2=None):
    rng = np.random.default_rng(seed)
    W1, W2 = rng.normal(size=n), rng.normal(size=n)
    A1 = rng.binomial(1, ex(W1)) if a1 is None else np.full(n, a1)
    C1 = rng.binomial(1, 0.92, n)
    L2 = 0.5*W1 + 0.5*A1 + rng.normal(size=n)
    A2 = rng.binomial(1, ex(0.5*L2)) if a2 is None else np.full(n, a2)
    if det and a2 is None: A2 = np.where(A1 == 1, 1, A2)
    C2 = rng.binomial(1, 0.92, n)
    Y = rng.binomial(1, ex(-0.3 + 0.8*W1 + 1.0*A1 - 0.8*A2 + 0.3*L2 + 0.4*W2))
    f = pd.DataFrame(dict(W1=W1, W2=W2, A1=A1.astype(float), C1=C1.astype(float), L2=L2, A2=A2.astype(float), C2=C2.astype(float), Y=Y.astype(float)))
    if a1 is None:
        f.loc[f.C1 == 0, ["L2", "A2", "C2", "Y"]] = np.nan; f.loc[f.C2 == 0, "Y"] = np.nan
    return f, Y
for a1 in ():
    print("truth E[Y(%d,0)]" % a1, law(400000, 9, a1=a1, a2=0)[1].mean(), " E[Y(%d,1)]" % a1, law(400000, 9, a1=a1, a2=1)[1].mean())
kw = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
for det in (True,):
    f, _ = law(2000, 1, det=det)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            r = LTMLE(regimens=LearnedRegimen(), outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(),
                treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=LogisticRegression(max_iter=1000), n_folds=10, random_state=0).fit(f, **kw)
            v = r["ey_regimen[learned regimen]"]; print("det", det, "psi", round(v.psi, 4), "ci", np.round(v.ci, 4), v.support.label)
            print(r.learned_regimen.describe())
        except Exception as e:
            print("det", det, type(e).__name__, str(e))
        print("  warnings:", [f"{x.category.__name__}: {str(x.message)[:200]}" for x in w][:5])
