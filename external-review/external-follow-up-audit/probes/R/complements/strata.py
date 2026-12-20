"""X175-F1. Archived guide fit and p07 benchmark, then reverse the stratum."""
from pathlib import Path
import sys
import cleverly

if Path(cleverly.__file__).resolve() != Path(sys.argv[1]).resolve() / "src/cleverly/__init__.py":
    raise RuntimeError("Expected the pinned library source")
print("begin", Path(__file__).stem, cleverly.__version__)

import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_linear_ate

ADJ = ("W1", "W2", "W3", "W4")

def guide_fit(n=1000, seed=1, **kw):
    frame, truth = make_linear_ate(n, seed=seed)
    study = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ))
    opts = dict(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000),
                cross_fit=False, random_state=1)
    opts.update(kw)
    return frame, study, study.estimate(ATE(), **opts)

frame, _, _ = guide_fit()
df = frame.assign(S=(frame.W3 > 0).astype(int))
st = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3", "W4", "S"), strata=("S",)))
fit = st.estimate(ATE(), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=1)
print(list(fit.estimates))
print("bound on ate[S=1]:", fit.sensitivity.omitted_confounding(estimand="ate[S=1]").lower)
records = {}
for est in ("ate", "ate[S=1]", "ate[S=0]"):
    print(est, "expect benchmark for selected key")
    try:
        b = fit.sensitivity.benchmark(estimand=est, covariates=("W1",), random_state=1)
    except cleverly.CleverlyError as err:
        print(est, "observed", type(err).__name__, str(err))
    else:
        print(est, "observed", b.to_dict())
        records[est] = b
print("capability row:", fit.sensitivity.capability("benchmark"))

short = CausalStudy(df, design=PointTreatment(
    outcome="Y", treatment="A", adjustment=("W2", "W3", "W4", "S"), strata=("S",)
)).estimate(ATE(), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000),
            cross_fit=False, random_state=1)
for est, b in records.items():
    elements = short.sensitivity.elements(estimand=est)
    reference = np.array([short[est].psi, elements.nu2, elements.sigma2])
    observed = np.array([b.psi_short, b.nu2_short, b.sigma2_short])
    print(est, "benchmark key", b.estimand, "expected", reference, "observed", observed,
          "match", np.allclose(reference, observed, rtol=1e-11, atol=1e-12),
          "psi gap if marginal substituted", short["ate"].psi - short[est].psi)
print("end strata")
