"""Per-draw allocation of the G5a/G5b/G5e(point) input builders at n=100k, p in {6, 200}."""
import sys, tracemalloc, warnings
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE
import importlib; R = importlib.import_module("cleverly.validation.refute")
warnings.simplefilter("ignore")
n = 100_000
for p in (6, 200):
    rng = np.random.default_rng(1)
    w = rng.normal(size=(n, p)); a = rng.binomial(1, expit(.3*w[:, 0])); y = .4*a + .3*w[:, 0] + rng.normal(size=n)
    f = pd.DataFrame({"Y": y, "A": a, **{f"W{j}": w[:, j] for j in range(p)}})
    fit = TMLE(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=200), cross_fit=False, simultaneous=False, random_state=1).fit(f, outcome="Y", treatment="A", covariates=[f"W{j}" for j in range(p)]).single()
    data = fit.data; cov_mib = data.covariates.nbytes / 2**20
    def peak(fn):
        tracemalloc.start(); tracemalloc.reset_peak(); out = fn(); cur, pk = tracemalloc.get_traced_memory(); tracemalloc.stop(); return pk / 2**20, out
    g = np.random.default_rng(0)
    noise, d1 = peak(lambda: R._noise_data(data, g, 0, False))
    ctl, d2 = peak(lambda: data.with_outcome(rng.normal(size=n), name="negative_control_outcome"))
    shared_cov = np.shares_memory(d2.covariates, data.covariates)
    print(f"p={p} covariates={cov_mib:.1f} MiB noise_draw_peak={noise:.1f} MiB negctl_peak={ctl:.1f} MiB negctl_shares_covariates={shared_cov}")
