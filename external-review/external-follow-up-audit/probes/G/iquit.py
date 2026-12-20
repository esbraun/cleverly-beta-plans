"""One published treatment-arm calculation, with a synthetic mirror as reference."""
import json
import math
import sys
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from cleverly.estimators import TMLE
from cleverly.sensitivity import missingness_tilt, tipping_gamma


def emit(event, **fields):
    print(json.dumps(dict(event=event, **fields), allow_nan=False), flush=True)


# Jackson et al. (2014), estimation example after Eq. 2. No individual data.
cells = ((131, 65, 41), (746, 286, 230))


def expected(g):
    ratio = math.exp(g)
    miss = [k * ratio / (r - k + k * ratio) for n, r, k in cells]
    full = (271 + 66 * miss[0] + 460 * miss[1]) / 877
    return full, miss


def learner():
    return LogisticRegression(C=np.inf, tol=1e-11, max_iter=2000)


def run():
    rows = [(w, a, int(i < r), float(i < k) if i < r else np.nan)
            for a in (0, 1) for w, (n, r, k) in enumerate(cells) for i in range(n)]
    data = pd.DataFrame(rows, columns=["W", "A", "R", "Y"])
    emit("fixture", rev=sys.argv[1], n=len(data), recorded=int(data.R.sum()),
         smoking=int(data.Y.sum()), sensitivity_reference=expected(1))
    result = TMLE(outcome_learner=learner(), missingness_learner=learner(),
                  treatment_learner=learner(), cross_fit=False, random_state=921019,
                  estimands=("ate", "ey"), simultaneous=False).fit(
                      data, outcome="Y", treatment="A", covariates=("W",), delta="R").single()
    ykey, = [name for name in result.estimates if name in ('ey1', 'ey[1]', 'ey[1.0]')]
    for name, e in result.estimates.items():
        emit("baseline", name=name, psi=float(e.psi), support=e.support.label,
             inference=e.inference, supplied=bool(e.supplies_inference))
    f0 = expected(0)[0]
    direction = {0: 0., 1: 1.}
    grid = [-2., -1., 0., math.log(2), 1., 2.]
    checks = []
    for name in (ykey, "ate"):
        out = missingness_tilt(result, grid, estimands=[name], arm_gamma=direction).to_frame()
        got = {}
        for row in out.to_dict("records"):
            g, value = float(row["gamma"]), float(row["psi"])
            delta = 0. if name == ykey else f0
            want = expected(g)[0] - delta
            emitted = abs(value - want) <= 1e-6
            if g == 0:
                emitted &= abs(value - float(result.estimates[name].psi)) <= 1e-12
            else:
                emitted &= min(abs(value - v + delta) for v in
                               (f0, expected(-g)[0], sum(expected(g)[1])/2)) > 1e-4
            emit("grid", name=name, gamma=g, psi=value, expected=want, check=emitted)
            got[g] = value
            checks.append(emitted)
        checks.append(len(out) == len(grid) and sorted(got) == grid and
                      all(got[l] < got[r] for l, r in zip(grid, grid[1:])))
        if name == ykey:
            checks.append(round(100 * got[1.]) == 85)
    for label, target, sign, crossing in (
            ("positive", expected(.83)[0] - f0, 1., .83),
            ("negative", expected(-.47)[0] - f0, 1., -.47),
            ("reversed", expected(.83)[0] - f0, -1., -.83),
            ("unreachable", .5, 1., None)):
        val = tipping_gamma(result, "ate", arm_gamma={0: 0., 1: sign}, search=(-2., 2.),
                            null_hypothesis=target)
        got = None if val is None else float(val)
        ok = got is None if crossing is None else got is not None and abs(got-crossing) <= 1e-4
        emit("crossing", case=label, target=target, gamma=got, expected=crossing, check=ok)
        checks.append(ok)
    return checks


with warnings.catch_warnings(record=True) as captured:
    warnings.simplefilter("always")
    flags = run()
emit("end", checks=flags, warnings=[[w.category.__name__, str(w.message)] for w in captured])
if not all(flags):
    raise SystemExit(1)
