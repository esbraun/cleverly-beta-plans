"""Public replay at e42b72b. Inspect the first cause's table before allocation."""
import json
import os
import sys

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"

import numpy as np
import pandas as pd
import cleverly as cl
from cleverly.exceptions import MethodConfigurationError
from cleverly.sensitivity import ConfounderStrengthGrid

seed = 81723
MiB = 1 << 20


class ProbeStop(BaseException):
    """Bypass the replay's handler for ordinary exceptions."""


def check(J, shared, limit):
    rng = np.random.default_rng(seed)
    code = np.r_[np.ones(200, int), 2 + np.arange(300) % (J - 1), np.zeros(100, int)]
    time = np.where(code == 0, J + 1, code)
    if shared:
        time[code == 2] = 1
    df = pd.DataFrame(dict(a=rng.integers(2, size=600), w=rng.normal(size=600),
                           t=time, e=code))
    study = cl.CausalStudy(df, design=cl.TimeToEvent(
        time="t", event="e", treatment="a", baseline=("w",), grid="continuous",
        causes={i: f"c{i}" for i in range(1, J + 1)}))
    target = cl.RegimeContrast({"on": 1, "off": 0}, reference="off", horizons=(J,))
    out = dict(declared=J, observed=len(set(code) - {0}), shared=shared,
               fit_limit=limit, expected_active=1 + int(shared),
               expected_possible_sets=2 if shared else 1,
               expected="fit refusal" if limit == MiB else "skip impossible sets or guard")
    try:
        fit = study.estimate(target, random_state=seed, n_jobs=1, cross_fit=False,
                             variance="influence_curve",
                             **({} if limit is None else {"max_memory_bytes": limit}))
    except MethodConfigurationError as exc:
        return dict(out, fit=type(exc).__name__, message=str(exc)[:300])
    out.update(fit="completed", stored_limit=fit.estimator.max_memory_bytes)
    key = next(k for k in fit.estimates if k.startswith("ate_regimen[") and ", c1 " in k)

    def observe(frame, event, arg):
        if frame.f_code.co_name != "_tied_sets":
            return None
        loc = frame.f_locals
        if event == "line" and "masks" in loc and "requested_bytes" not in out:
            h = loc["h"]
            rows = len(loc["masks"])
            active = np.count_nonzero(h > 0, axis=0)
            out.update(active_range=[int(active.min()), int(active.max())],
                       masks=rows, columns=h.shape[1], requested_bytes=8 * rows * h.shape[1])
            if out["requested_bytes"] > MiB:
                raise ProbeStop
        if event == "return" and "actual_bytes" not in out and "weights" in loc:
            weights = loc["weights"]
            out.update(actual_bytes=weights.nbytes,
                       positive_per_column=np.unique((weights > 0).sum(axis=0)).tolist())
        return observe

    previous = sys.gettrace()
    try:
        sys.settrace(observe)
        surface = fit.sensitivity.simulated_confounding(
            estimand=key, grid=ConfounderStrengthGrid((0.,), (0., .05)), random_state=seed)
        out.update(replay=[c.failure is None for c in surface.cells])
    except ProbeStop:
        out.update(replay="probe stopped before allocation")
    finally:
        sys.settrace(previous)
    return out


for args in [(4, False, 256 * MiB), (4, True, 256 * MiB), (24, False, MiB),
             (24, False, 256 * MiB), (24, False, None)]:
    print(json.dumps(check(*args)), flush=True)
