"""Which tilt carries the singular-Hessian notes of the engine-solver p-cell pilots (own6_*.txt)?
Runs ownsd.py's IPSI estimator with POP_TILT=engine on a few draws of one cell and logs, for every
inner solve whose NewtonDetail failure is set, the tilt (by column count and call order within the
pass), the Hessian condition number and each column's root mean square.
Usage (from this folder): POP_TILT=engine r5_singular.py <law> <cell> [R] [seed]"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plan"))
import numpy as np, pop, ownsd
law, cell = sys.argv[1], sys.argv[2]
R = int(sys.argv[3]) if len(sys.argv) > 3 else 3; seed = int(sys.argv[4]) if len(sys.argv) > 4 else 21
orig = pop._newton_logistic
log = []
def wrapped(C, y, off, w, **kw):
    beta, ok, det = orig(C, y, off, w, **kw)
    if det.failure is not None:
        norms = np.sqrt((C ** 2).mean(0))
        log.append((C.shape[1], det.failure, det.hessian_condition, np.round(norms, 4).tolist(), ok))
    return beta, ok, det
pop._newton_logistic = wrapped
Lg = pop.law_S(law); co = ownsd.glm_coefs(Lg); F = ownsd.LawF(law)
tags = cell.split("+"); pk = next((t for t in tags if t.startswith("p")), "pc")
rng = np.random.default_rng(seed)
for r in range(R):
    dd = F.draw(ownsd.N, rng); nu = F.truth_arrays(dd)
    for t in tags:
        if not t.startswith("p"):
            nu = ownsd.apply_version(nu, t, dd, co, F.hasZ)
    log.clear()
    with np.errstate(all="ignore"):
        e, it = ownsd.ipsi_est(dd, nu, pk, F.hasZ)
    print(f"replicate {r}: passes {it}; flagged solves {len(log)}")
    for k, f, cond, ev, ok in log:
        print(f"   tilt with {k} columns: {f}, cond {cond:.2e}, column RMS {ev}, converged {ok}")
