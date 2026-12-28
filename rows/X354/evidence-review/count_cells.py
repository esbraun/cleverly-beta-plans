"""Count columns from the matrices the outcome learner receives, without its declaration.

Arguments: tree. For each fitted arm and visit prints rows, distinct cells, rank and free parameters."""
import collections, sys
sys.path[:0] = [sys.argv[1] + "/src", sys.argv[1]]
import numpy as np
from tests.studies import point_survival_properties as p
law = p.common.THREE_ARM; seen = collections.defaultdict(list); real = p.common.CellMeans.fit
def fit(self, X, y, sample_weight=None):
    if self.role == "static":
        M = np.round(np.asarray(X, float), 9); cells, idx = np.unique(M, axis=0, return_inverse=True)
        D = np.eye(len(cells))[idx.ravel()]                       # the saturated design it fits
        full = np.column_stack([np.ones(len(M)), D])
        levels = [len(np.unique(M[:, j])) for j in range(M.shape[1])]
        r = real(self, X, y, sample_weight); pred = np.asarray(r.predict(X) if not hasattr(r, "predict_proba") else r.predict_proba(X)[:, 1])
        hat = D @ np.linalg.pinv(D) @ np.asarray(y, float).ravel() if sample_weight is None or np.ptp(sample_weight) == 0 else None
        seen[M.shape[1]].append((len(M), len(cells), np.linalg.matrix_rank(full) - 1, tuple(levels), None if hat is None else float(np.abs(hat - pred).max())))
        return r
    return real(self, X, y, sample_weight)
p.common.CellMeans.fit = fit
for i in (0, 84, 90, 124, 580, 1364):
    p.fit_label("three_arm_t3", law.draw(2000, p._seed("interval_calibration", "three_arm_t3", i)))
for k, v in seen.items():
    print(k, "inputs:", len(v), "fits, rows", min(x[0] for x in v), "-", max(x[0] for x in v), "| cells", collections.Counter(x[1] for x in v), "| rank less intercept", collections.Counter(x[2] for x in v), "| input levels", {x[3] for x in v}, "| max gap to OLS on cells", max((x[4] or 0) for x in v))
