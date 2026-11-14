"""Review 3, finding 1: the classifier's policy steps derived from the branch's lowered map.
argv: law n lo:hi variant

law: Gcap (law G, Shift(1, cap=CAP_G), a cap inside the support), Gneg (law G, Shift(-1)),
     Bp2 (law B, ModifiedPolicy p2 with the row-specific knee u(W) - 1, declared Support(0, u(W))),
     T (law T, Shift(1, cap=4.5); a check that the derived steps reproduce rev 3's `indmin`).
variant: default (default stack), steps (default stack + derived steps), logit, logitsteps,
     logitdrop_image (steps without the smooth pieces' image indicators), logitdrop_identity
     (without the identity pieces' indicators), logitdrop_support (image indicators that ignore the
     support, declared or empirical).

Steps, from `branch.lowered(frame, n)`: for each smooth piece, the indicator that the dose x lies in
the piece's image of the support, 1{inside(inverse(x)) and L <= inverse(x) <= U}; for each identity
piece, its membership test at x.  L, U are the declared support's bounds on the row; without a
declared support, the observed min and max of the dose (whole sample here; the plan asks for each
fold's training rows).  The columns are appended to every one-column dose block of the stack, as
the atom indicators are.  Metric: ||r_n - r0||_n / SD(D0), the IC gap SD(IC - EIF)/SD(D0), and the
share of the squared ratio error and the bias in named regions."""
import json, os, sys, time, warnings
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import laws, lawsb
import cleverly.learners.density_ratio as DR
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
from cleverly.interventions.policy import (ModifiedPolicy, Piece, Support, policy_branches,
                                           lazy_frame)

law, n, variant = sys.argv[1], int(sys.argv[2]), sys.argv[4]
lo, hi = map(int, sys.argv[3].split(":"))
CAP_G = 3.30    # population 0.9 quantile of A under law G (3.2994 by Monte Carlo, 4e6 draws)
TRB = json.load(open("/tmp/claude-0/fix9-plan/truthb.json"))
TR2 = json.load(open("/tmp/claude-0/fix9-plan/truth2.json"))


def _upper_b(h):
    return lawsb.upper("B", np.asarray(h["W1"], float), np.asarray(h["W2"], float))


def _knee(h):
    return _upper_b(h) - 1.0


TNEG = ModifiedPolicy("tneg", pieces=(
    Piece(-np.inf, laws.LO + 1.0),
    Piece(laws.LO + 1.0, np.inf, lambda a, h: np.asarray(a, float) - 1.0,
          lambda b, h: np.asarray(b, float) + 1.0, lambda b, h: np.ones_like(np.asarray(b, float)))),
    policy_kind="known")
P2 = ModifiedPolicy("p2", pieces=(
    Piece(-np.inf, _knee, lambda a, h: np.asarray(a, float) + 1.0,
          lambda b, h: np.asarray(b, float) - 1.0, lambda b, h: np.ones_like(np.asarray(b, float))),
    Piece(_knee, np.inf)), policy_kind="known")


def policy():
    return {"Gcap": Shift(1.0, cap=CAP_G), "Gneg": Shift(-1.0, cap=None), "Bp2": P2,
            "T": Shift(1.0, cap=laws.HI), "Tneg": TNEG}[law]


def assign(a, w1, w2):
    if law == "Gcap":
        return np.where(a + 1 <= CAP_G, a + 1, a)
    if law == "Gneg":
        return a - 1
    if law == "T":
        return laws.shifted("T", a)
    if law == "Tneg":
        return np.where(a >= laws.LO + 1.0, a - 1.0, a)
    return lawsb.assign("B", a, w1, w2)


def r0(a, w1, w2):
    if law == "Bp2":
        return lawsb.r0("B", a, w1, w2)
    if law == "T":
        return laws.r0("T", a, w1, w2)
    c = laws.c_of(w1, w2)
    if law == "Tneg":
        g = lambda v: laws.pdf("T", v, c)
        return g(a + 1) / g(a) * (a + 1 <= laws.HI) + (a < laws.LO + 1.0)
    g = lambda v: laws.pdf("G", v, c)
    if law == "Gneg":
        return g(a + 1) / g(a)
    return g(a - 1) / g(a) * (a <= CAP_G) + (a > CAP_G - 1)


def q0(a, w1, w2):
    return laws.q0(a, w1, w2)


def draw(nn, seed):
    return lawsb.draw("B", nn, seed) if law == "Bp2" else laws.draw("T" if law in ("T", "Tneg") else "G", nn, seed)


def truth():
    if law == "Bp2":
        return TRB["B"]
    if law == "T":
        return TR2["T"]
    if law == "Tneg" and os.path.exists("/tmp/claude-0/fix9-plan/truth_tneg.json"):
        return tuple(json.load(open("/tmp/claude-0/fix9-plan/truth_tneg.json")))
    f = draw(4_000_000, 99)
    w1, w2, a, y = (f[k].to_numpy(float) for k in ("W1", "W2", "A", "Y"))
    psi = float(q0(assign(a, w1, w2), w1, w2).mean())
    eif = r0(a, w1, w2) * (y - q0(a, w1, w2)) + q0(assign(a, w1, w2), w1, w2) - psi
    if law == "Tneg":
        json.dump([psi, float(eif.std())], open("/tmp/claude-0/fix9-plan/truth_tneg.json", "w"))
    return psi, float(eif.std())


