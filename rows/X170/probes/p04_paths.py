"""X170 p04: chunked memory path, band, bootstrap, assessment surface, learner edge (C2, C4, C7).

$PY p04_paths.py OUTDIR
 a  n=2000: max_memory_bytes between the predicted minimum and the dense peak -> same estimates;
 b  simultaneous band: support label and coverage of the pointwise intervals;
 c  n_bootstrap=20 percentile: labels, interval present;
 d  validate(), diagnostics ops, sensitivity rows, assess(include_refits=True) outcome per op;
 e  CoxHazard subclass in the hazard library (clone path), unstable user learner.
"""
import json
import sys
import time
import traceback
import warnings

import numpy as np

from cleverly.survival import ContinuousSurvivalTMLE, CoxHazard
from law import draw

out = sys.argv[1]
H = (0.5, 1.0, 2.0)
res = {}
kw_fit = dict(time="time", event="event", treatment="A", baseline=["x1", "x2"])


def guard(name, fn):
    t0 = time.time()
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            v = fn()
            res[name] = {"ok": True, "value": v}
        except Exception as e:  # noqa: BLE001
            res[name] = {"ok": False, "error": f"{type(e).__name__}: {e}"[:500],
                         "where": traceback.format_exc().splitlines()[-3][:200]}
    res[name]["seconds"] = round(time.time() - t0, 1)
    res[name]["warnings"] = sorted({f"{x.category.__name__}: {str(x.message)[:200]}" for x in w})
    print(name, json.dumps(res[name], default=str)[:600], flush=True)


f = draw(2000, seed=1)


def fit(**kw):
    kw.setdefault("random_state", 0)
    return ContinuousSurvivalTMLE(H, restricted_horizons=(2.0,), **kw).fit(f, **kw_fit)


ref = fit()


def chunked():
    outv = {}
    for b in (190e6, 220e6, 260e6):
        r = fit(max_memory_bytes=int(b))
        outv[str(int(b))] = max(
            max(abs(r[k].psi - ref[k].psi), abs(r[k].std_error - ref[k].std_error)) for k in ref
        )
    return outv


guard("a_chunked", chunked)


def band():
    r = fit(simultaneous=True)
    b = r.bands if hasattr(r, "bands") else getattr(r, "_bands", None)
    return {"type": type(b).__name__, "support": getattr(getattr(b, "support", None), "label", None),
            "repr": repr(b)[:300]}


guard("b_band", band)


def boot():
    r = fit(n_bootstrap=20)
    k = "ate_regimen[1 vs 0, 1 @ t=2]"
    e = r[k]
    return {"label": e.support.label, "ci": list(e.confidence_interval()),
            "attrs": [a for a in dir(e) if "boot" in a.lower()],
            "boot_reason": str(getattr(e, "bootstrap", ""))[:300]}


guard("c_bootstrap20", boot)
guard("d_validate", lambda: repr(ref.validate())[:800])
guard("d_diagnostics_dir", lambda: [a for a in dir(ref.diagnostics) if not a.startswith("_")])
for op in ("support", "score_equations", "nuisance_models", "influence"):
    guard(f"d_diag_{op}", lambda op=op: repr(getattr(ref.diagnostics, op)())[:500])
guard("d_sensitivity_dir", lambda: [a for a in dir(ref.sensitivity) if not a.startswith("_")])
for op in ("evalue", "omitted_confounding", "tipping_point"):
    guard(f"d_sens_{op}", lambda op=op: repr(getattr(ref.sensitivity, op)())[:500])
guard("d_assess_refits", lambda: repr(ref.assess(include_refits=True, random_state=0))[:1500])
guard("d_replayability", lambda: repr(ref.replayability)[:600])


class MyCox(CoxHazard):
    pass


guard("e_cox_subclass", lambda: fit(hazard_library=[MyCox("main")])["ate_regimen[1 vs 0, 1 @ t=2]"].psi)


class Unstable(CoxHazard):
    def __init__(self, formula="main"):
        super().__init__(formula)

    def fit(self, *a, **k):
        self._shift = np.random.default_rng().normal()
        return super().fit(*a, **k)


guard("e_unstable", lambda: fit(hazard_library=[Unstable()])["ate_regimen[1 vs 0, 1 @ t=2]"].psi)
json.dump(res, open(f"{out}/p04.json", "w"), indent=1, default=str)
