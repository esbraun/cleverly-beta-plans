"""Classifier route on law T (capped shift): diagnosis of the stall.  argv: law n lo:hi variant
variant: default (default stack), trees (stack of the default HGB and RF only), ind (default stack
plus 1{a > u - delta} and 1{a < l + delta} beside the dose), indcap (only 1{a > u - delta}),
treesind (trees plus both indicators).  Metric: ||r_n - r0||_n / SD(D0), split by region, and the
IC gap SD(IC - EIF)/SD(D0)."""
import json, sys, time, warnings
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import laws
import cleverly.learners.density_ratio as DR
from cleverly.estimators import TMLE
from cleverly.interventions import Shift

TR = json.load(open("/tmp/claude-0/fix9-plan/truth2.json"))
law, n, variant = sys.argv[1], int(sys.argv[2]), sys.argv[4]
lo, hi = map(int, sys.argv[3].split(":"))
psi0, bound = TR[law]
CAP = laws.HI if law == "T" else None
_orig = DR._with_atoms


AMIN = [None]


def _ind(block, atoms):
    block = _orig(block, atoms)
    if block.shape[1] != 1:
        return block
    a = block[:, 0]
    if variant in ("indmin", "logitind"):
        # package-computable: the policy's held region (capped shift only) and the region below
        # the smallest assigned dose, min(A) + delta
        cols = [block, (a < AMIN[0] + laws.DELTA).astype(float)[:, None]]
        if law == "T":
            cols.append((a > laws.HI - laws.DELTA).astype(float)[:, None])
        return np.column_stack(cols)
    cols = [block, (a > laws.HI - laws.DELTA).astype(float)[:, None]]
    if variant in ("ind", "treesind"):
        cols.append((a < laws.LO + laws.DELTA).astype(float)[:, None])
    return np.column_stack(cols)


if variant in ("ind", "indcap", "treesind", "indmin", "logitind"):
    DR._with_atoms = _ind


def learner():
    if variant.startswith("logit"):
        from sklearn.linear_model import LogisticRegression
        return LogisticRegression(C=1e6, max_iter=5000)
    if variant.startswith("trees"):
        from cleverly.learners.library import default_library
        from cleverly import SuperLearner
        lib = [est for name, est in default_library("classification", random_state=0) if name != "lasso"]
        return SuperLearner(library=lib, task="classification", random_state=0)
    return None


import law as L1
for d in range(lo, hi):
    frame = laws.draw(law, n, 9100 * n + d + {"G": 0, "T": 1, "C": 2, "S": 3}[law] * 100000)
    w1, w2, a = (frame[k].to_numpy(float) for k in ("W1", "W2", "A"))
    rt = laws.r0(law, a, w1, w2)
    AMIN[0] = float(a.min())
    t0 = time.time()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = TMLE(policies=(Shift(laws.DELTA, cap=CAP),), outcome_learner=L1.LinearOutcome(0),
                   treatment_learner=learner(), ratio="classifier", cross_fit=True, simultaneous=False,
                   max_iter=100, tol=1e-10, random_state=0,
                   q_bounds={"C": (-80.0, 80.0), "S": (-1000.0, 1000.0)}.get(law, (-40.0, 40.0)),
                   ).fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2"]).single()
    rn = np.asarray(res.nuisance.policies.policy_ratio[:, 0], float)
    names = [s for s in res.names if s.startswith("ey_policy")] if hasattr(res, "names") else None
    est = res[names[0] if names else list(res.estimates.keys())[0]]
    ic = np.asarray(est.influence_curve)
    err2 = (rn - rt) ** 2
    row = dict(law=law, n=n, draw=d, variant=variant, sec=round(time.time() - t0, 1),
               ratio=round(float(np.sqrt(err2.mean()) / bound), 5),
               icgap=round(float(np.std(ic - laws.eif(law, frame, psi0)) / bound), 5))
    if law == "T":
        for nm, sel in (("top", a > laws.HI - laws.DELTA), ("bottom", a < laws.LO + laws.DELTA)):
            row["share2_" + nm] = round(float(err2[sel].sum() / err2.sum()), 4)
            row["bias_" + nm] = round(float(np.mean((rn - rt)[sel])), 4)
        mid = (a >= laws.LO + laws.DELTA) & (a <= laws.HI - laws.DELTA)
        row["bias_mid"] = round(float(np.mean((rn - rt)[mid])), 4)
    print(json.dumps(row), flush=True)
