"""Reviewer's probe: how many DR-TMLE fits return, and are the returned ones calibrated.

Usage: fit_probe.py LIBRARY HARNESS PANEL BOUNDS FIRST LAST OUT.jsonl WORKERS
LIBRARY is the checkout under test. HARNESS is a checkout of e8935ffeb594 for the S law
and its seeds. PANEL is S, S4000 (frozen pilot keys) or M<n> (ordinary normal law of
boundary-design.md, seeds 930000 + i and 940000 + i). BOUNDS is auto, loose or b01.
NOGATE=1 turns the displacement ratio check off. Set the BLAS thread variables to 1.
"""

import json
import os
import sys
import warnings
from multiprocessing import get_context

import numpy as np
import pandas as pd

LIBRARY, HARNESS, PANEL, BOUNDS = sys.argv[1:5]
sys.path[:0] = [LIBRARY + "/src", HARNESS]
PAIRS = {"auto": "auto", "loose": (1e-4, 1 - 1e-4), "b01": (0.01, 0.99)}


def sample(i):
    from scipy.special import expit
    from sklearn.linear_model import LogisticRegression
    from tests.studies import drtmle_sparse_support as study
    from tests.studies import drtmle_sparse_support_laws as laws

    if PANEL.startswith("S"):
        key = study.phase_jobs("pilot")[0][PANEL, i]
        frame, names = laws.draw("S", 4000 if PANEL == "S4000" else 8000, key.draw_seed)
        truth = laws.truths("S")
        return (
            frame,
            names,
            (truth["EY1"], truth["ATE"]),
            laws.c1.learners(),
            key.fold_seed,
        )
    n = int(PANEL[1:])
    rng = np.random.default_rng(930000 + i)
    w = rng.standard_normal((n, 3))
    a = rng.binomial(1, expit(w @ [0.8, 0.4, -0.4]))
    y = rng.binomial(1, expit(-0.3 + 0.5 * a + w @ [0.6, -0.4, 0.3]))
    x, mass = np.polynomial.hermite_e.hermegauss(150)
    mean = [
        float(mass @ expit(-0.3 + 0.5 * arm + np.sqrt(0.61) * x) / np.sqrt(2 * np.pi))
        for arm in (0, 1)
    ]
    frame = pd.DataFrame(w, columns=["w1", "w2", "w3"]).assign(A=a, Y=y.astype(float))
    learners = [LogisticRegression(C=1e4, max_iter=1000) for _ in range(2)]
    return frame, ["w1", "w2", "w3"], (mean[1], mean[1] - mean[0]), learners, 940000 + i


def job(i):
    import cleverly
    from cleverly.estimators import DRTMLE
    from sklearn.linear_model import LinearRegression

    assert cleverly.__file__.startswith(LIBRARY)
    if os.environ.get("NOGATE"):
        from cleverly.fluctuation import _treatment_path as path

        check = path._displacement

        def ungated(*args):
            ratio, failure = check(*args)
            return ratio, None if str(failure).startswith(
                "treatment_ratio"
            ) else failure

        path._displacement = ungated
    frame, names, truth, (outcome, treatment), seed = sample(i)
    model = DRTMLE(
        estimands=("ate", "ey1"),
        cross_fit=True,
        random_state=seed,
        reduced_crossfit="foldwise",
        reduction="univariate",
        outcome_learner=outcome,
        treatment_learner=treatment,
        reduced_outcome_learner=LinearRegression(),
        reduced_mechanism_residual_learner=LinearRegression(),
        g_bounds=PAIRS[BOUNDS],
    )
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            result = model.fit(
                frame, treatment="A", outcome="Y", covariates=names
            ).single()
    except cleverly.CleverlyError as error:
        record = getattr(error, "record", None)
        if record is None:
            raise
        groups = [g for g in record.detail.get("groups", ()) if g.get("failure")]
        return {
            "i": i,
            "reason": record.reason,
            "step": str(record.detail.get("step")),
            "population": str(record.detail.get("population")),
            "group_rows": groups[0]["n"] if groups else None,
        }
    from cleverly.estimators.tmle import reported_mechanism

    fm = result.repeats[0].fluctuations["mean"]
    rec = fm.reduction
    g = np.asarray(reported_mechanism(result.repeats[0].nuisance, fm, (0.0, 1.0)))
    g = g if g.ndim == 1 else g[:, -1]
    g0 = np.asarray(result.repeats[0].nuisance.propensity.arm(1.0))
    if not os.path.exists(LIBRARY + "/src/cleverly/fluctuation/_treatment_segment.py"):
        g, g0 = (
            np.clip(g, *result.config.g_bounds),
            np.clip(g0, *result.config.g_bounds),
        )
    low = (frame.v.to_numpy() == 0) if "v" in frame else np.ones(len(frame), bool)
    a1 = frame.A.to_numpy()
    lo = np.abs(np.log(g / (1 - g)) - np.log(g0 / (1 - g0)))
    row = {
        "i": i,
        "exit": str(rec.exit_reason),
        "conv": bool(rec.converged),
        "rounds": int(rec.n_outer),
        "ratio": float(g[low].mean() / g0[low].mean()),
        "K": float((a1[low] / g[low]).mean()),
        "K0": float((a1[low] / g0[low]).mean()),
        "wall": int((lo > np.log(3) - 1e-6).sum()),
        "scores": [
            float(np.abs(np.asarray(x.score)).max())
            for x in (fm, rec, fm.mechanism)
            if x is not None
        ],
    }
    row["all"] = [
        [float(v) for v in np.abs(np.asarray(x.score)).ravel()]
        for x in (fm, rec, fm.mechanism)
        if x is not None
    ]
    tr = [
        t
        for t in (
            getattr(rec, "treatment_audit", None) or getattr(rec, "audit", ()) or ()
        )
        if t.get("population") == "production" and t.get("blocks")
    ]
    if tr:
        t = tr[-1]
        row["last"] = [
            str(t["step"]),
            [
                [b.get("segment_reason"), b.get("alpha"), b.get("projected_rows")]
                for b in t["blocks"]
            ],
        ]
    for name, value in zip(("ey1", "ate"), truth, strict=True):
        item = result[name]
        row[name] = [
            float(item.psi),
            float(item.std_error),
            *map(float, item.ci),
            value,
        ]
    return row


if __name__ == "__main__":
    first, last, out, workers = (
        int(sys.argv[5]),
        int(sys.argv[6]),
        sys.argv[7],
        int(sys.argv[8]),
    )
    with get_context("spawn").Pool(workers) as pool, open(out, "a") as stream:
        for row in pool.imap_unordered(job, range(first, last)):
            stream.write(json.dumps(row) + "\n")
            stream.flush()
