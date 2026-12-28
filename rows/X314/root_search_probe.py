"""Reviewer's probe: which law P fits have a row-limited root that plan rev 15's search does not reach.

Usage: root_search_probe.py LIBRARY FIRST LAST OUT.jsonl WORKERS
LIBRARY is a scratch checkout of e0ec98b1fa4 with box_root_probe.patch applied. The patch's search is
replaced in memory by the one plan rev 15 describes: start at zero, 50 updates, 30 halvings, damping
sqrt(eps) * sum(w) in the whitened design. After each failed search a linear program finds the smallest
score that any probabilities inside the closed limits reach, as a multiple of the solver's tolerance.
At most 1 means that the equation can be solved, so rev 15 would withhold the fit. Set BLAS threads to 1.
"""

import json
import sys
import warnings
from multiprocessing import get_context

import numpy as np

LIBRARY = sys.argv[1]
sys.path[:0] = [LIBRARY + "/src", LIBRARY]
EPS = np.finfo(float).eps
FAILED = []


def logit(p):
    return np.log(p) - np.log1p(-p)


def attainable(block, box):
    """Smallest largest score over the closed limits, divided by the tolerance."""
    from scipy.optimize import linprog

    a = (block.h * block._weights[:, None]).T
    scale = 1 / np.abs(a).sum(axis=1).max()
    a, one = a * scale, -np.ones((a.shape[0], 1))
    b = a @ block.a
    fit = linprog(
        np.r_[np.zeros(a.shape[1]), 1],
        A_ub=np.vstack([np.hstack([a, one]), np.hstack([-a, one])]),
        b_ub=np.r_[b, -b],
        bounds=[*zip(box.lower, box.upper, strict=True), (0, None)],
        method="highs",
    )
    return None if fit.status else float(fit.x[-1] / scale / block.threshold)


def search(block, box):
    a, w, h = block.a, block._weights, block.h
    lo, hi, x = logit(box.lower), logit(box.upper), logit(block.p)
    _, s, vt = np.linalg.svd(np.sqrt(w)[:, None] * block.design.c, full_matrices=False)
    keep = s > s[0] * 1e-12
    whiten = vt.T[:, keep] / s[keep]
    u = block.design.c @ whiten

    def terms(eta):
        z = np.clip(eta, lo, hi)
        q = 1 / (1 + np.exp(-z))
        return a * z - np.logaddexp(0, z) + (a - q) * (eta - z), q

    beta, eta = np.zeros(u.shape[1]), x
    m, q = terms(eta)
    for update in range(51):
        r = np.where(eta <= lo, box.lower, np.where(eta >= hi, box.upper, q))
        if np.abs(h.T @ (w * (a - r))).max() <= block.threshold:
            return block.design.coefficient(whiten @ beta)
        if update == 50:
            break
        score = u.T @ (w * (a - r))
        active = w * q * (1 - q) * ((eta > lo) & (eta < hi))
        info = u.T @ (active[:, None] * u) + np.sqrt(EPS) * w.sum() * np.eye(len(beta))
        step = np.linalg.solve(info, score)
        for power in range(30):
            trial = beta + 0.5**power * step
            after = x + u @ trial
            m2, q2 = terms(after)
            slack = 32 * EPS * float(np.sum(w * (np.abs(m) + np.abs(m2))))
            if np.sum(w * (m2 - m)) >= 1e-4 * 0.5**power * (score @ step) - slack:
                break
        else:
            break
        beta, eta, m, q = trial, after, m2, q2
    FAILED.append(attainable(block, box))
    return None


def job(key):
    kind, n, seed = key
    warnings.simplefilter("ignore")
    from cleverly.fluctuation import _treatment_fit
    from tests.unit import test_drtmle_projection as law

    _treatment_fit._box_root = search
    FAILED.clear()
    frame = law.law_p(n, seed)
    if kind == "estimated":
        columns = {"outcome": "Y", "treatment": "A", "covariates": ["W1", "W2"]}
        fit = law.law_p_estimator().fit(frame, **columns).single()
    else:
        fit = law.law_p_fit(frame)
    return {
        "key": key,
        "converged": bool(fit.fluctuations["effect_modification"].reduction.converged),
        "attainable": list(FAILED),
        "withheld": any(v is not None and v <= 1 for v in FAILED),
    }


if __name__ == "__main__":
    first, last, out, workers = sys.argv[2:6]
    seeds = range(int(first), int(last))
    keys = [(k, n, s) for s in seeds for n in (600, 2000) for k in ("estimated", "declared")]
    with get_context("spawn").Pool(int(workers)) as pool, open(out, "w") as stream:
        for row in pool.imap_unordered(job, keys):
            print(json.dumps(row), file=stream, flush=True)
