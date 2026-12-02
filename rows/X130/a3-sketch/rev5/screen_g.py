"""Screen propensity learners for a cell B witness on L2 at n = 4000 (rev A3-5).

For each real sample (fresh probe seeds 9,600,000 + j, a range no design stream uses), fit the
pilot's selection library and each candidate out of fold (core.select's 10 folds), and record:
- the candidate's RMSE against the true propensity, and its calibration where g < 0.05 or g > 0.95;
- whether it would be selected, or tie within one paired SE of the selected member (the blind note);
- its 5-fold cross-fitting time.

Usage: CLEVERLY_TMLE=... python3 screen_g.py START STOP OUT.jsonl [JOBS]
"""
import json
import os
import sys
import time
from multiprocessing import get_context

import oracle as O

core, L, D = O.core, O.L, O.core.D
import numpy as np  # noqa: E402
from sklearn.ensemble import HistGradientBoostingClassifier  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.model_selection import StratifiedKFold  # noqa: E402
from sklearn.pipeline import make_pipeline  # noqa: E402
from sklearn.neural_network import MLPClassifier  # noqa: E402
from sklearn.preprocessing import SplineTransformer, StandardScaler  # noqa: E402

BASE = 9_600_000
BOUNDS = (0.009531766137734012, 0.990468233862266)  # cleverly's default at n = 4000


def candidates(seed):
    return {
        "hgb2": HistGradientBoostingClassifier(max_depth=2, max_iter=100, learning_rate=0.1,
                                               min_samples_leaf=40, early_stopping=False, random_state=seed),
        "hgb2_500": HistGradientBoostingClassifier(max_depth=2, max_iter=500, learning_rate=0.1,
                                                   min_samples_leaf=40, early_stopping=False, random_state=seed),
        "hgb2_es": HistGradientBoostingClassifier(max_depth=2, max_iter=1000, learning_rate=0.1,
                                                  min_samples_leaf=40, early_stopping=True,
                                                  validation_fraction=0.1, n_iter_no_change=20,
                                                  random_state=seed),
        "hgb3_300": HistGradientBoostingClassifier(max_depth=3, max_iter=300, learning_rate=0.1,
                                                   min_samples_leaf=20, early_stopping=False, random_state=seed),
        "spline_add": make_pipeline(SplineTransformer(n_knots=5, degree=3),
                                    LogisticRegression(C=100.0, max_iter=5000)),
        "mlp": make_pipeline(StandardScaler(), MLPClassifier(hidden_layer_sizes=(32,), alpha=1e-2, max_iter=2000,
                                                             early_stopping=True, n_iter_no_change=20,
                                                             random_state=seed)),
    }


def one(j):
    seed = BASE + j
    frame = L.draw_law("L2", 4000, seed, slope=D.SLOPE)
    X = frame[list(L.COVARIATES)].to_numpy(float)
    A = frame["A"].to_numpy(int)
    g0 = L.propensity(X[:, :4], X[:, 4:6])
    n = len(A)
    s = seed % (2**31 - 1)
    folds = list(StratifiedKFold(D.FOLDS, shuffle=True, random_state=s).split(X, A))
    oof, secs = {}, {}
    lib = {k: (lambda k=k: core.library_member(k, s)) for k in ("main", "pairwise", "spline", "hgb")}
    only = os.environ.get("SCREEN_ONLY")
    cand = {k: (lambda k=k: candidates(s)[k]) for k in candidates(s) if not only or k in only.split(",")}
    for name, make in {**lib, **cand}.items():
        p = np.empty(n)
        t0 = time.time()
        for tr, te in folds:
            p[te] = make().fit(X[tr], A[tr]).predict_proba(X[te])[:, 1]
        secs[name] = (time.time() - t0) / 2  # 10 folds; about twice a 5-fold cross-fit
        oof[name] = p
    loss = {k: -(A * np.log(np.clip(p, 1e-6, 1 - 1e-6)) + (1 - A) * np.log(np.clip(1 - p, 1e-6, 1)))
            for k, p in oof.items()}
    out = dict(j=j, seed=seed)
    libnames = list(lib)
    for c in cand:
        names = libnames + [c]
        chosen = min(names, key=lambda k: loss[k].mean())
        pse = float(np.std(loss[c] - loss[chosen], ddof=1) / np.sqrt(n))
        gap = float(loss[c].mean() - loss[chosen].mean())
        p = np.clip(oof[c], *BOUNDS)
        lo, hi = g0 < 0.05, g0 > 0.95
        out[c] = dict(chosen=chosen, gap=gap, paired_se=pse, z=gap / pse if pse > 0 else 0.0,
                      tied=bool(chosen == c or gap <= pse), rmse=float(np.sqrt(np.mean((p - g0) ** 2))),
                      low_g=float(g0[lo].mean()), low_ghat=float(p[lo].mean()),
                      high_g=float(g0[hi].mean()), high_ghat=float(p[hi].mean()), secs5=secs[c])
    out["library"] = {k: dict(loss=float(loss[k].mean()),
                              rmse=float(np.sqrt(np.mean((np.clip(oof[k], *BOUNDS) - g0) ** 2)))) for k in libnames}
    return out


if __name__ == "__main__":
    start, stop, path = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    jobs = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    with get_context("spawn").Pool(jobs) as pool, open(path, "a") as fh:
        for rec in pool.imap_unordered(one, range(start, stop)):
            fh.write(json.dumps(rec) + "\n")
            fh.flush()
