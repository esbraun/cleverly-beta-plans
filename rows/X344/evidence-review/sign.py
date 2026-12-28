"""Finding 7: does a wide or penalized atom classifier pull the limits of the dose bound inward?

PYTHONPATH=<cleverly-tmle>/src:<cleverly-tmle> python sign.py N ATOMS_STEP C DESIGN DRAWS
Dose on 3 * STEP + 1 atoms of [0, 3] whose law depends on six covariates (multinomial logit), outcome model
correct with main terms, mechanism DESIGN (main or pairs) with penalty C. Prints, for the two
estimands, the drift of each limit in standard errors (minus = the lower end moves out, plus = the upper end moves out).
"""
import os, sys, warnings
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[k] = "1"
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy.special import expit, softmax
from sklearn.linear_model import LogisticRegression as LR
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures as PF
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
from cleverly.sensitivity import omitted_variable as ov
N, STEP, C, DESIGN, DRAWS = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), sys.argv[4], int(sys.argv[5])
J, p = 3 * STEP + 1, 6
DOSE = np.linspace(0, 3, J); MOVE = np.array([k + STEP if k + STEP < J else k for k in range(J)])
SLOPE = np.array([.35, -.3, .25, -.2, .15, .1]); B = np.array([.4, -.3, .2, .2, -.1, .1])
def law(w):
    g = softmax((w @ SLOPE)[:, None] * (DOSE - 1.5)[None], axis=1)
    pushed = np.zeros_like(g)
    for k in range(J): pushed[:, MOVE[k]] += g[:, k]
    return g, pushed / g
risk = lambda a, w: expit(-.6 + .4 * a + w @ B)
def terms(w, a, y):
    g, al = law(w); i = np.arange(len(w)); q = risk(DOSE[a], w)
    return q, al[i, a], al[i, MOVE[a]], risk(DOSE[MOVE[a]], w)
r0 = np.random.default_rng(1); W = r0.choice([-1., 1.], size=(400000, p)); G, AL = law(W)
Q = expit(-.6 + .4 * DOSE[None] + (W @ B)[:, None])
PSI = (G * Q[:, MOVE]).sum(1).mean(); NAT = (G * Q).sum(1).mean(); S2 = (G * Q * (1 - Q)).sum(1).mean(); NU2 = (G * AL ** 2).sum(1).mean()
rows = []
for seed in range(DRAWS):
    rng = np.random.default_rng([3447, seed, N, J]); w = rng.choice([-1., 1.], size=(N, p)); g, _ = law(w)
    a = np.minimum((rng.random(N)[:, None] > g.cumsum(1)).sum(1), J - 1)
    q = risk(DOSE[a], w); y = rng.binomial(1, q); q, al, am, qd = terms(w, a, y)
    f = pd.DataFrame(w, columns=[f"W{i}" for i in range(p)]).assign(A=DOSE[a], Y=y.astype(float))
    lr = lambda c: LR(C=c, max_iter=3000, solver="lbfgs" if J > 4 else "newton-cholesky")
    m = lr(C) if DESIGN == "main" else make_pipeline(PF(2, interaction_only=True, include_bias=False), lr(C))
    r = TMLE(outcome_learner=LR(C=1e8, max_iter=3000, solver="newton-cholesky"), treatment_learner=m, cross_fit=False, simultaneous=False, g_bounds=(.01, .99), random_state=0, density_bins=J,
             policies=[Shift(0., cap=3., name="natural course"), Shift(1., cap=3., name="+1")]).fit(
        f, outcome="Y", treatment="A", covariates=[f"W{i}" for i in range(p)], dose_atoms=tuple(DOSE)).single()
    s = np.sqrt(.3 * .2 / .8)
    for name, t0, n2, phi, me in (("mean", PSI, NU2, al * (y - q) + qd - PSI, "ey_policy[+1]"),
                                  ("contrast", PSI - NAT, NU2 - 1, al * (y - q) + qd - y - (PSI - NAT), "ate_policy[+1 vs natural course]")):
        sc = np.sqrt(S2 * n2); pb = (n2 * ((y - q) ** 2 - S2) + S2 * (2 * am - al ** 2 - NU2)) / (2 * sc)
        b = ov.omitted_variable_bounds(r, me, cf_y=.3, cf_d=.2, level=.95)
        for side, end in ((-1, "lower"), (1, "upper")):
            c, t = phi + side * s * pb, t0 + side * s * sc
            lim = b.ci_lower if side < 0 else b.ci_upper
            rows.append((name, end, (getattr(b, end) - t - c.mean()) / (c.std() / N ** .5), float(side * (lim - t) >= 0), b.limit_reading.licensed))
d = pd.DataFrame(rows, columns=["estimand", "end", "z", "covered", "licensed"])
print(sys.argv[1:], d.groupby(["estimand", "end"]).agg(z=("z", "mean"), se=("z", "sem"), cov=("covered", "mean"), lic=("licensed", "mean")).round(3).to_string().replace("\n", "\n   "), flush=True)
