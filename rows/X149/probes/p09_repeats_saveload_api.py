"""X149 probe 09: the median rule over repeats by hand, save/load of inference objects, API surfaces.

Run from the cleverly-tmle clone.
"""

from __future__ import annotations

import math
import tempfile
import warnings
from pathlib import Path

import numpy as np
from scipy import stats
from sklearn.linear_model import LinearRegression, LogisticRegression

import cleverly
from cleverly.datasets import make_longitudinal
from cleverly.inference import median_estimates, run_bootstrap
from cleverly.longitudinal import LTMLE

warnings.simplefilter("ignore")
results = []


def ok(name, cond, detail=""):
    results.append((name, bool(cond), detail))


frame, _ = make_longitudinal(n=800, seed=1)
spec = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
lt = dict(
    outcome_learner=LinearRegression(),
    treatment_learner=LogisticRegression(max_iter=1000),
    censoring_learner=LogisticRegression(max_iter=1000),
)
rep = LTMLE({"always": 1, "never": 0}, n_folds=3, repeats=5, random_state=0, **lt).fit(frame, **spec)
draws = getattr(rep, "repeats", None)
print("repeat draws attribute:", type(draws).__name__, None if draws is None else len(draws))
if draws is not None:
    per = [d.estimates if hasattr(d, "estimates") else d for d in draws]
    for name, e in rep.estimates.items():
        ts = np.array([p[name].psi for p in per])
        vs = np.array([p[name].variance for p in per])
        t_med = np.median(ts)
        v_med = np.median(vs + (ts - t_med) ** 2)
        ok(f"repeats {name}: median point", math.isclose(e.psi, t_med, rel_tol=1e-12), f"{e.psi} vs {t_med}")
        ok(f"repeats {name}: CCDDHNR (3.14) variance", math.isclose(e.std_error**2, v_med, rel_tol=1e-9), f"{e.std_error**2} vs {v_med}")
    if rep.simultaneous is not None:
        cs = [d.simultaneous.critical_value for d in draws if getattr(d, "simultaneous", None) is not None]
        print("band c (median of draws):", rep.simultaneous.critical_value, "draw cs:", np.round(cs, 4))

# bootstrap + band on an in-sample fit; save/load round trip of every inference object
res = LTMLE({"always": 1, "never": 0}, n_folds=1, n_bootstrap=30, bootstrap_interval="bca", simultaneous=True, random_state=0, **lt).fit(frame, **spec)
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "r.cleverly"
    res.save(path)
    back = cleverly.load(path)
for name, e in res.estimates.items():
    b = back.estimates[name]
    ok(f"save/load {name}: ci, pvalue", e.ci == b.ci and (e.pvalue == b.pvalue or (math.isnan(e.pvalue) and math.isnan(b.pvalue))))
    ok(f"save/load {name}: bootstrap draws and BCa limits", np.array_equal(e.bootstrap.draws, b.bootstrap.draws) and e.bootstrap.ci == b.bootstrap.ci)
ok("save/load: multiplier band", res.simultaneous.bands == back.simultaneous.bands and res.simultaneous.critical_value == back.simultaneous.critical_value)
ok("save/load: bootstrap band", getattr(res, "bootstrap_band", None) is None or res.bootstrap_band.critical_value == back.bootstrap_band.critical_value)
fr = res.to_frame()
print("to_frame columns:", list(fr.columns))
print(res.summary())

# direct run_bootstrap on CausalData, and BootstrapResult's surface
from cleverly.data import CausalData  # noqa: E402

rng = np.random.default_rng(0)
import pandas as pd  # noqa: E402

f = pd.DataFrame({"Y": rng.normal(size=300), "A": rng.binomial(1, 0.5, 300), "W": rng.normal(size=300)})
data = CausalData.from_frame(f, outcome="Y", treatment="A", covariates=["W"])


def refit(sample):
    y = np.asarray(sample.outcome if hasattr(sample, "outcome") else sample.y, float)
    return {"mean": (float(y.mean()), float(y.std(ddof=1) / math.sqrt(y.size)))}


try:
    br = run_bootstrap(data, refit, n_replicates=200, random_state=1)
    print(br.summary())
    print(br.to_frame().head())
    s = br.interval("mean")
    d = br.draws["mean"]
    ok("BootstrapResult.interval percentile = np.quantile", np.allclose(s.ci, np.quantile(d, [0.025, 0.975])))
    ok("BootstrapResult.interval SE", math.isclose(s.std_error, np.std(d, ddof=1)))
    try:
        sb = br.interval("mean", interval="bca")
        print("bca without estimate/acceleration:", sb.ci)
    except Exception as exc:  # noqa: BLE001
        print("bca without estimate:", type(exc).__name__, str(exc)[:160])
    try:
        br.interval("nope")
    except Exception as exc:  # noqa: BLE001
        print("unknown name:", type(exc).__name__, str(exc)[:160])
except Exception as exc:  # noqa: BLE001
    print("run_bootstrap direct:", type(exc).__name__, str(exc)[:300])

for nm, good, detail in results:
    print(("PASS " if good else "FAIL ") + nm + ("" if good else "  " + detail))
print(f"{sum(g for _, g, _ in results)}/{len(results)} pass")
