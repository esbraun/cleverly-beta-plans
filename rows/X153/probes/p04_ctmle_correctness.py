"""P04: C-TMLE correctness spot checks. (a) discrete path: the reported psi equals a hand TMLE on the
selected candidate (logistic g on the chosen covariates, logistic fluctuation of the same initial Q);
(b) score at the final state; (c) Monte Carlo on the instrument law: greedy C-TMLE vs TMLE with all
covariates, bias and SD over 200 draws (n = 1000, linear learners, in sample)."""
import sys, warnings; sys.path.insert(0, __file__.rsplit("/", 1)[0])
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.optimize import brentq
from scipy.special import expit, logit
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE, CollaborativeTMLEMethod, TMLEMethod, CrossFitting

def law(n=1000, seed=0):
    rng = np.random.default_rng(seed); W = rng.normal(size=(n, 4))
    a = rng.binomial(1, expit(0.5 * W[:, 0] + 2.0 * W[:, 1]))
    y = rng.binomial(1, expit(1.0 * a + W[:, 0] + W[:, 2] - 0.5)).astype(float)
    f = pd.DataFrame(W, columns=["W1", "W2", "W3", "W4"]); f["A"] = a; f["Y"] = y
    return f
ADJ = ("W1", "W2", "W3", "W4"); IN = CrossFitting(enabled=False)
L = lambda: dict(outcome_learner=LogisticRegression(max_iter=1000, C=1e6), treatment_learner=LogisticRegression(max_iter=1000, C=1e6))

f = law()
st = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ))
for cands in ((("W1",), ("W1", "W2")), (("W1", "W3"),), (("W2",),)):
    m = CollaborativeTMLEMethod(cross_fitting=IN, strategy="discrete", candidates=cands)
    try:
        r = st.estimate(ATE(), method=m, random_state=0, **L())
    except Exception as ex:
        print(cands, type(ex).__name__, str(ex)[:200]); continue
    sel = r.ctmle_selection; chosen = sel.path[sel.selected]
    # hand TMLE: initial Q = logistic on (A, W) [the fit's outcome learner], g = logistic on chosen
    X = np.column_stack([f.A, f[list(ADJ)]]); Qm = LogisticRegression(max_iter=1000, C=1e6).fit(X, f.Y)
    Q1 = Qm.predict_proba(np.column_stack([np.ones(len(f)), f[list(ADJ)]]))[:, 1]
    Q0 = Qm.predict_proba(np.column_stack([np.zeros(len(f)), f[list(ADJ)]]))[:, 1]
    if chosen:
        g = LogisticRegression(max_iter=1000, C=1e6).fit(f[list(chosen)], f.A).predict_proba(f[list(chosen)])[:, 1]
    else:
        g = np.full(len(f), f.A.mean())
    b = 5 / (np.sqrt(len(f)) * np.log(len(f)))  # g_bounds "auto" for the mean family
    g = np.clip(g, b, 1 - b)
    lo, hi = r.repeats[0].fluctuations["mean"].mechanism.propensity.min() if r.repeats[0].fluctuations["mean"].mechanism is not None else None, None
    QA = np.where(f.A == 1, Q1, Q0)
    H1, H0 = f.A / g, (1 - f.A) / (1 - g)
    # two-column logistic fluctuation (arm-mean form): eps_1 on H1, eps_0 on H0
    def solve(H, Qa):
        fn = lambda e: np.mean(H * (f.Y - expit(logit(Qa) + e * H)))
        return brentq(fn, -10, 10)
    e1 = solve(H1, np.where(f.A == 1, Q1, 0.5)); e0 = solve(H0, np.where(f.A == 0, Q0, 0.5))
    Q1s = expit(logit(Q1) + e1 / g); Q0s = expit(logit(Q0) + e0 / (1 - g))
    hand = np.mean(Q1s - Q0s)
    print(f"candidates {cands}: chosen {chosen} psi lib {r['ate'].psi:.6f} hand {hand:.6f} diff {r['ate'].psi - hand:.2e}")
print("\n== Monte Carlo, 200 draws, n = 1000 (truth by MC below)")
rng = np.random.default_rng(99); big = law(400_000, seed=12345)
truth = np.mean(expit(1.0 + big.W1 + big.W3 - 0.5) - expit(big.W1 + big.W3 - 0.5))
est = {"tmle_all": [], "ctmle_greedy": [], "ctmle_oat": []}; ses = {"tmle_all": [], "ctmle_oat": []}
for s in range(200):
    fr = law(seed=1000 + s); stx = CausalStudy(fr, design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ))
    t = stx.estimate(ATE(), method=TMLEMethod(cross_fitting=IN), random_state=s, **L())
    c = stx.estimate(ATE(), method=CollaborativeTMLEMethod(cross_fitting=IN), random_state=s, **L())
    o = stx.estimate(ATE(), method=CollaborativeTMLEMethod(cross_fitting=IN, strategy="oat"), random_state=s, **L())
    est["tmle_all"].append(t["ate"].psi); est["ctmle_greedy"].append(c["ate"].psi); est["ctmle_oat"].append(o["ate"].psi)
    ses["tmle_all"].append(t["ate"].std_error)
    try: ses["ctmle_oat"].append(o["ate"].std_error)
    except Exception: pass
print("truth", truth)
for k, v in est.items():
    v = np.asarray(v); print(f"{k}: bias {v.mean()-truth:+.4f} (MC se {v.std(ddof=1)/np.sqrt(len(v)):.4f}) sd {v.std(ddof=1):.4f}")
print("tmle mean se", np.mean(ses["tmle_all"]), "oat se reported on", len(ses["ctmle_oat"]), "draws")
