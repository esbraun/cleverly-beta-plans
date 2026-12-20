"""One fixed sample, four singleton requests, B=200. No coverage comparisons."""
import json
from pathlib import Path
import sys
import warnings

root = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(root), str(root / "src")]

import numpy as np
import pandas as pd
import cleverly
from cleverly.estimators import TMLE
from tests.discrete_law import PROBS, SUPPORT
from tests.discrete_law_longitudinal import CellMeans

N, B = 1000, 200
SAMPLE, FIT = 78035, 78036
TARGETS = ("ate", "ey0", "ey1", "rr")


def emit(**fields):
    print(json.dumps(fields, allow_nan=False), flush=True)


def support(s):
    return dict(label=s.label, row=s.row, reason=s.reason, limits=s.limits, evidence=s.evidence)


def check(frame, target, expected, swapped):
    record = dict(event="request", target=target, expected_point=expected,
                  expected_bootstrap=("supported" if target == "ate" else
                                      "experimental, withheld, diagnostic or explicitly qualified"))
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            fit = TMLE(
                outcome_learner=CellMeans(), treatment_learner=CellMeans(),
                cross_fit=False, estimands=(target,), simultaneous=False,
                alpha_sig=0.05, n_bootstrap=B, n_jobs=1, random_state=FIT,
            ).fit(frame.copy(), outcome="Y", treatment="A", covariates=["W"]).single()
            e = fit[target]
            record.update(names=list(fit.estimates), psi=float(e.psi), alpha=float(e.alpha),
                          inference=e.inference, analytic=support(e.support),
                          point_error=abs(float(e.psi) - expected),
                          reversed_arm_error=abs(float(e.psi) - swapped))
            b = e.bootstrap
            if b is None:
                record["bootstrap"] = None
            else:
                record["bootstrap"] = dict(
                    **support(b.support), usable=int(b.n_replicates), failed=int(b.n_failed),
                    interval=b.interval, diagnostic=bool(b.diagnostic),
                    boundary_node=bool(b.boundary_node), below_floor=bool(b.below_floor),
                    ci=[float(x) for x in b.ci])
            record["export"] = {k: v for k, v in e.to_dict().items() if k.startswith("bootstrap")}
            record["short"] = str(fit.summary())
            record["full"] = str(fit.summary(detail="full"))
        except Exception as exc:
            record.update(error=type(exc).__name__, message=str(exc))
        record["warnings"] = [[w.category.__name__, str(w.message)] for w in caught]
    emit(**record)


def main():
    assert Path(cleverly.__file__).resolve().is_relative_to(root / "src")
    emit(event="start", n=N, B=B, sample=SAMPLE, fit=FIT, targets=TARGETS)
    idx = np.random.default_rng(SAMPLE).choice(len(SUPPORT), N, p=PROBS.ravel())
    frame = pd.DataFrame(np.asarray(SUPPORT, float)[idx], columns=["W", "A", "Y"])
    # Independent empirical standardization for saturated fits. Reverse arm
    # identities as a planted comparator error, leaving the actual fits untouched.
    w, a, y = frame.to_numpy().T
    means = [sum(float(np.mean(w == v)) * float(np.mean(y[(a == arm) & (w == v)]))
                 for v in np.unique(w)) for arm in (0, 1)]
    def values(m0, m1):
        return dict(ate=m1 - m0, ey0=m0, ey1=m1, rr=m1 / m0)
    expected, reversed_arms = values(*means), values(*means[::-1])
    for target in TARGETS:
        check(frame, target, expected[target], reversed_arms[target])
    emit(event="end", requests=len(TARGETS))


if __name__ == "__main__":
    main()
