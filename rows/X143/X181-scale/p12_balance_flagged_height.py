"""X181 p12: balance() height and save cost when every covariate stays above the threshold.

A constant treatment model (DummyClassifier) leaves the weights flat, so every covariate that
predicts treatment stays imbalanced after weighting and the unpaged figure draws all of them.
"""
import warnings, time, io; warnings.simplefilter("ignore")
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.special import expit
from sklearn.dummy import DummyClassifier
from harness.learners import l0
import cleverly, cleverly.plotting as P
from cleverly.sensitivity import covariate_balance
for p in (100, 300):
    n = 20000; rng = np.random.default_rng(0)
    X = rng.normal(size=(n, p)); a = rng.binomial(1, expit(X @ np.full(p, 2.0 / np.sqrt(p))))
    cols = [f"w{j:03d}" for j in range(p)]
    f = pd.DataFrame(X, columns=cols); f["A"] = a; f["Y"] = rng.binomial(1, expit(0.3 * a + X[:, 0]))
    res = cleverly.CausalStudy(f, design=cleverly.PointTreatment(outcome="Y", treatment="A", adjustment=tuple(cols))).identify(cleverly.ATE()).estimate(
        outcome_learner=l0("classification"), treatment_learner=DummyClassifier(strategy="prior"), random_state=0)
    t = covariate_balance(res); fr = t.to_frame()
    print(f"p={p} flagged after weighting:", int((fr["smd_weighted"].abs() > 0.1).sum()), "of", len(fr))
    for kw in ({}, {"page": 1}):
        plt.close("all"); t0 = time.perf_counter(); fig = P.balance(t, **kw); d = time.perf_counter() - t0
        out = {}
        for fmt, dpi in (("png", 100), ("png", 300), ("svg", 100), ("pdf", 100)):
            b = io.BytesIO(); t1 = time.perf_counter()
            try:
                fig.savefig(b, format=fmt, dpi=dpi); out[f"{fmt}{dpi}"] = (round(time.perf_counter() - t1, 2), round(b.tell() / 1e6, 2))
            except Exception as ex:
                out[f"{fmt}{dpi}"] = type(ex).__name__ + ": " + str(ex)[:80]
        print(" ", kw, "draw", round(d, 2), "size_in", fig.get_size_inches().round(1), out)
