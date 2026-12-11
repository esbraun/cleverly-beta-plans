"""X170 p03: support labels at the documented boundaries (C5).

$PY p03_labels.py OUTDIR
Fits on law.py and records, per estimate, the label and the reason text, at:
n 499/500 (two causes), one cause n 999/1000, three causes (cause 2 split) n 1000,
in-sample Cox main n 999/1000, in-sample default library n 1000, restricted horizon at and past
the last target, ratios without a restricted horizon, p=20 covariates, simultaneous band.
"""
import json
import sys
import warnings

import numpy as np

from cleverly.survival import ContinuousSurvivalTMLE, CoxHazard
from law import draw

out = sys.argv[1]
H = (0.5, 1.0, 2.0)
res = {}


def run(name, n, *, causes=2, p=2, taus=(), horizons=H, three=False, **kw):
    f = draw(n, p=p, seed=7, causes=causes)
    if three:
        u = np.random.default_rng(3).uniform(size=n)
        f.loc[(f.event == 2) & (u < 0.5), "event"] = 3
    kw.setdefault("random_state", 0)
    m = ContinuousSurvivalTMLE(horizons, restricted_horizons=taus, **kw)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            r = m.fit(f, time="time", event="event", treatment="A",
                      baseline=[c for c in f.columns if c.startswith("x")])
        except Exception as e:  # noqa: BLE001
            res[name] = {"error": f"{type(e).__name__}: {e}"[:400]}
            print(name, res[name], flush=True)
            return None
    rows = {}
    for k, v in r.items():
        s = v.support
        rows[k] = {"label": s.label, "reason": s.reason[:600],
                   "evidence": list(getattr(s, "evidence", ()) or ())}
    res[name] = {"n": n, "estimates": rows,
                 "warnings": sorted({f"{x.category.__name__}: {str(x.message)[:160]}" for x in w})}
    print(name, {k: v["label"] for k, v in rows.items()}, flush=True)
    return r


cox = dict(hazard_library=[CoxHazard("main")], censoring_library=[CoxHazard("main")])
run("n499", 499)
run("n500", 500)
run("one_cause_999", 999, causes=1)
run("one_cause_1000", 1000, causes=1)
run("three_causes_1000", 1000, three=True)
run("three_causes_999", 999, three=True)
run("insample_cox_999", 999, cross_fit=False, **cox)
run("insample_cox_1000", 1000, cross_fit=False, **cox)
run("insample_default_1000", 1000, cross_fit=False)
run("restricted_at_last_1000", 1000, taus=(2.0,))
run("restricted_past_last_1000", 1000, taus=(3.0,))
run("restricted_early_1000", 1000, taus=(1.0,), horizons=(0.5, 1.0))
run("p20_1000", 1000, p=20)
r = run("band_1000", 1000, simultaneous=True)
if r is not None:
    try:
        b = r.band() if hasattr(r, "band") else None
        res["band_1000"]["band"] = str(b)[:400]
    except Exception as e:  # noqa: BLE001
        res["band_1000"]["band"] = f"{type(e).__name__}: {e}"[:300]
json.dump(res, open(f"{out}/p03.json", "w"), indent=1)
