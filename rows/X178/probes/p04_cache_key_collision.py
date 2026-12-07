"""X178 probe 4: the assessment cache keys an unrecognised argument by its repr.

A pandas Series' repr shows only its head and tail, so two different negative-control outcomes
that agree there share one cache key, and the second refute() call returns the first one's answer.
Witness: the same two controls passed as NumPy arrays (keyed by a digest) give different answers.
"""
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_linear_ate

frame, _ = make_linear_ate(n=1000, seed=1)
st = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3", "W4")))
fit = lambda: st.identify(ATE()).estimate(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=0)
rng = np.random.default_rng(0)
c1 = frame["W1"].to_numpy() + rng.normal(size=len(frame))
c2 = c1.copy(); c2[100:900] = frame["A"].to_numpy()[100:900] * 5.0 + rng.normal(size=800)  # same head/tail, effect 5 in the middle
for kind, conv in [("numpy", lambda c: c), ("pandas.Series", lambda c: pd.Series(c, index=frame.index))]:
    r = fit()
    out = []
    for c in (c1, c2):
        rep = r.diagnostics.refute(tests=("negative_control_outcome",), negative_control_outcome=conv(c), random_state=21)
        out.append(rep.to_frame().iloc[0].to_dict())
    print(kind, "cache keys:", len(r.assessment_cache))
    for o in out: print("   ", {k: o[k] for k in list(o)[:6]})
