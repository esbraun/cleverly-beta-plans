"""D1b probe: LogisticRegression on the dense long hazard table against its CSR form.

Usage (cleverly-tmle worktree as cwd): OMP_NUM_THREADS=1 PYTHONPATH=src python probe_sparse.py
"""

import time

import numpy as np
import scipy.sparse as sp
from sklearn.linear_model import LogisticRegression

from cleverly.learners.density import _long_expansion, bin_edges, default_density_bins

for n in (10000, 30000):
    rng = np.random.default_rng(20261114)
    w = rng.normal(size=(n, 4))
    a = rng.normal(2.5 + 0.6 * w[:, 0], 1.2)
    e = bin_edges(a, default_density_bins(n), name="A")
    b = e.size - 1
    bins = np.clip(np.digitize(a, e) - 1, 0, b - 1)
    x, y, _ = _long_expansion(w, bins, b - 1)
    xs = sp.csr_matrix(x)
    for solver in ("lbfgs", "newton-cholesky", "liblinear"):
        t = time.perf_counter()
        d = LogisticRegression(max_iter=1000, solver=solver).fit(x, y)
        td = time.perf_counter() - t
        t = time.perf_counter()
        s = LogisticRegression(max_iter=1000, solver=solver).fit(xs, y)
        ts = time.perf_counter() - t
        pd_, ps = d.predict_proba(x)[:, 1], s.predict_proba(x)[:, 1]
        print(
            n, b, solver, round(x.nbytes / 2**20),
            round((xs.data.nbytes + xs.indices.nbytes + xs.indptr.nbytes) / 2**20),
            round(td, 2), round(ts, 2), np.max(np.abs(d.coef_ - s.coef_)),
            np.max(np.abs(pd_ - ps) / pd_), d.n_iter_, s.n_iter_,
        )
