"""Review 3.1: is the classifier-route DR cell's remainder visible, and how does it scale with n?

argv: law(G|T) n lo:hi variant(logit|logitsteps|default|steps)

Wrong Q: OLS on [1, A, W1, W2] (the plan's 5.1 DR cell).  Ratio: classifier route, cross-fitted,
with the lowered-map steps patched in as clf4.py does (steps variants).  Reports per draw:
  ratio  = ||r_n - r0||_n / SD(D0)
  rem    = sqrt(n) E_n[(r_n - r0)(Q0 - Q_ols)] / SD(D0)   (drproxy's remainder proxy, in SE units)
  z      = (psi_n - psi0) / SE_n  of the TMLE estimate, and cover = |z| <= 1.96
Output: one JSON line per draw on stdout; skips draws already in $DRCLF_OUT.
"""
import json, os, sys, time, warnings
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-review31/src0/src")
sys.path.insert(0, "/tmp/claude-0/fix9-review31")
import laws
import cleverly.learners.density_ratio as DR
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
from cleverly.interventions.policy import Support, policy_branches, lazy_frame
from sklearn.linear_model import LinearRegression, LogisticRegression

law, n, variant = sys.argv[1], int(sys.argv[2]), sys.argv[4]
lo, hi = map(int, sys.argv[3].split(":"))
TR2 = json.load(open("/tmp/claude-0/fix9-review31/truth2.json"))
psi0, sd0 = TR2[law]
pol = Shift(1.0, cap=laws.HI) if law == "T" else Shift(1.0, cap=None)
CTX = {}
_orig = DR._with_atoms


def step_cols(x):
    lm, L, U = CTX["lm"], CTX["L"], CTX["U"]
    cols = []
    for piece in lm.smooth:
        with np.errstate(all="ignore"):
            inv = np.asarray(piece.inverse(x), float).reshape(-1)
        ok = np.isfinite(inv)
        safe = np.where(ok, inv, x)
        cols.append(ok & np.asarray(piece.inside(safe), bool) & (safe >= L) & (safe <= U))
    for member in lm.identity:
        cols.append(np.asarray(member(x), bool))
    return [c.astype(float)[:, None] for c in cols]


def _patched(block, atoms):
    block = _orig(block, atoms)
    if block.shape[1] != 1 or block.shape[0] != CTX["n"]:
        return block
    return np.column_stack([block, *step_cols(block[:, 0])])


if variant in ("steps", "logitsteps"):
    DR._with_atoms = _patched
learner = LogisticRegression(C=1e6, max_iter=5000) if variant.startswith("logit") else None

done = set()
out = os.environ.get("DRCLF_OUT")
if out and os.path.exists(out):
    for line in open(out):
        r = json.loads(line)
        if r["law"] == law and r["n"] == n and r["variant"] == variant:
            done.add(r["draw"])
for d in range(lo, hi):
    if d in done:
        continue
    frame = laws.draw(law, n, 31_000_000 + 1000 * n + d)
    w1, w2, a, y = (frame[k].to_numpy(float) for k in ("W1", "W2", "A", "Y"))
    rt = laws.r0(law, a, w1, w2)
    fs = lazy_frame(lambda: frame[["W1", "W2"]])
    CTX["n"] = n
    CTX["lm"] = policy_branches(pol)[0][1].lowered(fs, n)
    CTX["L"], CTX["U"] = (laws.LO, laws.HI) if law == "T" else (float(a.min()), float(a.max()))
    kw = {"treatment_support": Support(laws.LO, laws.HI)} if law == "T" else {}
    X = np.column_stack([np.ones(n), a, w1, w2])
    qols = X @ np.linalg.lstsq(X, y, rcond=None)[0]
    t0 = time.time()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = TMLE(policies=(pol,), outcome_learner=LinearRegression(), treatment_learner=learner,
                   ratio="classifier", cross_fit=True, simultaneous=False, max_iter=100,
                   tol=1e-10, random_state=0, q_bounds=(-60.0, 60.0),
                   ).fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2"], **kw).single()
    rn = np.asarray(res.nuisance.policies.policy_ratio[:, 0], float)
    key = [k for k in res.estimates if "policy" in k] or list(res.estimates)
    est = res[key[0]]
    psi, se = float(est.psi), float(np.sqrt(est.variance))
    row = dict(law=law, n=n, draw=d, variant=variant, sec=round(time.time() - t0, 1),
               ratio=round(float(np.sqrt(np.mean((rn - rt) ** 2)) / sd0), 5),
               rem=round(float(np.sqrt(n) * np.mean((rn - rt) * (laws.q0(a, w1, w2) - qols)) / sd0), 4),
               z=round((psi - psi0) / se, 4), se_ratio_proxy=round(se * np.sqrt(n) / sd0, 4))
    print(json.dumps(row), flush=True)
