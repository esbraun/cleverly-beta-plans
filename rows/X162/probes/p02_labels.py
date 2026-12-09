"""X162 p02: support labels (C5) on mediation fits, including derived estimates.

Run from the cleverly-tmle root: ``python -I <plans>/rows/X162/probes/p02_labels.py``.
Checks the user guide's "How much to trust the interval" and the ``MediationResult.ratio``
docstring ("An odds ratio reads experimental: no study measures it"), the in-sample, three-arm,
continuous-outcome, tilt-ratio and g_bounds rules, and what derived estimates read.
"""

from __future__ import annotations

import sys
import warnings

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly import CausalStudy, IncrementalMediation, InterventionalMediation, MediatedTreatment
from cleverly import NaturalMediation
from cleverly.interventions import Incremental

warnings.simplefilter("ignore")


def frame(n: int = 2000, seed: int = 0, arms: int = 2, continuous: bool = False) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    w1, w2 = rng.normal(size=n), rng.normal(size=n)
    if arms == 2:
        a = rng.binomial(1, expit(0.4 * w1 - 0.3 * w2))
    else:
        a = rng.integers(0, arms, size=n)
    z = rng.binomial(1, expit(-0.4 + 0.5 * a + 0.5 * w1))
    m = 0.5 * a + 0.6 * z + 0.3 * w1 + rng.normal(size=n)
    p = expit(-0.8 + 0.5 * a + 0.4 * z + 0.5 * m + 0.3 * w2)
    y = rng.beta(4 * p, 4 * (1 - p)) if continuous else rng.binomial(1, p)
    return pd.DataFrame({"W1": w1, "W2": w2, "A": a, "Z": z, "M": m, "Y": y})


L = dict(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
         intermediate_learner=LogisticRegression(), pseudo_learner=LinearRegression(),
         random_state=0)
LC = dict(L, outcome_learner=LinearRegression(), q_bounds=(0.0, 1.0))


def labels(result) -> dict[str, str]:
    return {k: v.support.label for k, v in result.items()}


def show(tag, result) -> None:
    print(f"{tag}: {labels(result)}")


def main() -> None:
    f = frame()
    dz = MediatedTreatment(outcome="Y", treatment="A", mediators=("M",), adjustment=("W1", "W2"),
                           intermediate_confounder="Z")
    d0 = MediatedTreatment(outcome="Y", treatment="A", mediators=("M",), adjustment=("W1", "W2"))
    sz, s0 = CausalStudy(f, design=dz), CausalStudy(f.drop(columns="Z"), design=d0)

    inter = sz.estimate(InterventionalMediation(), **L)
    nat = s0.estimate(NaturalMediation(), **L)
    natr = s0.estimate(NaturalMediation(scale="ratio"), **L)
    inc = sz.estimate(IncrementalMediation([Incremental(2.0)]), **L)

    print("== derived estimates")
    nte_rr = natr["nte_rr"]
    via_ratio = nat.ratio("ey_med[a=1,m=1]", "ey_med[a=0,m=0]")
    print(f"natural nte_rr      psi={nte_rr.psi:.6f} label={nte_rr.support.label}")
    print(f"natural ratio(b11,b00) psi={via_ratio.psi:.6f} label={via_ratio.support.label}")
    print("  same number:", np.isclose(nte_rr.psi, via_ratio.psi), nte_rr.ci, via_ratio.ci)
    o = inter.ratio("ey_med[a=1,m=1]", "ey_med[a=0,m=0]", kind="or")
    print(f"interventional odds ratio label={o.support.label} (docstring: experimental)")
    pm = inter.contrast(lambda p: p[0] / p[1], ["iie", "ite"], name="proportion_mediated")
    print(f"proportion mediated label={pm.support.label}")
    ir = inc.ratio("ey_med_ipsi[odds x2]", "ey_med_ipsi[natural]")
    print(f"incremental ratio label={ir.support.label} (UG: reported as differences only)")
    sq = inter.contrast(lambda p: p[0] ** 2, ["ide"], name="ide_squared")
    print(f"ide^2 label={sq.support.label}")

    print("== configuration rules")
    show("in-sample interventional", sz.estimate(InterventionalMediation(), **L, cross_fit=False))
    show("in-sample incremental",
         sz.estimate(IncrementalMediation([Incremental(2.0)]), **L, cross_fit=False))
    f3 = frame(arms=3)
    s3 = CausalStudy(f3, design=dz)
    try:
        show("three arms 1 vs 0", s3.estimate(InterventionalMediation(treated=1, control=0), **L))
        show("three arms 2 vs 1", s3.estimate(InterventionalMediation(treated=2, control=1), **L))
    except Exception as exc:
        print("three arms:", type(exc).__name__, str(exc)[:200])
    fc = frame(continuous=True)
    sc = CausalStudy(fc, design=dz)
    sc0 = CausalStudy(fc.drop(columns="Z"), design=d0)
    show("continuous interventional", sc.estimate(InterventionalMediation(), **LC))
    show("continuous natural", sc0.estimate(NaturalMediation(), **LC))
    show("continuous incremental", sc.estimate(IncrementalMediation([Incremental(2.0)]), **LC))
    for delta in (0.5, 0.499, 2.0, 2.001):
        r = sz.estimate(IncrementalMediation([Incremental(delta)]), **L)
        print(f"delta {delta}: {sorted(set(labels(r).values()))}")
    r = sz.estimate(IncrementalMediation([Incremental(2.0), Incremental(0.25)]), **L)
    print("deltas (2, 0.25):", labels(r))
    auto = 5 / (np.sqrt(2000) * np.log(2000))
    for b in (auto, auto * 1.01, 0.05, 0.001):
        r = sz.estimate(InterventionalMediation(), **dict(L, g_bounds=b))
        print(f"g_bounds={b:.5f}: {sorted(set(labels(r).values()))}")
    r = sz.estimate(InterventionalMediation(), **dict(L, g_bounds=(0.05, 0.95)))
    print("g_bounds=(0.05, 0.95):", sorted(set(labels(r).values())))
    r = sz.estimate(InterventionalMediation(), **dict(L, g_bounds=(0.001, 0.9)))
    print("g_bounds=(0.001, 0.9) [upper bound inside range]:", sorted(set(labels(r).values())),
          "resolved bound text:", r["ide"].support.reason[:120])
    # Experimental reason text and summary agreement
    exp = sz.estimate(InterventionalMediation(), **L, cross_fit=False)
    print("in-sample reason:", exp["ide"].support.reason)
    print("summary mentions experimental:", "experimental" in str(exp.summary()).lower())
    print("supported summary mentions supported:", "supported" in str(inter.summary()).lower())
    print("summary notes (supported):", [n.text for n in inter.summary().notes][:4])


if __name__ == "__main__":
    sys.exit(main())