psi0, bound = truth()
CTX = {}
_orig = DR._with_atoms


def step_cols(x):
    lm, L, U = CTX["lm"], CTX["L"], CTX["U"]
    cols = []
    if variant == "logitrev3":
        # rev 3's dose-only steps: the region below the smallest assigned dose, and the held
        # region typed as a function of the dose (the cap; for p2 the pooled knee)
        cols = [x < CTX["amin"] + 1.0]
        cols.append(x > (CAP_G - 1.0 if law == "Gcap" else CTX["kpool"]))
        return [c.astype(float)[:, None] for c in cols]
    if variant != "logitdrop_image":
        for piece in lm.smooth:
            with np.errstate(all="ignore"):
                inv = np.asarray(piece.inverse(x), float).reshape(-1)
            ok = np.isfinite(inv)
            safe = np.where(ok, inv, x)
            ind = ok & np.asarray(piece.inside(safe), bool)
            if variant != "logitdrop_support":
                ind &= (safe >= L) & (safe <= U)
            cols.append(ind)
    if variant != "logitdrop_identity":
        for member in lm.identity:
            cols.append(np.asarray(member(x), bool))
    return [c.astype(float)[:, None] for c in cols]


def _patched(block, atoms):
    block = _orig(block, atoms)
    if block.shape[1] != 1 or block.shape[0] != CTX["n"]:
        return block
    return np.column_stack([block, *step_cols(block[:, 0])])


if variant in ("steps", "logitsteps", "logitrev3") or variant.startswith("logitdrop"):
    DR._with_atoms = _patched


def learner():
    if variant.startswith("logit"):
        from sklearn.linear_model import LogisticRegression
        return LogisticRegression(C=1e6, max_iter=5000)
    return None


import law as L1
SEED = {"Gcap": 7, "Gneg": 8, "Bp2": 9, "T": 1, "Tneg": 2}[law]
import os
DONE = set()
if os.environ.get("CLF4_OUT") and os.path.exists(os.environ["CLF4_OUT"]):
    for line in open(os.environ["CLF4_OUT"]):
        r = json.loads(line)
        if r["law"] == law and r["n"] == n and r["variant"] == variant:
            DONE.add(r["draw"])
for d in range(lo, hi):
    if d in DONE:
        continue
    frame = draw(n, 9400 * n + d + SEED * 100000)
    w1, w2, a = (frame[k].to_numpy(float) for k in ("W1", "W2", "A"))
    rt = r0(a, w1, w2)
    pol = policy()
    fs = lazy_frame(lambda: frame[["W1", "W2"]])
    CTX["n"] = n
    CTX["amin"] = float(a.min())
    CTX["kpool"] = float(np.median(lawsb.upper("B", w1, w2) - 1.0)) if law == "Bp2" else None
    CTX["lm"] = policy_branches(pol)[0][1].lowered(fs, n)
    if law == "Bp2":
        CTX["L"], CTX["U"] = np.zeros(n), lawsb.upper("B", w1, w2)
    elif law in ("T", "Tneg"):
        CTX["L"], CTX["U"] = laws.LO, laws.HI
    else:
        CTX["L"], CTX["U"] = float(a.min()), float(a.max())
    kw = {"treatment_support": Support(0.0, _upper_b)} if law == "Bp2" else (
        {"treatment_support": Support(laws.LO, laws.HI)} if law in ("T", "Tneg") else {})
    t0 = time.time()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = TMLE(policies=(pol,), outcome_learner=L1.LinearOutcome(0),
                   treatment_learner=learner(), ratio="classifier", cross_fit=True, simultaneous=False,
                   max_iter=100, tol=1e-10, random_state=0, q_bounds=(-60.0, 60.0),
                   ).fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2"], **kw).single()
    rn = np.asarray(res.nuisance.policies.policy_ratio[:, 0], float)
    names = [s for s in res.names if s.startswith("ey_policy")] if hasattr(res, "names") else None
    est = res[names[0] if names else list(res.estimates.keys())[0]]
    ic = np.asarray(est.influence_curve)
    y = frame["Y"].to_numpy(float)
    eif = rt * (y - q0(a, w1, w2)) + q0(assign(a, w1, w2), w1, w2) - psi0
    err2 = (rn - rt) ** 2
    row = dict(law=law, n=n, draw=d, variant=variant, sec=round(time.time() - t0, 1),
               ratio=round(float(np.sqrt(err2.mean()) / bound), 5),
               icgap=round(float(np.std(ic - eif) / bound), 5),
               ncols=len(step_cols(a)) if DR._with_atoms is _patched else 0)
    if law == "Gcap":
        regions = {"jump_up": (a > CAP_G - 1) & (a <= CAP_G), "above_cap": a > CAP_G}
    elif law == "Gneg":
        regions = {"top_empty": a > a.max() - 1}
    elif law == "Tneg":
        regions = {"top_empty": a > laws.HI - 1, "held": a < laws.LO + 1}
    elif law == "T":
        regions = {"top": a > laws.HI - 1, "bottom": a < laws.LO + 1}
    else:
        u = lawsb.upper("B", w1, w2)
        regions = {"held": a >= u - 1, "bottom": a < 1}
    for nm, sel in regions.items():
        row["share2_" + nm] = round(float(err2[sel].sum() / err2.sum()), 4)
        row["bias_" + nm] = round(float(np.mean((rn - rt)[sel])), 4) if sel.any() else None
    print(json.dumps(row), flush=True)
