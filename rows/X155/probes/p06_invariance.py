"""X155 p06: invariances and path agreement of a direct (and analytic) point riesz_tmle ATE (C2, exact).

Default folds (by position; no row permutation); deterministic GLM learners.
  $PY rows/X155/probes/p06_invariance.py [direct|analytic]
Prints one line per check: name, max |difference| of psi and SE against the reference.
"""
import io
import sys
import tempfile
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

import cleverly
from cleverly import ATE, CausalStudy, PointTreatment, RiskRatio
from cleverly.learners.crossfit import Folds, SplitPlan
from cleverly.riesz import AnalyticRepresenter, DirectRiesz

warnings.simplefilter("ignore")
strategy = sys.argv[1] if len(sys.argv) > 1 else "direct"
rep = DirectRiesz() if strategy == "direct" else AnalyticRepresenter()
extra = {} if strategy == "direct" else {"treatment_learner": LogisticRegression(max_iter=1000)}
rng = np.random.default_rng(1)
n = 500
w1, w2 = rng.uniform(-1, 1, n), rng.uniform(-1, 1, n)
z = rng.binomial(1, 0.4, n).astype(float)
a = rng.binomial(1, 1 / (1 + np.exp(-(0.6 * w1 - 0.4 * w2 + 0.3 * z))))
y = rng.binomial(1, 1 / (1 + np.exp(-(-0.2 + 0.8 * a + w1 * w2 + 0.3 * z))))
base = pd.DataFrame({"Y": y, "A": a, "W1": w1, "W2": w2, "Z": z, "uid": np.arange(n)})
fold_of_uid = np.arange(n) % 5
rng.shuffle(fold_of_uid)


def fit(frame, estimand=None, cols=("W1", "W2", "Z"), y="Y", t="A", **opts):
    plan = None  # a hand-built split is refused (no generator record): folds follow row position
    study = CausalStudy(frame, design=PointTreatment(outcome=y, treatment=t, adjustment=tuple(cols)))
    kw = {"outcome_learner": LogisticRegression(max_iter=1000), "representer": rep, "random_state": 0, **extra, **opts}
    if plan is not None:
        kw["split_plan"] = plan
    return study.identify(estimand or ATE()).estimate("riesz_tmle", **kw)


def num(res):
    f = res.to_frame()
    return f[["psi", "std_err"]].to_numpy(dtype=float)


def report(name, res, ref, sign=1.0):
    try:
        d = np.max(np.abs(num(res) * np.array([sign, 1.0]) - num(ref)))
    except Exception as exc:  # noqa: BLE001
        d = f"{type(exc).__name__}: {exc}"
    print(f"{name:28s} {d}")


ref = fit(base)
print(ref.to_frame()[["estimand", "psi", "std_err", "support"]].to_string())
perm = rng.permutation(n)
# row order: not exact-checkable, folds are drawn by position (random_partition(n, seed)) and a
# hand-built split_plan is refused; see the asymptotic check in p04.
report("column order", fit(base[["Z", "uid", "W2", "Y", "A", "W1"]]), ref)
report("adjustment order", fit(base, cols=("Z", "W2", "W1")), ref)
report("non-default index", fit(base.set_axis(np.arange(n) * 7 + 3)), ref)
report("string index", fit(base.set_axis([f"r{i}" for i in range(n)])), ref)
report("float32 covariates", fit(base.astype({"W1": "float32", "W2": "float32"})), ref)
report("int8 binary", fit(base.astype({"Z": "int8", "A": "int8", "Y": "int8"})), ref)
report("bool binary", fit(base.astype({"Z": "bool", "A": "bool", "Y": "bool"})), ref)
report("nullable Int64", fit(base.astype({"Z": "Int64", "A": "Int64"})), ref)
report("dotted names", fit(base.rename(columns={"W1": "w.1", "Y": "y.out", "A": "a.t"}), cols=("w.1", "W2", "Z"), y="y.out", t="a.t"), ref)
# non-string column names: known library-wide crash, X147-F5 (not refiled)
report("arm relabel (A->1-A) sign", fit(base.assign(A=1 - base["A"])), ref, sign=-1.0)
report("random_state repeat", fit(base), ref)
report("n_jobs=4", fit(base, n_jobs=4), ref)
# max_memory_bytes: refused cleanly on a point Riesz fit (no guard runs), checked in p08
buf = tempfile.NamedTemporaryFile(suffix=".pkl", delete=False).name
try:
    ref.save(buf)
    report("save/load", cleverly.load(buf), ref)
except Exception as exc:  # noqa: BLE001
    print("save/load", type(exc).__name__, exc)
try:
    print("summary ok", len(str(ref.summary())))
except Exception as exc:  # noqa: BLE001
    print("summary", type(exc).__name__, exc)
rr = fit(base, estimand=RiskRatio())
rr_flip = fit(base.assign(A=1 - base["A"]), estimand=RiskRatio())
print("rr", num(rr)[0], "flip", num(rr_flip)[0], "product", num(rr)[0][0] * num(rr_flip)[0][0])
