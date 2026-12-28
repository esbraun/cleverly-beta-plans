"""Reviewer's probe: which law P fits are refused, and do two other certificates return them.

Usage: refusal_probe.py LIBRARY MODE FIRST LAST OUT.jsonl WORKERS
LIBRARY is the checkout under test. Law P is law_p in tests/unit/test_drtmle_projection.py, at
n = 600 and 2,000, with an estimated and a declared mechanism. MODE is "asis" or "alt". Under
"alt" two checks change, in memory only.
1. The clipped outcome root is compared on the concave objective whose gradient is the clipped
   score, not on the Bernoulli likelihood of the clipped predictions.
2. When the strict-sign check of a treatment block misses by rounding only, a linear program
   proposes another witness of overlap, and the library's exact certificate checks it.
Set the BLAS thread variables to 1.
"""

import json
import sys
import warnings
from multiprocessing import get_context

import numpy as np

LIBRARY, MODE, FIRST, LAST, OUT, WORKERS = sys.argv[1:7]
sys.path[:0] = [LIBRARY + "/src", LIBRARY]


def clipped_objective(eta, y, w, alpha):
    """Integrate y - clip(expit(eta)) over eta: concave, with the clipped score as gradient."""
    wall = np.log(alpha / (1 - alpha))
    inside = np.clip(eta, -wall, wall)
    tail = np.where(eta > wall, alpha * (eta - wall), 0.0)
    tail += np.where(eta < -wall, (1 - alpha) * (eta + wall), 0.0)
    return float(np.sum(w * (y * eta - np.logaddexp(0, inside) - tail)))


def overlap(certificate):
    """Propose strictly signed residuals orthogonal to the design, then prove them exactly."""
    from cleverly.fluctuation._treatment_certificate import TreatmentCertificate
    from scipy.optimize import linprog

    c, a, w = certificate._c, certificate._a, certificate._w
    sign, n = 2 * a - 1, len(a)
    equal = np.c_[(c * (w * sign)[:, None]).T, np.zeros(c.shape[1])]
    least = np.c_[-np.eye(n), np.ones(n)]
    found = linprog(
        np.r_[np.zeros(n), -1],
        A_ub=least,
        b_ub=np.zeros(n),
        A_eq=equal,
        b_eq=np.zeros(len(equal)),
        bounds=[(0, 1)] * n + [(None, None)],
    )
    if found.x is None:
        return False
    proof = TreatmentCertificate(certificate._h, c, a, w, n, 1.0)
    return proof.check(a - sign * found.x[:n])


def patch():
    from cleverly.fluctuation import _treatment_certificate as certificates
    from cleverly.fluctuation import iterative

    if hasattr(iterative, "clipped_objective"):
        return
    iterative.clipped_objective = clipped_objective
    text = open(iterative.__file__).read()
    start, end = (text.index("def " + x) for x in ("_finish_clipped", "_solve_fluctuation_ruled"))
    old = "np.isfinite(value) and np.isfinite(initial) and value >= initial"
    new = (
        "clipped_objective(eta, y, weights, alpha) >= "
        "clipped_objective(offset, y, weights, alpha) - 1e-9"
    )
    assert old in text[start:end]
    exec(text[start:end].replace(old, new), iterative.__dict__)
    plain = certificates.TreatmentCertificate.check

    def check(self, s):
        if plain(self, s):
            return True
        if not self.max_correction <= self._tol:
            return False
        if not hasattr(self, "_overlap"):
            self._overlap = overlap(self)
        return self._overlap

    certificates.TreatmentCertificate.check = check


def job(key):
    import cleverly
    from tests.unit import test_drtmle_projection as law

    assert cleverly.__file__.startswith(LIBRARY)
    if MODE == "alt":
        patch()
    warnings.simplefilter("ignore")
    kind, n, seed = key
    frame, row = law.law_p(n, seed), {"kind": kind, "n": n, "seed": seed}
    try:
        if kind == "declared":
            result = law.law_p_fit(frame)
        else:
            result = law.law_p_estimator().fit(
                frame, outcome="Y", treatment="A", covariates=["W1", "W2"]
            )
            result = result.single()
    except cleverly.CleverlyError as error:
        detail = error.record.detail
        return row | {"reason": error.record.reason, "equation": str(detail.get("equation"))}
    reduction = result.fluctuations["effect_modification"].reduction
    errors = [
        e.std_error if kind == "declared" else e.plugin_std_error for e in result.estimates.values()
    ]
    return row | {
        "converged": bool(reduction.converged),
        "psi": [float(e.psi) for e in result.estimates.values()],
        "se": [float(e) for e in errors],
    }


if __name__ == "__main__":
    seeds = json.loads(FIRST) if FIRST.startswith("[") else range(int(FIRST), int(LAST))
    keys = [(k, n, i) for n in (600, 2000) for k in ("estimated", "declared") for i in seeds]
    with get_context("spawn").Pool(int(WORKERS)) as pool, open(OUT, "a") as stream:
        for row in pool.imap_unordered(job, keys):
            stream.write(json.dumps(row) + "\n")
            stream.flush()
