"""S0 p1 (seed 21, POP_TILT=engine): for the first R replicates, the singular values of the
pass-1 g-tilt columns (relative to the largest) and the condition number of that solve's Hessian at
the solved coefficient, with its failure code.  Shows whether the 13 extra singular-Hessian codes
of S0 p1 (r6_sing_S0_p1.txt) are a structural near-collinearity present in every fit and crossing
the engine's 1e12 condition threshold in some, or something else.
Usage (from this folder): POP_TILT=engine r6_pass1_cond.py [R]"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plan"))
import numpy as np, pop, ownsd
R = int(sys.argv[1]) if len(sys.argv) > 1 else 40
F = ownsd.LawF("S0"); rng = np.random.default_rng(21)
orig = pop.tilt; calls = []
def tilt(off, C, y, w, iters=200, tol=1e-14):
    beta = orig(off, C, y, w, iters=iters, tol=tol)
    C = np.asarray(C, float).reshape(len(y), -1)
    p = pop.ex(off + C @ beta); H = C.T @ (C * (w * p * (1 - p))[:, None])
    try:
        sv, c = np.linalg.svd(C, compute_uv=False), np.linalg.cond(H)
    except np.linalg.LinAlgError:  # the non-finite passes of replicate 148
        sv, c = np.full(C.shape[1], np.nan), np.nan
    calls.append((sv, c, pop.TILT_FAIL[-1] if pop.TILT_FAIL else None))
    return beta
pop.tilt = tilt
conds = []
for r in range(R):
    dd = F.draw(ownsd.N, rng); nu = F.truth_arrays(dd)
    calls.clear()
    with np.errstate(all="ignore"):
        ownsd.ipsi_est(dd, nu, "p1", False, max_pass=40)
    if len(calls) > 3:
        sv, c, f = calls[3]; conds.append(c)
        if r < 12 or f == "singular_hessian":
            print(f"replicate {r}: pass-1 g tilt sv/sv_max {np.array2string(sv / sv[0], precision=2)}, Hessian cond {c:.2e}, code {f}")
    pop.TILT_FAIL.clear(); pop.TILT_SCORES.clear(); pop.TILT_NEWTON.clear()
conds = np.array(conds); conds = conds[np.isfinite(conds)]
print(f"pass-1 g-tilt Hessian condition over {conds.size} fits: median {np.median(conds):.2e}, "
      f"p90 {np.quantile(conds, .9):.2e}, max {conds.max():.2e}, above 1e12 {int(np.sum(conds > 1e12))}")
