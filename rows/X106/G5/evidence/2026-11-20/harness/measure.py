"""One refute call in this process, for X106 G5 acceptance. Prints one JSON line.

Usage: python measure.py CELL N. Cells:
  C   future_treatment on the G5c pilot's binary two-node LTMLE (pilot_band.py fixture);
  EL  plasmode, n_replicates=10, on G5's longitudinal pilot fixture
      (test_longitudinal_generated_outcomes._panel/_fit, static always and never);
  ELF the EL call through result.diagnostics.refute (descriptive);
  EC1k, EC10k, ECiid  plasmode, n_replicates=10, on an in-sample point fit with 1,000 or
      10,000 clusters, or none;
  G   default-band direct TMLE of ate, rr, or (G5g pilot fixture), refute n_replicates=5;
  G1  the same fixture with one estimand (no band), the control.
Tests come from G5_TESTS_REPO; the package from PYTHONPATH."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import hashlib, json, struct, sys, time, warnings
warnings.simplefilter("ignore")
CELL, N = sys.argv[1], int(sys.argv[2])
sys.path.insert(0, os.environ["G5_TESTS_REPO"])
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly
from cleverly.validation import refute
rng = np.random.default_rng(4715)
if CELL == "C":
    from cleverly.longitudinal import LTMLE
    w = rng.normal(size=(N, 2)); a = rng.binomial(1, expit(0.3 * w[:, 0])); y = rng.binomial(1, expit(-.5 + .4 * a + .3 * w[:, 0]))
    l2 = rng.normal(size=N) + .3 * w[:, 0] + .3 * a; a2 = rng.binomial(1, expit(.4 * l2)); y2 = rng.binomial(1, expit(-.5 + .4 * a2 + .3 * l2 + .2 * y))
    panel = pd.DataFrame(dict(W=w[:, 0], A1=a, Y1=y, L2=l2, A2=a2, Y2=y2))
    result = LTMLE({"always": 1, "never": 0}, outcome_learner=LogisticRegression(max_iter=200), pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=200), n_folds=2, simultaneous=False, random_state=4715).fit(panel, outcome="Y2", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["Y1", "L2"]])
    control = .3 * w[:, 0] + rng.normal(size=N)
    kwargs = dict(estimand=list(result.estimates)[0], tests=["future_treatment"], future_treatment_control=control)
elif CELL in ("EL", "ELF"):
    from tests.unit.test_longitudinal_generated_outcomes import _fit, _panel
    result = _fit(_panel(n=N, seed=0))
    kwargs = dict(estimand=next(name for name in result if name.startswith("ate")), tests=("plasmode",), n_replicates=10, random_state=7)
elif CELL.startswith("EC"):
    from cleverly import ATE, CausalStudy, PointTreatment
    w = rng.normal(size=(N, 2)); a = rng.binomial(1, expit(w[:, 0])); y = 0.5 * w[:, 0] - 0.3 * w[:, 1] + 0.5 * a + rng.normal(size=N)
    frame = pd.DataFrame({"W1": w[:, 0], "W2": w[:, 1], "A": a, "Y": y})
    clusters = {"EC1k": 1000, "EC10k": 10000, "ECiid": None}[CELL]
    if clusters:
        frame["g"] = rng.integers(0, clusters, size=N)
    design = PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2"), cluster="g" if clusters else None)
    result = CausalStudy(frame, design=design).identify(ATE()).estimate(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=0)
    kwargs = dict(tests=("plasmode",), n_replicates=10, random_state=7)
else:
    from cleverly.estimators import TMLE
    w = rng.normal(size=(N, 3)); a = rng.binomial(1, expit(.3 * w[:, 0])); y = rng.binomial(1, expit(-.5 + .4 * a + .3 * w[:, 0]))
    frame = pd.DataFrame(dict(Y=y, A=a, W0=w[:, 0], W1=w[:, 1], W2=w[:, 2]))
    estimands = ("ate", "rr", "or") if CELL == "G" else ("ate",)
    result = TMLE(outcome_learner=LogisticRegression(max_iter=200), treatment_learner=LogisticRegression(max_iter=200), n_folds=2, random_state=4715, estimands=estimands).fit(frame, outcome="Y", treatment="A", covariates=["W0", "W1", "W2"]).single()
    kwargs = dict(estimand="ate", n_replicates=5, random_state=7)
out = {"cell": CELL, "n": N, "cleverly": cleverly.__file__, "band_on_fit": getattr(result, "simultaneous", None) is not None}
t = time.perf_counter()
report = result.diagnostics.refute(**kwargs) if CELL == "ELF" else refute(result, **kwargs)
out["t_refute"] = time.perf_counter() - t
h = hashlib.sha256()
for test in report.tests:
    h.update(test.name.encode())
    for v in (*test.values, *test.standard_errors):
        h.update(struct.pack("<d", v))
    for v in (test.statistic, test.statistic_pvalue):
        if v is not None:
            h.update(struct.pack("<d", float(v)))
out["values_sha"] = h.hexdigest()
print(json.dumps(out), flush=True)
