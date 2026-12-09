"""X162 p06: result surface, assessment facades, refit and global state (C2 paths, C7, T7).

Run from the cleverly-tmle root: ``python -I <plans>/rows/X162/probes/p06_surface.py``.
"""

from __future__ import annotations

import sys
import traceback
import warnings

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.special import expit  # noqa: E402
from sklearn.linear_model import LinearRegression, LogisticRegression  # noqa: E402

import cleverly  # noqa: E402
from cleverly import CausalStudy, IncrementalMediation, InterventionalMediation  # noqa: E402
from cleverly import MediatedTreatment  # noqa: E402
from cleverly.interventions import Incremental  # noqa: E402


def frame(n=1500, seed=0):
    rng = np.random.default_rng(seed)
    w1, w2 = rng.normal(size=n), rng.normal(size=n)
    a = rng.binomial(1, expit(0.4 * w1 - 0.3 * w2))
    z = rng.binomial(1, expit(-0.4 + a + 0.5 * w1))
    m = 0.5 * a + 0.6 * z + 0.3 * w1 + rng.normal(size=n)
    y = rng.binomial(1, expit(-0.8 + 0.5 * a + 0.4 * z + 0.5 * m + 0.3 * w2))
    return pd.DataFrame({"W1": w1, "W2": w2, "A": a, "Z": z, "M": m, "Y": y})


L = dict(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
         intermediate_learner=LogisticRegression(), pseudo_learner=LinearRegression(),
         random_state=0)


def attempt(tag, fn):
    try:
        out = fn()
        text = out if isinstance(out, str) else repr(out)
        print(f"OK   {tag}: {text[:300]}")
        return out
    except Exception as exc:
        tb = traceback.extract_tb(exc.__traceback__)
        where = next((f"{fr.filename.split('src/')[-1]}:{fr.lineno}" for fr in reversed(tb)
                      if "cleverly" in fr.filename), "?")
        print(f"ERR  {tag}: {type(exc).__name__}: {str(exc)[:300]} @{where}")
        return None


def main() -> None:
    f = frame()
    design = MediatedTreatment(outcome="Y", treatment="A", mediators=("M",),
                               adjustment=("W1", "W2"), intermediate_confounder="Z")
    study = CausalStudy(f, design=design)
    effect = study.identify(InterventionalMediation())
    attempt("identify summary", lambda: str(effect.summary()))
    np.random.seed(123)
    state = np.random.get_state()[1][:5].copy()
    filters = list(warnings.filters)
    figs = plt.get_fignums()
    r = effect.estimate(**L)
    print("global RNG untouched:", np.array_equal(state, np.random.get_state()[1][:5]))
    print("warning filters untouched:", filters == list(warnings.filters))
    print("figures untouched:", figs == plt.get_fignums())
    attempt("isinstance CausalResult", lambda: isinstance(r, cleverly.CausalResult))
    attempt("plot()", lambda: r.plot())
    attempt("capabilities", lambda: r.diagnostics.capabilities)
    attempt("support report", lambda: r.diagnostics.support().to_frame().to_string())
    attempt("score check", lambda: r.diagnostics.score_check())
    attempt("validate", lambda: r.validate().to_frame().to_string())
    attempt("assess", lambda: r.assess().to_frame()[["check", "status"]].to_string())
    attempt("replayability", lambda: r.replayability)
    attempt("learners plan_only", lambda: r.diagnostics.learners(plan_only=True))
    rep = attempt("learners calibration+history",
                  lambda: r.diagnostics.learners(checks=("calibration", "history"),
                                                 random_state=0))
    if rep is not None:
        attempt("learners summary", lambda: str(rep.summary()))
    attempt("nuisance_diagnostics", lambda: r.diagnostics.nuisance_diagnostics())
    attempt("refute facade", lambda: r.diagnostics.refute(estimand="ide"))
    attempt("sensitivity capabilities", lambda: r.sensitivity.capabilities)
    attempt("sensitivity evalue", lambda: r.sensitivity.evalue("ide"))
    attempt("sensitivity covariate_balance", lambda: r.sensitivity.covariate_balance())
    attempt("refit frozen folds equals fit", lambda: all(
        r.estimator.refit(r.data, frozen_folds=r.nuisance.folds)[k].psi == r[k].psi for k in r))
    attempt("refit new seed differs", lambda: r.estimator.refit(r.data, random_state=7)["ide"].psi)
    attempt("planned refit", lambda: r.estimator._planned_refit(r.data))
    attempt("threads_per_fit=1 equal", lambda: effect.estimate(**L, threads_per_fit=1)["ide"].psi
            == r["ide"].psi)
    attempt("alpha=0.1 width", lambda: (lambda e: (e.ci[1] - e.ci[0]) / (r['ide'].ci[1] -
            r['ide'].ci[0]))(effect.estimate(**L, alpha=0.1)["ide"]))
    attempt("provenance", lambda: r.provenance)
    attempt("to_frame polars", lambda: type(r.to_frame(backend="polars")).__name__)
    attempt("summary html", lambda: len(r._repr_html_()))
    attempt("fitted_learners", lambda: r.fitted_learners)
    attempt("nuisance.models kept", lambda: len(r.nuisance.models))
    attempt("parameter_keys", lambda: r.parameter_keys)
    attempt("identified_effect", lambda: type(r.identified_effect).__name__)
    inc = study.estimate(IncrementalMediation([Incremental(2.0)]), **L)
    attempt("incremental support report", lambda: inc.diagnostics.support().to_frame().to_string())
    attempt("incremental validate", lambda: inc.validate().to_frame().to_string())
    attempt("incremental inner codes", lambda: inc.inner_codes)
    # default learner path (super learner) on a small frame: label and timing
    import time
    t0 = time.perf_counter()
    d = attempt("default learners", lambda: {k: v.support.label for k, v in
                                             effect.estimate(random_state=0).items()})
    print(f"default learner fit: {time.perf_counter() - t0:.1f}s")
    attempt("planned_fits default", lambda: effect.planned_fits(random_state=0))
    plt.close("all")


if __name__ == "__main__":
    sys.exit(main())
