"""X163 probe 06: structural positivity violation and one extreme weight; LTMLE against point TMLE."""
import warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import LTMLE

kw = dict(outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(),
          treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=LogisticRegression(max_iter=1000))
spec = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
K = "ate_regimen[always vs never]"
for seed in range(3):
    frame, truth = make_longitudinal(n=4000, seed=seed)
    df = frame.copy(); df["A1"] = (df.W1 > 0).astype(float)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        r = LTMLE({"always": 1, "never": 0}, reference="never", n_folds=1, random_state=0, **kw).fit(df, **spec)
    p = r[K]
    print(f"seed {seed} separation: psi {p.psi:.4f} se {p.std_error:.4f} ci {np.round(p.ci,3)} {p.support.label} truth {truth[K]:.4f} warnings {[type(x.message).__name__ for x in w]}")
    try:
        print("  summary plan table:", [l for l in r.summary().splitlines() if "of 4,000" in l])
    except Exception as e:
        print(e)
# point TMLE with a separating treatment
rng = np.random.default_rng(0); n = 4000
W = rng.normal(size=(n, 2)); A = (W[:, 0] > 0).astype(float)
Y = (rng.random(n) < 1 / (1 + np.exp(-(0.8 * A + 0.5 * W[:, 0])))).astype(float)
d = pd.DataFrame({"W1": W[:, 0], "W2": W[:, 1], "A": A, "Y": Y})
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    pr = CausalStudy(d, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2"))).identify(ATE(reference=0)).estimate(
        outcome_learner=LogisticRegression(max_iter=1000), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=0)
print("point separation:", pr["ate"].psi, pr["ate"].std_error, pr["ate"].support.label, [type(x.message).__name__ for x in w])

# extreme weight
frame, truth = make_longitudinal(n=4000, seed=1)
for big in (1.0, 1e2, 1e4, 1e6):
    df = frame.copy(); df["wt"] = 1.0; i = df.index[df.C2.eq(1) & df.A1.eq(1) & df.A2.eq(1)][0]; df.loc[i, "wt"] = big
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        r = LTMLE({"always": 1, "never": 0}, reference="never", n_folds=1, random_state=0, **kw).fit(df, **{**spec, "weights": "wt"})
    print(f"weight {big:g}: always psi {r['ey_regimen[always]'].psi:.4f} se {r['ey_regimen[always]'].std_error:.4f} | ate {r[K].psi:.4f} se {r[K].std_error:.4f} {r[K].support.label} warns {sorted({type(x.message).__name__ for x in w})}")
