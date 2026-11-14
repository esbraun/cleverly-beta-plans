"""(1) restricted row = sum_m w_m point rows, on a non-saturated hazard (psi, score, IC).
(2) the walk with mixed targets: rescaling time (tau in other units) must not change the
    risks' path under the covariance norm; check how SIGMA_FLOOR and the euclidean norm react."""
import numpy as np

from cleverly.survival import _targeting
from cleverly.survival._targeting import Problem, evaluate, point_weights, restricted_weights, walk
from tests.unit.test_continuous_survival_functionals import _problem

problem, dlam = _problem((3.0,), (2.5,), hazard_by=(0,))
grid_size = problem.at_risk.shape[1]
from tests.unit.test_continuous_survival import _arrays

T = _arrays()[2]
grid = np.unique(T)
w = restricted_weights(grid, 2.5)
pts = Problem(problem.arm, problem.at_risk, problem.events, problem.weight,
              point_weights(np.arange(grid.size), grid.size))
ev_pts = evaluate(pts, dlam)
ev = evaluate(problem, dlam)
M, J = grid.size, 2
for a in (0, 1):
    for j in range(J):
        p = (a * J + j) * 2 + 1
        cols = [(a * J + j) * M + m for m in range(M)]
        print("lin IC err", np.max(np.abs(ev.influence[:, p] - ev_pts.influence[:, cols] @ w)),
              "score err", abs(ev.score[p] - ev_pts.score[cols] @ w))

# (2) scale: multiply the restricted weight row by c (as if time in other units)
for norm in ("covariance", "variance", "euclidean"):
    res = []
    for c in (1.0, 1e3, 1e5):
        rows = problem.target_weights.copy()
        rows[1] *= c
        prob = Problem(problem.arm, problem.at_risk, problem.events, problem.weight, rows)
        r = walk(prob, dlam, cutoff=1e-6, norm=norm, max_steps=5000)
        res.append((c, r.converged, r.steps, r.evaluation.psi[[0, 2, 4, 6]]))
    base = res[0][3]
    for c, conv, steps, psi in res:
        print(norm, f"c={c:g}", conv, steps, f"max |risk - risk(c=1)| = {np.max(np.abs(psi - base)):.2e}")
