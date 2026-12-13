"""X170 p06: hazard learners, selection and the result surface (C2, C5, C7, T9).

$PY p06_learners.py OUTDIR
- CoxHazard("main") on law.py cause 1 at n 20,000: coefficients against the truth (A -1.0,
  x1 0.5, x2 0.3), cause-specific (cause 2 treated as censoring).
- select_hazard over the default library with folds; HazardSelection fields.
- StratifiedNelsonAalen(by=(0,)) as the only hazard and censoring learner, cross-fitted.
- a library mixing Cox and Nelson-Aalen (documented CapabilityError at fit).
- in-sample fit at n 1,000 with StratifiedNelsonAalen on a continuous column (by=(1,)), whose
  class is not Donsker (cox.py class note), and on the treatment only: the labels.
- result surface: initial_estimates, n_folds, curve (both scales), contrast, ratio, rmtl, rmst,
  summary, to_dict, to_frame, replayability, the walk record's standardized score.
"""
import json
import sys
import warnings

import numpy as np

from cleverly.survival import (ContinuousSurvivalTMLE, CoxHazard, StratifiedNelsonAalen,
                               select_hazard)
from cleverly.survival.cox import default_library
from law import draw

out = sys.argv[1]
res = {}


def note(k, v):
    res[k] = v
    print(k, str(v)[:300], flush=True)


f = draw(20000, seed=11)
X = f[["A", "x1", "x2"]].to_numpy(float)
ev1 = (f.event == 1).to_numpy(float)
m = CoxHazard("main").fit(X, f.time.to_numpy(), ev1)
note("cox_cause1_coef", {"coef": [float(c) for c in m.coef_], "truth": [-1.0, 0.5, 0.3],
                         "converged": bool(m.converged_)})
ev2 = (f.event == 2).to_numpy(float)
m2 = CoxHazard("main").fit(X, f.time.to_numpy(), ev2)
note("cox_cause2_coef", {"coef": [float(c) for c in m2.coef_], "truth": [-0.5, -0.5, 0.2]})
folds = np.arange(len(f)) % 5
sel = select_hazard(default_library(), X, f.time.to_numpy(), ev1, folds)
note("select_hazard", {"names": sel.names, "losses": [float(x) for x in sel.losses],
                       "chosen": sel.chosen_name})

base = dict(time="time", event="event", treatment="A", baseline=["x1", "x2"])
g = draw(1000, seed=5)
H = (0.5, 1.0, 2.0)


def fit(name, **kw):
    kw.setdefault("random_state", 0)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            r = ContinuousSurvivalTMLE(H, **kw).fit(g, **base)
        except Exception as e:  # noqa: BLE001
            note(name, {"error": f"{type(e).__name__}: {e}"[:400]})
            return None
    note(name, {"labels": {k: v.support.label for k, v in r.items() if "t=2]" in k},
                "reasons": sorted({v.support.reason[:200] for v in r.values()})[:3],
                "warnings": sorted({str(x.message)[:120] for x in w})[:3]})
    return r


na0 = StratifiedNelsonAalen(by=(0,))
fit("nelson_aalen_crossfit", hazard_library=[na0], censoring_library=[na0])
fit("mixed_library", hazard_library=[CoxHazard("main"), na0])
na1 = StratifiedNelsonAalen(by=(1,))
fit("insample_na_continuous", cross_fit=False, hazard_library=[na1], censoring_library=[na1])
fit("insample_na_treatment", cross_fit=False, hazard_library=[na0], censoring_library=[na0])
r = fit("surface", restricted_horizons=(2.0,))
if r is not None:
    keys = list(r.keys())
    arms = sorted({k.split("[")[1].split(",")[0] for k in keys if "[" in k}) if keys else []
    s = {}
    for label, call in [
        ("keys", lambda: keys[:12]),
        ("initial_estimates", lambda: list(r.initial_estimates.items())[:3]),
        ("n_folds", lambda: r.n_folds),
        ("curve_risk", lambda: r.curve().shape if hasattr(r.curve(), "shape") else str(r.curve())[:200]),
        ("curve_survival", lambda: str(r.curve("survival"))[:200]),
        ("to_frame", lambda: r.to_frame().shape),
        ("to_dict_keys", lambda: sorted(r.to_dict())[:15]),
        ("summary", lambda: str(r.summary())[:300]),
        ("replayability", lambda: str(r.replayability())[:200]),
        ("standardized_score", lambda: [float(x) for x in r.record.standardized_score][:6]),
        ("max_abs_std_score", lambda: float(np.max(np.abs(r.record.standardized_score)))),
    ]:
        try:
            s[label] = call()
        except Exception as e:  # noqa: BLE001
            s[label] = f"{type(e).__name__}: {e}"[:300]
    note("surface_calls", s)
json.dump(res, open(f"{out}/p06.json", "w"), indent=1, default=str)
