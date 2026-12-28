"""Finding 2 and the warning, on the fixture of the report and on larger shifts and weights.

Run from the root of a tree with that tree and its src on PYTHONPATH."""

import numpy as np, warnings, sys

sys.path.insert(0, ".")
import tests.unit.test_projection_basis as P
from cleverly.utils.bounds import resolve_outcome_floor
from cleverly.fluctuation import _score
from cleverly.fluctuation._basis import Whitening

n = 600


def mk(wt=0.0005, q0=1e-7):
    a = P.law("lone", n=n)
    a.g[:] = 0.5
    a.basis = a.basis[:, [0, 2]]
    a.a[:] = np.arange(n) % 2
    a.q[:] = np.where(a.a, 0.45, 0.200001)
    a.y[:] = np.where(a.a, 0.5, 0.2)
    ix = np.arange(1, 49, 2)
    a.basis[:, 1] = 0
    a.basis[ix, 1] = np.linspace(0.5, 1, 24)
    a.q[ix] = q0
    a.y[ix] = 0
    a.weights[ix] = wt
    return a


for wt, q0 in ((0.0005, 1e-7), (0.01, 1e-7), (1.0, 1e-7), (1.0, 1e-4), (0.05, 1e-5)):
    a = mk(wt, q0)
    floor = resolve_outcome_floor("auto", a.y, a.q, a.weights, groups=[a.a, 1 - a.a])
    for k in (0, 10, 100, 1000):
        B = np.array([[1.0, k], [0, 1]])
        x = a.covariate(B)
        w = a.weights
        h = x @ Whitening.of(x, w * a.q * (1 - a.q), n).transform
        print(
            wt,
            q0,
            k,
            "floor %.2g" % floor.lower,
            "cert",
            _score.certified_root(x, a.y, w, a.q),
            "white",
            _score.certified_root(h, a.y, w, a.q),
            "sep",
            _score.separated_rows(x, a.y, w).sum(),
            [
                (f.__name__, r.converged, r.failure)
                for f, o in (
                    (P.walk, dict(step_size=0.05)),
                    (P.bounded, {}),
                    (
                        P.newton,
                        dict(
                            stopping="sample_size",
                            stop=P.StopContext(np.arange(n), 1.0),
                        ),
                    ),
                    (P.newton, {}),
                )
                for r in [f(a, B, floor=floor, tol=1e-10, **o)]
            ],
        )
print("warnings")
a = mk()
floor = resolve_outcome_floor("auto", a.y, a.q, a.weights, groups=[a.a, 1 - a.a])
for f, o in (
    (P.walk, dict(step_size=0.05)),
    (P.bounded, {}),
    (P.newton, dict(iterate="best")),
    (P.newton, {}),
):
    with warnings.catch_warnings(record=True) as s:
        warnings.simplefilter("always")
        r = f(a, np.eye(2), floor=floor, tol=0.001, **{**o, "warn": True})
    print(r.converged, [str(m.message) for m in s])
