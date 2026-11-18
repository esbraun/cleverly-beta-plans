"""cvxpy 1.9.3 (Clarabel / SCS / OSQP not applicable: exp cone needed) on weighted L1 logistic, a few penalties.
Objective: (1/n) sum_i w_i [log(1+exp(eta_i)) - y_i eta_i] + lambda ||b||_1, intercept free.
usage: bench_cvxpy.py n p solver n_penalties"""
import sys
from survey_common import *
add_path("cvxpy")
import cvxpy as cp
n, p, solver, K = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], int(sys.argv[4])
d = setup(n, p); nn = d.z.shape[0]
b = cp.Variable(d.z.shape[1]); b0 = cp.Variable()
lam = cp.Parameter(nonneg=True)
eta = d.z @ b + b0
loss = cp.sum(cp.multiply(d.prob.w, cp.logistic(eta) - cp.multiply(d.t, eta))) / nn
prob = cp.Problem(cp.Minimize(loss + lam * cp.norm1(b)))
idx = np.linspace(5, 98, K).astype(int); lams = d.lams[idx]
ic = np.zeros(K); co = np.zeros((K, d.z.shape[1])); times = []
for k, l in enumerate(lams):
    lam.value = float(l); s = time.perf_counter()
    prob.solve(solver=getattr(cp, solver))
    times.append(time.perf_counter() - s); ic[k] = b0.value; co[k] = b.value
d.lams = lams
r = kkts(d, ic, co)
print(f"RESULT cvxpy/{solver} n={n} p={d.z.shape[1]}: {np.mean(times):.2f}s per penalty (x99 = {99*np.mean(times):.0f}s), max kkt {r.max():.2e} median {np.median(r):.2e}")
