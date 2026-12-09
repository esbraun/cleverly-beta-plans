"""X162 p01: the user-guide examples, the decomposition, paths and the result surface.

Run from the cleverly-tmle root: ``python -I <plans>/rows/X162/probes/p01_basics.py``.
Checks: the user-guide example runs (UG "Estimate the interventional effects"); ide + iie = ite
exactly; ratio effects; natural and incremental examples; the study API and the direct class agree;
to_frame/summary/save-load round trip; a fixed seed repeats bit for bit; the frame is not mutated;
labels read as the user guide says.
"""

from __future__ import annotations

import copy
import sys
import tempfile
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression

import cleverly
from cleverly import CausalStudy, IncrementalMediation, InterventionalMediation, MediatedTreatment
from cleverly import NaturalMediation
from cleverly.estimators import MediationTMLE
from cleverly.interventions import Incremental

warnings.simplefilter("default")


def doc_frame(n: int = 2000, seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    w1, w2 = rng.normal(size=n), rng.normal(size=n)
    a = rng.binomial(1, expit(0.4 * w1 - 0.3 * w2))
    z = rng.binomial(1, expit(-0.4 + a + 0.5 * w1))
    m = 0.5 * a + 0.6 * z + 0.3 * w1 + rng.normal(size=n)
    y = rng.binomial(1, expit(-0.8 + 0.5 * a + 0.4 * z + 0.5 * m + 0.3 * w2))
    return pd.DataFrame({"W1": w1, "W2": w2, "A": a, "Z": z, "M": m, "Y": y})


LEARNERS = dict(
    outcome_learner=LogisticRegression(),
    treatment_learner=LogisticRegression(),
    intermediate_learner=LogisticRegression(),
    pseudo_learner=LinearRegression(),
)


def main() -> None:
    print("cleverly", cleverly.__version__)
    visits = doc_frame()
    before = visits.copy(deep=True)
    design = MediatedTreatment(
        outcome="Y", treatment="A", mediators=("M",), adjustment=("W1", "W2"),
        intermediate_confounder="Z",
    )
    study = CausalStudy(visits, design=design)
    result = study.estimate(InterventionalMediation(), **LEARNERS, random_state=0)
    print(result.summary())
    print("frame unchanged:", visits.equals(before))
    ide, iie, ite = (result[k] for k in ("ide", "iie", "ite"))
    print("ide+iie-ite:", ide.psi + iie.psi - ite.psi)
    ic = result.influence_curves
    print("IC ide+iie-ite max:", np.max(np.abs(ic["ide"] + ic["iie"] - ic["ite"])))
    print("labels:", {k: v.support.label for k, v in result.items()})
    b = result
    print("ide = b10 - b00:", ide.psi - (b["ey_med[a=1,m=0]"].psi - b["ey_med[a=0,m=0]"].psi))
    print("iie = b11 - b10:", iie.psi - (b["ey_med[a=1,m=1]"].psi - b["ey_med[a=1,m=0]"].psi))

    # Ratio scale
    rr = study.estimate(InterventionalMediation(scale="ratio"), **LEARNERS, random_state=0)
    print("ratio keys:", list(rr))
    for k in ("ide_rr", "iie_rr", "ite_rr"):
        e = rr[k]
        lo, hi = e.ci
        print(f"  {k}: {e.psi:.4f} ci ({lo:.4f}, {hi:.4f}) contains={lo <= e.psi <= hi} "
              f"label={e.support.label}")
    print("  ide_rr*iie_rr - ite_rr:", rr["ide_rr"].psi * rr["iie_rr"].psi - rr["ite_rr"].psi)
    print("  blocks same as difference fit:",
          all(rr[k].psi == result[k].psi for k in result if k.startswith("ey_med")))

    # Direct class
    data = design.prepare(visits)
    direct = MediationTMLE(**LEARNERS, random_state=0).fit(data)
    print("direct == study:", all(direct[k].psi == result[k].psi and
                                  direct[k].std_error == result[k].std_error for k in result))
    again = study.estimate(InterventionalMediation(), **LEARNERS, random_state=0)
    print("seed repeat bitwise:", all(again[k].psi == result[k].psi for k in result))

    # to_frame and save/load
    frame = result.to_frame()
    print("to_frame columns:", list(frame.columns))
    print(frame.round(4).to_string())
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "m.joblib"
        result.save(path)
        loaded = cleverly.load(path)
        print("load type:", type(loaded).__name__,
              "same:", all(loaded[k].psi == result[k].psi for k in result))
        print("loaded summary ok:", bool(str(loaded.summary())))
    print("repr:", repr(result))
    try:
        result.estimate
    except Exception as exc:
        print("estimate raises:", type(exc).__name__, exc)
    print("n:", result.n, "psi('ide'):", result.psi("ide"))
    print("cov shape:", result.covariance().shape)
    print("scores:", {k: f"{v:.2e}" for k, v in result.scores.items()})
    print("inner codes:", result.inner_codes)
    c = result.contrast(lambda p: p[0] / p[1], ["iie", "ite"], name="prop_mediated")
    print("contrast prop mediated:", c.psi, c.ci, c.support.label)
    r = result.ratio("ey_med[a=1,m=1]", "ey_med[a=0,m=0]")
    print("ratio:", r.name, r.psi, r.ci, r.support.label)
    o = result.ratio("ey_med[a=1,m=1]", "ey_med[a=0,m=0]", kind="or")
    print("odds ratio:", o.name, o.psi, o.ci, o.support.label)
    print("summary full ok:", len(str(result.summary(detail="full"))))
    print("fit_warnings attr:", hasattr(result, "fit_warnings"), result.fit_warnings)

    # Natural effects without the confounder
    nat_design = MediatedTreatment(outcome="Y", treatment="A", mediators=("M",),
                                   adjustment=("W1", "W2"))
    nat_study = CausalStudy(visits.drop(columns="Z"), design=nat_design)
    nat = nat_study.estimate(NaturalMediation(), outcome_learner=LogisticRegression(),
                             treatment_learner=LogisticRegression(),
                             pseudo_learner=LinearRegression(), random_state=0)
    print("natural:", {k: round(v.psi, 4) for k, v in nat.items()},
          {k: v.support.label for k, v in nat.items()})
    natr = nat_study.estimate(NaturalMediation(scale="ratio"), outcome_learner=LogisticRegression(),
                              treatment_learner=LogisticRegression(),
                              pseudo_learner=LinearRegression(), random_state=0)
    print("natural ratio labels:", {k: v.support.label for k, v in natr.items()})
    try:
        study.estimate(NaturalMediation(), **LEARNERS, random_state=0)
    except Exception as exc:
        print("natural with Z refuses:", type(exc).__name__, str(exc)[:160])

    # Incremental
    inc = study.estimate(IncrementalMediation([Incremental(2.0)]), **LEARNERS, random_state=0)
    print(inc.summary())
    print("inc labels:", {k: v.support.label for k, v in inc.items()})
    de, ie, te = (inc[f"{s}[odds x2]"] for s in ("de_ipsi", "ie_ipsi", "te_ipsi"))
    print("de+ie-te:", de.psi + ie.psi - te.psi)
    inc3 = study.estimate(IncrementalMediation([Incremental(3.0)]), **LEARNERS, random_state=0)
    print("delta 3 labels:", {k: v.support.label for k, v in inc3.items()})
    inc1 = study.estimate(IncrementalMediation([Incremental(1.0)]), **LEARNERS, random_state=0)
    print("delta 1:", {k: round(v.psi, 6) for k, v in inc1.items()})
    # g_bounds above auto
    tight = study.estimate(InterventionalMediation(), **LEARNERS, random_state=0,
                           g_bounds=0.05) if False else None
    print("done")


if __name__ == "__main__":
    sys.exit(main())
