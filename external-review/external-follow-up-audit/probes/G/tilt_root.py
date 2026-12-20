"""Compare two confidence-limit searches with public tilt rows on one sample."""
import json
import math
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

import cleverly
from cleverly.estimators import TMLE
from cleverly.sensitivity import missingness_tilt, tipping_gamma

N, SEED, FIT = 4000, 57381, 57382
DIRECTION = {0: 0., 1: 1.}
SEARCH = (-2., 2.)
FIELDS = ("ci_lower", "ci_upper")
GAMMA_TOL, VALUE_TOL = 1.01e-4, 1e-5


def emit(kind, **values):
    print(json.dumps(dict(kind=kind, **values), allow_nan=False,
                     default=lambda x: x.item()), flush=True)


def fit():
    # tests/studies/missingness_tilt_law.py, as in tilt_scope.py.
    g = np.random.default_rng(SEED)
    w = g.standard_normal(N)
    z = g.binomial(1, .5, N).astype(float)
    a = g.binomial(1, expit(.1 + .5*w - .4*z)).astype(float)
    m = g.binomial(1, expit(1.2 + .5*a + .25*w - .4*z))
    y = g.binomial(1, expit(-1.6 + .8*a + .6*w - .5*z + .5*a*w)).astype(float)
    frame = pd.DataFrame(dict(W1=w, W2=z, A=a, Delta=m, Y=np.where(m, y, np.nan)))
    missing = [int(np.sum((a == arm) & (m == 0))) for arm in (0, 1)]
    assert min(missing) > 0

    def logit():
        return LogisticRegression(C=1e4, max_iter=5000, random_state=FIT)

    q = make_pipeline(PolynomialFeatures(2, interaction_only=True, include_bias=False),
                      StandardScaler(), logit())
    model = TMLE(estimands=("ey1", "ey0", "ate", "att", "rr"), outcome_learner=q,
                 treatment_learner=logit(), missingness_learner=logit(), cross_fit=False,
                 random_state=FIT, alpha_sig=.05, n_jobs=1)
    result = model.fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2"],
                       delta="Delta").single()
    e = result["ate"]
    emit("parent", missing=missing, psi=e.psi, ci=e.ci, se=e.std_error,
         support=e.support.label, inference=str(e.inference))
    return result


def rows(result, values):
    tilt = missingness_tilt(result, gamma=values, estimands=("ate",), arm_gamma=DIRECTION)
    assert abs(tilt.level-.95) < 1e-10
    records = tilt.to_frame().to_dict("records")
    assert len(records) == len(values)
    out = []
    for g, record in zip(values, records, strict=True):
        assert record["estimand"] == "ate" and record["gamma"] == g
        row = {key: float(record[key]) for key in ("gamma", "psi", "std_err", *FIELDS)}
        assert all(map(math.isfinite, row.values())) and row["std_err"] > 0
        assert row["ci_lower"] < row["psi"] < row["ci_upper"]
        out.append(row)
    return out


def search(result, null):
    value = tipping_gamma(result, "ate", use_ci=True, search=SEARCH,
                          null_hypothesis=null, arm_gamma=DIRECTION)
    return None if value is None else float(value)


def crossing(result, grid, field, direction):
    baseline = grid[8]
    null = baseline[field] + direction*.005
    # Independent bisection using only published limits and the designated half.
    lo, hi = (grid[0], baseline) if direction == -1 else (baseline, grid[-1])
    monotone = all(l[field] < r[field] for l, r in zip(grid, grid[1:]))
    bracket = lo[field] < null < hi[field]
    root = search(result, null)
    if not (monotone and bracket and root is not None and math.isfinite(root)
            and SEARCH[0]+.01 < root < SEARCH[1]-.01):
        emit("crossing", field=field, null=null, reported=str(root),
             monotone=monotone, bracket=bracket, expected="interior root", ok=False)
        return False
    for _ in range(21):
        mid, = rows(result, [(lo["gamma"] + hi["gamma"])/2])
        monotone &= lo[field] < mid[field] < hi[field]
        if mid[field] < null:
            lo = mid
        else:
            hi = mid
    reference = (lo["gamma"] + hi["gamma"])/2
    before, at, after = rows(result, [root-.01, root, root+.01])
    other = "ci_upper" if field == "ci_lower" else "ci_lower"

    def accepts(key, gamma, row):
        return (abs(gamma-reference) <= GAMMA_TOL and abs(row[key]-null) <= VALUE_TOL
                and before[key] < null-1e-5 and after[key] > null+1e-5)

    controls = {key: not accepts(key, root, at) and abs(at[key]-null) > 1e-3
                for key in ("psi", other)}
    controls["shift"] = not accepts(field, after["gamma"], after)
    ok = (monotone and lo[field] <= null <= hi[field] and direction*root > .01
          and accepts(field, root, at) and all(controls.values()))
    emit("crossing", field=field, null=null, reported=root, expected=reference,
         gamma_error=abs(root-reference), residual=at[field]-null, monotone=monotone,
         final_bracket=[lo, hi], public_rows=[before, at, after], controls=controls, ok=ok)
    return ok


def main():
    assert Path(cleverly.__file__).resolve().is_relative_to(Path(sys.argv[1]).resolve()/"src")
    emit("start", n=N, seed=SEED, fit_seed=FIT, direction=DIRECTION, search=SEARCH)
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        result = fit()
        grid = rows(result, [i/4 for i in range(-8, 9)])
        b = grid[8]
        e = result["ate"]
        anchor = np.allclose([b[k] for k in ("psi", "std_err", *FIELDS)],
                             [e.psi, e.std_error, *e.ci], atol=1e-10, rtol=1e-9)
        emit("grid", expected="MAR same as parent", matched=anchor, rows=grid)
        checks = [anchor, crossing(result, grid, "ci_lower", -1),
                  crossing(result, grid, "ci_upper", 1)]
        null = (b["psi"] + b["ci_upper"])/2
        root = search(result, null)
        interior = b["ci_lower"] < b["psi"] < null < b["ci_upper"]
        ok = interior and null-b["psi"] > 1e-3 and root == 0.
        emit("inside", null=null, expected=0., reported=root, interior=interior,
             point_gap=null-b["psi"], ok=ok)
        checks.append(ok)
    emit("end", ok=all(checks), checks=checks,
         warnings=[(w.category.__name__, str(w.message)) for w in seen])


if __name__ == "__main__":
    main()
